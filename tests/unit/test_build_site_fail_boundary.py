"""Pin `fail` boundary behaviour in `scripts/build_site.py` (issue #158)."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = REPO_ROOT / "scripts" / "build_site.py"


def load_build_site() -> ModuleType:
    spec = importlib.util.spec_from_file_location("build_site_fail_boundary", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_fail_with_an_empty_message_still_exits_two(capsys: pytest.CaptureFixture[str]) -> None:
    module = load_build_site()

    with pytest.raises(SystemExit) as raised:
        module.fail("")

    assert raised.value.code == 2
    assert capsys.readouterr().err == "build_site: \n"


def test_fail_names_the_message_and_exits_two(capsys: pytest.CaptureFixture[str]) -> None:
    module = load_build_site()

    with pytest.raises(SystemExit) as raised:
        module.fail("no rule directory at rules/builtin")

    assert raised.value.code == 2
    assert capsys.readouterr().err == "build_site: no rule directory at rules/builtin\n"
