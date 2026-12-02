# AR-04A-R1 — Writer validation boundary

**Result: unresolved; no validation was run against a pending proposal.**

Mission Control's Writer workspace is a read model over stored `writer_editing_book` integration records. The current `/api/writer/books` endpoint returned 35 Writer book summaries. Review Studio's selected Distillation report (`edit-20261127T204534922742Z-43659031edd8`) was stale against the live chapter and was not used as current evidence.

The inspected Mission Writer API exposes read/refresh and a registered-book audit operation. It does not expose an isolated-book registration endpoint. Writer's registry at `C:\Projects\writer\config\web\projects.yaml` contains the production Distillation project. No registry entry, audit, report, or Mission integration record was created or modified for an isolated copy in this qualification.

No non-mutating Writer operation was bound to a proposal ID and replacement digest. Deterministic Writer checks, model-assisted checks, stale-validation invalidation, and Workbench consumption of an exact validation result are therefore not proven here. AR-04B must define and implement the smallest reusable Writer-to-Workbench validation adapter after AR-04A gates are met; it must not create a second validation or apply engine.

## AR-04A-R2 addendum

Writer `quality verify` was run read-only against proposal `rs-90220e2783264259` and its exact replacement digest. Outcome: `passed_with_semantic_unknown`. Deterministic identity, scope and structural checks passed; finding-specific semantics remain unknown. The regression result is limited because no original Writer findings file existed and the current CLI supplies no revised finding comparison. Durable report: `data/ar04a-r2/writer-validation/validation-result.json`. This result does not authorize applying the proposal.
