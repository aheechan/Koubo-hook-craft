#!/usr/bin/env python3
import sys, unittest, tempfile, csv, shutil
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "gates"))
from common import validate_contract

COLS = ["sentence_id","P","entity","entity_type","mention_type","matched_alias","required","first_appearance","visual_required","person_plate_status"]

class TestCompositeKey(unittest.TestCase):
    def test_same_sentence_different_entity_ok(self):
        d = Path(tempfile.mkdtemp())
        try:
            p = d / "EP99_entity_occurrence.csv"
            with p.open("w", encoding="utf-8-sig", newline="") as f:
                w = csv.DictWriter(f, fieldnames=COLS); w.writeheader()
                w.writerow({"sentence_id":"P01-S01","P":"P01","entity":"E001","entity_type":"PERSON","mention_type":"name","matched_alias":"A","required":"true","first_appearance":"true","visual_required":"true","person_plate_status":"pending"})
                w.writerow({"sentence_id":"P01-S01","P":"P01","entity":"E002","entity_type":"PERSON","mention_type":"name","matched_alias":"B","required":"true","first_appearance":"true","visual_required":"true","person_plate_status":"pending"})
            errs, _ = validate_contract(p, "entity_occurrence.json")
            self.assertFalse(any("duplicate" in e for e in errs), errs)
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_duplicate_pair_fails(self):
        d = Path(tempfile.mkdtemp())
        try:
            p = d / "EP99_entity_occurrence.csv"
            with p.open("w", encoding="utf-8-sig", newline="") as f:
                w = csv.DictWriter(f, fieldnames=COLS); w.writeheader()
                for _ in range(2):
                    w.writerow({"sentence_id":"P01-S01","P":"P01","entity":"E001","entity_type":"PERSON","mention_type":"name","matched_alias":"A","required":"true","first_appearance":"true","visual_required":"true","person_plate_status":"pending"})
            errs, _ = validate_contract(p, "entity_occurrence.json")
            self.assertTrue(any("duplicate" in e for e in errs), errs)
        finally:
            shutil.rmtree(d, ignore_errors=True)

if __name__ == "__main__":
    unittest.main()
