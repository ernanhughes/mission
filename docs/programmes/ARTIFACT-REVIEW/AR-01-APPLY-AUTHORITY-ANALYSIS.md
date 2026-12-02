# AR-01 Apply authority analysis

## Workbench

Workbench has a concrete local FastAPI boundary in `C:\Projects\workbench\src\workbench\app.py`; its `GET /api/conversations/{cid}/reader` is separate from mutating proposal routes such as `POST /api/conversations/{cid}/proposals/{pid}/accept` and `/undo`. It reads Writer's Readthrough paragraph spans where available, with a local-parser fallback. Proposal checks bind source revision and paragraph hashes, require a line-bounded plain-prose paragraph, and reject stale base, wrong target and out-of-scope replacements. `service.py::accept` rechecks the exact source snapshot and candidate-bound checks, freezes the proposal and calls the journaled transaction. Its receipt includes operation ID, commit and resulting file hash; duplicate accepts are idempotent. `gitops.py` commits the target file alone, while undo is a separate recorded operation and refuses ambiguous/edited targets.

Limitations: Workbench is loopback-only and has no user accounts; its lock is process-local, and a non-cooperating writer can race in the compare/replace interval. Reporting applied edits back to Writer was not wired in the inspected M4 docs. The endpoint is not yet a safe remote MC service contract.

## Improve

Improve's `src/improve/cli/apply.py` accepts an accepted-review ID via `improve apply run ... --yes`; no callable MC API was evidenced. `ApplyService` rechecks review authority and target-file hash, applies an exact-region replacement through `ManuscriptWriter`, preserves BOM/newlines, captures before/after snapshots and hashes, verifies and can roll back. It records into Improve's own store and does not create a Git commit. The surrounding domain is semantic impact/review/apply for Hugo knowledge-library changes. It is an independently implemented source-bound path, but evidence does not establish ordinary book-chapter editing as its intended authority.

## Recommendation

For a future single-paragraph prose edit in a book chapter, **Workbench is the candidate mutation authority** because its unit, Writer Readthrough integration, exact targeting, hash-bound accept, journal, commit and undo fit that workflow. This is a recommendation, not authorization or an MC integration design approval.

AR-02/AR-04 must first establish Workbench runtime configuration, identity mapping from MC artifact/revision to conversation/proposal, safe caller authentication, preserving explicit human approval, single-process/write race limits, and Writer reconciliation. Keep Improve authoritative for its accepted corpus changes unless its owner documents broader scope. Do not consolidate Workbench and Improve in this stage. Writer remains findings/evidence owner, not the canonical write path.

No canonical write was attempted. No Workbench/Improve API or CLI was invoked.
