"""Pin `_join` boundary behaviour in `scripts/bypass_probe.py` (issue #170)."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = REPO_ROOT / "scripts" / "bypass_probe.py"


def load_bypass_probe() -> ModuleType:
    spec = importlib.util.spec_from_file_location("bypass_probe_join_boundary", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_join_with_no_parts_returns_empty_string() -> None:
    module = load_bypass_probe()

    assert module._join() == ""


def test_join_concatenates_parts_in_order() -> None:
    module = load_bypass_probe()

    assert module._join("ev", "al") == "eval"
    assert module._join("Buffer", ".from") == "Buffer.from"
    assert module._join("", "a", "", "b") == "ab"
