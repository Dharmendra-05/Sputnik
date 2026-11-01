"""
Tests for scripts/rebuild_pipeline.py (Master Pipeline CLI Orchestrator)
"""

import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def test_orchestrator_help():
    cmd = [sys.executable, str(PROJECT_ROOT / "scripts" / "rebuild_pipeline.py"), "--help"]
    res = subprocess.run(cmd, cwd=PROJECT_ROOT, capture_output=True, text=True)
    assert res.returncode == 0
    assert "Sputnik Master Pipeline CLI Orchestrator" in res.stdout


def test_orchestrator_stage_aliases():
    from scripts.rebuild_pipeline import STAGE_MAP, STAGE_ALIASES
    assert "segregate" in STAGE_MAP
    assert "features" in STAGE_MAP
    assert "train" in STAGE_MAP
    assert "flowcharts" in STAGE_MAP
    assert "notebook" in STAGE_MAP
    assert "test" in STAGE_MAP
    assert set(STAGE_ALIASES["quick"]).issubset(set(STAGE_MAP.keys()))
    assert set(STAGE_ALIASES["all"]) == set(STAGE_MAP.keys())
