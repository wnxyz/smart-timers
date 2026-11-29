import importlib.util
from pathlib import Path
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo
import unittest
spec=importlib.util.spec_from_file_location('engine',Path(__file__).parents[1]/'custom_components/smart_timers/engine.py')
e=importlib.util.module_from_spec(spec);spec.loader.exec_module(e)
TZ=ZoneInfo('Europe/London');UTC=timezone.utc

def t(s): return datetime.fromisoformat(s).replace(tzinfo=TZ).astimezone(UTC)
def solar(day,kind):return e.local_instant(day,'07:45' if kind=='sunrise' else '16:00',TZ)
def fixed(x):return {'kind':'fixed','time':x}
def w(a,b,**extra):return {'id':extra.pop('id','a'),'start':a,'end':b,**extra}
class TestEngine(unittest.TestCase):
    def ev(self,windows,at):return e.evaluate(windows,t(at),TZ,solar,'timer')
    def test_christmas(self):
        windows=[w(fixed('07:30'),fixed('08:30')),w({'kind':'sunset'},fixed('23:30'),id='b')]
        for hh,expected in [('07:29',False),('07:30',True),('08:29',True),('08:30',False),('16:00',True),('23:30',False)]:
            self.assertEqual(self.ev(windows,'2026-11-27T'+hh)[0],expected)
    def test_overlap(self):
        windows=[w(fixed('16:00'),fixed('20:00')),w(fixed('18:00'),fixed('22:00'),id='b')]
        active,on,off=self.ev(windows,'2026-11-27T19:00');self.assertTrue(active);self.assertEqual(off,t('2026-11-27T22:00'));self.assertEqual(on,t('2026-11-28T16:00'))
    def test_adjacent(self):
        windows=[w(fixed('10:00'),fixed('11:00')),w(fixed('11:00'),fixed('12:00'),id='b')]
        self.assertEqual(self.ev(windows,'2026-11-27T10:30')[2],t('2026-11-27T12:00'))
    def test_midnight_start_day(self):
        windows=[w(fixed('23:00'),fixed('02:00'),overnight=True,days=[4])]
        self.assertTrue(self.ev(windows,'2026-11-28T01:00')[0]);self.assertFalse(self.ev(windows,'2026-11-28T02:00')[0]);self.assertFalse(self.ev(windows,'2026-11-29T01:00')[0])
    def test_compound(self):
        windows=[w(fixed('05:00'),{'kind':'later','time':'08:00','solar':'sunrise','offset':30})]
        self.assertTrue(self.ev(windows,'2026-11-27T08:10')[0]);self.assertFalse(self.ev(windows,'2026-11-27T08:15')[0])
    def test_earlier(self):
        windows=[w(fixed('05:00'),{'kind':'earlier','time':'08:00','solar':'sunrise','offset':0})]
        self.assertEqual(self.ev(windows,'2026-11-27T06:00')[2],t('2026-11-27T07:45'))
    def test_random_stable(self):
        window=w({'kind':'sunset'},{'kind':'random','time':'23:00','latest':'23:30'})
        day=date(2026,11,27);a=e.occurrence(window,day,TZ,solar,'timer');b=e.occurrence(window,day,TZ,solar,'timer');self.assertEqual(a,b);self.assertTrue(t('2026-11-27T23:00')<=a[1]<=t('2026-11-27T23:30'))
    def test_season_wrap(self):
        windows=[w(fixed('07:30'),fixed('08:30'),season=['11-15','01-06'])]
        self.assertTrue(self.ev(windows,'2027-01-06T08:00')[0]);self.assertFalse(self.ev(windows,'2027-01-07T08:00')[0]);self.assertFalse(self.ev(windows,'2027-07-01T08:00')[0])
    def test_invalid_solar(self):
        self.assertIsNone(e.occurrence(w({'kind':'sunset'},fixed('15:00')),date(2026,11,27),TZ,solar,'a'))
        self.assertIsNone(e.occurrence(w({'kind':'sunset'},fixed('23:00')),date(2026,11,27),TZ,lambda d,k:None,'a'))
    def test_duration_crossing(self):
        windows=[w(fixed('23:30'),{'kind':'duration','minutes':90})];self.assertTrue(self.ev(windows,'2026-11-28T00:30')[0]);self.assertFalse(self.ev(windows,'2026-11-28T01:00')[0])
    def test_spring_forward(self):
        x=e.local_instant(date(2026,3,29),'01:30',TZ);self.assertEqual(x.astimezone(TZ).hour,2)
    def test_fall_back(self):
        a=e.local_instant(date(2026,10,25),'01:30',TZ);b=e.local_instant(date(2026,10,25),'01:30',TZ,True);self.assertEqual(b-a,timedelta(hours=1))
    def test_disabled_empty(self):
        self.assertEqual(self.ev([w(fixed('07:00'),fixed('09:00'),enabled=False)],'2026-11-27T08:00'),(False,None,None))
    def test_priority(self):
        self.assertIsNone(e.desired_state('Paused',True,True));self.assertFalse(e.desired_state('Temporary OFF',True,True));self.assertTrue(e.desired_state('Permanent ON',False,False));self.assertTrue(e.desired_state('Auto',False,True));self.assertFalse(e.desired_state('Auto',False,False))
    def test_continuous(self):
        windows=[w(fixed('00:00'),fixed('00:00'),overnight=True)]
        self.assertEqual(self.ev(windows,'2026-11-27T08:00'),(True,None,None))
if __name__=='__main__':unittest.main()
