"""Pin `_replace` boundary behaviour in `scripts/build_site.py` (issue #167)."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = REPO_ROOT / "scripts" / "build_site.py"

START = "<!-- A:START -->"
END = "<!-- A:END -->"


def load_build_site() -> ModuleType:
    spec = importlib.util.spec_from_file_location("build_site_replace_boundary", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_replace_with_adjacent_markers_and_an_empty_body_inserts_one_blank_line() -> None:
    module = load_build_site()

    result = module._replace(f"{START}{END}", START, END, "", "page")

    assert result == f"{START}\n\n{END}"


def test_replace_swaps_the_marked_block_and_keeps_the_text_around_it() -> None:
    module = load_build_site()
    text = f"head\n{START}\nold row\nold row two\n{END}\ntail\n"

    result = module._replace(text, START, END, "new row", "page")

    assert result == f"head\n{START}\nnew row\n{END}\ntail\n"


def test_replace_is_idempotent_for_the_same_body() -> None:
    module = load_build_site()
    text = f"head\n{START}\nold\n{END}\ntail\n"

    once = module._replace(text, START, END, "body", "page")
    twice = module._replace(once, START, END, "body", "page")

    assert twice == once


@pytest.mark.parametrize(
    "text",
    [
        pytest.param("no markers here", id="neither-marker"),
        pytest.param(f"{START} only a start", id="no-end"),
        pytest.param(f"only an end {END}", id="no-start"),
        pytest.param(f"{START}a{END}{START}b{END}", id="two-blocks"),
        pytest.param(f"{START}{START}{END}", id="duplicate-start"),
    ],
)
def test_replace_refuses_anything_but_exactly_one_start_and_one_end(
    text: str, capsys: pytest.CaptureFixture[str]
) -> None:
    module = load_build_site()

    with pytest.raises(SystemExit) as raised:
        module._replace(text, START, END, "body", "site/page.html")

    assert raised.value.code == 2
    err = capsys.readouterr().err
    assert err.startswith("build_site: site/page.html: expected exactly one ")
    assert START in err and END in err
