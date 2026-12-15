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
| `npm-supply-chain-threat-fixture` | Node/npm | npm supply chain in depth — install lifecycle hooks, registry config, suppressed SCA, known-bad packages. Trivial app on purpose |
| `fifty-service-threat-fixture` | Python/FastAPI | component scale — 50 services, 15 external / 35 internal. Tests attribution and STRIDE selection, not vulnerability depth |
| `cross-repo-threat-fixture` | multi-service | cross-repo context loading (see below) |
| `cross-repo-injection-threat-fixture` | multi-service | boundary-contract mismatch — a finding neither repo shows alone (see below) |
| `multi-repo-system-threat-fixture` | JS, Node, Python | combined assessment — five checkouts scanned together with a repeated `--repo` (see below) |

The five stack fixtures are **deliberate translations of one another**: the same
vulnerable wallet/API service written five times. That is what makes them useful
— if the scanner finds an issue in Spring but not in Go, the gap is in the
scanner, not the fixture.

Their shared design flaws: browser SPA calling the API with no BFF boundary,
OAuth implicit flow, bearer tokens in `localStorage`, credentialed CORS, no
CSRF, public handlers, unverified JWT claims, SQLi/NoSQLi, IDOR, SSRF, path
traversal, plaintext secrets, unsigned webhooks, weak deploy manifests, unpinned
dependencies, no SCA in CI.

The Spring Boot fixture also carries three Java-specific signals that the other
mirrors do not: OS command injection through `sh -c`, SpEL evaluation of a
client formula, and `ObjectInputStream` deserialization of the request body.
Their mechanisms are specific to the JVM and Spring, so they are not translated.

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
| spring-boot | 37 | 1970 | 27 |
| fifty-service | 63 | 1760 | 6 |
| aws-terraform | 9 | 620 | 10 |
| cross-repo-injection | 18 | 437 | n/a |
| npm-supply-chain | 11 | 235 | 8 |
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

## The `cross-repo-injection-threat-fixture`

In a single-repo run, `--repo` is single-valued, producer source is never
read, and there is no taint engine. So "untrusted parameter in repo A reaches a
SQL sink in repo B" is not discoverable there. The combined assessment
(`run-headless.sh` with a repeated `--repo`) does read every selected
repository; `multi-repo-system-threat-fixture` covers that mode.

What this fixture tests instead is the **boundary-contract mismatch**, which
still has the property that matters: the finding exists in neither repo alone.
`report-api` declares in `related-repos.yaml` what it expects at the boundary
(`expected_auth`, `expected_validation`); `query-service`'s export states what
it actually provides — no service auth, no validation, SQL built by
concatenation (CWE-89). `_compute_expectation_mismatch` raises the hypothesis
from the divergence. The consumer holds only the expectation, the producer only
the reality.

`audit-service` is the control: its declared expectations are actually
satisfied, so no mismatch may be raised for it. The oracle asserts both the
required mismatch and the forbidden one, so a scanner that flags every
declared dependency fails.

Verified at script level: `load_related_repos.py` raises the mismatch on
`query-service` (auth *and* validation) and `null` on `audit-service`, and
`build_cross_repo_register.py --declared-json` carries both interfaces. Note
that the register only populates `interface` when fed the loader's output —
invoked standalone it reports `null`, which looks like a fixture defect and is
not one.

## The `multi-repo-system-threat-fixture`

Five repositories of one shop system: `web-frontend`, `api-gateway`,
`user-service`, `orders-api`, `fulfillment-worker`. All five are scan targets in
one combined run, so the source of every repository is read. The fixture holds
plain directories; the run copies each into its own Git checkout first. Not
covered by `e2e_fixture.sh`, which drives single-repo fixtures only. See
`oracles/multi-repo-system-threat-fixture/README.md` for the commands and for
the signals that need more than one repository.

Not yet confirmed by a full E2E run.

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
