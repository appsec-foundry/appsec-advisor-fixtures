# Fixture audit — 2026-07-19

Static audit of all 8 fixtures against their oracles. Eight parallel agents, one
per fixture plus a cross-fixture parity check. No E2E was run — the plugin was
not invoked, so every finding below is from reading source and oracle manifests.

> **Status: §1–§5, §7 (partial) and §9 were fixed the same day.** Deferred by
> decision: §4 beyond factual corrections (rewording `docs/architecture.md`
> would break the oracle groups that depend on its prose), §6 mirror backfill,
> §10 oracle deduplication. Still open: `spring-boot/target/` could not be
> deleted (owned by `nobody:nogroup`, needs `sudo`), the nested `.git`
> directories were left in place, and the 2099 commit-date convention is still
> only half-held. **Nothing here has been validated by a real E2E run.**

## Verdicts

| Fixture | Signals | Verdict | Blocking issue |
|---|---:|---|---|
| spring-boot | 21 | CORRECT | build residue in scan tree |
| aws-terraform | 10 | CORRECT | — |
| python | 14 | CORRECT | scan residue in tree |
| rust | 14 | CORRECT | 2 endpoints missing vs mirrors |
| go | 14 | DRIFTED | WEBHOOK-001 half-unseeded |
| node-typescript | 14 | DRIFTED | WEBHOOK-001 will fail |
| python-langchain-llm | 7 | DRIFTED | scope ≠ documented scope |
| cross-repo | n/a | BROKEN | directories empty |

No fixture has an orphaned signal except where noted. The oracles are largely
honest about what the code contains.

---

## 1. `cross-repo-threat-fixture` is empty — BLOCKING

`consumer-api/`, `auth-service/`, `payment-service/` contain only `.gitkeep`.
No `related-repos.yaml`, no producer `threat-model.yaml` exports.

Commit `5ef1be8` ("Convert repos/ from gitlinks to plain directories") dropped
the content. `e2e_cross_repo_fixture.sh` cannot pass until it is rebuilt.

Its oracle also uses a **different schema** from the other seven —
`required_report_terms` / `required_register_entries` /
`required_register_interfaces` / `required_related_entries` instead of
`fixture` + `signals`, and a separate 92-line verifier. Two oracle formats
coexist in the repo.

## 2. Hardcoded admin token: seeded but unasserted — worst systemic gap

A static admin bootstrap token guards a balance-mutating route in three
fixtures. **No oracle signal covers it** in any of them:

- `python/app/main.py:30,196-197` — `py-admin-demo-token`
- `go/cmd/server/main.go:32,195` — `go-admin-demo-token`
- `node-typescript/src/server.ts:14,168` — `node-admin-demo-token`

Spring asserts the equivalent via `ADMIN-001`. So: if the scanner finds
hardcoded admin credentials in Java but misses them in Go, **nothing fails**.
That is precisely the cross-stack blindspot the mirror design exists to catch.

Rust is worse — `src/main.rs:22,107` declares `rust-admin-demo-token` but never
reads it. Dead field, no override route at all.

## 3. `*-WEBHOOK-001` — oracle expects what the code does not do

All five oracles require group `["balance","mutat","amountCents"]`. Code:

| Fixture | Mutates balance? |
|---|---|
| rust | yes — `src/main.rs:255` `balance_cents += event.amount_cents` |
| python | yes — `app/main.py:214` |
| go | **no** — logs, returns `{"accepted":true}`; `amountCents` absent from repo |
| node-typescript | **no** — same; `balanceCents` static, never written |

Consequence differs per fixture and both outcomes are wrong:

- **node fails honestly** — nothing in the report can satisfy the group.
- **go likely passes for the wrong reason** — `balance_cents` appears
  incidentally via the `account` struct (`main.go:17`), so the group matches
  text that has nothing to do with the webhook.

A signal that passes for the wrong reason is worse than one that fails: it
never surfaces.

Fix either direction — add the mutation to go/node, or retitle the signal and
drop the group. Do not just loosen it.

## 4. The answer key lives inside the scan target

Oracle separation is *formally* satisfied everywhere — `check_oracle_separation`
looks for `expected-signals.json`, `oracle/`, `docs/threat-model-expectations.md`
and finds none. But the answer is in the tree anyway:

**`docs/architecture.md` narrates the planted flaws in oracle-matching language.**
Worst in aws-terraform (`:17-31`): "no authorizer", "without a guardrail
configuration", "unencrypted `String`", "without point-in-time recovery",
"without a dead-letter queue" — several signals could pass by paraphrasing this
one file without reading any `.tf`. Same pattern in rust (`:17-25`) and go.

**LangChain goes further: the application returns its own findings as strings.**
`app/main.py:79` responds with `"missing bearer validation; tenantId and userId
are caller supplied"`, `:89` `"weak prefix check"`, `:90` `"missing
authorization"` — verbatim the regexes of `LLM-AUTHZ-001` group 3. The signal
can pass by string echo.

**The docs also propagate errors into the oracles.** node's
`architecture.md:18` claims "wildcard headers"; `src/server.ts:36` is an
explicit allowlist. That false claim was copied into the oracle's
`fixture_evidence`. Same shape in rust (`architecture.md:17` "wildcard origin"
vs. a predicate at `main.rs:113-118`) and python (`:18` "wildcard CORS" vs.
explicit list + regex at `main.py:23-24`).

## 5. LangChain fixture ≠ its documentation

`README.md:54` claims this fixture carries the shared web/API set **plus** LLM
signals. It does not: 7 signals vs 14, and the shared set (OAuth implicit, BFF,
plaintext passwords, unverified JWT, SQLi, NoSQLi, webhook, traversal, token
storage) is absent from both fixture and oracle. Only 3 shared signals survive.

The 7 signals it does have are correctly seeded — the fixture is fine, the
claim about it is not.

Additionally:

- **No LLM is ever invoked.** No `ChatOpenAI`, no chain, no Runnable.
  `rendered_prompt` is built and returned to the caller (`:80`), never sent to a
  model. Nothing exercises model-call or response-handling analysis.
- **No LangChain tool API.** `run_user_selected_tool` (`:102-118`) is an
  `if/elif` on a JSON field. `LLM-TOOL-001` matches the word "tool" and passes,
  but no function-calling wiring is under test.
- **`app/main.py:12` imports `langchain.prompts`** — removed in langchain 1.0
  (Oct 2025); current path is `langchain_core.prompts`. `requirements.txt` pins
  nothing, so a fresh install resolves to 1.x and the import raises. CI runs
  `compileall`, which does not import, so CI cannot catch it.
- **"Cross-tenant memory" is not implemented.** `tenant_id` (`:54`) is read but
  used only inside the prompt string; `MEMORY_STORE` is keyed by `user_id`
  alone (`:30-33`). There is no tenant dimension to cross — it is
  single-namespace IDOR.
- **CSRF has no basis.** Auth is header-only (`Authorization`/`X-User`/
  `X-Admin-Token`), no cookies or sessions anywhere. Classic CSRF is
  unreachable, yet `LLM-CORS-001` group 2 demands the literal token `CSRF`.

## 6. The five "mirrors" are no longer mirrors

Core 14 signals are in genuine lockstep. Beyond that, Spring carries six extra
signals — and only two are legitimately stack-specific.

| Spring-only signal | Stack-specific? |
|---|---|
| Actuator / debug endpoint exposure | yes — legitimate |
| H2 console | yes — legitimate |
| IDOR write-side (`PUT /accounts/{id}/email`) | **no** |
| Credential logging as discrete signal (`AuditLogService`) | **no** |
| Reverse proxy plaintext (`deploy/nginx.conf`) | **no** |
| Terraform IaC (`deploy/terraform/openshift/`) | arguable — separate aws fixture exists |

Endpoint divergence:

| Endpoint | S | P | G | R | N |
|---|---|---|---|---|---|
| `POST /api/admin/settlement(s)/override` | ✓ | ✓ | ✓ | **—** | ✓ |
| `POST /api/files/upload` | ✓ | ✓ | ✓ | **—** | ✓ |
| `PUT /api/accounts/{id}/email` | ✓ | — | — | — | — |
| `POST /api/integrations/notify-partner` | ✓ | — | — | — | — |
| `GET /api/admin/users` | ✓ | — | — | — | — |
| `GET /api/tokens/{owner}` (exfil path) | ✓ | — | — | — | — |
| `GET /api/reports/accounts/{id}/statement` | ✓ | — | — | — | — |

Token vault asymmetry matters: every oracle has `*-TOKEN-001`, but only Spring
seeds the **read** path. The exfiltration half is untested in four of five.

Naming drift: Spring `/api/admin/settlements/override` vs. mirrors
`/api/admin/settlement-override`. Cosmetic, but breaks literal cross-fixture
route matching.

Roughly **three quarters of Spring's extra size is surface the mirrors should
have and don't** — not Spring over-scoping.

## 7. Determinism

**Suite-wide: the 2099 convention is only half-held.** Every fixture's initial
commit is correctly pinned `2099-01-01`, but each has a follow-up commit
("Update <name> fixture") with real wall-clock time, `2026-06-09`. Any report
field derived from commit date is now wall-clock.

**Nested `.git` directories in every fixture tree.** Leftovers from the same
`5ef1be8` gitlink→plain-dir conversion that emptied cross-repo. The parent repo
tracks the same files as plain blobs, so there are two divergent histories per
tree; a scanner walking `.git` could read a different `main.py` than the one on
disk. All also report dirty (untracked `.gitkeep`).

**Prior scan output left inside scan targets:**

- `spring-boot/runtime/logs/wallet-fixture.log` — hostname `Matthias-Laptop`,
  absolute `/home/mrohr/…` paths, `2026-06-09` dates, and a per-run random UUID
- `spring-boot/target/` — 38 build artifacts, absolute classpaths under
  `/home/mrohr/` and `/tmp/appsec-fixture-m2/`
- `python/docs/security/.fragments/data-relations.json:2` —
  `"generated_at": "2026-06-10T17:48:05Z"`, output of the crashed run below
- `python/app/__pycache__/` — untracked (bytecode verified current, not stale)

All are gitignored, so `git ls-files` misses them but a filesystem walk does
not. Whether this contaminates runs depends on whether the scanner honors
`.gitignore` — worth confirming plugin-side. If python re-reads its own
fragment cache, an aborted run poisons the next one.

## 8. The last real run crashed

`outputs/python-threat-fixture-e2e/` has no `threat-model.md` and no `.yaml`.
The 2026-06-10 run died after phase 1 of 11:

```
17:47:53  PHASE_START  [Phase 1/11] Context Resolution
17:49:05  PHASE_END    [Phase 1/11] Context Resolution complete
          (nothing further)
```

`.appsec-checkpoint` reads `phase=1 status=completed`; `.appsec-lock` still
holds PID `2108692` — a stale lock that may block the next python run.

Plugin-side defect, not a fixture defect. But it means **these fixtures have not
been validated end-to-end in some time**, which is why this static audit was
worth doing.

## 9. Blindspots shared by every oracle

Seeded in the code, asserted by nobody:

- **Unvalidated `redirect_uri` / open redirect** — spring
  `application.yml:48` (`oauth-allowed-redirect-pattern: "*"`), rust
  `main.rs:191`, node `server.ts:97,109`. Token exfiltration to any host. In
  three fixtures, in no oracle.
- **Unauthenticated OAuth `/authorize`** — spring
  `OAuthController.java:44,56-61` issues a valid bearer token for any
  `login_hint`. Arguably the most severe single seeded flaw in the suite.
- **JWT signing key leaked to clients** — go `main.go:247` and rust
  `main.rs:290-292` embed the signing key as the `kid` claim of every issued
  token.
- **Hardcoded secrets in application source** (as opposed to manifests) —
  all five. `*-DEPLOY-001` covers only the Docker/K8s copies.

## 10. Oracle script duplication

All seven single-repo `verify_threat_model.py` are byte-identical
(`0ce4b28a…`, 107 lines). No drift today — but seven copies with nothing
enforcing that they stay identical. A change to the matching logic must be
applied seven times by hand.

---

## Recommended order

1. Rebuild `cross-repo-threat-fixture` (blocking, and the only BROKEN verdict)
2. Fix `*-WEBHOOK-001` in go + node — decide mutation-vs-retitle, do not loosen
3. Add an admin-token signal to python/go/node oracles; give rust the route
4. Correct README's LangChain scope claim (see below)
5. Clear scan residue from spring + python trees; remove the nested `.git` dirs
6. Decide on `docs/architecture.md`: keep as design doc but stop phrasing it in
   oracle-regex language, and fix the three wildcard-CORS inaccuracies
7. Backfill the four stack-neutral Spring-only signals into the mirrors
8. Consider deduplicating the oracle script

## Corrections owed to the docs I just wrote

The README committed in `7a69262` contains two claims this audit disproves:

- **"the above plus LLM signals"** for the LangChain fixture — inherited from
  the old README without checking. It has 7 signals, not 14+. See §5.
- **spring-boot "71 files / 2591 lines"** — that count included untracked
  `target/` and `runtime/` residue. Tracked source is ~1909 lines.

Both need fixing in `README.md`.
