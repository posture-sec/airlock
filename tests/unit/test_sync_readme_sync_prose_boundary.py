"""Pin `sync_prose` boundary behaviour in `scripts/sync_readme.py` (issue #215)."""

from __future__ import annotations

import importlib.util
from pathlib import Path
from types import ModuleType

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = REPO_ROOT / "scripts" / "sync_readme.py"


def load_sync_readme() -> ModuleType:
    spec = importlib.util.spec_from_file_location("sync_readme_prose_boundary", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def marked(module: ModuleType, value: str) -> str:
    return f"prefix {module.PROSE_START}{value}{module.PROSE_END} suffix"


def test_current_prose_returns_text_and_none() -> None:
    module = load_sync_readme()
    content = marked(module, "1200 tests in CI")

    updated, reason = module.sync_prose(content, 1200)

    assert updated == content
    assert reason is None


def test_stale_prose_returns_rewritten_text_and_reason() -> None:
    module = load_sync_readme()
    content = marked(module, "999 tests in CI")

    updated, reason = module.sync_prose(content, 1200)

    assert updated == marked(module, "1200 tests in CI")
    assert reason is not None
    assert "999 tests in CI" in reason
    assert "'1200 tests in CI'" in reason


def test_content_without_markers_is_returned_unchanged() -> None:
    module = load_sync_readme()
    content = "README without count markers\n"

    updated, reason = module.sync_prose(content, 1200)

    assert updated == content
    assert reason is None
