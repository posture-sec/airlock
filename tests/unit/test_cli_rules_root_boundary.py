"""Pin `rules_root` boundary behaviour in `src/airlock/cli.py` (issue #219)."""

from __future__ import annotations

from pathlib import Path

from airlock.cli import rules_root


def test_packaged_rules_win_over_a_checkout_tree(tmp_path: Path) -> None:
    package = tmp_path / "src" / "airlock"
    packaged = package / "rules"
    packaged.mkdir(parents=True)
    (packaged / "roles.toml").write_text("[]\n", encoding="utf-8")
    (tmp_path / "rules").mkdir(parents=True)
    (tmp_path / "rules" / "roles.toml").write_text("[]\n", encoding="utf-8")

    assert rules_root(package) == packaged


def test_source_checkout_without_packaged_rules_uses_repository_root(tmp_path: Path) -> None:
    package = tmp_path / "src" / "airlock"
    package.mkdir(parents=True)
    root_rules = tmp_path / "rules"
    root_rules.mkdir(parents=True)
    (root_rules / "roles.toml").write_text("[]\n", encoding="utf-8")

    assert rules_root(package) == root_rules


def test_boundary_packaged_directory_without_roles_file_falls_back(tmp_path: Path) -> None:
    package = tmp_path / "src" / "airlock"
    (package / "rules").mkdir(parents=True)
    root_rules = tmp_path / "rules"
    root_rules.mkdir(parents=True)
    (root_rules / "roles.toml").write_text("[]\n", encoding="utf-8")

    assert rules_root(package) == root_rules
    assert rules_root(package) != package / "rules"
