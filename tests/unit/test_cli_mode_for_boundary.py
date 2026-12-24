"""Pin `_mode_for` boundary behaviour in `src/airlock/cli.py` (issue #228)."""

from __future__ import annotations

import argparse

import pytest

from airlock.cli import EVENT_MODES, UsageError, _mode_for
from airlock.model import Mode


def namespace(*, mode: str | None = None, event: str | None = None) -> argparse.Namespace:
    return argparse.Namespace(mode=mode, event=event)


def test_neither_flag_resolves_to_full() -> None:
    assert _mode_for(namespace()) is Mode.FULL


@pytest.mark.parametrize("mode", list(Mode))
def test_an_explicit_mode_is_returned_as_given(mode: Mode) -> None:
    assert _mode_for(namespace(mode=mode.value)) is mode


@pytest.mark.parametrize(("event", "implied"), sorted(EVENT_MODES.items()))
def test_an_event_alone_resolves_to_the_mode_it_implies(event: str, implied: Mode) -> None:
    assert _mode_for(namespace(event=event)) is implied


@pytest.mark.parametrize(("event", "implied"), sorted(EVENT_MODES.items()))
def test_an_event_and_the_mode_it_implies_agree(event: str, implied: Mode) -> None:
    assert _mode_for(namespace(event=event, mode=implied.value)) is implied


def test_an_event_and_a_different_mode_are_refused_naming_both() -> None:
    with pytest.raises(UsageError) as caught:
        _mode_for(namespace(event="push", mode="pr"))

    assert str(caught.value) == "--event push implies mode push, not --mode pr"


@pytest.mark.parametrize("event", ["release", "PUSH", "Pull_Request", ""])
def test_an_event_airlock_has_no_trust_model_for_is_refused_with_the_known_list(
    event: str,
) -> None:
    with pytest.raises(UsageError) as caught:
        _mode_for(namespace(event=event))

    known = ", ".join(sorted(EVENT_MODES))
    assert str(caught.value) == (
        f"airlock has no trust model for event {event!r}; known events are {known}"
    )


def test_an_unknown_event_is_refused_even_when_the_mode_is_valid() -> None:
    with pytest.raises(UsageError, match="no trust model for event 'release'"):
        _mode_for(namespace(event="release", mode="full"))


def test_a_mode_outside_the_enum_is_not_caught_here() -> None:
    # argparse `choices` keeps this from happening on the command line; the function itself
    # lets the enum's own error through rather than guessing a mode.
    with pytest.raises(ValueError):
        _mode_for(namespace(mode="everything"))
