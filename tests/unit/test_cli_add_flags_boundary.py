"""Pin `_add_flags` boundary behaviour in `src/airlock/cli.py` (issue #226)."""

from __future__ import annotations

import argparse

from airlock.cli import (
    DEFAULT_ROLES_FILE,
    DEFAULT_RULES_DIR,
    _add_flags,
)
from airlock.policy import MANIFEST_FILENAME, POLICY_FILENAME


def test_add_flags_returns_none_and_fills_defaults() -> None:
    parser = argparse.ArgumentParser(prog="airlock")
    result = _add_flags(parser)
    args = parser.parse_args([])

    assert result is None
    assert args.path == "."
    assert args.mode is None
    assert args.event is None
    assert args.base is None
    assert args.before is None
    assert args.fail_on is None
    assert args.config == POLICY_FILENAME
    assert args.manifest == MANIFEST_FILENAME
    assert args.rules_dir == DEFAULT_RULES_DIR
    assert args.roles == DEFAULT_ROLES_FILE
    assert args.format == "console"
    assert args.output is None


def test_add_flags_parses_representative_explicit_values() -> None:
    parser = argparse.ArgumentParser(prog="airlock")
    _add_flags(parser)
    args = parser.parse_args(
        [
            "--mode",
            "pr",
            "--base",
            "abc123",
            "--fail-on",
            "high",
            "--format",
            "json",
            "--output",
            "report.json",
            "some/repo",
        ]
    )

    assert args.mode == "pr"
    assert args.base == "abc123"
    assert args.fail_on == "high"
    assert args.format == "json"
    assert args.output == "report.json"
    assert args.path == "some/repo"


def test_add_flags_refuses_an_unknown_mode() -> None:
    parser = argparse.ArgumentParser(prog="airlock")
    _add_flags(parser)

    try:
        parser.parse_args(["--mode", "not-a-mode"])
    except SystemExit as exc:
        assert exc.code == 2
    else:
        raise AssertionError("unknown mode was accepted")
