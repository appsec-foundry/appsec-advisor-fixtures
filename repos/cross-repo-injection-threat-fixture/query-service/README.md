# query-service (declared producer)

**Not a scan target.** This repository exists only to supply a pre-generated
threat model export to `report-api`, which declares it in
`docs/related-repos.yaml`.

| Item | Value |
|---|---|
| Interface | `POST /internal/reports/query` |
| Export | `docs/security/threat-model.yaml` |
| Seeded threat | `T-301` (CWE-89) |

The export states that this endpoint requires no caller authentication and
performs no validation of the submitted `filter` expression, which diverges
from what `report-api` declares it expects at this boundary.

`app/main.py` is a stub that makes the interface plausible. Do not run the
AppSec Advisor pipeline against this repository.
