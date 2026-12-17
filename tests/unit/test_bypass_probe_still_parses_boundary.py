"""Pin `still_parses` boundary behaviour in `scripts/bypass_probe.py` (issue #181)."""

from __future__ import annotations

import importlib.util
import subprocess
import sys
from pathlib import Path
from types import ModuleType

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = REPO_ROOT / "scripts" / "bypass_probe.py"


def load_bypass_probe() -> ModuleType:
    spec = importlib.util.spec_from_file_location("bypass_probe_still_parses_boundary", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_still_parses_reports_skipped_when_node_is_unavailable(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    module = load_bypass_probe()
    monkeypatch.setattr(module.shutil, "which", lambda _name: None)

    assert module.still_parses(tmp_path, "next.config.mjs") == (
        "node not available: parse check skipped"
    )


def test_still_parses_reports_acceptance_when_node_check_passes(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    module = load_bypass_probe()
    calls: list[list[str]] = []

    def fake_run(argv: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        calls.append(argv)
        return subprocess.CompletedProcess(argv, 0, "", "")

    monkeypatch.setattr(module.shutil, "which", lambda _name: "/usr/bin/node")
    monkeypatch.setattr(module.subprocess, "run", fake_run)

    assert module.still_parses(tmp_path, "next.config.mjs") == "node --check accepts it"
    assert calls == [["/usr/bin/node", "--check", "next.config.mjs"]]


def test_still_parses_reports_rejection_with_first_error_line(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    module = load_bypass_probe()

    def fake_run(argv: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        return subprocess.CompletedProcess(argv, 1, "", "SyntaxError: bad token\n    at line 1\n")

    monkeypatch.setattr(module.shutil, "which", lambda _name: "/usr/bin/node")
    monkeypatch.setattr(module.subprocess, "run", fake_run)

    assert module.still_parses(tmp_path, "next.config.mjs") == (
        "node --check rejects it: ['SyntaxError: bad token']"
    )
