"""Pin `main` boundary behaviour in `scripts/sync_readme.py` (issue #217)."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = REPO_ROOT / "scripts" / "sync_readme.py"


def load_sync_readme() -> ModuleType:
    spec = importlib.util.spec_from_file_location("sync_readme_main_boundary", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_main_returns_zero_when_sync_succeeds(monkeypatch: pytest.MonkeyPatch) -> None:
    module = load_sync_readme()
    calls: list[bool] = []

    def fake_sync(*, check: bool = False) -> bool:
        calls.append(check)
        return True

    monkeypatch.setattr(module, "sync", fake_sync)
    monkeypatch.setattr(sys, "argv", [str(SCRIPT)])

    assert module.main() == 0
    assert calls == [False]


def test_main_returns_one_when_check_reports_mismatch(monkeypatch: pytest.MonkeyPatch) -> None:
    module = load_sync_readme()
    calls: list[bool] = []

    def fake_sync(*, check: bool = False) -> bool:
        calls.append(check)
        return False

    monkeypatch.setattr(module, "sync", fake_sync)
    monkeypatch.setattr(sys, "argv", [str(SCRIPT), "--check"])

    assert module.main() == 1
    assert calls == [True]
