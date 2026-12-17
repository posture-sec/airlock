"""Pin `main` boundary behaviour in `scripts/build_site.py` (issue #169)."""

from __future__ import annotations

import importlib.util
import shutil
import sys
from pathlib import Path
from types import ModuleType

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = REPO_ROOT / "scripts" / "build_site.py"


def load_build_site() -> ModuleType:
    spec = importlib.util.spec_from_file_location("build_site_main_boundary", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def copy_inputs(tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    (root / "rules").mkdir(parents=True)
    shutil.copytree(REPO_ROOT / "rules" / "builtin", root / "rules" / "builtin")
    shutil.copytree(REPO_ROOT / "site", root / "site")
    return root


def test_main_returns_zero_when_check_matches(tmp_path: Path) -> None:
    module = load_build_site()
    root = copy_inputs(tmp_path)

    assert module.main(["--root", str(root), "--check"]) == 0


def test_main_returns_one_when_check_finds_stale_site(tmp_path: Path) -> None:
    module = load_build_site()
    root = copy_inputs(tmp_path)
    (root / "site" / "data" / "rules.json").write_text("{}\n", encoding="utf-8")

    assert module.main(["--root", str(root), "--check"]) == 1


def test_main_writes_stale_site_without_check(tmp_path: Path) -> None:
    module = load_build_site()
    root = copy_inputs(tmp_path)
    target = root / "site" / "data" / "rules.json"
    target.write_text("{}\n", encoding="utf-8")

    assert module.main(["--root", str(root)]) == 0
    assert target.read_text(encoding="utf-8") != "{}\n"
