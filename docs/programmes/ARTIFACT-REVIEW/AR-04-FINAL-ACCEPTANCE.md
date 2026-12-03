# AR-04-FINAL — Acceptance decision

## 2026-12-02 operational requalification update

**Isolated live workflow: PASS. Canonical editing authority: NOT QUALIFIED.** At the owner's explicit direction, Writer's candidate-receipt migration was applied to the exact runtime database `writer`, version 0 → 2. Live Writer validation produced immutable receipt `wcv_149c38d50fc84a24a7434d5119721e59`; exact approval, isolated apply, ALIVE read-back, duplicate apply, undo and duplicate undo all completed. The isolated file returned to SHA-256 `0652cd1f1fbf3eda0108b4720c96c43e5b5699a179bfeaa42c29c7e98eb0f539`; the canonical file remained at that same digest throughout.

Approval was explicitly scoped to `ar04a-r2-isolated-distillation` and recorded principal `qualification_test_principal` with `human_verified=false`. This demonstrates the isolated qualification mechanism, not authenticated owner authority for canonical books. Mission's state-proxy fix and ALIVE refresh/read-back bridge are now live. See `AR-05-LIVE-EVIDENCE.md` for receipts, operation identities, event IDs and remaining reliability limits.

**Verdict: CONDITIONAL ACCEPTANCE of the implementation and the isolated live application workflow. Canonical editing remains NOT QUALIFIED.**

| Gate | Decision | Evidence / limit |
|---|---|---|
| A. Existing live proposal workflow | Pass for isolated workflow | Live proposal was recovered, validated, approved, applied, read back and undone through Mission/Workbench/Writer. |
| B. Proposal restart durability | Pass for Mission state | Mission restarted while pending and recovered the same conversation/proposal. Workbench restart while applied remains untested. |
| C. Immutability and idempotency | Pass live | Duplicate apply and duplicate undo returned existing results without a second file write. |
| D. Isolated operator authority | Pass for qualification only | Exact approval is scoped to the isolated root; principal is explicitly not human-verified. |
| E. Exact approval binding | Pass live | Approval binds source, original, replacement, project, chapter, Writer receipt, expiry and proposal. |
| F. Writer validation semantics | Pass for deterministic gate | Immutable receipt and candidate delta gate passed; semantic benefit remains editorial judgment. |
| G. Writer-to-Workbench contract | Pass live | Receipt re-resolved and digest/identity checked before approval and apply. |
| H. Asynchronous response isolation | Pass | Existing focused frontend cases pass. |
| I. Protected-content enforcement | Partial | Proposal checks passed; the default Mission `aitest` wrapper selected zero tests, while the focused direct pytest file passed. |
| J. Draft/navigation reliability | Partial | Durable proposal status rehydrates; browser drafts remain session-scoped. |
| K. Export compatibility | Not verified | No retained browser download/parser run in this completion slice. |
| L. Independent engineering review | Conditional | Prior review findings remain; no new Worker review was run for AR-05 because route health and cost estimates were unknown. See `AR-04-FINAL-INDEPENDENT-REVIEW.md`. |
| M. Source mutation protection | Pass live | Isolated apply/undo verified; canonical hash remained unchanged. |
| N. Durable evidence | Pass for API and transaction evidence | Writer receipt, approval record, operation/undo commits, source digests and ALIVE events are retained; no screenshot was captured. |

## Exit condition

The named isolated live cycle is complete. Remaining AR-04 conditions are authenticated human operator authority for canonical books, a compatible managed Workbench route for ordinary startup, and closure of prior independent-review findings. No canonical application or publication was performed.
