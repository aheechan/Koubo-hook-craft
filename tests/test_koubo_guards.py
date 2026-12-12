#!/usr/bin/env python3
import sys, unittest, tempfile, subprocess, shutil
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
KOUBO = SKILL / "scripts" / "koubo.py"

class TestKouboGuards(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())
        self.p = self.d / "ep-99 Demo"

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(KOUBO), *args], capture_output=True, text=True, encoding="utf-8", errors="replace")

    def test_init_cannot_jump(self):
        r = self.run_cli("init", str(self.p), "--step", "step4")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("only allows step0", r.stdout)

    def test_ready_before_step4_fails(self):
        self.run_cli("init", str(self.p))
        r = self.run_cli("ready", str(self.p))
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("requires step4", r.stdout)

    def test_init_seeds_templates(self):
        self.run_cli("init", str(self.p))
        reg = self.p / "EP99_asset_registry.csv"
        self.assertTrue(reg.exists())
        header = reg.read_text(encoding="utf-8-sig").splitlines()[0]
        self.assertIn("entity_id", header)
        self.assertIn("lifecycle", header)

if __name__ == "__main__":
    unittest.main()
