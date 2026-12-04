# Source registry

**Snapshot date:** 2026-12-04. Repository refs below are local HEADs observed for HARNESS-00. A clean/dirty label describes the inherited working tree, not this investigation. Tests and live systems were not exercised.

## Repositories

| Repository | HEAD | Start-of-work state | Evidence read |
|---|---:|---|---|
| C:\Projects\mission | 7b49310 | main, about 152 existing dirty entries | AGENTS.md; README.md; PROJECT-INTELLIGENCE.md; MC10-WORKFLOW-CONTRACT.md; MC11-TEMPLATES-AND-LANGUAGE.md; docs/programmes/HARNESS-EVOLUTION-01 reports, contracts and inventories; workflow/API source |
| C:\Projects\stephanie | bf5d2cf2 | codex/ar06-loop-live-qualification, 5 modified files | README.md; sis/main.py; Worker service paths |
| C:\Projects\worker | b588d80 | main, clean | README.md; src/server, schema, executors, model runtime/usage packages |
| C:\Projects\work | 99f555f | main, clean | README.md; docs/NEXT_CONTRACT.md |
| C:\Projects\workbench | 9fe6386 | main, 1 modified file | AGENTS.md; docs/contract.md; briefing.md; workflow/knowledge source |
| C:\Projects\writer | bd6b6f0f1 | main, clean | README.md; docs/architecture/overview.md; Mission integration descriptions |
| C:\Projects\next | 4d971f5 | main, clean | next/export.py; tests/test_export_contract.py |
| C:\Projects\rein | 0d37eab | main, 1 untracked directory | README/docs and mission integration references; limited source inspection |
| C:\Projects\check | 1eadfdf | main, 8 dirty entries | README.md; src/check and integration references |
| C:\Projects\inspect | b880993 | main, clean | README and read-only capability report paths |
| C:\Projects\zeromodel | 282e921 | main, clean | README and artifact/verification paths |
| C:\Projects\alive | 3e78eb52 | main, clean | README.md; docs/ARCHITECTURE.md; docs/ALIVE-02-DESIGN.md |
| C:\Projects\cocoder | ee56056 | main, clean | Mission integration and MC10/MC11 contracts; README not deeply inspected |
| C:\Projects\praxis | cc79961 | main, clean | docs/research/PRAXIS-WORKER-INTEGRATION.md; Mission prior H0/H1/H5 results |
| C:\Projects\improve | 745d0ca | main, clean | repository/research paths discovered; limited source inspection |
| C:\books\harness | b27b6a5 | main, clean | README.md; AGENTS.md; content/planning structure |
| C:\books\pi | 2f67603 | main, clean | README.md; AGENTS.md |
| C:\book-projects\pi-agents | 5bc4e63 | main, clean | README.md and examples layout |

At investigation start, the captured Mission status summary reported 152 dirty entries. At completion, git status --porcelain --untracked-files=all reported 176 entries, including these 21 new package files. The earlier summary did not record its untracked-file expansion mode, so the counts are not strictly comparable; file-level status confirms this task added only the planning directory. Other inspected repository HEADs and dirty counts match the initial snapshot. Existing dirty files were not edited intentionally.

## HARNESS-02A-R1 context-reconciliation snapshot — 2026-12-04

This snapshot supersedes older revisions for current handoff purposes; the HARNESS-00/HARNESS-01 tables above remain historical records. Full current details and dirty-state preservation instructions are in `CURRENT-HANDOFF.md`.

| Repository / system | Revision / state | Evidence consulted |
|---|---|---|
| C:\Projects\mission | `main` `9070595`, 179 dirty entries before this documentation update | Git HEAD/status; API Harness source; docs 23–24; `D:\tools\mc.bat status` |
| C:\Projects\writer | `main` `47f6f647d`, 1 dirty entry: `config/web/projects.yaml` Harness registration | Git HEAD/status/diff; read-only Writer editing status for report `edit-20261204T005824203220Z-2fddb251c810` |
| C:\Projects\worker | `main` `b588d80`, clean | Git HEAD/status; Worker status and read-only route catalogue/availability from prior 02A preflight |
| C:\Projects\workbench | `main` `9fe6386`, 1 dirty entry: `workbench.cmd` | Git HEAD/status; read-only `GET /api/chapter-improve/config` (feature disabled because author pairing is disabled) |
| C:\Projects\check | `main` `306a42b`, clean | Git HEAD/status; commit identity verified |
| C:\books\harness | `main` `25f0a4e`, 20 untracked entries under `chats/` and `edition-2/` | Git HEAD/status; no files modified by context-reconciliation task |
| Production applications | Mission `8790` and five core services healthy | `D:\tools\mc.bat status` |
| Verification instance | Port `8791` has no listener | `Get-NetTCPConnection -LocalPort 8791 -State Listen` returned no rows |

Mission `9070595` is “CHECK-05: copy full repair detail and record copy verification” and is a descendant of `56a94e6`, “CHECK-05: complete Check operational integration in Mission Control.” Check `306a42b` is “CHECK-05: bounded config interface and operational integration support.” The exact Writer modification is the 26-line Harness project registry entry already described in doc 24; it was not an unexplained concurrent edit.

The book's Writer report remains `stale: false` for the registered original chapter directory. The report was generated at `b27b6a5`; commits after that revision include chat archives, and the 20 current untracked files are in the separate `edition-2/` tree. They are outside the Writer registry's `content/books/harness/*.md` source. Do not mix Edition 2 into the frozen baseline without an explicit decision.

## Local authoritative documents

- Mission Control project guidance: C:\Projects\mission\AGENTS.md.
- Prior harness research: C:\Projects\mission\docs\programmes\HARNESS-EVOLUTION-01\H0-H1-FINAL-REPORT.md; H0-ECOSYSTEM-CAPABILITY-INVENTORY.md; H0-CAPABILITY-OWNERSHIP-MATRIX.md; H1-EXTERNAL-IMPLEMENTATION-REVIEW.md; H2 architecture/contract records; H3/H4 evaluation reports; H6-FINAL-REPORT.md; H7-INTEGRATION-INPUTS.md.
- Worker integration: C:\Projects\mission\docs\MC10-WORKFLOW-CONTRACT.md; C:\Projects\praxis\docs\research\PRAXIS-WORKER-INTEGRATION.md.
- ALIVE event/lifecycle: C:\Projects\alive\docs\ARCHITECTURE.md; docs/ALIVE-02-DESIGN.md.
- Pi writing session and policy: C:\Projects\workbench\docs\contract.md; AGENTS.md.
- Harness book constraints: C:\books\harness\AGENTS.md and README.md.
- Pi Agents version pin: C:\books\pi\AGENTS.md and C:\book-projects\pi-agents\README.md.

## Primary external references

Checked 2026-12-04 through official repositories / arXiv abstract. Branch tip is not pinned to a downloaded commit; cite as a dated public-page observation.

1. Pi toolkit (MIT): https://github.com/earendil-works/pi
2. DeepSeek Harness (MIT): https://github.com/deepseek-ai/deepseek-harness
3. pi-harness by wangmiaozero (AGPL-3.0): https://github.com/wangmiaozero/pi-harness
4. *A Programming Paradigm for Spatiotemporal Composability*, arXiv:2608.25512 v1: https://arxiv.org/abs/2608.25512
5. Separate project pi-harness/pi-harness, not the Pi framework or wangmiaozero app: https://github.com/pi-harness/pi-harness

## Evidence limit

Public-page descriptions and license labels were checked; external source code was not cloned, built or audited line by line. Internal prior H1 analysis covers more projects and must be consulted before licensing or runtime decisions.

## HARNESS-02A-R1 resume source snapshot — 2026-12-04

This snapshot supersedes the earlier repository refs above for the current R1 handoff. Counts are read-only observations, not authorship claims.

| Repository | Branch / revision | Working tree | Evidence inspected |
|---|---|---:|---|
| `C:\Projects\mission` | `main` / `9c06a62` | 14 entries after this R1 update | Source preflight, typed Worker request, Writer request adapter, focused tests and updated R1 programme records |
| `C:\Projects\writer` | `main` / `4347ff10c` | clean | Writer registered chapter configuration; exact-source validation service, immutable receipt store and editorial-candidate POST/GET routes |
| `C:\Projects\workbench` | `main` / `d56221b` | clean | Chapter Improve API's pairing and PostgreSQL gates; prior read-only runtime config reports pairing disabled |
| `C:\Projects\worker` | `main` / `b588d80` | clean | Public `worker.work-request.v1` contract and existing route-governance instructions; no request made |
| `C:\books\harness` | `main` / `25f0a4e` | 53 untracked entries | Status only; untracked material preserved and excluded from the registered 30-chapter target |

No Writer or Workbench file, service, database, model route, manuscript or Git history was changed in this slice. No Worker request or inference occurred. Mission also added a tested but not yet wired resolver for active Work Envelopes with exact scope digests. The Mission suite `backend/tests/test_harness_book_purpose.py` passed 12 tests (0.23s); `compileall` and `git diff --check` completed without code/whitespace errors (Git emitted only line-ending normalization warnings).


## HARNESS-02A-R1 context-recovery snapshot — 2026-12-04

| Source | Latest observed state | Evidence / limits |
|---|---|---|
| Mission | `main` `9070595`; 241 entries from `git status --short --untracked-files=all` | 38 current status entries are in this Harness documentation package. The remainder includes existing Harness, REIN/AR and other work. Counts do not establish authorship; preserve all. |
| Writer | `main` `47f6f647d`; 1 dirty entry (`config/web/projects.yaml`) | Exact diff is the HARNESS project registration; read-only Writer status says baseline `stale: false` for its registered corpus. |
| Worker | `main` `b588d80`; clean | Read-only status/catalogue checks from prior 02A preflight. |
| Workbench | `main` `9fe6386`; 1 dirty entry (`workbench.cmd`) | Preserved; no edit by this stage. |
| Check | `main` `306a42b`; clean | Read-only Git status and revision check. |
| Harness book | `main` `25f0a4e`; 20 untracked files under `chats/` and `edition-2/` | Preserved; Writer's registered source covers original numbered chapter corpus only. |
| Runtime | Mission port 8790 and five core services healthy; port 8791 not listening | `D:\\tools\\mc.bat status` and listener check; no restart or deployment. |

The full R1 commission, book-purpose contract and CH02 finding bodies were not found in the accessible sources. See documents 25–30 and `CURRENT-HANDOFF.md`; implementation remains paused. No inference, manuscript passage disclosure, service restart, staging, commit or push occurred during this context-recovery documentation work.




## HARNESS-02A-R1 recovery and authorization event — 2026-12-04

Recovered documents 25–27 were verified against `SHA256SUMS.txt`. The archive itself was not found in Downloads during the check; extracted source documents were already present in this package. The recovery README identifies the original conversation provenance and the distinction between architectural review, proposed implementation commission and proposed book purpose.

The programme owner explicitly approved the recovered R1 implementation commission and separately confirmed the proposed book-purpose contract on 2026-12-04. See `31-HARNESS-02A-R1-SOURCE-RECOVERY.md` and `OWNER-DIRECTION.md`. This authorizes implementation within R1 only. It does not authorize inference, manuscript-passage disclosure, production restart, canonical manuscript changes, HARNESS-02B, commit or push.

## HARNESS-02A-R1 engineering and ecosystem-evidence snapshot — 2026-12-04

| Source | Evidence incorporated | Limits |
|---|---|---|
| Mission source | `backend/mission_control/harness_book_purpose.py`, `api/harness.py`, Harness UI and focused tests | Working-tree changes are not independently reviewed; no Worker inference or production deployment |
| Writer | Retained report `edit-20261204T005824203220Z-2fddb251c810`; source digests checked for 30 registered chapters | Mechanical findings are review prompts, not editorial defects; edition-2 remains excluded |
| Worker | Read-only catalogue, preflight and cached availability observations in document 33 | Current quota/admission unknown; no discovery or inference run; no reservation created |
| Workbench | Read-only `/api/chapter-improve/config` result recorded in document 33 | Pairing disabled; no restart, enablement or acceptance-boundary bypass |
| REIN-UI-03 | `docs/acceptance/REIN-UI-03/REPORT.md`, receipts and screenshots | Reported operational evidence; no new live verification; no pending-action dispatch |
| AR-06 | `docs/programmes/ARTIFACT-REVIEW/AR-06-ACCEPTANCE.md`, `docs/acceptance/AR-06-FINAL/REPORT.md` | Conversational gate NOT MET; workflow-control cause remains unconfirmed |

Changes in this snapshot include documents 32–34 and R1 implementation work described in `CURRENT-HANDOFF.md`. The short purpose suite passed 5/5 (0.18s), the frontend outcome suite passed 2/2 (0.78s), and Python compileall succeeded. The long browser HarnessPage test was intentionally deferred. No full suite, Worker inference, service restart or manuscript write occurred in this pass. All other dirty files/workstreams remain preserved.

## HARNESS-02A-R1 resumed implementation snapshot — 2026-12-04

| Repository / system | Current observed state | Handling |
|---|---|---|
| Mission | `main` `9070595`, 272 dirty entries; 45 entries in the Harness documentation package | Preserved; count includes this task's R1 updates and unrelated/concurrent REIN/AR/other docs and source work |
| Writer | `main` `47f6f647d`, 1 dirty entry (`config/web/projects.yaml`) | Preserved |
| Worker | `main` `b588d80`, clean | No changes |
| Workbench | `main` `9fe6386`, 1 dirty entry (`workbench.cmd`) | Preserved |
| Stephanie | `codex/ar06-loop-live-qualification` `bf5d2cf2`, 5 dirty entries | Git status only; not opened or modified in this resumed pass |
| Harness book | `main` `25f0a4e`, 53 untracked entries under `edition-2/` and `edition-2.zip` | Preserved; not registered as the target corpus |

Added the read-only `POST /api/harness/cultivation/preflight` contract and fixed-source verification helper. The focused purpose/source suite passed 8/8 (1.37s), the frontend submission-outcome suite passed 2/2 (0.78s), and Python compileall passed. No Worker request, inference, production restart, manuscript write, commit or push occurred. The route is not loaded into production; no deployment was performed. R1 remains in progress; see documents 35 and `CURRENT-HANDOFF.md`.
## HARNESS-02A-R1 source and request slice — 2026-12-04

This snapshot extends the earlier repository-status table above. The final focused backend suite in this pass is 10/10 (0.24s); Python compileall passed. See the latest `CURRENT-HANDOFF.md` and document 35 for exact behavior. The Worker payload builder and response validator remain local deterministic code and did not call Worker or retain candidates. Read-only Worker preflight reports quota unknown; no discovery or inference was performed.
