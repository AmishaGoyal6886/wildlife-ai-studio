import copy
import unittest
from .unified import UnifiedDecision


def window(native="Outside species",focal="Covered species",event="Animal",start=0,alert=False):
    s=lambda name:dict(id=name,scientific=name,common=name,score=99)
    return dict(start=start,end=start+5,focal=[s(focal)],detections=[dict(s(native),percentile=1)] if alert else [],
                exploration=dict(candidates=[dict(s(native),index=42)],sound_events=[dict(common=event)],
                                 uncertainty=dict(native_margin=5,focal_margin=.5)))


class FusionTests(unittest.TestCase):
    def setUp(self):
        self.f=UnifiedDecision(["Covered species"],["Covered species","Outside species"],dict(version="test",native_margin=1,focal_margin=.2,outside_min_windows=2))

    def test_outside_coverage_repeated_evidence(self):
        self.assertIsNone(self.f.apply([window()])["primary"])
        result=self.f.apply([window(),window(start=5)])
        self.assertEqual(result["primary"]["scientific"],"Outside species")
        self.assertEqual(result["primary"]["window_indices"],[0,1])

    def test_conflict_and_noise_abstain(self):
        self.assertIsNone(self.f.apply([window(native="Covered species",focal="Different species")])["primary"])
        self.assertIsNone(self.f.apply([window(native="Covered species",event="Speech")])["primary"])

    def test_silence_and_scores_not_mixed(self):
        w=window(native="Covered species");result=self.f.apply([w])
        changed=copy.deepcopy(w);changed["focal"][0]["score"]=.0001;changed["exploration"]["candidates"][0]["score"]=-900
        self.assertEqual(result,self.f.apply([changed]))
        w["exploration"]["candidates"]=[];w["exploration"]["sound_events"]=[]
        self.assertTrue(self.f.apply([w])["abstained"])

    def test_alerts_deduplicated_and_not_recalibrated(self):
        result=self.f.apply([window(alert=True),window(alert=True,start=5)])
        self.assertEqual(len(result["historically_supported_alerts"]),1)
        self.assertEqual(result["historically_supported_alerts"][0]["historical_percentile"],1)
        self.assertEqual(len(result["historically_supported_alerts"][0]["intervals"]),2)


if __name__ == "__main__": unittest.main()
