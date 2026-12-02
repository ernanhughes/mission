# AR-02 apply authority investigation

## Decision: no mutation owner is wired into Review Studio

AR-02 implements reading and selection only. No proposal, approval or apply request is issued, and the Review Studio UI does not expose a mutation action.

## Existing boundaries inspected

- **Writer** owns analysis reports, findings and read-through paragraph evidence. It is not the canonical chapter mutation authority for this stage.
- **Workbench** is the strongest candidate for a future single-paragraph prose proposal/apply boundary. Its local conversation reader is distinct from mutating proposal routes. Proposal validation binds document revision and paragraph identity; acceptance rechecks the exact source snapshot, journals the operation, commits the target file alone, and records receipt/hash data. Undo is separately recorded and refuses ambiguous or edited targets.
- **Improve** has an exact source-bound apply path for its own accepted-review corpus, preserving BOM/newlines and before/after hashes. Evidence does not establish ordinary book-chapter editing as its intended authority.
- **ALIVE** owns the chapter source/read-through surface used by Review Studio. The selected Distillation artifact is pinned and read-only.

## Future governed path

Preserve separate stages: **read → select → propose → validate → approve → apply → verify**. A future integration must identify the exact Workbench conversation/proposal from the Mission Control document ID and owner revision; establish caller authentication; retain explicit human approval; reject stale or ambiguous source; address Workbench's process-local lock and non-cooperating writer race; preserve idempotency, journal/undo and read-back; and reconcile Writer after a real mutation. No browser selection alone can authorize that path.

## Current limitations

Workbench's read/proposal routes are loopback-only and have no user account authentication. Its process-local lock does not prevent an external writer racing the compare/replace interval. Writer reconciliation after apply and a stable remote MC caller contract remain unresolved. These are AR-04 gates, not AR-02 work.

**No apply route, Workbench proposal or Improve apply command was called. No canonical manuscript changed.**
