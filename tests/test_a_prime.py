#!/usr/bin/env python3
import json, unittest
from pathlib import Path

S = Path(__file__).resolve().parents[1]

class TestAPrime(unittest.TestCase):
    def test_workflow_gates_exist(self):
        w = json.loads((S / "workflow.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(w["steps"]), 6)
        for step in w["steps"]:
            self.assertTrue((S / step["gate"]).exists(), step["gate"])

    def test_policy_has_no_manual(self):
        p = json.loads((S / "policy/default.json").read_text(encoding="utf-8"))
        self.assertFalse(p.get("manual_search", True))
        self.assertNotIn("manual", p["source_classes"])

    def test_contracts(self):
        for name in ["entity_register.json", "entity_occurrence.json", "asset_registry.json", "shot_plan.json", "api_gen_log.json", "visual_units.json", "pre_shot_plan.json", "i2v_plan.json", "spare_i2v.json", "search_candidate_pool.json", "lipsync_selection.json", "lipsync_manifest.json", "fact_check.json", "redline_review.json", "data_inventory.json", "data_card_inventory.json"]:
            c = json.loads((S / "contracts" / name).read_text(encoding="utf-8"))
            self.assertIn("required", c)
            self.assertIn("primary_key", c)

    def test_gate_scripts_exist(self):
        for name in ["gate0_structure.py", "gate1a_writing.py", "gate1b_writing.py", "gate2_search.py", "gate2c_api.py", "gate2b_asset.py", "gate3_lipsync.py", "gate4_shot_ready.py"]:
            self.assertTrue((S / "gates" / name).exists())

if __name__ == "__main__":
    unittest.main()
