# AGENTS.md

Guidance for AI agents working in `appsec-advisor-fixtures`.

Read `README.md` first for what this repo is and how a run works.

## Golden rules

1. **Determinism over realism.** Fixtures are synthetic and minimal. Do not add
   dependencies, real logic, or "more realistic" code unless a test in
   `appsec-advisor` requires it. More code = more drift = flakier E2E.
2. **The oracle is the contract.** `oracles/<fixture>/expected-signals.json`
   defines what a passing run looks like. Change a fixture's interface,
   component name, or boundary and you must update its oracle in the same
   change.
3. **Never put oracle material inside a scan target.** The oracle asserts this
   and will fail the run. No `expected-signals.json`, no
   `docs/threat-model-expectations.md`, no `oracle/` under `repos/`.
4. **Don't run the E2E from here.** The drivers live in the plugin repo.
5. **`outputs/` is generated.** Never hand-edit or commit run artifacts.
6. **The five stack fixtures mirror each other.** Adding a signal to one usually
   means adding it to `python`, `rust`, `go`, `node-typescript`, and
   `spring-boot` — plus each oracle. Divergence silently weakens the suite,
   because it stops proving the scanner is stack-independent.

## Editing an oracle

`expected-signals.json` holds a list of signals; each signal has `groups`, and
each group is a list of regexes. A group passes if **any** regex in it matches
the report text; a signal passes only if **all** its groups pass. So: regex
alternatives within a group, independent requirements across groups.

Prefer editing `expected-signals.json` (declarative) over
`verify_threat_model.py` (logic).

Loosening a signal to make a run go green is only correct when the fixture
genuinely changed. Otherwise it hides a scanner regression — which is the one
thing this repo exists to catch.

## Cross-repo invariants

The `cross-repo-threat-fixture` interfaces must agree in three places:

| Producer | interface |
|---|---|
| `auth-service` | `POST /internal/auth/verify` |
| `payment-service` | `POST /internal/payments/charge` |

1. `repos/cross-repo-threat-fixture/consumer-api/docs/related-repos.yaml`
2. each producer's `docs/security/threat-model.yaml`
   (`attack_surface.entry_point` + `components.paths`)
3. `oracles/cross-repo-threat-fixture/expected-signals.json`
   (`required_register_interfaces`)

The oracle also requires the literal terms `auth-service` and
`payment-service` in the report (`required_report_terms`).

Two schema details are easy to get wrong when editing the producer exports:

- `commit_sha` lives at `meta.git.commit_sha`, not `meta.commit_sha`.
- `components[].paths[]` is matched as a *substring of the entry point*, so it
  must hold the route (`/internal/auth/verify`), not a source file path.
  Getting this wrong silently empties `handling_components` and
  `upstream_properties.controls` instead of erroring.

`related-repos.yaml` sets `additionalProperties: false` — unknown keys are
rejected. Validate changes with the plugin's `scripts/load_related_repos.py`
and `scripts/build_cross_repo_register.py` before running a full E2E.

## Verifying a change

No tests here. Validate from the plugin repo:

```bash
cd ../appsec-advisor
pytest tests/test_e2e_fixture_script.py          # driver/doc contract — fast, no scan
./scripts/e2e_fixture.sh --fixture <name> --depth quick --clean-output   # full run
```

The full run invokes Claude Code: slow and costly. Do not launch one without
being asked. Success = oracle exits `0`.

## Style

- Terse and synthetic. No speculative fields, no comments explaining obvious
  code.
- Keep timestamps far-future (`2099-...`) and `commit_sha` values stable.
- Surgical edits. Touch a fixture file only when a specific oracle signal
  requires it.
