"""Pin `scan` boundary behaviour in `scripts/bypass_probe.py` (issue #180)."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = REPO_ROOT / "scripts" / "bypass_probe.py"


def load_bypass_probe() -> ModuleType:
    spec = importlib.util.spec_from_file_location("bypass_probe_scan_boundary", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def write_scanner(repo: Path, body: str) -> None:
    target = repo / ".github" / "scripts" / "malware_scan.py"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(body, encoding="utf-8")


def test_scan_returns_nonzero_exit_code_and_combined_output(tmp_path: Path) -> None:
    module = load_bypass_probe()
    write_scanner(
        tmp_path,
        "import sys\nprint('out line')\nprint('err line', file=sys.stderr)\nsys.exit(3)\n",
    )

    assert module.scan(tmp_path) == (3, "out line\nerr line")


def test_scan_returns_zero_and_output_for_clean_scanner(tmp_path: Path) -> None:
    module = load_bypass_probe()
    write_scanner(tmp_path, "print('no findings')\n")

    assert module.scan(tmp_path) == (0, "no findings")
