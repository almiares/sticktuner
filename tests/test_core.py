import unittest
import numpy as np
from analysis_core import calculate_axis, Diagnostic, phase_at, default_roles
from backend import DemoBackend

class TestAxis(unittest.TestCase):
    def test_stable(self):
        r=calculate_axis([0]*60,[-1,1],[[0]*30]*3)
        self.assertEqual(r.deadzone_pct,.5)
        self.assertEqual(r.status,"Estable en prueba")
    def test_drift_jitter(self):
        r=calculate_axis([.02,.03]*30,[-1,1],[[.035]*30]*3)
        self.assertAlmostEqual(r.center_pct,2.5)
        self.assertAlmostEqual(r.jitter_pct,1)
        self.assertAlmostEqual(r.return_error_pct,3.5)
        self.assertEqual(r.deadzone_pct,4)
        self.assertIn("Deriva",r.status)
        self.assertIn("Jitter",r.status)
    def test_negative_and_peak(self):
        r=calculate_axis([-.015]*59+[-.034],[-1,1],[[0]*20]*3)
        self.assertAlmostEqual(r.center_pct,-1.5)
        self.assertEqual(r.deadzone_pct,3.9)
    def test_no_center(self):
        r=calculate_axis([.8]*40,[-1,1],[[.8]*40]*3,False)
        self.assertIsNone(r.deadzone_pct)
        self.assertEqual(r.high_pct,100)
    def test_insufficient(self):
        self.assertIsNone(calculate_axis([0]*10,[-1,1],[[0]*30]*3).deadzone_pct)
        self.assertIsNone(calculate_axis([0]*60,[-1,1],[[0]*30]*2).deadzone_pct)
    def test_large_and_incomplete(self):
        r=calculate_axis([.2]*40,[-.7,.8],[[0]*30]*3)
        self.assertIn("Revisar prueba",r.status)
        self.assertIn("Recorrido incompleto",r.status)
    def test_rounding_cap(self):
        r=calculate_axis([1]*40,[-1,1],[[1]*30]*3)
        self.assertEqual(r.deadzone_pct,100)

class TestDiagnostic(unittest.TestCase):
    def test_phase_boundary(self):
        self.assertEqual(phase_at(10)[0],"travel")
        self.assertEqual(phase_at(25)[:3],("return",0,False))
        self.assertEqual(phase_at(29)[:3],("return",0,True))
        self.assertEqual(phase_at(35)[:3],("return",1,True))
        self.assertEqual(phase_at(43)[0],"done")
    def test_two_devices(self):
        d=Diagnostic(100,{1:default_roles(4),2:default_roles(4)})
        for t in np.arange(0,43,.02):
            p,_,record,_=phase_at(t)
            x=(-1 if int(t*10)%2 else 1) if p=="travel" else 0 if record else .9
            d.feed(100+t,{1:(x,x,x,.6),2:(x,x,.025 if p!="travel" else x,-.8)})
        r=d.finish()
        self.assertEqual(r[1][0].deadzone_pct,.5)
        self.assertEqual(r[2][2].deadzone_pct,3)
        self.assertIsNone(r[2][3].deadzone_pct)
    def test_demo_two(self):
        b=DemoBackend()
        self.assertEqual(len(b.poll()),2)
        self.assertEqual(len(b.poll()[0].axes),4)

if __name__=="__main__": unittest.main()
