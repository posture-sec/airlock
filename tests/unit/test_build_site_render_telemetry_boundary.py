"""Pin `render_telemetry` boundary behaviour in `scripts/build_site.py` (issue #165)."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = REPO_ROOT / "scripts" / "build_site.py"


def load_build_site() -> ModuleType:
    spec = importlib.util.spec_from_file_location("build_site_telemetry_boundary", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def rule(module: ModuleType, severity: str, detector: str) -> object:
    return module.RuleData(
        id="test-rule",
        title="Test rule",
        severity=severity,
        family="builtin_patterns",
        detector=detector,
        roles=("source",),
        suppressible=True,
        rationale="why",
    )


def test_empty_rules_returns_zero_telemetry_block() -> None:
    module = load_build_site()

    rendered = module.render_telemetry(())

    assert rendered.count('<div class="tel">') == 6
    assert '<span class="tel-v">0</span>' in rendered
    assert '<span class="tel-v">0 / 0</span>' in rendered
    assert '<span class="tel-v">00</span>' in rendered


def test_rules_render_one_escaped_telemetry_cell_per_row() -> None:
    module = load_build_site()
    rules = (
        rule(module, "high", "builtin:pattern"),
        rule(module, "warn", "config:test"),
    )

    rendered = module.render_telemetry(rules)

    assert rendered.count('<div class="tel">') == 6
    assert '<span class="tel-v">2</span>' in rendered
    assert '<span class="tel-v">1 / 1</span>' in rendered
    assert '<span class="tel-v">01</span>' in rendered
