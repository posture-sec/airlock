"""Pin `build_parser` boundary behaviour in `src/airlock/cli.py` (issue #227)."""

from __future__ import annotations

import argparse

import pytest

from airlock import __version__
from airlock.cli import RENDERERS, build_parser
from airlock.model import Mode


def test_build_parser_returns_the_airlock_parser() -> None:
    parser = build_parser()

    assert isinstance(parser, argparse.ArgumentParser)
    assert parser.prog == "airlock"


def test_build_parser_returns_a_new_parser_on_every_call() -> None:
    assert build_parser() is not build_parser()


def test_scan_with_no_further_arguments_takes_the_documented_defaults() -> None:
    args = build_parser().parse_args(["scan"])

    assert args.command == "scan"
    assert args.path == "."
    assert args.mode is None
    assert args.event is None
    assert args.base is None
    assert args.before is None
    assert args.fail_on is None
    assert args.format == "console"
    assert args.output is None


def test_scan_accepts_every_mode_and_every_report_format() -> None:
    parser = build_parser()

    for mode in Mode:
        assert parser.parse_args(["scan", "--mode", mode.value]).mode == mode.value
    for name in RENDERERS:
        assert parser.parse_args(["scan", "--format", name]).format == name


@pytest.mark.parametrize(
    "argv",
    [
        pytest.param([], id="no-command"),
        pytest.param(["frobnicate"], id="unknown-command"),
        pytest.param(["scan", "--mode", "everything"], id="unknown-mode"),
        pytest.param(["scan", "--format", "xml"], id="unknown-format"),
        pytest.param(["scan", "--fail-on", "catastrophic"], id="unknown-severity"),
        pytest.param(["manifest"], id="manifest-without-a-verb"),
        pytest.param(["manifest", "add", "a.wasm"], id="add-without-origin-and-source"),
    ],
)
def test_input_the_parser_cannot_place_exits_with_a_usage_error(
    argv: list[str], capsys: pytest.CaptureFixture[str]
) -> None:
    with pytest.raises(SystemExit) as raised:
        build_parser().parse_args(argv)

    assert raised.value.code == 2
    assert capsys.readouterr().err.startswith("usage: airlock")


def test_manifest_add_and_check_are_parsed_as_verbs() -> None:
    parser = build_parser()

    add = parser.parse_args(
        ["manifest", "add", "a.wasm", "b.wasm", "--origin", "built", "--source", "ci"]
    )
    check = parser.parse_args(["manifest", "check"])

    assert (add.command, add.verb, add.targets) == ("manifest", "add", ["a.wasm", "b.wasm"])
    assert (add.origin, add.source, add.repo) == ("built", "ci", ".")
    assert (check.command, check.verb, check.path) == ("manifest", "check", ".")


def test_version_flag_prints_the_package_version_and_exits_zero(
    capsys: pytest.CaptureFixture[str],
) -> None:
    with pytest.raises(SystemExit) as raised:
        build_parser().parse_args(["--version"])

    assert raised.value.code == 0
    assert capsys.readouterr().out == f"airlock {__version__}\n"
