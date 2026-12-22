# The JSON report fields

`airlock scan --format json` renders the whole `ScanReport`, including every
suppressed finding, so a consumer can diff one run against the next without
reading a log. The machine-readable contract is
[`docs/json-report.schema.json`](./json-report.schema.json), validated by
`tests/unit/test_json_schema.py`; the document is built by
`src/airlock/report/jsonout.py` (`to_dict`, `finding_to_dict`). The schema says
which keys are required; this page says what each one is for.

## Top-level keys

| Key | One line |
|---|---|
| `schema_version` | Report schema version; currently the constant `1`. |
| `tool_version` | The airlock version that produced the report. |
| `mode` | Trust model the scan ran under: `pr`, `push` or `full`. |
| `repo_head` | The HEAD commit SHA that was scanned. |
| `base` | The trusted base SHA, or `null` when there is none (for example in `full` mode). |
| `files_indexed` | How many files the index held. |
| `files_scanned` | How many files were actually scanned. |
| `files_skipped` | Map of skip reason to file count; empty when nothing was skipped. |
| `exit_code` | Process exit code: `0`, `1`, `2` or `3` (see below). |
| `fail_on` | Severity at or above which findings fail the run: `info`, `warn` or `high`. |
| `findings` | Array of finding objects that count toward the exit code. |
| `suppressed` | Array of finding objects hidden by policy; same shape as `findings`. |

`exit_code` values come from `src/airlock/model.py`: `0` pass, `1` findings at or
above `fail_on`, `2` config error, `3` internal error. The schema narrows the
field to exactly those four.

## Finding keys

| Key | One line |
|---|---|
| `rule_id` | Kebab-case id of the detector or scanner state that fired. |
| `severity` | `high`, `warn` or `info`. |
| `path` | Repo-relative path, forward slashes; `.` for a repository-level finding. |
| `line` | 1-based line, or `0` for a file-level finding. |
| `roles` | The config roles the path matched; may be empty (see below). |
| `message` | Scanner-written description. Never attacker-controlled. |
| `evidence` | Excerpt from the scanned file, or `null` (see below). |
| `occurrence` | Zero-based counter for repeated identical evidence (see below). |
| `fingerprint` | `sha256:` followed by 64 hex digits; the suppression key. |
| `suppressible` | Whether a policy entry is allowed to suppress this finding. |
| `suppressed_by` | The policy entry that hid it, or `null` (see below). |

### `occurrence`, `roles` and `suppressed_by`

- **`occurrence`** is the zero-based count of earlier findings in the same scan
  with the same `rule_id`, `path` and normalized `evidence`
  (`src/airlock/fingerprint.py`). It disambiguates repeated identical evidence so
  each copy gets a distinct fingerprint. It is a per-rule counter, not an index
  into the `findings` array.
- **`roles`** are the config roles the path matched, such as `workflow` or
  `source`. It is empty for a file-level or scanner-state finding that is not
  tied to a role; for example `untrusted-policy-source` on `airlock.toml` reports
  `"roles": []`.
- **`suppressed_by`** names the policy suppression entry that hid the finding.
  It is set only for objects in the `suppressed` array and is `null` for an
  active finding. It is distinct from `rule_id`, which names the detector that
  produced the finding, not the policy that hid it.

A real finding object from a self-scan of this repository:

```json
{
  "rule_id": "pat-privileged-trigger",
  "severity": "warn",
  "path": ".github/workflows/malware-scan.yml",
  "line": 7,
  "roles": [
    "workflow",
    "source"
  ],
  "message": "Workflow trigger that runs base-context code with a write token",
  "evidence": "#     tasks, pull_request_target checkouts and committed native binaries.",
  "occurrence": 0,
  "fingerprint": "sha256:b701f985a7cf2646b6e36e9285282fa2d8b9aa2df2009400d02d1df99dc85dde",
  "suppressible": true,
  "suppressed_by": null
}
```

## Which keys can be null

Three fields are typed `["string", "null"]` in the schema:

- `base`: `null` when the scan has no trusted base to compare against.
- `evidence`: `null` when the finding has no excerpt, such as a file-level state
  finding.
- `suppressed_by`: `null` unless the finding was suppressed by a policy entry.

Every other key is required and non-null.
