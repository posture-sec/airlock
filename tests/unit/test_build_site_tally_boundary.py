"""Pin `_tally` boundary behaviour in `scripts/build_site.py` (issue #163)."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = REPO_ROOT / "scripts" / "build_site.py"


def load_build_site() -> ModuleType:
    spec = importlib.util.spec_from_file_location("build_site_tally_boundary", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def rule(
    module: ModuleType,
    *,
    rule_id: str = "test-rule",
    severity: str = "high",
    family: str = "builtin_patterns",
    detector: str = "pattern",
) -> object:
    return module.RuleData(
        id=rule_id,
        title="Test rule",
        severity=severity,
        family=family,
        detector=detector,
        roles=("source", "other"),
        suppressible=True,
        rationale="why",
    )


def test_empty_group_reports_only_the_rule_count() -> None:
    module = load_build_site()

    assert module._tally([]) == "0 RULES"


def test_single_rule_and_mixed_severities_follow_severity_order() -> None:
    module = load_build_site()

    assert module._tally([rule(module, severity="high")]) == "1 RULES / 1 HIGH"
    mixed = [
        rule(module, severity="info"),
        rule(module, severity="warn"),
        rule(module, severity="high"),
        rule(module, severity="warn"),
    ]
    # Input order does not matter: high, then warn, then info, and absent severities are omitted.
    assert module._tally(mixed) == "4 RULES / 1 HIGH / 2 WARN / 1 INFO"
    assert module._tally([rule(module, severity="info")]) == "1 RULES / 1 INFO"
