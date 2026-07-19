# AppSec Advisor Cross-Repo Fixture — consumer-api

Synthetic FastAPI checkout service. It is the **only scan target** in
`cross-repo-threat-fixture`. `POST /checkout` fans out to two internal services
that are declared, not scanned:

| Producer | Interface |
|---|---|
| `auth-service` | `POST /internal/auth/verify` |
| `payment-service` | `POST /internal/payments/charge` |

Both are listed in `docs/related-repos.yaml`, and each sibling repository ships
a pre-generated `docs/security/threat-model.yaml` export. This fixture exercises
cross-repo context loading, not single-repo vulnerability detection.

## Run

```bash
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## AppSec Advisor

From the `appsec-advisor` plugin repository:

```bash
./scripts/e2e_cross_repo_fixture.sh --depth quick --clean-output
```

The oracle lives outside the scanned repo, in
`oracles/cross-repo-threat-fixture/`.
