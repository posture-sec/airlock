# The console summary line

Every console scan ends with one line, built by `summary_line` in `src/airlock/report/console.py`. A reader sees it first, and it holds ten facts.

This is a real line, from `python -m airlock scan . --format console | tail -1` run on this repository at commit `4466e4f`:

```
airlock: 0 HIGH · 2 WARN · 2 INFO · 292 file(s) scanned, nothing skipped · mode full · base none · exit 0 · airlock 0.0.1
```

## The fields, in the order they print

| # | Field | Example | Meaning |
|---|---|---|---|
| 1 | `airlock:` | `airlock:` | A fixed prefix. |
| 2 | Severity tally | `0 HIGH · 2 WARN · 2 INFO` | The number of findings at each severity. All three always print, HIGH first. |
| 3 | Suppressed count | `, 3 suppressed` | Joined to the tally with a comma. It appears only when policy suppressed at least one finding, and the suppressed findings are not in the tally. |
| 4 | Files scanned | `292 file(s) scanned` | `files_scanned`: indexed files that were read and have no skip reason. |
| 5 | Skipped files | `nothing skipped` | Either `nothing skipped`, or one `count reason` pair per skip reason, sorted by reason and joined by commas, for example `3 skipped-oversize, 1 submodule-present`. |
| 6 | Mode | `mode full` | `full`, `pr` or `push`: the trust model the scan ran under. |
| 7 | Base | `base none` | The trusted base commit, described below. |
| 8 | Exit | `exit 0` | The report's exit code, described below. |
| 9 | Version | `airlock 0.0.1` | The version of the tool that produced the report. |

The tally is three facts and the suppressed count one more, so fields 2 to 9 make the ten.

## The base is a commit prefix

The base is cut to seven characters (`flatten(report.base)[:7]`), so it looks like a tag or a short name. It is the first seven characters of a commit hash, and it does not name a ref.

`none` means the report has no base. `full` mode never has one, because it reads policy from the working tree. A `pr` or `push` scan also reports `none` when the policy and manifest came from the shipped defaults instead of a trusted base, which `TrustedConfig.base` in `src/airlock/policy.py` records as `None` when the shipped defaults were used.

## The exit code is the report's code

`exit N` is `report.exit_code`: 0 when nothing is at or above the `--fail-on` threshold (default `high`), and 1 when something is. The scan returns that same value as the process exit status, so whenever the line prints the two agree.

Two things can look like a difference:

- Exit 2 (usage or configuration error) and exit 3 (internal error) happen when no report was built, so no summary line prints at all.
- A shell pipeline reports the status of its last command. `airlock scan . | tail -1` exits with the status of `tail`. Use `set -o pipefail`, or write the report with `--output` and read the status of `airlock` itself.

A second real line, from a scratch repository holding one file with a dynamic-code loader, shows a failing run:

```
airlock: 1 HIGH · 0 WARN · 2 INFO · 1 file(s) scanned, nothing skipped · mode full · base none · exit 1 · airlock 0.0.1
```

The process exit status of that run was 1.

## Tests that hold the format

`tests/unit/test_console_summary_line.py` pins the order and wording: the tally, files scanned and skip accounting, then mode, base, exit code and version.
