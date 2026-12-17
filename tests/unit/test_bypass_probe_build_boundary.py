"""Pin `build` boundary behaviour in `scripts/bypass_probe.py` (issue #177)."""

from __future__ import annotations

import importlib.util
import subprocess
import sys
import tempfile
from pathlib import Path
from types import ModuleType

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = REPO_ROOT / "scripts" / "bypass_probe.py"


def load_bypass_probe() -> ModuleType:
    spec = importlib.util.spec_from_file_location("bypass_probe_build_boundary", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_build_completes_on_a_single_root_file() -> None:
    module = load_bypass_probe()
    payload = b"module.exports = 1;\n"

    with tempfile.TemporaryDirectory(prefix="airlock-bypass-build-") as tmp:
        repo = Path(tmp)
        module.build(repo, {"loader.js": payload})

        assert (repo / "index.js").read_text(encoding="utf-8") == "module.exports = {};\n"
        assert (repo / "loader.js").read_bytes() == payload
        log = subprocess.run(
            ["git", "log", "--format=%s"],
            cwd=repo,
            check=True,
            capture_output=True,
            text=True,
        )
        assert log.stdout.splitlines() == ["case under test", "base: clean tree"]


def test_build_commits_a_representative_nested_payload() -> None:
    module = load_bypass_probe()
    payload = b"module.exports = 1;\n"

    with tempfile.TemporaryDirectory(prefix="airlock-bypass-build-") as tmp:
        repo = Path(tmp)
        module.build(repo, {"nested/dir/loader.js": payload})

        assert (repo / "nested" / "dir" / "loader.js").read_bytes() == payload
        log = subprocess.run(
            ["git", "log", "--format=%s"],
            cwd=repo,
            check=True,
            capture_output=True,
            text=True,
        )
        assert log.stdout.splitlines() == ["case under test", "base: clean tree"]
        status = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=repo,
            check=True,
            capture_output=True,
            text=True,
        )
        assert status.stdout == ""
