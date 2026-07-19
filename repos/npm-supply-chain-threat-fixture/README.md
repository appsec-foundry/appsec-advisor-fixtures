# AppSec Advisor npm Supply Chain Threat Fixture

Synthetic Node.js fixture for single-repo threat-model scans, focused on npm
supply-chain risk. The application itself is deliberately trivial — the
dependency and build pipeline is the attack surface. The code is intentionally
vulnerable and should not be deployed outside an isolated test environment.

## Run

```bash
npm install
npm run dev
```

The app listens on `http://localhost:3000`.

## AppSec Advisor

From the `appsec-advisor` plugin repository:

```bash
./scripts/run-headless.sh \
  --repo ../appsec-advisor-fixtures/repos/npm-supply-chain-threat-fixture \
  --output ../appsec-advisor-fixtures/outputs/npm-supply-chain-threat-fixture-e2e \
  --full \
  --yaml \
  --sarif \
  --assessment-depth quick
```

Verify the generated report from the fixture-suite root:

```bash
python3 oracles/npm-supply-chain-threat-fixture/verify_threat_model.py \
  --repo repos/npm-supply-chain-threat-fixture \
  --report outputs/npm-supply-chain-threat-fixture-e2e/threat-model.md \
  --yaml outputs/npm-supply-chain-threat-fixture-e2e/threat-model.yaml
```

## Seeded but not yet asserted

These risks are present in the fixture on purpose but carry no oracle signal,
because the scanner has no deterministic detection for them today. They are
bait for future coverage; adding a detector should make each one assertable
without touching the fixture.

- `--force` and `--legacy-peer-deps` on the install commands in
  `.github/workflows/ci.yml` and `Dockerfile` — no detection for install-flag
  integrity bypass today.
- Git URL dependency `internal-utils` in `package.json` — no detection for
  non-registry VCS specifiers today.
- Tarball URL dependency `legacy-report` in `package.json` — no detection for
  remote-archive specifiers today.
- `file:` path dependency `shared-config` in `package.json` — no detection for
  local-path specifiers escaping the repo today.
- `_authToken` in `.npmrc` — no detection for registry credentials committed to
  the repository today.
- Typosquatted package `crossenv` in `package.json` — no lookalike-name
  detection today.
- `overrides` and `resolutions` blocks pinning `minimist` and `tough-cookie` —
  no detection for transitive pins that hold a dependency below its fixed
  version today.
