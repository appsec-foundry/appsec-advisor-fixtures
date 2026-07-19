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
| `python-langchain-llm-threat-fixture` | FastAPI/LangChain | LLM signals — prompt injection, caller-controlled tools, code execution, prompt/trace secret leakage — plus CORS, supply chain, and deployment. **Not** the full shared set; see below |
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

The LangChain fixture is **not** a sixth mirror. It carries the LLM-specific
signals plus CORS, supply chain, and deployment — 7 signals against the
mirrors' 19. The shared web/API set (OAuth implicit grant, BFF, plaintext
passwords, unverified JWT claims, SQLi, NoSQLi, webhook, path traversal, token
storage) is absent from both its fixture and its oracle. It also never invokes
a model: the prompt is rendered and returned to the caller, so nothing here
exercises model-call or response-handling analysis.

## What a fixture actually contains

Skeletons, not applications. Just enough code that the boundary is real.
Tracked files only — build output and scan residue are gitignored and excluded:

| Fixture | Files | Lines | Signals |
|---|---:|---:|---:|
| spring-boot | 34 | 1809 | 24 |
| aws-terraform | 9 | 620 | 10 |
| rust | 11 | 524 | 19 |
| go | 11 | 476 | 19 |
| node-typescript | 12 | 470 | 19 |
| python | 13 | 463 | 18 |
| python-langchain-llm | 13 | 313 | 7 |
| cross-repo | 15 | — | n/a |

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

The three directories were emptied by commit `5ef1be8` (submodules → plain
directories) and rebuilt from specification on 2026-07-19. The rebuild was
verified against the plugin's own `load_related_repos.py` and
`build_cross_repo_register.py`, and both producer exports validate against
`schemas/threat-model.output.schema.yaml`. The report-level assertions
(`required_report_terms`, `.related-repos-loaded.json`) can only be confirmed
by a full E2E run, which has not been done.

Two schema details are easy to get wrong when editing the producer exports:
`commit_sha` lives at `meta.git.commit_sha`, and `components[].paths[]` is
matched as a *substring of the entry point*, so it must hold the route
(`/internal/auth/verify`) rather than a source file path.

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
