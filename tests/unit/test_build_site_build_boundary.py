"""Pin `build` boundary behaviour in `scripts/build_site.py` (issue #168)."""

from __future__ import annotations

import importlib.util
import shutil
import sys
import tomllib
from pathlib import Path
from types import ModuleType

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = REPO_ROOT / "scripts" / "build_site.py"


def load_build_site() -> ModuleType:
    spec = importlib.util.spec_from_file_location("build_site_build_boundary", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def copy_inputs(tmp_path: Path) -> Path:
    """A repository copy holding only what `build` reads."""
    root = tmp_path / "repo"
    (root / "rules").mkdir(parents=True)
    shutil.copytree(REPO_ROOT / "rules" / "builtin", root / "rules" / "builtin")
    shutil.copytree(REPO_ROOT / "site", root / "site")
    return root


def shipped_rule_count() -> int:
    total = 0
    for path in (REPO_ROOT / "rules" / "builtin").glob("*.toml"):
        total += len(tomllib.loads(path.read_text(encoding="utf-8"))["rule"])
    return total


def test_build_returns_the_three_outputs_and_the_rule_count(tmp_path: Path) -> None:
    module = load_build_site()
    root = copy_inputs(tmp_path)

    outputs, total = module.build(root)

    assert set(outputs) == {
        root / "site" / "rules.html",
        root / "site" / "index.html",
        root / "site" / "data" / "rules.json",
    }
    assert total == shipped_rule_count() > 0
    assert all(isinstance(text, str) and text for text in outputs.values())


def test_build_writes_nothing_to_disk(tmp_path: Path) -> None:
    module = load_build_site()
    root = copy_inputs(tmp_path)
    before = {p: p.read_bytes() for p in (root / "site").rglob("*") if p.is_file()}

    module.build(root)

    after = {p: p.read_bytes() for p in (root / "site").rglob("*") if p.is_file()}
    assert after == before
    assert not (root / "site" / "data" / "rules.json").exists() or (
        "rules.json" in {p.name for p in before}
    )


def test_build_is_deterministic(tmp_path: Path) -> None:
    module = load_build_site()
    root = copy_inputs(tmp_path)

    assert module.build(root) == module.build(root)


def test_build_agrees_with_the_committed_site() -> None:
    module = load_build_site()

    outputs, _ = module.build(REPO_ROOT)

    for path, expected in outputs.items():
        assert path.read_text(encoding="utf-8") == expected, path.name


@pytest.mark.parametrize("missing", ["rules.html", "index.html"])
def test_build_names_the_page_that_is_missing(
    tmp_path: Path, missing: str, capsys: pytest.CaptureFixture[str]
) -> None:
    module = load_build_site()
    root = copy_inputs(tmp_path)
    (root / "site" / missing).unlink()

    with pytest.raises(SystemExit) as raised:
        module.build(root)

    assert raised.value.code == 2
    assert f"no page at {root / 'site' / missing}" in capsys.readouterr().err


def test_build_refuses_a_root_with_no_rule_directory(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    module = load_build_site()

    with pytest.raises(SystemExit) as raised:
        module.build(tmp_path)

    assert raised.value.code == 2
    assert "no rule directory at" in capsys.readouterr().err
