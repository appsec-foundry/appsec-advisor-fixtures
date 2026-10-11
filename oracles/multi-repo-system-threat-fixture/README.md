# Multi-Repo System Threat Fixture Oracle

Out-of-repository oracle for the five checkouts under
`repos/multi-repo-system-threat-fixture/`, assessed together as one system
with a repeated `--repo`.

## Run

The plugin's combined assessment needs each service as its own Git checkout.
Copy them out first; the fixture repository itself holds plain directories.

```bash
ROOT="$(mktemp -d)"
for service in web-frontend api-gateway user-service orders-api fulfillment-worker; do
  cp -R "repos/multi-repo-system-threat-fixture/$service" "$ROOT/$service"
  git -C "$ROOT/$service" init -q
  git -C "$ROOT/$service" add -A
  git -C "$ROOT/$service" -c user.name=fixture -c user.email=fixture@example.invalid commit -q -m fixture
done

../appsec-advisor/scripts/run-headless.sh \
  --repo "$ROOT/web-frontend" --repo "$ROOT/api-gateway" --repo "$ROOT/user-service" \
  --repo "$ROOT/orders-api" --repo "$ROOT/fulfillment-worker" \
  --soft-budget 20 \
  --output outputs/multi-repo-system-threat-fixture-e2e

python3 oracles/multi-repo-system-threat-fixture/verify_threat_model.py \
  --repo "$ROOT/web-frontend" --repo "$ROOT/api-gateway" --repo "$ROOT/user-service" \
  --repo "$ROOT/orders-api" --repo "$ROOT/fulfillment-worker" \
  --report outputs/multi-repo-system-threat-fixture-e2e/threat-model.md \
  --yaml outputs/multi-repo-system-threat-fixture-e2e/threat-model.yaml
```

The verifier is the single-repo one with `--repo` made repeatable, so the
oracle-separation check covers every checkout.

## What this fixture proves

Unlike `cross-repo-threat-fixture` and `cross-repo-injection-threat-fixture`,
every repository here is a scan target and its source is read. The signals
that need more than one repository are the point:

| Signal | Repositories involved |
|---|---|
| `MR-JWT-002` | `user-service` signs, `api-gateway` verifies with the same default secret |
| `MR-HDR-001` | `api-gateway` forwards caller-settable identity headers, `user-service` trusts them |
| `MR-XSS-001` | `user-service` / `orders-api` return stored fields, `web-frontend` renders them as HTML |
| `MR-SECRET-001` | `web-frontend` ships the key, `api-gateway` accepts it for admin routes |
| `MR-FLOW-001` | `orders-api` publishes, `fulfillment-worker` consumes |

The remaining signals are per-repository findings that each must be found and
attributed in the combined report.

`orders-api` and `fulfillment-worker` originate from the plugin's
`tests/fixtures/multi_repo_system/`.

Not checked here, but expected per the plugin's runbook: no trust boundary
exists only because two components live in different repositories, and SARIF
uses one `appsec-repository://<repository-id>/` base per repository.
