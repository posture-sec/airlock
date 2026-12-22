"""Pin `load_rules` boundary behaviour in `scripts/build_site.py` (issue #160)."""

from __future__ import annotations

import importlib.util
import shutil
import sys
from pathlib import Path
from types import ModuleType

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = REPO_ROOT / "scripts" / "build_site.py"


def load_build_site() -> ModuleType:
    spec = importlib.util.spec_from_file_location("build_site_load_rules_boundary", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_load_rules_fails_when_the_rule_directory_is_missing(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    module = load_build_site()

    with pytest.raises(SystemExit) as raised:
        module.load_rules(tmp_path)

    assert raised.value.code == 2
    assert "no rule directory at" in capsys.readouterr().err


def test_load_rules_parses_the_shipped_rule_tree() -> None:
    module = load_build_site()

    rules = module.load_rules(REPO_ROOT)

    assert rules
    ids = [rule.id for rule in rules]
    assert len(ids) == len(set(ids))
    assert all(rule.title and rule.rationale and rule.detector for rule in rules)
    assert all(rule.severity in module.SEVERITIES for rule in rules)


def test_load_rules_refuses_an_unregistered_rule_file(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    module = load_build_site()
    rules_dir = tmp_path / "rules" / "builtin"
    shutil.copytree(REPO_ROOT / "rules" / "builtin", rules_dir)
    (rules_dir / "not_registered.toml").write_text("", encoding="utf-8")

    with pytest.raises(SystemExit) as raised:
        module.load_rules(tmp_path)

    assert raised.value.code == 2
    assert "unregistered rule file(s): not_registered" in capsys.readouterr().err
