#!/usr/bin/env python3
import sys, unittest, tempfile, csv, shutil
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "gates"))
from common import validate_contract

FACT = ["claim_id","sentence_id","claim","status","source_tier","source_url","notes"]

class TestFactContract(unittest.TestCase):
    def _check(self, status):
        d = Path(tempfile.mkdtemp())
        try:
            p = d / "EP99_fact_check.csv"
            with p.open("w", encoding="utf-8-sig", newline="") as f:
                w = csv.DictWriter(f, fieldnames=FACT); w.writeheader()
                w.writerow({"claim_id":"C1","sentence_id":"P01-S01","claim":"x","status":status,"source_tier":"1","source_url":"https://e","notes":""})
            return validate_contract(p, "fact_check.json")
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_union_status_accepted(self):
        errs, _ = self._check("political_context")
        self.assertFalse(any("bad status" in e for e in errs), errs)

    def test_unknown_status_rejected(self):
        errs, _ = self._check("maybe")
        self.assertTrue(any("bad status" in e for e in errs), errs)

if __name__ == "__main__":
    unittest.main()
