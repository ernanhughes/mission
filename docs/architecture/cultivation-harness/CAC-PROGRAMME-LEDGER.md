# CAC programme ledger

**Date:** 2026-12-04
**Purpose:** Reconcile the proposed CAC-00…CAC-09 programme identifiers with the existing commission numbering. This ledger is **additive**; it does not replace `COMMISSION-REGISTER.md` or any HARNESS record. `COMMISSION-REGISTER.md` is currently dirty with concurrent HARNESS-02B work and was not modified.

## Programme phases

| ID | Objective | Status | Evidence | Authority boundary |
|---|---|---|---|---|
| CAC-00 | Read-only inventory of `C:\Projects`; reconcile the contract with Mission/Worker/ALIVE/Inspect/Check | **Complete; accepted as development evidence** | `CAC-00-INVENTORY.md/.json`, `CAC-00-GAP-MATRIX.md`, `CAC-00-CONTRACT-RECONCILIATION.md` | Read-only; no source modified |
| CAC-01 | Three application pilots (REIN, Worker, Mission) + negative tests + offline catalogue | **Complete; development accepted** | `CAC-01-*` reports, pilot manifests/adapters | No live execution; no production integration |
| CAC-02 | Shared SDK and contract consolidation | **Complete (this commission)** | `cultivation/` repo, `CAC-02-*` docs | Library only; no service/port/bus |
| CAC-03 | Inspect and Check integration (second pilot batch) | **Complete (this commission)** | `CAC-03-INSPECT-CHECK-ADOPTION.md`; manifests/adapters | Read-only; no repairs/models |
| CAC-04 | Mission Control application registry projection | **Design only** | `CAC-03-MISSION-INTEGRATION-DESIGN.md` | No Mission source modified; needs authorization |
| CAC-05 | Ecosystem-wide adoption in batches | **Planned** | `CAC-03-MIGRATION-MATRIX.md` (48 rows) | Batches 3–4 not executed |
| CAC-06 | Governed capability invocation | **Not authorized** | — | Separate owner decision; Level 4 |
| CAC-07 | Application quality and evaluation | **Not authorized** | Evaluation spec only (`CAC-03-EVALUATION.md`) | No paid inference; Level 4–5 |
| CAC-08 | Cultivation and continuous improvement | **Not authorized** | — | Level 5; separate programme |
| CAC-09 | New application templates and generators | **Templates delivered; generators future** | `cultivation/templates/` (6) | Templates are examples, not published packages |

## Mapping to existing records

- CAC-00/01 were executed under the owner-supplied `03-rollout-commission.md` and `PROMPT-FOR-LOCAL-AGENT.md`; no prior CAC identifier existed in the HARNESS register.
- CAC-02/03 were executed under the owner-supplied review/commission in the current conversation. The HARNESS-02A-R1 closure (document 47) and HARNESS-02B gate are **unchanged** and **not affected**.
- The proposed CAC-04…CAC-09 identifiers are programme placeholders, not authorizations.

## Current canonical state

| Item | Value |
|---|---|
| Canonical contract | CAC v0.2.0 |
| Superseded | v0.1.0 (historical only; loader-compatible) |
| SDKs | Python (`cultivation`), TypeScript/Bun (`@cultivation/cac`) |
| Manifests | rein, worker, mission, inspect, check (all v0.2.0) + static template |
| Conformance | 15 cases, Python + TypeScript; 14/11 SDK tests pass |
| Evaluation | Deterministic; 0.568 → 0.901 mean recall; larger representation |
| Migration | 48 projects; batches 0–4; batches 1–2 delivered |
| Live observations | Only Check `capabilities --json` probe |
| Mission integration | Design only |

## Next owner decision

The reviewable pilot is complete. The next decisions, in order, are:

1. **Accept or conditionally accept** the CAC-02/03 evidence.
2. **Authorize CAC-04** (read-only Mission catalogue projection) — prefer a clean tree or an isolated worktree because HARNESS-02B documentation work is concurrent.
3. **Authorize CAC-05 batch 3** (Writer, Workbench, ALIVE, Next, Reader, Sidecar, Praxis) — one batch at a time.
4. **Keep CAC-06+ gated** — no governed invocation, quality scoring or cultivation until separately approved.
5. **Supply the original CAC v0.1 ZIP** if it exists, so the reconciliation can include it.

## Preservation record

- Mission: pre-existing R1 docs plus concurrent HARNESS-02B work preserved; only new CAC files added. Concurrent backend modifications (`harness_book_purpose.py`, `harness_cultivation.py`, two tests) and new `49-HARNESS-02B-OWNER-AUTHORIZATION.md` appeared during this session and were not touched.
- REIN: `scripts/readonly_refresh.py` untracked file preserved.
- Inspect: `docs/consumer-map-contract.md` and `scripts/build_consumer_map.py` untracked files preserved.
- No commit, push, restart, inference, migration or production write.
