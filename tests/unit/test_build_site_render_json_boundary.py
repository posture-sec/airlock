"""Pin `render_json` boundary behaviour in `scripts/build_site.py` (issue #166)."""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from types import ModuleType

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = REPO_ROOT / "scripts" / "build_site.py"


def load_build_site() -> ModuleType:
    spec = importlib.util.spec_from_file_location("build_site_json_boundary", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def rule(module: ModuleType) -> object:
    return module.RuleData(
        id="test-rule",
        title="Test rule",
        severity="high",
        family="builtin_patterns",
        detector="builtin:pattern",
        roles=("source",),
        suppressible=True,
        rationale="why",
    )


def test_empty_rules_renders_valid_json_with_zero_counts() -> None:
    module = load_build_site()

    rendered = module.render_json(())

    assert rendered.endswith("\n")
    payload = json.loads(rendered)
    assert payload["counts"] == {"high": 0, "warn": 0, "info": 0, "total": 0}
    assert payload["rules"] == []


def test_rules_render_json_with_all_columns_and_counts() -> None:
    module = load_build_site()

    payload = json.loads(module.render_json((rule(module),)))

    assert payload["counts"] == {"high": 1, "warn": 0, "info": 0, "total": 1}
    assert payload["rules"] == [
        {
            "id": "test-rule",
            "title": "Test rule",
            "severity": "high",
            "family": "builtin_patterns",
            "detector": "builtin:pattern",
            "roles": ["source"],
            "suppressible": True,
            "rationale": "why",
        }
    ]
