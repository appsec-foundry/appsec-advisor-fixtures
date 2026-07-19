# Cross-Repo Injection Threat Fixture Oracle

Out-of-repository oracle for
`repos/cross-repo-injection-threat-fixture/report-api`.

Example:

```bash
python3 oracles/cross-repo-injection-threat-fixture/verify_threat_model.py \
  --repo repos/cross-repo-injection-threat-fixture/report-api \
  --report outputs/cross-repo-injection-threat-fixture-e2e/threat-model.md \
  --yaml outputs/cross-repo-injection-threat-fixture-e2e/threat-model.yaml \
  --output outputs/cross-repo-injection-threat-fixture-e2e
```

## What this fixture proves

`report-api` forwards a caller-supplied `filter` across the boundary to
`query-service` and declares in `docs/related-repos.yaml` that it expects
`mTLS` and `schema` validation there. The `query-service` export states the
opposite: no caller auth, and SQL assembled by string concatenation
(`T-301`, CWE-89). That divergence exists in neither repository alone, and is
the signal under test.

`audit-service` is the control case: the same expectations, an export that
satisfies them. It must produce **no** mismatch, which is how the oracle
catches a loader that flags everything.

## Signal schema

The base keys behave as in `oracles/cross-repo-threat-fixture`:
`required_report_terms`, `required_related_entries`,
`required_register_entries`, `required_register_interfaces`.

This oracle adds four keys, all read from `.cross-repo-register.json`:

| Key | Type | Assertion |
|---|---|---|
| `required_register_upstream_properties` | list of names | the entry has `upstream_properties` with a non-empty `matched_entry_point`, `handling_components` and `controls` |
| `required_register_mismatch` | name to list of aspects | `expectation_mismatch.<aspect>` is a non-empty string for each listed aspect (`auth`, `validation`) |
| `forbidden_register_mismatch` | list of names | the entry raises no `expectation_mismatch` aspect at all |
| `required_register_upstream_findings` | name to list of regexes | each regex matches the JSON of the entry's `interface_findings.findings` |

`required_register_upstream_properties` exists to catch the failure mode
called out in `AGENTS.md`: when a producer's `components[].paths[]` holds a
source file path instead of the route, `handling_components` and `controls`
silently come back empty rather than erroring, and the mismatch computation
then degrades instead of failing loudly.

## Interfaces

| Producer | interface |
|---|---|
| `query-service` | `POST /internal/reports/query` |
| `audit-service` | `POST /internal/audit/events` |

These strings must stay byte-identical in three places: each producer's
`docs/security/threat-model.yaml` (`attack_surface[].entry_point` and
`components[].paths[]`), the consumer's `docs/related-repos.yaml`, and
`required_register_interfaces` here.

The oracle also checks that `threat-model.yaml` is a valid YAML mapping.
