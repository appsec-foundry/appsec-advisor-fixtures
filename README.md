# appsec-advisor-fixtures

Scan targets and oracles for the [`appsec-advisor`](../appsec-advisor) plugin.

This is a **separate sibling checkout** on purpose. E2E runs need something to
scan, and the plugin must never scan or mutate its own test data.

```text
<workspace>/
  appsec-advisor/            # the plugin under test
  appsec-advisor-fixtures/   # this repo
```

Nothing here builds, runs, or deploys. There are no tests in this repo.

## How a run works

The driver lives in the plugin repo. It scans one fixture, writes the generated
threat model to `outputs/`, then runs that fixture's oracle against it.

```text
repos/<fixture>/            →  appsec-advisor  →  outputs/<fixture>-e2e/
  synthetic vulnerable code       (scan)             threat-model.md + .yaml
                                                            ↓
                                                oracles/<fixture>/
                                                  verify_threat_model.py
                                                  exit 0 = pass
```

The oracle sits **outside** the scanned directory so the scanner cannot read the
answer key. `verify_threat_model.py` even asserts this, and fails if oracle
material shows up inside the scan target.

## Layout

```text
repos/      scan targets — synthetic vulnerable code
oracles/    expected-signals.json + verify_threat_model.py per fixture
outputs/    generated run artifacts (gitkept empty, never committed)
```

Every fixture name appears in all three, e.g. `repos/python-threat-fixture`,
`oracles/python-threat-fixture`, `outputs/python-threat-fixture-e2e`.

## The fixtures

| Fixture | Stack | Tests |
|---|---|---|
| `spring-boot-threat-fixture` | Spring Boot | full single-repo signal set (largest fixture) |
| `python-threat-fixture` | FastAPI/Starlette | same signals, Python idioms |
| `node-typescript-threat-fixture` | Express/TypeScript | same signals, Node idioms |
| `go-threat-fixture` | Go `net/http` | same signals, Go idioms |
| `rust-threat-fixture` | Axum/Tokio | same signals, Rust idioms |
| `python-langchain-llm-threat-fixture` | FastAPI/LangChain | the above **plus** LLM signals — prompt injection, caller-controlled tools, code execution, prompt/trace secret leakage |
| `aws-terraform-threat-fixture` | Terraform only | IaC surface — no application code |
| `cross-repo-threat-fixture` | multi-service | cross-repo context loading (see below) |

The five stack fixtures are **deliberate translations of one another**: the same
vulnerable wallet/API service written five times. That is what makes them useful
— if the scanner finds an issue in Spring but not in Go, the gap is in the
scanner, not the fixture.

Their shared design flaws: browser SPA calling the API with no BFF boundary,
OAuth implicit flow, bearer tokens in `localStorage`, credentialed CORS, no
CSRF, public handlers, unverified JWT claims, SQLi/NoSQLi, IDOR, SSRF, path
traversal, plaintext secrets, unsigned webhooks, weak deploy manifests, unpinned
dependencies, no SCA in CI.

**The exact list any run must produce lives in
`oracles/<fixture>/expected-signals.json`** — that file is the contract, not
this README. Read it there rather than trusting a prose summary.

## What a fixture actually contains

Skeletons, not applications. Just enough code that the boundary is real:

| Fixture | Files | Lines |
|---|---:|---:|
| spring-boot | 71 | 2591 |
| aws-terraform | 9 | 620 |
| python | 15 | 527 |
| rust | 11 | 508 |
| go | 11 | 470 |
| node-typescript | 12 | 458 |
| python-langchain-llm | 14 | 349 |

`python-threat-fixture` is one 243-line `app/main.py` holding every endpoint,
plus an SPA stub, a `docs/architecture.md` carrying the design signals, and
deploy/CI files carrying the infrastructure signals. Almost every handler is
itself a finding.

No tests, no real database, no business logic — see Conventions.

## Running the E2E

From the **plugin repo**, not from here:

```bash
cd ../appsec-advisor
./scripts/e2e_fixture.sh --fixture spring-boot-threat-fixture --depth quick --clean-output
./scripts/e2e_cross_repo_fixture.sh --depth quick --clean-output
```

`e2e_fixture.sh --fixture <name>` drives every single-repo fixture; the
cross-repo one has its own driver. Both default to this sibling checkout and can
be repointed with `--fixture-root`, or with explicit `--repo` / `--oracle` /
`--output`. Full flag and exit-code contracts:
`appsec-advisor/docs/e2e-fixtures.md` and
`appsec-advisor/docs/e2e-cross-repo-fixture.md`.

These runs are **manual, opt-in, and cost money** — they invoke Claude Code. The
plugin's `pytest tests/` only checks the driver/doc contract; it never scans
these fixtures.

Debugging a failure: the driver passes `--keep-runtime-files`, so
`outputs/<fixture>-e2e/` retains the intermediate dispatch context alongside the
report.

## The `cross-repo-threat-fixture`

Different in kind from the rest. `consumer-api` exposes `POST /checkout` and
fans out to two internal services that are **declared, not scanned** — the
consumer lists them in `docs/related-repos.yaml`, and each ships a pre-generated
`docs/security/threat-model.yaml`.

| Repo | Role | Interface |
|---|---|---|
| `consumer-api` | scan target | `POST /checkout` |
| `auth-service` | declared producer | `POST /internal/auth/verify` |
| `payment-service` | declared producer | `POST /internal/payments/charge` |

This exercises the context loader, register builder, and STRIDE dispatch slicing
without adding scan targets. The oracle asserts the report names both producers,
that `related-repos.yaml` was loaded, and that the register carries both
interfaces.

> **Currently empty.** The three directories hold only `.gitkeep`. Commit
> `5ef1be8` converted them from submodules to plain directories and the content
> did not survive. Until it is restored, `e2e_cross_repo_fixture.sh` cannot
> pass. The single-repo fixtures are unaffected.

## Conventions

- **Determinism over realism.** Synthetic and minimal by design. More code means
  more drift and flakier runs.
- Threat-model exports use a far-future `meta.generated` (`2099-01-01`) and
  stable `commit_sha` values.
- Fixtures under `repos/` are plain directories, not submodules. Edit and commit
  them here.
- `outputs/` is generated. The driver writes only there and never touches the
  fixture repos.

Editing fixtures: read `AGENTS.md` first.
