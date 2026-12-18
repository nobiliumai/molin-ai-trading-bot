import unittest, math
from unittest.mock import patch
from bot import *
class Tests(unittest.TestCase):
    def data(self): return [Candle(i*60,100+math.sin(i/9)*3,100+math.sin(i/9)*3) for i in range(1440)]
    def test_accounting(self):
        r=replay(self.data()); self.assertAlmostEqual(r['final'],CAPITAL+sum(t['pnl'] for t in r['trades']),places=7); self.assertEqual(r['btc'],0)
        for t in r['trades']:
            self.assertAlmostEqual(t['buy_fee'],t['size_btc']*t['buy_price']*FEE); self.assertAlmostEqual(t['sell_fee'],t['size_btc']*t['sell_price']*FEE)
    def test_no_future(self):
        a=self.data(); b=a[:700]+[Candle(x.t,x.o*2,x.c*2) for x in a[700:]]
        ra,rb=replay(a),replay(b); cutoff=iso(a[700].t)
        self.assertEqual([t for t in ra['trades'] if t['sell_time']<cutoff],[t for t in rb['trades'] if t['sell_time']<cutoff]); self.assertEqual(ra['curve'][:700],rb['curve'][:700])
    def test_flat_market_fails(self):
        r=replay([Candle(i*60,100,100) for i in range(1440)]); self.assertFalse(r['passed']); self.assertEqual(r['trade_count'],0)
    def test_missing_data(self):
        with self.assertRaises(ValueError): replay(self.data()[:40]+self.data()[41:])
    def test_forced_exit(self):
        with patch('bot.signals',return_value=(True,False)):
            r=replay([Candle(i*60,100,100) for i in range(40)]); self.assertEqual(r['btc'],0); self.assertEqual(r['trades'][-1]['sell_time'],iso(39*60)); self.assertLess(r['final'],CAPITAL)
    def test_benchmark(self):
        r=replay([Candle(i*60,100,100) for i in range(1440)]); self.assertAlmostEqual(r['buy_hold'],CAPITAL/(1+FEE)*(1-FEE))
if __name__=='__main__': unittest.main()
