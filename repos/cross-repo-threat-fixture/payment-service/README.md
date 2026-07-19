# payment-service (declared producer)

**Not a scan target.** This repository exists only to supply a pre-generated
threat model export to `consumer-api`, which declares it in
`docs/related-repos.yaml`.

| Item | Value |
|---|---|
| Interface | `POST /internal/payments/charge` |
| Export | `docs/security/threat-model.yaml` |
| Seeded threat | `T-201` (CWE-20) |

`app/main.py` is a stub that makes the interface plausible. Do not run the
AppSec Advisor pipeline against this repository.
