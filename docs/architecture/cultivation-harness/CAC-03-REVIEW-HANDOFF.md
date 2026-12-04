# CAC-03 — Independent review handoff

**Date:** 2026-12-04
**Reviewer instruction:** verify the claims below against the files and tests; do not accept this report as evidence by itself.

## 1. Scope to review

- Canonical contract: `C:\Projects\cultivation\schemas\cultivation-app.v0.2.0.schema.json`
- Python SDK: `C:\Projects\cultivation\src\cultivation\` (9 modules)
- TypeScript SDK: `C:\Projects\cultivation\typescript\src\` (9 modules)
- Templates: `C:\Projects\cultivation\templates\` (6)
- Pilot manifests/adapters: REIN, Worker, Mission, Inspect, Check
- Programme docs under `C:\Projects\mission\docs\architecture\cultivation-harness\CAC-02-*`, `CAC-03-*`

## 2. Claims to verify independently

| Claim | How to check |
|---|---|
| Canonical contract is v0.2.0 and maps existing contracts | Read `CAC-02-CONTRACT-RECONCILIATION.md`; diff fields against Mission/Worker/ALIVE/Inspect/Check sources |
| Six manifests validate | Run the schema validation command in `CAC-03-CONFORMANCE-RESULTS.md` |
| Python SDK passes 14 tests | `python -m pytest tests -q` (14 dots, exit 0) |
| TypeScript SDK passes 11 tests | `bun test` (11 pass) |
| Both SDKs pass 15 conformance cases | Run `selftest` in each SDK / adapter |
| REIN/Worker adapters reuse the SDK | Read the two adapters; compare to `CAC-02-CONSOLIDATION.md` |
| Inspect adapter is read-only | Read `inspect/cac_adapter.py`; it reads `output/*.json` only |
| Check adapter does not touch the ledger | Read `check/cac_adapter.py`; only `check capabilities --json` is invoked |
| No existing source was modified | `git status` in each repo; compare against the recorded dirty states |
| No inference/restart/commit/push | Check command history / git logs; no such action was issued |

## 3. Specific risks to probe

1. **Readiness derivation** — does `unsupported`/`unknown` ever surface as healthy? Test: set all dimensions unsupported, expect `unknown`.
2. **Side-effect enforcement** — can a capability with `side_effects != none` avoid approval? Expect constructor rejection.
3. **Governed invocation** — can `invoke` run a write capability without authorization? Expect `CAC_DENIED_INVOCATION`.
4. **Evidence provenance** — does `live-demo` without time/revision pass? Expect flag.
5. **Stale health** — does an expired `expires_at` still report the declared status? Expect downgrade to `unknown`.
6. **v0.1.0 compatibility** — does an old manifest load? Expect normalization, not rejection.
7. **Check live probe** — confirm it is `check capabilities --json` only (no DB/model) and that it does not mutate anything.
8. **Inspect shadowing** — confirm the adapter's `sys.path` sanitization is sufficient and does not break normal imports.

## 4. Known limitations (not defects to rediscover)

- No live Mission CAC surface; design only.
- All pilot readiness is `unknown` (truthful; no live observation).
- Only Check's capability probe is live.
- The evaluation is deterministic substring retrieval, not a model benchmark.
- The new `cultivation` repo is uncommitted and not `git init`-ed.
- The TypeScript SDK is imported relatively from the Worker adapter; no package publish.

## 5. Acceptance checklist

- [ ] Supported contract versions are exactly `0.1.0` (compat) and `0.2.0` (canonical).
- [ ] `unsupported` and `unknown` never produce `healthy`.
- [ ] Governed invocation fails closed without authorization.
- [ ] Side effects require approval at construction and schema level.
- [ ] `live-demo` evidence requires time + revision.
- [ ] Stale observations downgrade to `unknown`.
- [ ] All five pilot manifests + static template validate.
- [ ] Python 14 and TypeScript 11 SDK tests pass; 15 conformance cases pass in both.
- [ ] REIN and Worker adapters are materially smaller and use the SDK.
- [ ] Inspect and Check adapters are read-only and preserve native ownership.
- [ ] No pre-existing dirty file was modified.
- [ ] No commit, push, restart, inference, migration or production write occurred.

## 6. Reproduction

See `CAC-03-CONFORMANCE-RESULTS.md` §5 for exact commands. A reviewer should run them from a clean shell and report any deviation before accepting.
