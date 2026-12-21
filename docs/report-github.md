# GitHub annotation caps

`airlock scan --format github` writes `::error`, `::warning` and `::notice` workflow commands, one per finding, HIGH first. GitHub keeps only the first ten annotations of each level from a single step and discards the rest without a trace in the check run. The renderer therefore chooses the survivors itself, with a cap per severity.

## The caps

The constants are in `src/airlock/report/github.py`.

| Severity | Command | Constant | Value |
|---|---|---|---|
| (all levels) | | `ANNOTATIONS_PER_LEVEL` | 10 |
| HIGH | `::error` | `HIGH_ANNOTATIONS` | 9 |
| WARN | `::warning` | `WARN_ANNOTATIONS` | 9 |
| INFO | `::notice` | `INFO_ANNOTATIONS` | 8 |

Each level keeps one slot of the ten for the note that says something was withheld. INFO keeps a second slot, because the notice about suppressed findings is also a `::notice`. The three caps are defined from `ANNOTATIONS_PER_LEVEL`, and `tests/unit/test_github_budget.py` pins the result: no level ever exceeds `ANNOTATIONS_PER_LEVEL` lines, for any number of findings and with or without suppressions.

The caps are constants in the renderer, not policy. A repository cannot raise them, and no environment variable or command line flag changes them.

## What happens to the rest

When a severity is over its cap, the renderer lists the first findings of that severity up to the cap and then adds one withheld note for that severity:

```
::error title=airlock::3 HIGH finding(s) are not annotated above; the step summary and JSON output list them all.
```

The note is one line per severity, not one per finding, and its count is the number withheld. A scan with no finding over a cap has no withheld note.

When policy suppressed findings, one more `::notice` says how many were hidden and that `--format json` names each one and its reason. This separate notice is covered by `tests/unit/test_github_suppressed_note.py`.

## Which outputs still hold every finding

- `--format json` holds every finding, and the suppressed ones in a separate list.
- `--format console` and `--format sarif` have no cap in the renderer and list every finding.
- The step summary lists every HIGH finding. It counts WARN and INFO findings and does not list them, so for those two severities it does not hold every finding, although the withheld note says the step summary lists them all. To see a withheld WARN or INFO finding, read the JSON or console output.
