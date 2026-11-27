import unittest
from unittest.mock import patch
import numpy as np
from fastapi.testclient import TestClient
from .api import create_app
from .exploration import NativeExplorer, region_context
from .test_api import Stub


class ExplorationTests(unittest.TestCase):
    def setUp(self):
        self.explorer = NativeExplorer()

    def test_taxonomy_and_index_contract(self):
        self.assertEqual(len(self.explorer.species), 14597)
        self.assertEqual(len(self.explorer.events), 198)
        self.assertEqual(self.explorer.entries[9791]["scientific"], "Pavo cristatus")
        with self.assertRaises(RuntimeError):
            self.explorer.verify_mapping([9791],["Wrong species"])

    def test_multilabel_ranking_silence_and_no_rejection(self):
        logits = np.full(14795,-12.)
        logits[9791], logits[64] = 2., 1.5
        args = [np.ones(1536),logits,np.array([.8,.2]),[{"scientific":"Pavo cristatus"},{"scientific":"Other"}],{"center":np.zeros(1536),"scale":np.ones(1536)}]
        window = self.explorer.window(*args,True)
        self.assertEqual([x["index"] for x in window["candidates"][:2]],[9791,64])
        self.assertGreater(sum(x["score"] for x in window["candidates"][:2]),1)
        self.assertFalse(window["uncertainty"]["rejection_applied"])
        self.assertFalse(self.explorer.window(*args,False)["candidates"])
        summary = self.explorer.summary([{"exploration":window}])
        self.assertEqual(summary["candidates"][0]["peak_window"],0)

    def test_large_logits_keep_true_order(self):
        values=np.full(14795,-20.)
        values[64],values[9791]=200.,201.
        ranked=self.explorer.ranked(values,self.explorer.species,2)
        self.assertEqual([x["index"] for x in ranked],[9791,64])

    def test_search_and_input_bounds(self):
        explorer = self.explorer
        class Model(Stub):
            def __init__(self): self.explorer=explorer
        with TestClient(create_app(Model)) as api:
            r=api.get("/api/species?q=Indian%20Peafowl").json()
            self.assertEqual(r["results"][0]["index"],9791)
            self.assertEqual(api.get("/api/region?country=ZZ&indices=9791").status_code,400)
            self.assertEqual(api.get("/api/region?country=IN&indices=-1").status_code,400)
            self.assertEqual(api.get("/api/region?country=IN&indices=14795").status_code,400)

    def test_region_preserves_unknown(self):
        with patch("backend.exploration._occurrence",return_value={"status":"unknown","reason":"unavailable"}):
            r=region_context(self.explorer,[9791],"IN")
        self.assertEqual(r["results"][0]["status"],"unknown")
        self.assertIn("not a native-range",r["disclosure"])


if __name__ == "__main__": unittest.main()
