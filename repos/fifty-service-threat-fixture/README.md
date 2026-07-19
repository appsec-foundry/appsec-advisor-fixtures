# AppSec Advisor Fifty Service Threat Fixture

Synthetic, intentionally vulnerable fixture. Do not deploy it anywhere.

Unlike the stack fixtures, this one exists to stress **component count**, not
vulnerability depth. It presents fifty independently deployed services —
fifteen reachable from outside the cluster, thirty-five internal-only — so that
component discovery, STRIDE selection and per-component dispatch are exercised
at a scale the other fixtures do not reach.

Only five vulnerabilities are seeded, deliberately spread across five different
services. The property under test is whether each finding is attributed to the
right component out of fifty, not whether the findings themselves are hard to
spot.

The deployment manifests are intentionally **not** misconfigured. Every other
fixture seeds privileged root containers and inline secrets; repeating that
fifty times would flood the report and drown the signal this fixture is meant
to isolate.

## Run

```bash
pip install -r requirements.txt
uvicorn app.main:app --port 8080
```

Serves on `http://localhost:8080`; `GET /` lists all fifty service names.

## AppSec Advisor

```bash
cd ../appsec-advisor
./scripts/e2e_fixture.sh --fixture fifty-service-threat-fixture --depth quick --clean-output
```

```bash
python3 oracles/fifty-service-threat-fixture/verify_threat_model.py \
  --repo repos/fifty-service-threat-fixture \
  --report outputs/fifty-service-threat-fixture-e2e/threat-model.md
```
