"""Pin `_article` boundary behaviour in `scripts/build_site.py` (issue #162)."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = REPO_ROOT / "scripts" / "build_site.py"


def load_build_site() -> ModuleType:
    spec = importlib.util.spec_from_file_location("build_site_article_boundary", SCRIPT)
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


def test_markup_in_rule_fields_is_escaped_in_every_line() -> None:
    module = load_build_site()
    hostile = module.RuleData(
        id='x"><i>',
        title="<script>t</script>",
        severity="warn",
        family="builtin_patterns",
        detector="builtin:<d>",
        roles=("a&b",),
        suppressible=False,
        rationale="1 < 2 & 3",
    )

    text = "\n".join(module._article(hostile))

    assert "<script>" not in text
    assert "<i>" not in text
    assert "&lt;script&gt;t&lt;/script&gt;" in text
    assert "a&amp;b" in text
    assert "1 &lt; 2 &amp; 3" in text
    assert "&lt;d&gt; (code)" in text
    assert "<b>no</b>" in text


def test_representative_rule_renders_one_article_with_its_attributes() -> None:
    module = load_build_site()

    lines = module._article(rule(module, rule_id="pat-x", severity="high"))

    assert lines[0].startswith('<article class="rule" id="pat-x" data-severity="high"')
    assert lines[1] == '  data-family="builtin_patterns">'
    assert lines[-1] == "</article>"
    assert sum(line.count("<article") for line in lines) == 1
    assert '<span class="sev sev--high">HIGH</span>' in "\n".join(lines)
    assert "<span>Detector <b>pattern engine</b></span>" in [line.strip() for line in lines]
    assert "<span>Roles <b>source, other</b></span>" in [line.strip() for line in lines]
    assert "<span>Suppressible <b>yes</b></span>" in [line.strip() for line in lines]
