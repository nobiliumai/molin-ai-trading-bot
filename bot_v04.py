"""BTC/USD paper replay. Python 3.10+, standard library only."""
import argparse, csv, json, math, statistics, time, urllib.request, urllib.parse
from datetime import datetime, timezone
from pathlib import Path
from dataclasses import dataclass
FEE=.001
CAPITAL=10000.
STEP=60
N=1440

def iso(t): return datetime.fromtimestamp(t,timezone.utc).isoformat()
@dataclass(frozen=True)
class Candle:
    t:int
    o:float
    c:float

def fetch(start,end):
    out={}
    for a in range(start,end,STEP*250):
        b=min(end,a+STEP*250)
        q=urllib.parse.urlencode(dict(start=iso(a),end=iso(b),granularity=STEP))
        req=urllib.request.Request('https://api.exchange.coinbase.com/products/BTC-USD/candles?'+q,headers={'User-Agent':'BTC-paper-replay/0.4','Accept':'application/json'})
        for attempt in range(3):
            try:
                with urllib.request.urlopen(req,timeout=20) as r: rows=json.load(r)
                if not isinstance(rows,list): raise ValueError(str(rows))
                break
            except (OSError,ValueError):
                if attempt==2: raise
                time.sleep(2**attempt)
        for t,lo,hi,o,c,v in rows:
            if start<=t<end: out[int(t)]=Candle(int(t),float(o),float(c))
        time.sleep(.15)
    expected=list(range(start,end,STEP))
    if sorted(out)!=expected: raise ValueError(f'Incomplete feed: {len(out)}/{len(expected)} candles; no synthetic fills.')
    return [out[t] for t in expected]

def recovery_signal(h):
    """Fixed causal recovery rules; tuned on development windows only."""
    if len(h) < 90:
        return False
    p, prev = h[-1], h[-2]
    avg30 = statistics.mean(h[-30:])
    avg60 = statistics.mean(h[-60:])
    avg90 = statistics.mean(h[-90:])
    low10 = min(h[-10:])
    low15 = min(h[-15:])
    low20 = min(h[-20:])
    high45 = max(h[-45:])
    old_support = min(h[-75:-15])
    support = min(h[-55:-10])
    prev_support = min(h[-56:-11])
    r3 = p/h[-4]-1
    r5 = p/h[-6]-1
    r15 = p/h[-16]-1
    rising = r3 > .001 and p > prev
    failed_breakdown = low15 < old_support*.998 and p > old_support and r5 > .0015 and p < avg60
    volatility_recovery = r15 < -.004 and p/low10 > 1.003 and r3 > .0015 and p < avg30
    trend_pullback = avg30 > avg90*1.002 and low20 < high45*.995 and rising and p > avg90 and p < high45*.999
    support_reclaim = p > support and prev <= prev_support and low10 < support*.998 and r3 > .001
    return failed_breakdown or volatility_recovery or trend_pullback or support_reclaim

def signals(history,kind):
    if kind == 'recovery_v04':
        return recovery_signal(history), False
    if len(history)<30: return False,False
    fast=statistics.mean(history[-5:]); slow=statistics.mean(history[-30:]); p=history[-1]
    mean=statistics.mean(history[-20:]); sd=statistics.pstdev(history[-20:]); z=(p-mean)/sd if sd else 0
    momentum=(fast>slow*1.0005 and p>fast,fast<slow or p<fast*.998)
    reversal=(z<-1.5,z>=0)
    if kind=='momentum': return momentum
    if kind=='reversion': return reversal
    # Regime choice depends exclusively on closed historical candles.
    return momentum if abs(fast/slow-1)>.0015 else reversal

def replay(candles,kind='recovery_v04',slippage=0.):
    if len(candles)<31: raise ValueError('Insufficient candles')
    if any(not(math.isfinite(x.o) and math.isfinite(x.c) and x.o>0 and x.c>0) for x in candles): raise ValueError('Invalid prices')
    if any(b.t-a.t!=STEP for a,b in zip(candles,candles[1:])): raise ValueError('Missing or unordered candles')
    cash=CAPITAL; qty=0.; entry=None; history=[]; trades=[]; curve=[]; peak=CAPITAL; dd=0.; last_exit=-1000
    for i,x in enumerate(candles):
        buy,sell=signals(history,kind)
        # Prior candle closes generate signals; execute at next candle open.
        if qty:
            age=i-entry['index']; change=history[-1]/entry['buy_price']-1
            if sell or change<=(-.0075 if kind=="recovery_v04" else -.006) or change>=(.010 if kind=="recovery_v04" else .009) or age>=90 or i==len(candles)-1:
                price=x.o*(1-slippage); gross=qty*price; fee=gross*FEE; cash=gross-fee
                trades.append(dict(buy_time=entry['buy_time'],buy_price=entry['buy_price'],sell_time=iso(x.t),sell_price=price,size_btc=qty,buy_fee=entry['buy_fee'],sell_fee=fee,pnl=cash-entry['cash_before']))
                qty=0.; entry=None; last_exit=i
        elif buy and i<len(candles)-1 and (kind!="recovery_v04" or (len(trades)<10 and i-last_exit>=25 and i<len(candles)-15)):
            price=x.o*(1+slippage); notional=cash/(1+FEE); fee=notional*FEE; qty=notional/price
            entry=dict(index=i,buy_time=iso(x.t),buy_price=price,buy_fee=fee,cash_before=cash); cash=0.
        equity=cash+qty*x.c*(1-FEE)*(1-slippage); peak=max(peak,equity); dd=max(dd,1-equity/peak)
        curve.append(equity); history.append(x.c)
    bh=CAPITAL/(1+FEE)/(candles[0].o*(1+slippage))*candles[-1].c*(1-slippage)*(1-FEE)
    return dict(strategy=kind,start=iso(candles[0].t),end=iso(candles[-1].t+STEP),initial=CAPITAL,final=cash,pnl=cash-CAPITAL,return_pct=(cash/CAPITAL-1)*100,trade_count=len(trades),btc=qty,buy_hold=bh,buy_hold_pct=(bh/CAPITAL-1)*100,fees=sum(t['buy_fee']+t['sell_fee'] for t in trades),max_drawdown_pct=dd*100,passed=cash>CAPITAL and len(trades)>=5 and qty==0,trades=trades,curve=curve)

def report(r,out):
    out.mkdir(parents=True,exist_ok=True)
    (out/'results.json').write_text(json.dumps(r,indent=2),encoding='utf-8')
    fields=['buy_time','buy_price','sell_time','sell_price','size_btc','buy_fee','sell_fee','pnl']
    with (out/'trades.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(r['trades'])
    for t in r['trades']: print(json.dumps(t))
    print(json.dumps({k:v for k,v in r.items() if k not in ('trades','curve')},indent=2))
    lo=min(r['curve']+[CAPITAL]); hi=max(r['curve']+[CAPITAL]); span=max(hi-lo,1)
    points=' '.join(f'{20+i*760/max(1,len(r["curve"])-1):.2f},{205-(v-lo)*180/span:.2f}' for i,v in enumerate(r['curve']))
    cards=''.join(f'<section><small>{label}</small><strong>{value}</strong></section>' for label,value in [('Final balance',f'${r["final"]:,.2f}'),('Net return',f'{r["return_pct"]:+.3f}%'),('Closed trades',r['trade_count']),('Buy & hold',f'{r["buy_hold_pct"]:+.3f}%'),('Fees',f'${r["fees"]:.2f}'),('Max drawdown',f'{r["max_drawdown_pct"]:.3f}%')])
    rows=''.join('<tr>'+''.join(f'<td>{t[k]:.6f}</td>' if isinstance(t[k],float) else f'<td>{t[k]}</td>' for k in fields)+'</tr>' for t in r['trades'])
    (out/'report.html').write_text(f'''<!doctype html><meta charset=utf-8><title>BTC paper replay</title><style>body{{font:16px system-ui;background:#101d33;color:#f7f8fb;max-width:1100px;margin:40px auto;padding:20px}}h1{{font-size:30px}}main{{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px}}section{{background:#20324c;padding:20px;border-radius:8px}}small,strong{{display:block}}strong{{font-size:25px;margin-top:8px}}table{{border-collapse:collapse;font-size:12px;width:100%}}td,th{{text-align:left;padding:8px;border-bottom:1px solid #53627a}}svg{{width:100%;background:#17263d}}.note{{color:#bec9da}}</style><h1>BTC/USD paper trading</h1><p class=note>{r['start']} to {r['end']}  /  {r['strategy']}  /  Coinbase  /  0.1% each side</p><p>Acceptance criteria: <b>{'PASS' if r['passed'] else 'FAIL'}</b>  /  BTC remaining: {r['btc']}</p><main>{cards}</main><h2>Portfolio equity</h2><p class=note>Range ${lo:,.2f} to ${hi:,.2f}; marked to liquidation value.</p><svg viewBox="0 0 800 225" role="img" aria-label="Equity curve"><polyline points="{points}" fill="none" stroke="#b69a61" stroke-width="2"/></svg><h2>Trade ledger</h2><div style="overflow:auto"><table><thead><tr>{''.join(f'<th>{k}</th>' for k in fields)}</tr></thead><tbody>{rows}</tbody></table></div><p class=note>Historical simulation only. Future profitability is not guaranteed. Candle-open fills are an approximation.</p>''',encoding='utf-8')

def main():
    p=argparse.ArgumentParser(); p.add_argument('--evaluate',type=int,default=0,help='Number of preceding disjoint 24h windows for research only'); p.add_argument('--out',default='output'); a=p.parse_args()
    end=int(time.time())//STEP*STEP
    if not 0<=a.evaluate<=30: p.error('evaluate must be 0..30')
    data=fetch(end-N*STEP*(a.evaluate+1),end)
    out=Path(a.out)
    if a.evaluate:
        out.mkdir(parents=True,exist_ok=True); results=[]
        for j in range(a.evaluate):
            window=data[j*N:(j+1)*N]
            for k in ('momentum','reversion','adaptive','recovery_v04'):
                r=replay(window,k); results.append({x:y for x,y in r.items() if x not in ('trades','curve')})
        (out/'research.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
        for k in ('momentum','reversion','adaptive','recovery_v04'):
            rr=[r for r in results if r['strategy']==k]; print(k,'pass',sum(r['passed'] for r in rr),'/',len(rr),'median return %',statistics.median(r['return_pct'] for r in rr))
    # No retrospective selection based on the evaluation or latest window.
    report(replay(data[-N:]),out)
if __name__=='__main__': main()