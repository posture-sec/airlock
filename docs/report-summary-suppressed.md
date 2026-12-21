# The suppressed findings section of the report step summary

The report step summary ends with a section named `Suppressed findings`. It lists the findings that the policy removed from the active set, so a reviewer can see what the policy hid rather than only what the scan reported.

The renderer is `suppressed_section` in `src/airlock/report/summary.py`, called by `_document`.

## What the section shows

Each row has four columns, in this order:

| Column | Value |
|---|---|
| Rule | The rule ID of the suppressed finding. |
| Location | The repository-relative path and the line, written `path:line`. |
| Fingerprint | The fingerprint the suppression entry matched. |
| Reason | The reason text from the policy entry that covered the finding. |

The rows follow the same order as `ScanReport.suppressed`, which is report order. A row names the rule, the location and the fingerprint so a reader can find the finding again and confirm the suppression was the intended one.

The reason comes from the `reason` key of a `[[suppress]]` table in `airlock.toml`. The policy loader refuses an entry whose reason is empty or only whitespace, so every row carries a reason. That reason is a line in a reviewed file and it is not permanent: delete the entry, or let `expires` pass, and the finding returns to the active set.

Pipes and backticks in any cell are escaped before the row is written, because the values are attacker-controlled text and could otherwise break the Markdown table.

## The JSON output keeps the same findings

Suppression does not delete a finding from the machine-readable report. A suppressed finding stays in the `suppressed` array of the JSON output, and its `suppressed_by` field holds the reason string. Active findings have `suppressed_by` set to `null`. A consumer can therefore diff one run against the next and keep the full history, including the decisions the policy made.

## When nothing was suppressed

The section heading is always rendered. When `ScanReport.suppressed` is empty the section holds one line, `No finding was suppressed.`, and the four-column table is not written. The heading stays so the position of the section does not change between runs.

## Example

A finding with rule `cfg-dynamic-code` at `src/app.js:42` is covered by this policy entry:

```toml
[[suppress]]
rule = "cfg-dynamic-code"
path = "src/app.js"
fingerprint = "sha256:0000...0000"
reason = "Test fixture: the payload is inert and the file is not built."
expires = 2027-01-31
```

The step summary then carries a row like:

```
| cfg-dynamic-code | src/app.js:42 | sha256:0000...0000 | Test fixture: the payload is inert and the file is not built. |
```

The same finding appears in the JSON output under `suppressed`, with `"suppressed_by": "Test fixture: the payload is inert and the file is not built."`.

## Tests that hold the behaviour

- `tests/unit/test_summary_suppressed.py` pins the empty case, the table columns, and the escaping of pipes and backticks in a row.
- `tests/unit/test_summary_truncation.py` and `tests/unit/test_summary_size.py` pin the size budget that surrounds the section.

Run `python -m pytest tests/unit/test_summary_suppressed.py` to check the section.
