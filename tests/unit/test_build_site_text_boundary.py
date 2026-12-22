"""Pin `_text` boundary behaviour in `scripts/build_site.py` (issue #159)."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = REPO_ROOT / "scripts" / "build_site.py"


def load_build_site() -> ModuleType:
    spec = importlib.util.spec_from_file_location("build_site_text_boundary", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize(
    "entry",
    [
        {},
        {"title": None},
        {"title": ""},
        {"title": "   "},
        {"title": 7},
    ],
)
def test_text_refuses_a_missing_or_blank_value(
    entry: dict[str, object], capsys: pytest.CaptureFixture[str]
) -> None:
    module = load_build_site()

    with pytest.raises(SystemExit) as raised:
        module._text(entry, "title", "rules/builtin/patterns.toml: rule #1")

    assert raised.value.code == 2
    assert capsys.readouterr().err == (
        "build_site: rules/builtin/patterns.toml: rule #1: title must be a non-empty string\n"
    )


def test_text_returns_a_present_string_unchanged() -> None:
    module = load_build_site()

    assert module._text({"title": " Dynamic code "}, "title", "context") == " Dynamic code "
