"""Pin `engine_name` boundary behaviour in `scripts/build_site.py` (issue #161)."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = REPO_ROOT / "scripts" / "build_site.py"


def load_build_site() -> ModuleType:
    spec = importlib.util.spec_from_file_location("build_site_engine_name_boundary", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_pattern_detector_is_the_pattern_engine_and_the_empty_string_is_code() -> None:
    module = load_build_site()

    assert module.engine_name("pattern") == "pattern engine"
    # The boundary: anything that is not exactly "pattern" falls through to "(code)".
    assert module.engine_name("") == " (code)"
    assert module.engine_name("Pattern") == "Pattern (code)"
    assert module.engine_name("pattern ") == "pattern  (code)"


def test_builtin_prefix_is_stripped_and_other_names_are_kept_whole() -> None:
    module = load_build_site()

    assert module.engine_name("builtin:ci_surface") == "ci_surface (code)"
    assert module.engine_name("builtin:") == " (code)"
    # Only the first colon separates the prefix, so later colons survive.
    assert module.engine_name("builtin:a:b") == "a:b (code)"
    assert module.engine_name("config_role") == "config_role (code)"
