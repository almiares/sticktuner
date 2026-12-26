import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from correction_core import *
from vjoy_output import Feeder,VJoyError,OWN,FREE

class CorrectionTest(unittest.TestCase):
    def test_center_and_endpoints(self):
        a=AxisConfig(0,center=.05,deadzone=.03)
        self.assertEqual(a.transform(.05),0)
        self.assertAlmostEqual(a.transform(-1),-1)
        self.assertAlmostEqual(a.transform(1),1)
        self.assertEqual(a.transform(.06),0)
    def test_gain_curve_inversion(self):
        self.assertAlmostEqual(AxisConfig(0,gain=2,curve=2,invert=True).transform(.5),-.5)
        self.assertEqual(AxisConfig(0,gain=2).transform(.9),1)
        self.assertEqual(AxisConfig(0,gain=.5).transform(-1),-.5)
    def test_slider(self):
        a=AxisConfig(3,invert=True)
        self.assertEqual(a.transform(-1,True),1)
        self.assertEqual(a.transform(1,True),-1)
        self.assertEqual(a.transform(0,True),0)
    def test_center_capture(self):
        cfg=SlotConfig()
        self.assertEqual(capture_centers(cfg,[(.02,-.01,.04,.9)]*30),[.02,-.01,.04])
        with self.assertRaises(ValueError):capture_centers(cfg,[(.3,0,0,0)]*30)
        with self.assertRaises(ValueError):capture_centers(cfg,[(.1,0,0,0),(-.1,0,0,0)]*20)
        with self.assertRaises(ValueError):capture_centers(cfg,[(0,0,0,0)]*10)
    def test_profile_roundtrip(self):
        with TemporaryDirectory() as t:
            p=Path(t)/"test.json";a,b=SlotConfig(),SlotConfig();a.axes[0].center=.01;b.axes[2].invert=True
            save_profile(p,[a,b]);self.assertEqual(read_profile(p),[a,b])
            p.write_text('{"version":2,"slots":[]}')
            with self.assertRaises(ValueError):read_profile(p)
    def test_validation(self):
        s=SlotConfig();s.axes[2].source=0
        with self.assertRaises(ValueError):s.validate()
        s=SlotConfig();s.axes[0].gain=float("nan")
        with self.assertRaises(ValueError):s.validate()
        s=SlotConfig();s.axes[3].center=.01
        with self.assertRaises(ValueError):s.validate()
    def test_hat(self):
        for h,a in [((0,0),0xffffffff),((0,1),0),((1,1),4500),((1,0),9000),((0,-1),18000),((-1,0),27000),((-1,1),31500)]:
            self.assertEqual(hat_angle(h),a)

class FakeAPI:
    def __init__(self):
        self.owned=set();self.calls=[];self.fail_id=None;self.fail_write=False
    def describe(self,i):return {u:(0,32768) for u in USAGES}
    def AcquireVJD(self,i):
        if i==self.fail_id:return False
        self.owned.add(i);return True
    def GetVJDStatus(self,i):return OWN if i in self.owned else FREE
    def ResetVJD(self,i):self.calls.append(("reset",i));return True
    def ResetButtons(self,i):self.calls.append(("reset_buttons",i));return True
    def ResetPovs(self,i):self.calls.append(("reset_povs",i));return True
    def SetAxis(self,val,i,u):
        self.calls.append(("axis",i,u,val));return not self.fail_write
    def SetBtn(self,v,i,b):self.calls.append(("button",i,b,v));return True
    def SetContPov(self,v,i,h):self.calls.append(("hat",i,h,v));return True
    def RelinquishVJD(self,i):self.owned.discard(i);self.calls.append(("release",i))

class FeederTest(unittest.TestCase):
    def test_two_outputs_and_stop(self):
        a=FakeAPI();f=Feeder(a);f.start()
        self.assertEqual(a.owned,{1,2})
        f.send(1,(1,-1,.25,0),(2,16),(1,1))
        f.send(2,(0,0,0,1),(1,),(0,1))
        self.assertIn(("axis",1,0x30,32768),a.calls)
        self.assertIn(("axis",1,0x31,0),a.calls)
        self.assertIn(("button",1,16,1),a.calls)
        self.assertIn(("hat",1,1,4500),a.calls)
        self.assertIn(("axis",2,0x36,32768),a.calls)
        f.send(1,(0,0,0,0),(),(0,0))
        self.assertIn(("button",1,16,0),a.calls)
        self.assertEqual(f.stop(),[]);self.assertEqual(a.owned,set())
        self.assertIn(("release",2),a.calls)
    def test_partial_acquire_rollback(self):
        a=FakeAPI();a.fail_id=2;f=Feeder(a)
        with self.assertRaises(VJoyError):f.start()
        self.assertEqual(a.owned,set());self.assertEqual(f.owned,{})
    def test_error_neutralize(self):
        a=FakeAPI();f=Feeder(a);f.start();a.fail_write=True
        with self.assertRaises(VJoyError):f.send(1,(1,0,0,0),(),(0,0))
        self.assertTrue(f.stop());self.assertEqual(a.owned,set())
    def test_lost_device(self):
        a=FakeAPI();f=Feeder(a);f.start();a.owned.remove(1)
        with self.assertRaises(VJoyError):f.send(1,(0,0,0,0),(),(0,0))
        self.assertTrue(f.stop());self.assertEqual(a.owned,set())

if __name__=="__main__":unittest.main()
