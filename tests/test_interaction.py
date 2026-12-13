import unittest
from interaction import WinkDetector, CursorFilter, calibration_mapping


class WinkTests(unittest.TestCase):
    def setUp(self):
        self.d=WinkDetector()

    def feed(self,frames,**kwargs):
        return [v for t,l,r in frames if (v:=self.d.update(t,l,r,**kwargs)) is not None]

    def test_single_wink_fires_on_release(self):
        self.assertEqual(self.feed([(0,.3,.3),(.07,.3,.3),(.10,.1,.3),(.20,.1,.3)]),[])
        self.assertEqual(self.feed([(.23,.3,.3),(.30,.3,.3)]),["left"])

    def test_swapped_right(self):
        self.assertEqual(self.feed([(0,.3,.3),(.07,.3,.3),(.1,.3,.1),(.22,.3,.3)],swapped=True),["left"])

    def test_asymmetric_bilateral_blink(self):
        self.assertEqual(self.feed([(0,.3,.3),(.07,.3,.3),(.1,.1,.3),(.19,.1,.1),(.23,.3,.1),(.3,.3,.3)]),[])

    def test_short_noise(self):
        self.assertEqual(self.feed([(0,.3,.3),(.07,.3,.3),(.1,.1,.3),(.13,.3,.3)]),[])

    def test_long_closure(self):
        self.assertEqual(self.feed([(0,.3,.3),(.07,.3,.3),(.1,.1,.3)]+[(t/10,.1,.3) for t in range(2,9)]+[(.9,.3,.3)]),[])

    def test_gap_cancels_pending(self):
        self.feed([(0,.3,.3),(.07,.3,.3),(.1,.1,.3)])
        self.assertEqual(self.feed([(.5,.3,.3)]),[])

    def test_pause_cancels_and_requires_rearm(self):
        self.feed([(0,.3,.3),(.07,.3,.3),(.1,.1,.3)])
        self.assertIsNone(self.d.update(.2,.3,.3,enabled=False))
        self.assertEqual(self.feed([(.21,.1,.3),(.33,.3,.3)]),[])

    def test_invalid_landmarks_cancel(self):
        self.feed([(0,.3,.3),(.07,.3,.3),(.1,.1,.3)])
        self.assertIsNone(self.d.update(.2,float("nan"),.3))
        self.assertEqual(self.feed([(.21,.3,.3)]),[])

    def test_cooldown(self):
        frames=[(0,.3,.3),(.07,.3,.3),(.1,.1,.3),(.22,.3,.3),(.3,.3,.3),(.32,.3,.1),(.44,.3,.3)]
        self.assertEqual(self.feed(frames),["left"])

    def test_hysteresis_does_not_release_early(self):
        self.assertEqual(self.feed([(0,.3,.3),(.07,.3,.3),(.1,.1,.3),(.2,.24,.3),(.25,.3,.3)]),["left"])


class CursorTests(unittest.TestCase):
    def test_small_steps_accumulate(self):
        f=CursorFilter()
        f.update(0,(10,0),(0,0))
        moves=[v for i in range(1,31) if (v:=f.update(i*.01,(10,0),(0,0))) is not None]
        self.assertTrue(moves)
        self.assertGreaterEqual(moves[-1][0],8)

    def test_stale_target_and_pause_reset(self):
        f=CursorFilter()
        f.update(0,(100,100),(0,0))
        self.assertIsNone(f.update(.5,(100,100),(20,20)))
        self.assertIsNone(f.update(.51,None,(20,20),enabled=False))
        self.assertIsNone(f.update(.52,(100,100),(20,20)))

    def test_time_based_smoothing(self):
        a,b=CursorFilter(),CursorFilter()
        for f in (a,b):
            f.update(0,(100,0),(0,0))
        for i in range(1,11):
            a.update(i*.01,(100,0),(0,0))
        for i in range(1,6):
            b.update(i*.02,(100,0),(0,0))
        self.assertAlmostEqual(a.filtered[0],b.filtered[0],places=9)

    def test_calibration_requires_unilateral_evidence(self):
        self.assertIsNone(calibration_mapping([(.1,.1)]*10,"left"))
        self.assertIsNone(calibration_mapping([(.1,.3)]*3+[(.3,.1)]*3,"left"))
        self.assertTrue(calibration_mapping([(.3,.1)]*3,"left"))
        self.assertFalse(calibration_mapping([(.1,.3)]*3,"left"))


if __name__=="__main__":
    unittest.main()
