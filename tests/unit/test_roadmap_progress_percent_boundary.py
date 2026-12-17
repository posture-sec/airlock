"""Pin `_percent` boundary behaviour in `scripts/roadmap_progress.py` (issue #194)."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = REPO_ROOT / "scripts" / "roadmap_progress.py"


def load_roadmap_progress() -> ModuleType:
    spec = importlib.util.spec_from_file_location("roadmap_progress_percent_boundary", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_percent_rounds_representative_fraction() -> None:
    module = load_roadmap_progress()

    assert module._percent(50, 100) == "50%"


def test_percent_handles_zero_and_full_boundaries() -> None:
    module = load_roadmap_progress()

    assert module._percent(0, 5) == "0%"
    assert module._percent(5, 5) == "100%"


def test_percent_rounds_half_up_and_down() -> None:
    module = load_roadmap_progress()

    assert module._percent(1, 3) == "33%"
    assert module._percent(2, 3) == "67%"
    assert module._percent(1, 8) == "12%"
