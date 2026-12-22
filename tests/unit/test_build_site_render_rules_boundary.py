"""Pin `render_rules` boundary behaviour in `scripts/build_site.py` (issue #164)."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = REPO_ROOT / "scripts" / "build_site.py"


def load_build_site() -> ModuleType:
    spec = importlib.util.spec_from_file_location("build_site_render_rules_boundary", SCRIPT)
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


def test_no_rules_still_renders_every_family_section_with_a_zero_tally() -> None:
    module = load_build_site()

    rendered = module.render_rules(())

    assert rendered.count('<section class="family"') == len(module.FAMILIES)
    assert rendered.count("<article") == 0
    assert rendered.count("<span>0 RULES</span>") == len(module.FAMILIES)
    assert "[ 01 ] Pattern engine</b> / builtin_patterns" in rendered


def test_rules_are_grouped_under_their_family_with_one_article_each() -> None:
    module = load_build_site()
    rules = (
        rule(module, rule_id="r-one", family="builtin_patterns", severity="high"),
        rule(module, rule_id="r-two", family="builtin_patterns", severity="warn"),
        rule(module, rule_id="r-three", family="stellar_seed", severity="high"),
    )

    rendered = module.render_rules(rules)

    assert rendered.count("<article") == 3
    first = rendered.index('id="family-builtin_patterns"')
    seed = rendered.index('id="family-stellar_seed"')
    assert first < rendered.index('id="r-one"') < rendered.index('id="r-two"') < seed
    assert seed < rendered.index('id="r-three"')
    assert "<span>2 RULES / 1 HIGH / 1 WARN</span>" in rendered
    assert "<span>1 RULES / 1 HIGH</span>" in rendered
    # A rule naming a family that is not registered is not rendered anywhere.
    stray = module.render_rules((rule(module, rule_id="r-stray", family="nope"),))
    assert "r-stray" not in stray
