# The event to mode mapping

`airlock scan` takes `--event` and `--mode`. The mode is the trust model that
decides whether the scan reads a trusted base or the working tree, so picking the
wrong one is quiet: the scan runs and can still exit 0. `--event` lets a workflow
author pass a GitHub event name and have the mode derived, instead of guessing
which mode the event implies.

## The table

`EVENT_MODES` in `src/airlock/cli.py` defines the mapping exactly as below:

| GitHub event (`--event`) | Trust mode |
|---|---|
| `pull_request` | `pr` |
| `push` | `push` |
| `workflow_dispatch` | `full` |
| `schedule` | `full` |

An `--event` name that is not in the table is an error, not a silent fallback:
the scan exits 2 with `airlock has no trust model for event <name>; known events
are ...`.

## When both flags are passed

`resolve_mode` in `src/airlock/cli.py` resolves the two flags:

- `--event` alone: the implied mode from the table is used.
- `--mode` alone: that mode is used directly.
- Both, agreeing: the implied mode is used.
- Both, disagreeing: the scan exits 2 with `--event <event> implies mode
  <implied>, not --mode <mode>`.

So `--event` and `--mode` cannot disagree without an error; the parser enforces
it rather than averaging or preferring one.

## The call site in this repository

No workflow in this repository passes `--event`. The CI workflow
`.github/workflows/ci.yml` invokes the scanner directly as
`airlock scan --mode full .`, because the CI and scheduled scans always run in
`full` mode. `--event` is provided for a workflow that wires Airlock to GitHub's
`github.event_name` and wants the mode derived from it; this repository selects
the mode explicitly instead.
