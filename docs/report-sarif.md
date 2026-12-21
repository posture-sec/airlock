# SARIF output and suppressed findings

`airlock scan --format sarif` leaves suppressed findings out of the SARIF document. `airlock scan --format json` keeps every one of them, in a `suppressed` list, with the reason that hid it in `suppressed_by`.

The two behaviours are deliberate, and each is stated in the code:

- `src/airlock/report/sarif.py`, in the `render` docstring: suppressed findings are excluded, because they are not findings from the caller's perspective.
- `src/airlock/report/jsonout.py`, in the module docstring: the report includes every suppressed finding with the reason that hid it.

## What a reader sees

For one commit, the results in the SARIF document are the entries in the JSON `findings` list. The JSON `suppressed` list is extra, and none of it reaches SARIF. A team that uploads SARIF to code scanning therefore sees fewer alerts than the JSON file holds for the same commit whenever policy suppressed something. That is the suppression working, not a scan that missed a file.

SARIF results carry no `suppressions` property, so code scanning is never told that a finding was hidden.

## Where to read the suppression reasons

- `--format json`: each entry of the `suppressed` list has `suppressed_by`, the reason text from the matching `[[suppress]]` entry in `airlock.toml`, along with the rule, path and fingerprint.
- The step summary: when `GITHUB_STEP_SUMMARY` is set, the "Suppressed findings" table lists the rule, the location, the fingerprint and the reason of every suppressed finding.
- `--format github` and `--format console` give only the count: one notice for the annotations, and `N suppressed` in the console summary line.

## Is the reason always there

Every `[[suppress]]` entry must have a `reason` key. `src/airlock/policy.py` requires it, so every suppressed finding carries a `suppressed_by` value. The loader checks that the value is a string and does not check that it has any text, so a reason can be an empty string. Treat an empty `suppressed_by` as a policy entry that needs a better reason, not as a missing field.

## What SARIF does hold

One run with one `tool.driver`, a `rules` array with an entry for each rule id in first-seen order, and one result per finding with `ruleId`, `message.text`, the location and `partialFingerprints["airlock/v1"]`. Only the rule message reaches `message.text`. The evidence text is attacker-controlled, so it is left out.

Changing the renderer to include suppressed findings, for example as SARIF `suppressions` entries, would be a behaviour change and is not covered here.
