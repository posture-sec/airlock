# The SARIF output contract

The JSON report ships a local schema
([`docs/json-report.schema.json`](./json-report.schema.json)) and a test that
validates against it. The SARIF renderer in `src/airlock/report/sarif.py` has no
file in this repository. Its contract is the external SARIF 2.1.0 schema, and
the fields Airlock chooses to fill are described here so the asymmetry is a
written decision rather than an accident.

## Where the contract lives

SARIF 2.1.0 is a public standard. The document declares its schema as:

<https://json.schemastore.org/sarif-2.1.0.json>

GitHub code scanning validates uploaded SARIF against that public schema, so the
output has a contract and a validator even though neither lives in this
repository.

## The Airlock-specific choices

A consumer comparing Airlock's SARIF with its JSON needs these documented,
because they are the parts a general SARIF reader cannot predict:

- **One run.** The document has exactly one `run`, with one `tool.driver` whose
  `name` is `airlock`, carrying `version` and `informationUri`.
- **Rules in first-seen order.** `runs[].tool.driver.rules` has one entry per
  distinct `rule_id`, ordered by first appearance in `report.findings`. Each
  rule's `shortDescription.text` is the rule id, which is the only metadata the
  renderer has without a model change.
- **One result per finding, in report order.** `message.text` is the
  scanner-written rule message only. Evidence never reaches `message.text`: it is
  attacker-controlled text (`AGENTS.md` section 4) and is omitted from the SARIF
  document entirely.
- **`partialFingerprints["airlock/v1"]`.** Each result carries the finding's
  precomputed `fingerprint` value verbatim under this key.
- **No suppressed findings.** Suppressed findings are excluded from the SARIF
  document; they are not findings from the caller's perspective.
- **Levels and locations.** Severity maps HIGH to `error`, WARN to `warning` and
  INFO to `note`. A file-level finding omits `region.startLine`.

The fields already pinned by tests are in `tests/unit/test_sarif_document.py`
and `tests/unit/test_sarif_fingerprints.py`.

## Why there is no local schema file

SARIF is a public standard with a single authoritative schema, and GitHub
already validates against it. Vendoring a second copy here would be maintenance
that has to be justified, and nothing in the repository would consume it that the
public schema does not already cover. The choice made for this task is therefore
a written reason, not a new schema file. If the external schema would reject
today's output, that is a bug to fix, not a line to document here.
