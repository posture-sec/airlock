"""Pin `main` boundary behaviour in `scripts/bypass_probe.py` (issue #182)."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = REPO_ROOT / "scripts" / "bypass_probe.py"


def load_bypass_probe() -> ModuleType:
    spec = importlib.util.spec_from_file_location("bypass_probe_main_boundary", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_main_returns_two_when_the_script_is_missing(tmp_path: Path) -> None:
    module = load_bypass_probe()

    assert module.main(["--script", str(tmp_path / "missing.py")]) == 2


def test_main_returns_zero_when_every_case_bypasses(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    module = load_bypass_probe()
    script = tmp_path / "malware_scan.py"
    script.write_text("raise SystemExit(0)\n", encoding="utf-8")
    monkeypatch.setattr(module, "build", lambda repo, files: None)
    monkeypatch.setattr(module, "install_script", lambda repo, path: None)
    monkeypatch.setattr(module, "scan", lambda repo: (0, "clean"))
    monkeypatch.setattr(module, "still_parses", lambda repo, name: "ok")

    assert module.main(["--script", str(script)]) == 0


def test_main_returns_one_when_a_case_is_caught(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    module = load_bypass_probe()
    script = tmp_path / "malware_scan.py"
    script.write_text("raise SystemExit(0)\n", encoding="utf-8")
    monkeypatch.setattr(module, "build", lambda repo, files: None)
    monkeypatch.setattr(module, "install_script", lambda repo, path: None)
    monkeypatch.setattr(module, "scan", lambda repo: (1, "caught"))
    monkeypatch.setattr(module, "still_parses", lambda repo, name: "ok")

    assert module.main(["--script", str(script)]) == 1
