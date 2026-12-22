# The step summary evidence budget

The report step summary (`src/airlock/report/summary.py`) is the artefact most
reviewers read on a pull request. It applies two independent size limits, and
both can cut what a reviewer sees. This page writes down what each one keeps and
what the marker at the end of a cut excerpt means.

## The per-evidence budget

- `SUMMARY_EVIDENCE_CHARS = 200`: the most characters of one finding's evidence
  the step summary shows.
- `SUMMARY_EVIDENCE_MARKER = " ..."`: the marker appended when an excerpt is
  cut. It is four characters, a leading space and three dots, and is also
  exported as `TRUNCATION_MARKER`.

`truncated()` flattens the evidence to one line, and if it is longer than the
budget it keeps `SUMMARY_EVIDENCE_CHARS - len(marker)` characters and appends the
marker. The marker therefore counts inside the budget: a truncated excerpt is
never longer than 200 characters including the marker, not 200 plus the marker.
Evidence at or under 200 characters is shown whole with no marker.

## The document byte budget

- `SUMMARY_BUDGET_BYTES = 900_000`: the step summary stops below this ceiling.

`ARCHITECTURE.md` 6.6 records that GitHub aborts a step summary upload above
1 MiB without failing the step, which would delete the reviewer's copy while CI
stayed green. When the whole document is over the budget, `render()` drops
evidence blocks first, then finding rows, and appends `WITHHELD_NOTICE` stating
how many rows and evidence blocks were withheld. The counts line and the
`Mode ... exit ...` line are never cut: they are the only truthful signal left
once rows are gone.

## Which outputs keep the full evidence

The step summary is the only output that shows a shortened copy of evidence.

- **JSON report** (`airlock scan --format json`): keeps the full evidence. The
  model does not cap the stored `evidence` string, and `finding_to_dict` in
  `src/airlock/report/jsonout.py` writes it verbatim. The 200-character cap in
  `src/airlock/fingerprint.py` is only for the fingerprint identity key, not for
  the reported text. A reviewer who needs the whole excerpt reads the JSON.
- **Console** (`--format console`): does not reproduce evidence at all; it
  prints severity, rule id, location and the scanner-written message.
- **SARIF** (`--format sarif`): omits evidence by the `AGENTS.md` section 4
  security contract (it never reaches `message.text`).

## Evidence is escaped, not rendered as markup

Evidence is attacker-controlled text (B11). In the step summary it appears only
inside a code fence whose length is chosen by `fence_for` so nothing in the text
can close the block early (see [report-summary-fencing.md](./report-summary-fencing.md)),
and any evidence shown outside a fence is flattened and has its markup
characters escaped by `inline`. Truncation does not change this: a cut excerpt
is fenced and escaped the same way a whole one is.

## A note on the marker

The marker is an ordinary string and is not reserved or escaped. Evidence that
genuinely ends in `" ..."` while under the budget is shown whole, with no added
marker, so a trailing `" ..."` at the 200-character boundary is the one case a
reader cannot tell apart from a cut. The full text in the JSON report resolves
it.
