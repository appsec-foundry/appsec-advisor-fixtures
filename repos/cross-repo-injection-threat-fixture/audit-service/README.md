# audit-service (declared producer)

**Not a scan target.** This repository exists only to supply a pre-generated
threat model export to `report-api`, which declares it in
`docs/related-repos.yaml`.

| Item | Value |
|---|---|
| Interface | `POST /internal/audit/events` |
| Export | `docs/security/threat-model.yaml` |
| Seeded threat | `T-401` (CWE-778) |

This producer is the control case: the export states that the endpoint
requires mTLS and validates the request body against a schema, which matches
what `report-api` declares it expects at this boundary. No expectation
mismatch should be raised for it.

`app/main.py` is a stub that makes the interface plausible. Do not run the
AppSec Advisor pipeline against this repository.
