"""Pin `_tally` boundary behaviour in `scripts/roadmap_progress.py` (issue #195)."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = REPO_ROOT / "scripts" / "roadmap_progress.py"


def load_roadmap_progress() -> ModuleType:
    spec = importlib.util.spec_from_file_location("roadmap_progress_tally_boundary", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_tally_returns_one_for_a_ticked_box() -> None:
    module = load_roadmap_progress()

    assert module._tally("x") == 1


def test_tally_returns_zero_for_every_other_mark() -> None:
    module = load_roadmap_progress()

    assert module._tally(" ") == 0
    assert module._tally("~") == 0
    assert module._tally("") == 0
    assert module._tally("X") == 0
