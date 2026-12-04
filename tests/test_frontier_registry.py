"""Frontier registry is a read-only provenance and navigation index."""
import copy
import importlib.util
from pathlib import Path
import unittest

SCRIPT=Path(__file__).resolve().parents[1]/"scripts/project/frontier.py"
spec=importlib.util.spec_from_file_location("frontier",SCRIPT)
frontier=importlib.util.module_from_spec(spec)
spec.loader.exec_module(frontier)

class FrontierTests(unittest.TestCase):
    def test_all_original_findings_and_paths(self):
        self.assertEqual(frontier.validate(frontier.load()),[])
    def test_duplicate_and_unknown_track_rejected(self):
        d=copy.deepcopy(frontier.load())
        d["findings"].append(copy.deepcopy(d["findings"][0]))
        d["findings"][0]["track"]="missing"
        errs=frontier.validate(d)
        self.assertTrue(any("Duplicate" in e for e in errs))
        self.assertTrue(any("unknown track" in e for e in errs))
    def test_originality_verdicts_complete(self):
        d=frontier.load()
        retained={r["id"] for r in d["findings"] if r["originality"]["disposition"]=="retained_candidate"}
        self.assertEqual(retained,{"F02","F06","F29","F32","F33","F38"})
        self.assertEqual(sum(r["originality"]["disposition"]=="archived" for r in d["findings"]),43)
        d["findings"][0].pop("originality")
        self.assertTrue(any("originality" in e for e in frontier.validate(d)))
    def test_missing_source_rejected(self):
        d=copy.deepcopy(frontier.load())
        d["findings"][0]["sources"]=["not-present.md"]
        self.assertTrue(any("Missing" in e for e in frontier.validate(d)))

if __name__=="__main__":
    unittest.main()
