#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import run, result

project = Path(sys.argv[1])
code, out = run("scripts/check_structure.py", project)
raise SystemExit(result("gate0_structure", {"structure": "pass" if code == 0 else "fail"}, {"output": out[-2000:]}))
