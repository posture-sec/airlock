# Report formats

`airlock scan --format <name>` chooses how one scan result is rendered. Four renderers exist. They are registered in `RENDERERS` in `src/airlock/cli.py`, and `console` is the default.

| Format | Module | Read by |
|---|---|---|
| `console` | `src/airlock/report/console.py` | a person reading a terminal or a CI log |
| `github` | `src/airlock/report/github.py` | the author of a pull request, on the Actions run |
| `json` | `src/airlock/report/jsonout.py` | a program, or a person diffing two runs |
| `sarif` | `src/airlock/report/sarif.py` | GitHub code scanning, or any SARIF 2.1.0 consumer |

`--output <path>` writes the chosen format to a file instead of stdout.

## Which one should CI read

None of them gates the build. The verdict is the exit status, which is the same for every format: 0 when nothing is at or above `--fail-on` (default `high`), 1 when something is. The format only decides what a reader sees. Pick by reader:

- To see findings on the pull request checks, use `github`.
- To see alerts in the code scanning tab, use `sarif`.
- To keep a complete record, diff runs or read suppression reasons, use `json`.
- To read a log, use `console`.

A workflow can run the scanner more than once with different formats. With `--output`, nothing is written to stdout.

## `console`

One finding per line: severity, rule id, `path:line` and the message. The last line is a summary of the whole run, described in [the console summary line](report-console.md). There is no color and no terminal detection, so the same bytes go to a pipe, a file and a terminal.

It leaves out: the evidence text and the fingerprint of each finding, and the suppressed findings themselves. Only their number appears, in the summary line, and only when something was suppressed.

## `github`

GitHub workflow commands: `::error` for HIGH, `::warning` for WARN and `::notice` for INFO. HIGH findings come first. GitHub keeps only the first ten annotations of each level from one step, so the renderer applies a cap per severity and adds one note for what it withheld. The caps are on [the annotation caps page](report-github.md).

It leaves out: evidence, every finding past its cap, and the suppressed findings themselves. When something is suppressed it adds one notice that gives the count.

## `json`

The whole report: tool version, mode, `repo_head`, `base`, `files_indexed`, `files_scanned`, `files_skipped`, `exit_code` and `fail_on`, then every finding with its fingerprint and evidence. Findings that policy hid are in a separate `suppressed` list, and each one carries `suppressed_by`, the reason from the policy entry. Keys are sorted, so two runs over the same input produce the same bytes. The schema is `json-report.schema.json` in this directory.

It leaves out nothing the report holds. Evidence is attacker-controlled text from the scanned repository, so a consumer must not render it as markup.

## `sarif`

SARIF 2.1.0 with one run and one result per finding. Each result has the rule id, the rule message, the repository path, the start line when there is one, and `partialFingerprints["airlock/v1"]`. The renderer imposes no cap on the number of results.

It leaves out: suppressed findings, evidence (only the rule message reaches `message.text`), the skip accounting and the exit code. The suppression behaviour is on [the SARIF suppression page](report-sarif.md).

## The step summary

The step summary is not a `--format`. When the environment variable `GITHUB_STEP_SUMMARY` is set, a Markdown summary is appended to that file whichever format was chosen. It holds the counts, the skipped files by reason, every HIGH finding with an evidence excerpt and a table of suppressed findings with their reasons. WARN and INFO findings are counted there and not listed.

## What each output holds

| | `console` | `github` | `json` | `sarif` | step summary |
|---|---|---|---|---|---|
| Every HIGH finding | yes | up to its cap | yes | yes | yes |
| Every WARN and INFO finding | yes | up to their caps | yes | yes | counted only |
| Evidence | no | no | yes | no | an excerpt for HIGH |
| Each suppressed finding | no, a count | no, a count | yes, with reason | no | yes, with reason |
| Skipped files by reason | in the summary line | no | yes | no | yes |
