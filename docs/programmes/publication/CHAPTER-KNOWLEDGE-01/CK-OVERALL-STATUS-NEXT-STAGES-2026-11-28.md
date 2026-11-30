# Chapter Knowledge — Overall Status and Next Stages

**Snapshot:** 2026-11-30, Europe/London
**Purpose:** Handoff for the manager AI to resume the programme without
repeating accepted discovery or treating unverified work as complete.

## Executive status

The programme has eight earlier stages accepted within their recorded limits.
R4Q-09 is implemented in part but **not accepted**. Mission → Workbench
navigation, full-revision paragraph identity, history display and a live
Workbench health check are demonstrated. This continuation restored owner
resolution of the retained Capsule exact-edit response using an exact legacy
digest verifier, added Writer support for Workbench's current editorial-link/2
receipt, and corrected Mission's misleading stale-health label.

The remaining R4Q-09 gates are material: persist desktop and narrow screenshots;
qualify assessment staleness and rerun on a disposable chapter registered in
both Mission and Writer; and connect an executable exact-edit Capsule prompt
handoff. Fixture B is not registered in either project catalogue, and the
registered Distillation source is authoritative, so it was not edited. The
Mission workflow still says `DESIGN_ONLY`; semantic review remains blocked and
independence unverified. No inference or Apply occurred. **Do not start R4Q-10.**

See the R4Q-09C continuation in
`C:\Projects\workbench-r4q09\docs\reviews\CK-05C-WB-R4Q-09-RESULTS.md`.
The Capsule compatibility code is isolated in
`C:\Projects\capsule-r4q09`; the original Capsule checkout remains clean.

## Current database evidence

### Writer

- The owner supplied `F:\backups\writer_backup_20261128_125215.sql`, reported
  successful completion of `pg_dump -F c`, and then ran `pg_restore` against
  `writer_test`.
- The backup file was present at the reported path during this review and was
  **3,663,574,240 bytes**. Its `.sql` suffix does not change its custom format;
  `pg_restore`, not `psql`, is the correct restore tool.
- The restore process was subsequently observed no longer running, but its
  exit code could not be recovered. The report therefore does not claim an
  observed successful process exit.
- `WRITER_TEST_DSN` is configured at Windows Machine scope. A fresh identity
  check connected as role `writer` to `writer_test` on PostgreSQL 16.8; the
  credential-bearing DSN was not displayed. The process shell did not inherit
  the variable automatically, so qualification commands explicitly imported
  the Machine-scope value into their child process.
- Source and test database inventories matched at 738 user relations. Nine
  representative row counts matched exactly: `book_sentences` 947,110;
  `book_section_versions` 21,123; `book_chapter_versions` 6,135;
  `book_chapters` 430; `book_import_ledger` 3,793; `evidence_items` 774;
  `evidence_records` 8; `evidence_claims` 1; `sources` 41. Full-row digests
  matched for all eight original `evidence_records` and the one original
  `evidence_claims` row. The known orphan claim remains present and unchanged.
- The archive contained 9,758 TOC entries and 738 `TABLE DATA` entries,
  including both Evidence tables. The test DB was 15 GB; the live source was
  17.868 GB at inspection time. Size differs, so qualification relies on the
  inventory and representative logical checks above, not byte-size equality.
- Earlier read-only inventory of operational `writer` found PostgreSQL 16.8,
  732 public tables, 8 `evidence_records`, 1 `evidence_claims`, and no
  `evidence_schema_migrations` table. `source_path_hash` and `provenance_json`
  were absent. One orphan claim remained unrepaired. These are historical
  source observations, not yet post-restore parity checks.
- Do not apply the Evidence migration to operational `writer`. Migration
  testing belongs on `writer_test`, with the database identity guard enabled.

### Other isolated databases

The following direct PostgreSQL template copies were created and identity plus
base-table counts were checked:

| Source | Test copy | Base tables (source/copy) |
|---|---|---:|
| `ai` | `ai_test` | 83 / 83 |
| `alive` | `alive_test` | 47 / 47 |
| `capsule` | `capsule_ck05c_test_20261128` | 6 / 6 |

User-scope `AI_TEST_DSN` and `ALIVE_TEST_DSN` point to the corresponding copies
and both connected successfully. Existing `capsule_test` was left untouched.
No Workbench database copy was needed for the focused Workbench tests run so
far.

## Accepted work and evidence

- **CK-02:** the deterministic Chapter 03 component matrix was accepted with
  limits. MRI remains unknown/blocked; unsupported joins remain unqualified.
- **CK-03 / CK-03Q:** the Chapter Editor was implemented and bounded
  operationally demonstrated. The live page showed source and metadata
  identities and validation state. It does not establish a complete
  response-to-Evidence workflow.
- **CK-04:** Capsule package-bound response retention and deterministic
  assessment were implemented and qualified with limits. A genuine external
  response, source verification, Workbench proposal, and author acceptance
  remain outstanding.
- **CK-05A:** qualified within the stated owner-backed Capsule research
  projection scope.
- **CK-05B:** additive Evidence provenance migration and controlled Writer
  intake were qualified in isolated PostgreSQL. Existing Evidence rows were
  preserved and new records remained unverified/pending/raw. This does not
  authorize an operational migration.
- **Writer startup identity guard:** implemented in Writer branch
  `codex/ck05c-startup-guard`; focused tests passed (16). An independent
  read-only reviewer accepted the code scope after fixes. The live `:8012`
  process was not restarted with the guard.
- **Workbench focused checks:** existing focused suites passed (23), but they
  establish builder/check compatibility only, not source authority or an
  applied proposal.
- **CK-05C-WB-R3 candidate receipt implementation (2026-11-29):** Writer now
  issues immutable source-bound candidate-validation receipts; Workbench
  re-resolves Capsule and the Writer receipt at its existing Apply boundary.
  Focused Writer direct tests passed 13/13, Workbench AITEST tests passed
  13/13. The migration was applied/replayed on `writer_test` only, and its
  PostgreSQL trigger blocked UPDATE/DELETE in rolled-back fixtures. The
  Workbench adjacent proposal/apply run timed out after 37 passes; fast suite
  timed out after 15 passes. Independent review and full verification remain
  pending; see the CK-05C-WB-R3 convergence report and Workbench results.

The Mission worktree is dirty with prior publication/Chapter Editor changes;
the Writer and Workbench changes are on their named `codex/` branches. Preserve
all existing changes. No commit or push was performed in this work.

## What still blocks the practical workflow

1. **Controlled Writer application integration:** the guarded service runs at
   `http://127.0.0.1:8013` against `writer_test`, with bus workers disabled.
   Its health endpoint is HTTP 200/degraded because the local artifact report
   is absent; desk runtime and project catalog report `ok`. It has not been
   connected to Mission UI or used for Evidence intake. Stop the qualification
   service after its controlled integration window.
2. **CK-05AB-UI:** Mission/Stephanie does not yet provide a demonstrated way to
   select a retained Capsule response and submit it to Writer Evidence intake.
   The Chapter Editor render alone is not end-to-end acceptance.
3. **Worker provenance:** Workbench cannot independently resolve the exact
   retained Worker transformation and provenance chain. Do not fabricate
   dispatch receipts or use caller-supplied markers as Worker authority.
4. **Capsule edit projection:** `chapter.improve_readability` exists, but the
   registered response projection inspected so far is a research dossier,
   not a source-bound current-text/replacement transformation. Do not turn a
   research response into an editorial edit.
5. **Workbench governance and semantic review:** the structural receipt and
   Capsule re-resolution are implemented, but no independently reviewed
   semantic assessment, candidate-specific Apply/Undo, valid-candidate browser
   inspection or affected-chapter reassessment has been qualified. Writer
   app-wide startup and PostgreSQL committed-session receipt round-trip also
   remain unqualified. Worker and non-Capsule origins remain unresolved.
6. **CK-06:** no practical author-accepted Distillation improvement has been
   demonstrated through the complete workflow.

## Recommended next stages

### Stage 1 — Restored `writer_test` qualification (completed with limits)

The restore process is no longer active, though its exit code is unavailable.
The archive is readable and the target passed the database identity,
relation-inventory, representative row-count and original Evidence digest
checks documented above. Treat this as qualified for the scoped migration and
integration checks, with the missing restore exit code recorded as a limit.
Do not run tests or migrations against `writer`.

### Stage 2 — Evidence migration on the clone (completed for scoped gate)

The migration dry-run identified the expected ORM/schema gap. Versioned
migrations v1 and v2 were applied to `writer_test` only; replay was idempotent.
Existing Evidence/claim content and the orphan claim were preserved, and no
historical provenance was fabricated. The focused PostgreSQL gate passed after
v2. The current completion record includes exact columns, indexes, test data,
and short-suite results. The operational database remains untouched.

### Stage 2b — Guarded Writer service smoke (partial)

The qualification service is running at `http://127.0.0.1:8013`. Startup
logged that qualification mode disabled bus workers. `/desk/health` returned
HTTP 200 with degraded overall status because the local artifact report is
missing; the desk runtime and project catalog were `ok`. The service has not
been connected to Mission or used to submit Evidence.

After adding the already-declared `bleach` dependency to Writer's local
`.venv`, focused web startup/lifespan and Capsule adapter checks passed:
**11 passed in 6.61 s** with the long app-import case excluded. That case
exceeded the repository's ~2 s per-test threshold and is marked
`@pytest.mark.long`; it is deliberately deferred from routine runs. Native
pytest also reported warnings for disabled AITest settings and an AnyIO
deprecation.

The first independent review found a high-severity direct runtime URL override
bypass and several migration shape-validation gaps. The follow-up reviewer
confirmed those requested safeguards in the then-current supplied code with
no blockers; a final delta-review attempt was interrupted by an OpenCode
`ECONNRESET` after a small compatibility adjustment to construct legacy
`Memory` internally from the already-verified test config. That adjusted
runtime was exercised: startup succeeded, bus workers were disabled, and the
health endpoint returned HTTP 200. This final small delta has focused test and
live smoke evidence, but did not receive an additional independent review.

The short core suites were rerun after the guard and migration fixes:
`test_writer_core_config.py` plus `test_evidence_provenance_migration.py`,
**36 passed in 0.87 s**. The explicit test-only migration dry-run reported
`writer_test`, ledger version 2, no missing columns/indexes, and no changes to
apply. The PostgreSQL integration gate passed again, **1 passed in 1.11 s**;
it adds only uniquely named, unverified/pending/raw synthetic records and does
not delete or overwrite the restored historical rows.

An adjacent broad runtime-boundary suite was also attempted: **4 passed, 5
failed in 16.72 s**. The exact five failing tests were rerun, individually
selected, in a detached baseline worktree at the pre-change Writer HEAD; all
five also failed there. The pre-change source therefore already reproduces
their failed status, and the failures are inherited/environmental rather than
caused by the qualification guard. The observed failures involve 404 CLI
imports, missing expected runtime domains, an unavailable import dependency,
the absent top-level `book` CLI group, and a Typer `OptionInfo` being treated
as a format mode. The import error differed between worktrees (`bpy` versus a
Writer module import), so its exact environmental cause remains unresolved.
No CLI surface was changed to mask these existing failures. The full runtime
suite is not being repeated under the short-test policy. Native pytest
warnings remain as above.

### Stage 3 — Close the missing provenance contracts

Coordinate owner-backed interfaces for (a) exact Worker transformation
retrieval and chain verification, and (b) Capsule's source-bound edit response
projection carrying exact source identity and replacement identity. Keep
these contracts separate from model quality and from Mission UI presentation.
Update Workbench to resolve and validate those owner records itself rather
than accepting synthetic caller markers.

### Stage 4 — Demonstrate one governed Chapter 03 improvement

Implement retained-response selection and Evidence intake in the user-facing
Mission/Stephanie flow. On a controlled test source, create one real
source-bound candidate; independently review its semantic and evidence
quality; create a Workbench proposal; verify revision/digest checks; exercise
Apply and Undo with before/after evidence; reassess Chapter 03; then obtain
author acceptance. No model inference or external service call should happen
without the already required separate authorization and eligible route.

### Stage 5 — Expand only after CK-06 passes

After the single-chapter journey is repeatable, apply the accepted workflow to
the other representative chapters, then proceed to the seven priority books
(CK-07), and only then wider portfolio reuse (CK-08). Keep per-source
authority and acceptance evidence.

## Operating constraints for the next agent

- Keep operational `writer` untouched. `writer_test` is qualified with the
  documented limitation that the original restore process exit code was not
  captured; do not restore or migrate again without a newly demonstrated
  integration defect.
- Do not terminate database sessions or stop services without the owner's
  explicit direction. Do not start a competing restore.
- Do not repair the orphan claim, modify manuscripts/metadata, promote raw
  Evidence, submit externally, or call models as part of deterministic
  qualification.
- Preserve all dirty working trees; do not reset, commit, merge, or push unless
  separately requested.
- Run focused tests for changed code and immediate neighbours. Do not run
  long suites in routine loops; record deliberate deferrals.
- Keep accepted decisions and existing evidence. Do not restart architectural
  discovery or re-litigate accepted CK-02/03/04 work.

## Copy-ready manager AI instruction

> Continue CK-05C from the latest “practical workflow evidence” addendum. Do not restore `writer_test` or repeat accepted migrations. The controlled Mission → Stephanie → Capsule test copy → Writer Evidence intake is demonstrated for a synthetic response, and Capsule exact-edit projection is demonstrated for a retained synthetic edit. Next, pursue the narrow Worker owner-backed read-only transformation resolver only if it can be done without manufacturing records; no genuine eligible transformation was found. Respect the Workbench repository’s independent-review gate before extending its unreviewed proposal bridge. Then qualify Capsule-origin Workbench integration, Writer validation, independent semantic review, and disposable Apply/Undo. Keep qualification writes confined to `writer_test`, the Capsule test copy and disposable inputs. Do not touch operational databases or real manuscripts, invoke inference, submit externally, promote Evidence, activate production FABRIC, or commit/push. CK-05 overall remains blocked until the governed candidate journey is independently qualified.

## 2026-11-28 continuation — CK-05C-WB-R1 remediation

The owner explicitly authorized correcting the rejected Workbench bridge findings within CK-05C-WB-R1 and obtaining a new independent review. This does not waive Workbench's gate or authorize CK-06. Implementation now adds owner-resolved Capsule exact-edit admission into Workbench's existing ordinary single-paragraph proposal lifecycle and refuses the former caller-asserted Worker bridge. Candidate admission binds the active conversation, pinned tray chapter, canonical chapter, exact source and replacement identities, and one editable paragraph. It remains application-ineligible until Writer validation, independent semantic review and author approval exist. Stephanie provides an explicit loopback handoff.

**Operational evidence remains incomplete:** the live prompt-preparation attempt on the existing Stephanie qualification host failed before producing a retained prompt package (`prepared run has no retained prompt for its configured handoff stage`). At that point no valid retained candidate had been admitted; a disposable Workbench browser showed an owner-resolution refusal for a dummy nonexistent response only. A later isolated positive admission is recorded below. The 400 px UI check showed top navigation clipping. The fast Workbench suite hit the 30-second AITEST timeout after 18 selected tests passed; this is not a complete green suite. Focused Workbench (19), Capsule (22), Stephanie (15), and existing transaction fixture (2) tests passed; after the independent review's immutability correction, the Workbench focused set passed 20 tests in 2.87 seconds (receipt `exe_92008abdec04498e`). These deterministic tests do not establish semantic correctness or candidate-specific application.

Independent gpt-6-luna code review **ACCEPTED WITH LIMITATIONS** the fail-closed Capsule pending-candidate path, but rejected governed Apply and milestone/operational acceptance. It dispositioned F1 closed in Capsule code; F2 and F4 partial; F3 closed for Capsule code subject to operational qualification; and F5 closed in code but operationally unqualified. A High finding exposed that `accept(pid, replacement=...)` could bypass candidate immutability if a future gate made the candidate eligible. That override is now refused and a regression test covers the eligible-gate case. Independent delta review closed that finding. The full review and delta are at `C:/Projects/workbench/docs/reviews/CK-05C-WB-R1-INDEPENDENT-REVIEW.md`; keep CK-05C-WB-R1 milestone and operational acceptance open in `CK-05C-WB-REVIEW-CLOSURE.md`.

| CK-05C-WB-R1 gate | Current evidence / verdict |
|---|---|
| Initial findings F1–F5 | Remediation implemented in part; independent gpt-6-luna re-review pending |
| Capsule-origin admission | POSITIVE owner-resolved admission demonstrated for one retained synthetic response in a disposable source copy; application remains blocked |
| Worker-origin admission | Refused; resolver NOT IMPLEMENTED; genuine historical provenance NOT QUALIFIED |
| Writer validation | NOT_RUN |
| Independent semantic review | NOT_RUN |
| Actual candidate inspection | Workbench API proposal record inspected; valid-candidate browser display NOT DEMONSTRATED |
| Candidate-specific Apply/Undo | NOT_RUN (separate existing fixture transaction tests only) |
| CK-05 overall / CK-06 | BLOCKED / NOT STARTED |

Full commands, test timing/receipts, repository scopes, operational failure, UI findings and remaining boundaries are recorded in `C:/Projects/workbench/docs/reviews/CK-05C-WB-R1-RESULTS.md`. The exact independent dispositions must be recorded in `C:/Projects/workbench/docs/reviews/CK-05C-WB-REVIEW-CLOSURE.md`. Do not treat implementation-agent dispositions as review acceptance. No actual manuscript, operational database or inference service was used; no commit, merge, or push occurred. A possible partial test-database process-run record from the failed prompt-preparation attempt was not independently inspected and must not be claimed absent.


## 2026-11-28 continuation — CK-05C Workbench bridge review gate

The requested independent read-only review of the existing Workbench proposal bridge is complete. Reviewer: independent Codex review agent using `gpt-6-luna`; reviewed branch `codex/ck05c-governed-origins`, HEAD `a0cdc255083458614dc6d5947e160befc4ca6376`. Full findings are recorded in Workbench `docs/reviews/CK-05C-WB-INITIAL-BRIDGE-REVIEW.md`.

**Verdict: REJECT for connection to the governed Apply path.** The bridge's package line span (`lines:start-end`) is incompatible with Workbench's pinned, editable, single-paragraph proposal contract, and its source freshness helper is not on the ordinary Apply path. Its Worker verification and dispatch evidence are caller-supplied JSON rather than owner-resolved records; arbitrary chapter/origin IDs are accepted, and it hardcodes a Worker origin. It has no conversation/tray integration or author decision path. The single-paragraph Proposal pipeline, exact-byte journaled Apply, and conflict-aware Undo are reusable only after a candidate is rebound to those contracts.

No Workbench source changes or candidate insertions were made after the review. This follows the CK-05C-WB stop condition and Workbench `AGENTS.md` milestone gate. The affected milestone cannot proceed until the material findings are corrected within scope and independently re-reviewed; a final implementation review will still be needed afterward. Therefore Capsule-origin candidate inspection, Writer candidate validation, independent semantic review, and disposable Apply/Undo remain NOT DEMONSTRATED. The separate Worker resolver remains outstanding. CK-05AB-UI and synthetic Capsule exact-edit projection stay accepted within their documented limits; CK-05 overall remains BLOCKED.

No tests were run in this continuation because implementation was stopped at the review gate. No database, Capsule history, manuscript, Worker runtime, or Workbench application state was changed.

## Latest handoff — CK-05C-WB-R1 is in progress

The R1 remediation addendum above supersedes that earlier continuation's statement that no implementation changes followed the rejection. The initial independent review and delta review are complete. Current source/evidence are in Workbench `CK-05C-WB-R1-RESULTS.md` and `CK-05C-WB-R1-INDEPENDENT-REVIEW.md`; the gate is tracked in `CK-05C-WB-REVIEW-CLOSURE.md`. The limited code review accepted the blocked Capsule pending-proposal path with limitations; it did not accept the milestone or operational workflow. Do not start CK-06. The live Capsule handoff still failed before a package was retained, the fast Workbench suite is incomplete, and no Writer validation, semantic review, author approval, or candidate-specific Apply/Undo exists; valid-candidate browser inspection remains unqualified. The retained synthetic exact-edit response has been resolved and admitted in isolation; continue only with the downstream bounded gates (valid-candidate browser display if authorized and feasible, Writer validation, independent semantic review, author decision, and candidate-specific disposable Apply/Undo). No inference, production state, real manuscript, external submission, commit, merge or push.

## 2026-11-28 continuation — positive CK-05C-WB Capsule admission

The retained synthetic Capsule exact-edit response `rsp_c73b15ef36694b338107cb73ad3d954b` (package `sha256:d4f8ae2d693b8981c62cddf6df4920e95d7300f7fee52a28dde291e919764520`) was resolved and admitted by Workbench's actual candidate route in an isolated environment. It became pending proposal `capsule.1fad4deca42b126bf8a5c86eb4d21789`, bound to canonical paragraph `P5`, with Writer validation `NOT_RUN`, independent semantic review `PENDING`, author approval `PENDING`, and application `eligible: false`. The source was a disposable copy whose digest matched the Capsule source revision. No manuscript was edited. Capsule resolution used only `capsule_ck05c_test_20261128` and may have registered its consumer there. The response metadata says “Synthetic CK-05C fixture” and “Not a real model.”

The proposal record was inspected through the Workbench API; valid-candidate browser navigation/display was not demonstrated. An attempt to start a disposable UI instance from that file-backed state was rejected by automatic tool review before process launch, so no server was started and no workaround was attempted. Worker owner-backed resolution and genuine history remain unqualified. Writer validation, independent semantic review, author approval, and candidate-specific Apply/Undo remain outstanding. The fast Workbench suite remains incomplete (AITEST 30-second timeout after 18 selected tests passed). The milestone and CK-05 remain blocked; CK-06 has not started. No inference, production state, real manuscript mutation, external submission, commit, merge, or push occurred. Exact IDs, state and the first failed harness assertion are detailed in Workbench `docs/reviews/CK-05C-WB-R1-RESULTS.md`. This evidence-only continuation changed no code after the independent review.

## Latest handoff — CK-05C-WB-R2 P5 candidate validation

R2 reused the exact retained synthetic candidate and now provides its actual
Current Text and Recommended Change, adjacent chapter context, declared purpose
and argument/Evidence mappings, exact fingerprints, Writer findings, and a
prepared but undispatched semantic-review request in
`C:/Projects/workbench/docs/reviews/CK-05C-WB-R2-P5-REVIEW-DOSSIER.md`.

Writer deterministic preflight ran on paired disposable full-book inputs and
persisted two reports to the explicitly qualified `writer_test` database.
Before and after both returned `WARN / REVIEW` with the same Medium
`SUSPICIOUS_FENCE_CAPTURE` finding at lines 438–475, outside P5. Legacy argument
checks were identical. These results do not satisfy Writer's missing
owner-owned exact-candidate validation contract; the Workbench candidate
remains `NOT_RUN` / NOT QUALIFIED. No technical, Evidence-grounding, semantic,
or readability conclusion follows from structural checks. The retained
candidate's Accept request safely refused all three pending gates without
changing proposal/source hashes. Candidate-specific Apply/Undo was not run.

Independent read-only gpt-6-luna review confirmed that the existing Apply path
also expects an ordinary Writer finding link absent from this external
candidate and recommended keeping CK-05 blocked. The P5 semantic dossier has
not been submitted: model route/data eligibility and cost are unresolved, and
the current commission does not authorize inference or external submission.
Valid-candidate browser inspection remains unqualified because the prior UI
startup was rejected by automatic tool review; no alternate path was attempted.
Author approval remains pending, Worker origin remains unqualified, and the
fast Workbench suite remains incomplete (earlier timeout after 18 selected
tests). Focused R2 tests passed (2 + 2); no long suite ran. CK-05C-WB-R2 and
CK-05 remain BLOCKED; CK-06 is NOT STARTED.

## Latest handoff — CK-05C-WB-R3 convergence and Chapter 03 prompt

R3 preserves P5 as a synthetic regression fixture and documents the missing
Writer-owned source-bound candidate receipt/Workbench resolver contract; no
implementation or gate bypass occurred. The author-identified five-condition
overview at Ch03 lines 40–44 is the selected editorial question. Its medium
expository-overload observation is a lead only. Other reviewed signals (42
patterns, 59 complexity observations and seven needs-evidence records) remain
unconfirmed diagnostics or missing joins. Six of seven high complexity signals
are short references and the seventh is a formula introduction, so none is a
confirmed defect. The frozen manuscript and metadata fingerprints are recorded
in `CK-05C-WB-R3-CONVERGENCE-REPORT.md`.

Capsule `chapter.improve_readability` v1.1 prepared a local prompt and JSON
package under the CK-01 `prompts/` directory. It contains the exact selected
sentence, bounded chapter context, identity digests and limitations. It is
internal, not persisted to Capsule, not dispatched and not externally submitted.
No response, edit, model result or acceptance was created. Writer validation,
independent semantic review, author approval, valid-candidate browser
inspection, receipt-backed Apply/Undo, Worker origin resolution and verified
knowledge/Evidence joins remain outstanding. The Workbench fast suite remains
incomplete from its AITest deadline; no long suite ran. CK-05 remains BLOCKED;
CK-06 is NOT STARTED.

## 2026-11-29 implementation and verification update

The Writer receipt / Capsule resolver implementation is recorded in the CK-05
ledger and the CK-05C-WB-R3 convergence report. Independent review accepted the
bounded code scope after the implementation closed the initial findings. The
final Workbench fast-suite attempt selected and passed 19 tests before the
30-second AITest deadline; the 2,002-test suite remains incomplete. The
focused candidate suite passed 15/15, the focused Writer receipt tests passed
13/13, and the `writer_test` PostgreSQL migration-refusal test passed 1/1.
No long suite ran. CK-05 remains blocked: no semantic-review owner is
configured, so candidate Apply/Undo and author approval have not been
demonstrated. Committed-session PostgreSQL receipt readback, Writer app startup
in a complete environment, valid-candidate browser inspection, Worker origin
resolution, and verified chapter knowledge/Evidence joins remain open. The
P5 inversion remains synthetic; Ch03's five-condition passage remains the
selected real editorial question, with a local prompt prepared but not sent to
a model. No manuscript or operational database was changed; no inference,
external handoff, commit, merge, or push occurred.

## 2026-11-29 R4 semantic-review owner update

R4 implemented Writer as the authoritative manuscript semantic-review owner,
Capsule's bounded manual `chapter.review_transformation` process, and Workbench
review preparation/import controls with owner re-resolution at Apply. The six
review dimensions remain separate. Deterministic identity, schema, source and
quotation checks do not establish semantic truth. Writer's additive semantic
review migration v1 was applied only to `writer_test`; no operational
database was migrated. Capsule test-database persistence was not exercised
because Workbench's expected Capsule test DB pin is not configured.

Focused verification passed: Writer 7/7, Workbench candidate admission 16/16,
targeted slow UI review-controls test 1/1 (127 deselected; ~20 s), Capsule
prompt/response tests 24/24, and the Capsule process definition validates.
Independent read-only review closed two identity/linkage findings only and ran
no tests. The narrow viewport screenshot timed out, so responsive visual
qualification remains open. No full suite ran; unrelated slow tests were
deliberately skipped. No inference, external submission, real manuscript or
metadata mutation, operational migration, commit, merge or push occurred.

This does not complete the workflow: no configured Capsule DB response was
retained, no owner-verified independent reviewer identity exists, no author
decision or candidate Apply/Undo was demonstrated, and no genuine intellectual
improvement was assessed. P5 remains synthetic; the Ch03 five-condition
passage remains the real editorial question. CK-05 remains BLOCKED and CK-06
is NOT STARTED. The next qualification is isolated Capsule request/response
persistence followed by owner-resolved disposable Apply/Undo and reassessment;
real Ch03 review requires separate authorization and author judgment. Full
evidence is in `CK-05C-WB-R4-SEMANTIC-REVIEW-REPORT.md` and Workbench
`docs/reviews/CK-05C-WB-R4-RESULTS.md`.

## 2026-11-29 — R4Q-01 database inventory and protection

**Result: PARTIAL. No database was created, cloned, restored, migrated, or
modified.** Read-only inspection found no active PostgreSQL process or listener
on ports 5432–5434. Windows services `postgresql-x64-16`, `-17`, and `-18`
are stopped; Docker's Linux engine was unavailable. The configured Windows
service `postgresql-x64-16` targets
`E:\Program Files\PostgreSQL\16\data`; its installed server binary is
PostgreSQL 16.8 and that cluster reports major version 16. An E: PostgreSQL 17
cluster directory also exists, but its service is stopped. With no server
running, database existence, live schema/migration state, current sizes and
session counts could not be verified. Windows PostgreSQL events report startup
timeouts; the five latest E: attempt logs are zero bytes and do not expose the
underlying cause. No direct database queries were possible.

| Database | Purpose/config observed | Last recorded qualification evidence | Current size/state |
|---|---|---|---|
| `writer` | Operational DSN configured; protect | Historical inventory only | Size last reported 17.868 GB; current DB state unavailable |
| `writer_test` | Qualification DSN configured; reuse | Candidate receipt migrations v1/v2 and semantic-review migration v1 applied; prior trigger checks passed | Size last reported 15 GB; current existence/schema not rechecked |
| `capsule` | Operational DSN configured; protect | No R4 test operation | Current DB state unavailable |
| `capsule_ck05c_test_20261128` | Prior Capsule qualification target | Last recorded: 6 base tables versus 6 on `capsule`; synthetic P5 response was resolvable and may have written consumer registration | Current existence/schema/size unavailable |
| `capsule_test` | Existing test DB, no current test DSN configured | Earlier record says left untouched | Current existence/schema/size unavailable |
| `ai_test`, `alive_test` | Test DSNs configured; outside R4 needs | Earlier identity/connectivity and table-count checks passed | Current existence/schema/size unavailable; leave untouched |

The process environment has `WRITER_TEST_DSN`, `WRITER_DSN`, `CAPSULE_DSN`,
`AI_TEST_DSN`, and `ALIVE_TEST_DSN`. Their parsed targets are local port 5432;
credentials were not displayed. `CAPSULE_DSN` currently targets operational
`capsule`. `CAPSULE_DATABASE_NAME` and
`WORKBENCH_CAPSULE_EXPECTED_DATABASE` are absent at Process, User and Machine
scopes; `CAPSULE_TEST_DSN` and `CAPSULE_TEST_DATABASE_NAME` are also absent.
Workbench's `CapsuleOwnerClient` reads `CAPSULE_DSN`,
`CAPSULE_DATABASE_NAME`, and `WORKBENCH_CAPSULE_EXPECTED_DATABASE` and refuses
an unpinned database or `capsule`. Capsule persistence itself reads
`CAPSULE_DSN` and checks `CAPSULE_DATABASE_NAME` (defaulting to `capsule`).
Capsule integration tests use `CAPSULE_TEST_DSN` and
`CAPSULE_TEST_DATABASE_NAME` (default `capsule_test`).

After the instance is available and the qualification DB is confirmed,
Workbench can be launched from a PowerShell session with process-scoped
overrides (replace the DSN locally; do not share it):

```powershell
$env:CAPSULE_DSN = '<credential-bearing DSN for the confirmed Capsule test database>'
$env:CAPSULE_DATABASE_NAME = '<confirmed Capsule test database name>'
$env:WORKBENCH_CAPSULE_EXPECTED_DATABASE = '<same confirmed Capsule test database name>'
```

These are process-only settings; launch Workbench from that shell so it
inherits them. Do not set only the expected-name pin while retaining the
current DSN for operational `capsule`: Workbench will correctly reject that
mismatch.

No cleanup candidate is declared safe. Keep `writer_test` and
`capsule_ck05c_test_20261128` because they contain prior qualification evidence;
keep `capsule_test`, `ai_test`, and `alive_test` until their current contents,
owners and dependencies can be inventoried. Current storage reclaim is not
measurable with the server stopped. No migration or database creation was
needed or run for this inventory; whether Capsule's current schema needs a
migration remains unverified. **R4Q-02 cannot begin yet**: R4Q-01's exit condition
requires confirming a reusable Capsule qualification database, and the local
server is unavailable. Resume at this exact point when PostgreSQL is running;
do not repeat the prior clone or migrations.

### R4Q-01A completion — PostgreSQL availability and verified inventory

**Result: PASS for database availability and R4Q-01 inventory. R4Q-02 may
begin; it was not started here.** No service was started or restarted because
PostgreSQL was already accepting connections when checked. No Docker action,
database write, migration, copy, restore or deletion occurred.

The active server answered `pg_isready` on `localhost:5432`; a read-only
connection reported PostgreSQL 16.8 and data directory
`E:/Program Files/PostgreSQL/16/data`. `postmaster.pid`, TCP listener PID
23936, the data directory, and `pg_controldata` (cluster major 16; state
`in production`) agree. The current Windows service state is still `Stopped`,
and `pg_ctl status` says no server, despite the live listener and successful
database connections. The latest service-start log explains why a service
retry is unsafe: PostgreSQL was already active under PID 23936 and rejected a
second start because `postmaster.pid` existed. Do not restart or remove that
file while the listener is serving connections. The process/service-control
discrepancy remains an operational note; it does not prevent read-only database
qualification.

The startup log identifies the delay. PostgreSQL recorded that the system had
been interrupted and spent **530 seconds** synchronizing the data directory
with `fsync`; automatic WAL redo then took about **0.03 seconds** and the
end-of-recovery checkpoint completed. `pg_ctl` had already timed out after
about 60 seconds, while PostgreSQL continued startup. This explains the
timeouts and eventual live-but-service-stopped state. The reason for the
original interruption and the underlying storage/fsync latency are not
established. Free space was about **1.63 TiB on C:** and **5.45 TiB on E:**,
so disk capacity was not the constraint.

Read-only `pg_database_size` and catalog inspection verified the requested
databases on this instance:

| Database | PostgreSQL owner | Current size | R4 purpose / status |
|---|---|---:|---|
| `writer` | `writer` | 17.869 GB | Operational; protect |
| `writer_test` | `writer` | 16.221 GB (15.107 GiB) | Qualification; reusable |
| `capsule` | `capsule` | 13.03 MB | Operational; protect |
| `capsule_ck05c_test_20261128` | `writer` | 13.45 MB | Preferred qualification DB; reusable |
| `capsule_test` | `capsule` | 26.49 MB | Exists; prior record says left untouched |
| `ai_test` | `ai` | 65.13 MB | Outside R4; left untouched |
| `alive_test` | `alive` | 789.32 MB | Outside R4; left untouched |

`writer_test` contains the candidate receipt ledger at v2 and semantic-review
ledger at v1. The corresponding receipt/event tables exist; both row-mutation
and truncate guard triggers are enabled. No migration was rerun. On
`capsule_ck05c_test_20261128`, all six expected Capsule tables exist,
`capsule.schema_migrations` is at v5, and the configured Capsule role can
read the database. It contains 7 prompt packages, 12 responses and 120
response events. The previously retained synthetic response
`rsp_c73b15ef36694b338107cb73ad3d954b` remains linked to package digest
`sha256:d4f8ae2d693b8981c62cddf6df4920e95d7300f7fee52a28dde291e919764520`.
Only metadata and counts were read; response text was not inspected. No other
active connection to the requested Writer/Capsule databases was observed in
the read-only session snapshot.

Current Workbench configuration remains incomplete: `CAPSULE_DSN` targets
operational `capsule`; `CAPSULE_DATABASE_NAME` and
`WORKBENCH_CAPSULE_EXPECTED_DATABASE` are absent. `CAPSULE_TEST_DSN` and
`CAPSULE_TEST_DATABASE_NAME` are absent as well. No environment setting was
changed. Step 02 can use process-scoped PowerShell overrides to point all three
Workbench values (`CAPSULE_DSN`, `CAPSULE_DATABASE_NAME`,
`WORKBENCH_CAPSULE_EXPECTED_DATABASE`) at the verified existing
`capsule_ck05c_test_20261128` database; never point the Workbench test flow at
`capsule`.

### Storage review candidates — inventory only, no cleanup authorization

The active `pg_wal` directory contains 62 files totaling about **1.04 GB**;
PostgreSQL owns these live WAL files and they must not be manually removed.
The following R4-adjacent qualification databases merit a later owner/evidence
dependency check, but none is known safe to delete:

| Database | PostgreSQL owner | Size | Evidence/dependency status |
|---|---|---:|---|
| `capsule_ck05_qual_20261127` | `capsule` | 8.38 MB | Older qualification name; records/dependencies not checked |
| `capsule_qualification` | `capsule` | 8.47 MB | Qualification name; records/dependencies not checked |
| `writer_ck05ab_integrated_20261127` | `capsule` | 10.04 MB | Stage-named DB; dependencies not checked |
| `writer_ck05ab_migration_20261127` | `capsule` | 7.98 MB | Stage-named DB; dependencies not checked |
| `writer_ck05ab_restore_20261127` | `capsule` | 10.03 MB | Stage-named DB; dependencies not checked |
| `writer_ck05ab_runtime_20261127` | `capsule` | 10.00 MB | Stage-named DB; dependencies not checked |

Those six total about **52.4 MiB**; this is a review shortlist, not a safe
reclaim estimate. Keep `writer_test`, `capsule_ck05c_test_20261128`, and
`capsule_test` for their existing qualification role/evidence. `ai_test` and
`alive_test` have exactly the same database sizes as `ai` and `alive`,
respectively; equal size does not prove duplicate content, and both remain
outside this cleanup scope. Other unrelated test/qualification DBs were not
examined. `F:\backups` also contains a `writer_backup_20261128_125215.sql`
archive (3.66 GB, used for the `writer_test` restore), `co_backup.sql`
(86.62 GB), and several older Stephanie backup archives around 26–27 GB each.
Their contents, retention requirements and restore dependencies were not
checked; retain them pending a separate backup-retention review. PostgreSQL 17
and 18 services are stopped; no installation or cluster was removed.

**No extra database copy or migration is needed.** R4Q-01A verifies existing
Writer and Capsule qualification targets and completes the outstanding R4Q-01
availability/inventory exit conditions. Start R4Q-02 as a separate commission;
do not perform its configuration or writes as part of this step.

### R4Q-02 completion — Capsule qualification pin and owner resolution

**Result: PASS. R4Q-03 may begin.** PostgreSQL remained running; this step did
not restart it, create or modify a database, run a migration, or write to
Capsule. All qualification overrides were process-scoped.

The existing `CAPSULE_DSN` was parsed with SQLAlchemy's URL parser and its
database component was set to `capsule_ck05c_test_20261128`. In the verified
process, `CAPSULE_DATABASE_NAME`,
`WORKBENCH_CAPSULE_EXPECTED_DATABASE`, `CAPSULE_TEST_DATABASE_NAME`, and
`CAPSULE_TEST_DSN` all named that same database. `WORKBENCH_CAPSULE_PYTHON`
selected the verified Python 3.13 interpreter used by the Capsule owner CLI.
No User or Machine environment values were changed, and no credential-bearing
DSN was printed.

A read-only connection reported database
`capsule_ck05c_test_20261128`, role `capsule`, server `::1:5432`
(localhost loopback),
PostgreSQL 16.8 and Capsule schema version 5. The existing Workbench owner
projection succeeded for retained response
`rsp_c73b15ef36694b338107cb73ad3d954b` and package digest
`sha256:d4f8ae2d693b8981c62cddf6df4920e95d7300f7fee52a28dde291e919764520`.
It returned `VERIFIED` / `PROJECTED` under
`chapter.improve_readability` v1.1. Provenance remains explicitly
`author_reported`, with provider execution identity `UNKNOWN`; this does not
establish a genuine external model execution. Response content was not
reported. Missing and mismatched Workbench database pins both failed closed.
Inspection of the resolver confirmed it is a read-only owner operation and
does not register a consumer event.

The runtime role has CONNECT and Capsule-schema USAGE. Read-only catalog checks
reported SELECT and INSERT on all required Capsule tables, including prompt
packages, responses, process runs, materialized Capsules and response events;
required sequence USAGE/SELECT are present. UPDATE/DELETE are also currently
available to this role, but no privilege changes were made. The checks used
PostgreSQL catalog privilege functions and did not attempt test writes.

Added `C:\Projects\workbench\scripts\enter_capsule_qualification.ps1` as the
reusable initializer. Dot-source it in each PowerShell session before running
Workbench (`. C:\Projects\workbench\scripts\enter_capsule_qualification.ps1`).
It derives the approved test DSN from existing local `CAPSULE_DSN` using a
supported URL parser, applies process-only pins, selects the verified Python
interpreter, and checks database identity read-only. It rejects other target
database names, contains no credentials, and makes no database changes.

Verification was limited to the read-only connectivity/identity query, role
privilege queries, Workbench owner projection, pin-guard refusal checks, and
the initializer invocation. No test suites were run; long suites were
deliberately deferred. No model inference, application architecture change,
real manuscript edit, commit, merge or push occurred. Stop here at R4Q-02.

### R4Q-03 completion — committed Writer structural receipt

**Result: PASS for Writer domain persistence and independent retrieval. R4Q-04
may begin.** No migration, database creation, operational database access,
PostgreSQL restart, inference, semantic review, author approval, Apply/Undo,
or authoritative manuscript edit occurred.

The Writer process guard was enabled with expected database `writer_test` and
`WRITER_TEST_DSN`; both the guard and a direct identity query resolved database
`writer_test`, role `writer`, PostgreSQL 16.8 at `::1:5432`. Receipt schema
migrations v1/v2 and semantic-review migration v1 were already present. The
existing P5 Workbench conversation resolved the retained Capsule response,
package and transformation through the owner boundary. Its source is the
existing disposable copy
`C:\Temp\ck05c-wb-r1-positive-20261128\books\distillation\03-chapter.md`,
not the authoritative book. The exact span remains Unicode code points
2151–2185, `The short answer is compatibility.` →
`Compatibility is the short answer.` Source fingerprint:
`sha256:04681e7525cd275c57a1b26453b1a28752be130de420b78bed4c7362b7c10bab`.
Transformation identity:
`sha256:1fad4deca42b126bf8a5c86eb4d217891b6635a15e89ec21d553672ac954eaaf`.
Provenance remains synthetic/`author_reported`; provider execution identity is
`UNKNOWN`.

Workbench's existing `validate_capsule_candidate` flow called Writer's
existing validation route and domain in-process, using a temporary
`WRITER_PROJECTS_FILE` registration of that disposable source. Writer itself
read the registered file, verified source fingerprint and exact span, derived
the candidate document fingerprint, and ran `preflight` v9bb2bfbf1699 on both
versions. It committed one receipt through the insert-only PostgreSQL store:

| Receipt field | Value |
|---|---|
| Receipt ID | `wcv_926f190ffbff4986862f6cc3ef0d5c40` |
| Schema | `writer.editorial-candidate-validation/1` |
| Receipt digest | `sha256:33ecbf83598422f2bea133953f248d26ae9738741bb8f2de364f86023220b305` |
| Candidate identity | `sha256:d61a10d288db9d411a6cfeb4fe613c0c7eb6c8547230db3cf8cda2f59164c1e3` |
| Proposed document fingerprint | `sha256:8bb968a378b451761e5a0d2e5f1a4df348ffe32436bdc6b76b8cf098a7a8fce5` |
| Structural report | `WARN / REVIEW` before and after |
| Candidate delta gate | `PASS`; zero introduced findings |
| Inherited finding | `SUSPICIOUS_FENCE_CAPTURE`, MEDIUM/WARN, lines 438–475; visible before and after |
| Transaction | Committed; no direct SQL insert |

After the creating Python process exited, a new process and database session
retrieved the receipt through Writer's existing retrieval route. Receipt ID,
digest, transformation, source and proposed-document fingerprints matched the
Workbench proposal; Writer freshness was `CURRENT`. A deliberately altered
temporary copy returned `STALE`, and Workbench refused it. A missing receipt
returned 404; mismatched transformation identity was refused; repeating the
existing Workbench validation request reused the retained receipt, leaving
exactly one record for the transformation.

Technical correctness, semantic preservation, Evidence grounding, reader
benefit and editorial value remain `UNKNOWN`; Writer origin resolution remains
`NOT_RESOLVED_BY_WRITER`, semantic review remains
`NOT_RESOLVED_BY_WORKBENCH`, and application eligibility remains false. This
receipt demonstrates structural validation and durable persistence only; it
does not establish that the synthetic edit improves the chapter.

Focused operational verification covered Writer database identity and schema,
the Workbench-to-Capsule-to-Writer owner path, receipt commit/readback in a new
process/session, freshness, missing/mismatched identity refusal and duplicate
reuse. No pytest suite or HTTP server startup was run; this is domain/route
qualification, not application-wide Writer startup or HTTP-service
qualification. Long suites were deliberately deferred. The disposable
Workbench state now retains the receipt pointer for R4Q-04. Stop here at
R4Q-03.

### R4Q-04 completion — source-bound semantic-review package

**R4Q operational progress: 4 of 10 complete. Result: PASS; R4Q-05 may begin.** This qualifies preparation and durable
retention only; it does not qualify semantic review, response import, approval,
or application.

The pinned connections were verified before and after the owner operations:
`writer_test` / role `writer` and `capsule_ck05c_test_20261128` / role
`capsule`, PostgreSQL 16.8 at `::1:5432`. Capsule remained at schema v5;
Writer's existing semantic-review schema v1 was used. No migration, database
copy, service restart, global configuration change, or repository application
code change was made.

Workbench's existing `prepare_capsule_semantic_review` flow re-resolved the
Capsule transformation and current Writer receipt through their owners. It
created one Writer request through the existing semantic-review route and one
Capsule package through `chapter.review_transformation` v1.0. Both are retained
in their respective PostgreSQL qualification databases:

| Artifact | Identity |
|---|---|
| Writer request | `wsr_47c6dd3351a64450b36d52df096162c5` |
| Writer request digest | `sha256:60bb8b143f364c2b9fb345c5a116423413f880e62b5552de9f452c16530f03f3` |
| Structural receipt | `wcv_926f190ffbff4986862f6cc3ef0d5c40` / `sha256:33ecbf83598422f2bea133953f248d26ae9738741bb8f2de364f86023220b305` |
| Candidate identity | `sha256:d61a10d288db9d411a6cfeb4fe613c0c7eb6c8547230db3cf8cda2f59164c1e3` |
| Transformation | `sha256:1fad4deca42b126bf8a5c86eb4d217891b6635a15e89ec21d553672ac954eaaf` |
| Capsule package ID and digest | `sha256:1771a6bc27ff917bb378dd64407e02fae51b2337e747e801907dd4cd4f7435c9` |
| Rendered prompt digest | `sha256:2094cc9a760c467bc13d2d1e5a4c3a1997f078d8c5be5583586eca69ee6c8061` |
| Output contract | `writer.semantic-review-response.v1` |

A fresh Writer runtime retrieved the immutable request from Writer's semantic
review store and revalidated its contract digest. The separate Capsule owner
CLI retrieved the retained package by digest. The retained Capsule request
attachment was compared byte-for-byte with the Writer request; its attachment
content digest matched the Capsule source-input manifest. A read-only database
check found exactly one package row and zero response rows for this package.

The package includes the exact source and candidate excerpts, request/receipt
bindings, policy, response contract, and all six review dimensions. The context
projection is complete for its configured inputs: 12,941 UTF-8 bytes, estimated
3,914 tokens, under the existing 8,000-token budget; the rendered prompt is
estimated at 5,139 tokens. This is a context-size measure, not Evidence or
semantic sufficiency. Evidence and knowledge references are unverified;
chapter intention is not supplied as a separate owner-resolved record. The
request and prompt preserve the synthetic P5 classification, `author_reported`
provenance and unknown provider execution. No editorial benefit, reviewer
independence, or application eligibility is established.

The package state is `persisted`; dispatch is `not_dispatched`, and no
response exists. The author-facing generated prompt is retained at
`C:\Temp\ck05c-wb-r1-positive-20261128\semantic-review-prompt-r4q04.md`;
its package and attachment manifest is
`C:\Temp\ck05c-wb-r1-positive-20261128\semantic-review-package-r4q04-manifest.json`.
The full Capsule artifact remains in Capsule's local handoff directory and is
referenced in that manifest. Negative controls reused the accepted R4Q-02
wrong-database-pin refusal and R4Q-03 missing/mismatched/stale receipt refusal
evidence. Existing Capsule response-projection code/tests bind a response to
the retained Writer request; no synthetic response was created or imported.

Verification was limited to owner-route/domain preparation, read-only identity
queries, separate-process request/package retrieval, digest and exact
attachment checks, prompt-content checks, and response absence. No test suites
were run; long suites were deliberately deferred. Writer HTTP service startup
and browser integration remain unqualified. No model inference, external
submission, semantic verdict, author approval, Apply/Undo, or manuscript edit
occurred. Stop here at R4Q-04.

### R4Q-05 completion — response retention (**PARTIAL**)

The Capsule response-import and owner-readback path is demonstrated, but this
was not a clean single-record qualification. Use only the explicitly selected
response below if this sequence resumes; do not choose a response by listing or
by latest timestamp.

Pinned identities remained `writer_test` / role `writer` and
`capsule_ck05c_test_20261128` / role `capsule`, PostgreSQL 16.8 at
`::1:5432`. The retained R4Q-04 request, receipt and package identities were
resolved. The selected response is:

| Artifact | Identity |
|---|---|
| Selected Capsule response | `rsp_99ebb3a5b1dc4c0bae94413bab2c4992` |
| Response digest | `sha256:7a29b37c8ea7c95e112697791cacc1e4096b5e8bdb9d0c84fbf557839ada9dfa` |
| Package | `sha256:1771a6bc27ff917bb378dd64407e02fae51b2337e747e801907dd4cd4f7435c9` |
| Writer request | `wsr_47c6dd3351a64450b36d52df096162c5` / `sha256:60bb8b143f364c2b9fb345c5a116423413f880e62b5552de9f452c16530f03f3` |
| Writer receipt | `wcv_926f190ffbff4986862f6cc3ef0d5c40` / `sha256:33ecbf83598422f2bea133953f248d26ae9738741bb8f2de364f86023220b305` |
| Candidate / transformation | `sha256:d61a10d288db9d411a6cfeb4fe613c0c7eb6c8547230db3cf8cda2f59164c1e3` / `sha256:1fad4deca42b126bf8a5c86eb4d217891b6635a15e89ec21d553672ac954eaaf` |

A separate Capsule owner process retrieved this response; raw bytes and digest
matched, Writer's `SemanticReviewResponse` contract validated, and the Capsule
semantic-review projection returned `PROJECTED` against the exact request and
package. All six dimensions and `NO_CHANGE` were retained. Verdicts are limited
to this synthetic excerpt: forward preservation `PASS/PARTIAL`, Evidence
`UNKNOWN/PARTIAL`, technical correctness `PASS/PARTIAL`, epistemic integrity
`PASS/PARTIAL`, intellectual improvement `NO_ESTABLISHED_BENEFIT/COMPLETE`,
and defect attribution `UNKNOWN/COMPLETE`. This does not establish semantic
truth, Evidence support, reviewer independence, or editorial benefit.

The selected response carries synthetic qualification provenance, no provider
or model identity, `qualification_only=true`, and `relationship_claim=UNKNOWN`.
Its source and candidate quotations use full-document Unicode-codepoint offsets
`[2151,2185)` and were checked against both pinned texts. No author approval or
application eligibility is in the response. Capsule's owner import recorded
`author_reported`, `import_source=fixture`, `validation_state=NOT_ASSESSED`, and
`application_state=NOT_APPLIED`; the later owner projection validated the
response shape, identity binding and request association.

#### Findings during qualification

The Writer receipt contains the inherited `SUSPICIOUS_FENCE_CAPTURE` warning
at lines 438–475 in both before and candidate validation results, and sets
`inherited_findings_remain_visible=true`; it reports no introduced findings.
It does not provide `assessment.inherited_findings`. Workbench's R4Q-04 request
projection reads that absent key with an empty-list default, so the retained
request says `inherited_findings: []`. The warning remains retrievable through
the bound Writer receipt ID/digest. This is a request-context projection
omission, not a missing receipt finding. It does not prevent Capsule from
retaining a schema-valid response, but it limits the prompt supplied for any
real review. The selected synthetic response records the warning as
`PRESERVED_UNRESOLVED`, without an excerpt quotation or unrequested Evidence
reference.

The exported prompt contains response requirements in prose, but not the full
machine-readable Writer JSON Schema. The actual Writer Pydantic schema was
exported separately for inspection; this remains a prompt-quality limitation.
No prompt/package was revised in this step.

There are now four immutable Capsule responses for this package. Two earlier
rows had quotes at excerpt-relative offsets 1800–1834; those fail the actual
full-document quote convention. A third valid row (`rsp_99ebb3a5b1dc4c0bae94413bab2c4992`)
appeared before this run's import. I failed to inspect that third row before
importing one additional corrected response,
`rsp_735e7416b488411c9a8b7672bc2a9f93` /
`sha256:a0ca1eedc6180c34a26c91fb53c11b6101fa976f4e2de5c3d0a478fab4b8beff`.
That extra immutable response is also valid but redundant. No rows were deleted
or edited. The selected response remains `rsp_99ebb3a5b1dc4c0bae94413bab2c4992`;
keep the extra row out of downstream selection.

A read-only Writer event-store check also found review
`wsrr_6bb2b92b5b744bdb8404b493beaab025` at 22:30:27 London time on 2026-11-29,
with a corresponding `response_for_request` event, `NO_CHANGE`, and
`STRUCTURE_VERIFIED` / `BLOCKED`. This run did not call Writer's response import
or review-issuance route; the event predates this run's Capsule import. Its
creation source is not attributable from the retained event. It is outside
R4Q-05 scope and was not changed. Because a Writer review already exists,
R4Q-06 must not start as a clean issuance step until this record is reconciled.

The actual selected response JSON, Writer machine schema and evidence manifest
are retained at:

- `C:\Temp\ck05c-wb-r1-positive-20261128\semantic-review-response-r4q05.json`
- `C:\Temp\ck05c-wb-r1-positive-20261128\semantic-review-response-schema-r4q05.json`
- `C:\Temp\ck05c-wb-r1-positive-20261128\semantic-review-response-r4q05-evidence.json`

Minimal in-memory/refusal checks covered a wrong package, a missing dimension,
a mismatched transformation, incorrect quote coordinates, invalid schema, and
uncontracted author-approval/application-eligibility fields. No broad tests
were run. No model dispatch, external submission, Writer review issuance by
this run, approval, Apply/Undo, migration, operational database write, or
manuscript edit occurred. No code was changed. R4Q-05 demonstrates durable
Capsule retention but remains **PARTIAL** due to the uncontrolled extra records
and out-of-scope Writer event. Stop here; reconcile the existing Writer review
before beginning R4Q-06.

### R4Q-05A reconciliation — retained response and Writer event (**PASS**)

This read-only reconciliation resolves the unexpected Writer review event and
corrects the operational handoff. It made no database or application-record
writes, created no response/request/package/review receipt, ran no tests, and
changed no application code. The four immutable Capsule responses remain
untouched. R4Q-05's response-retention capability is accepted; its execution
discipline remains **PARTIAL** because four rows exist and an additional
Writer event was created outside the intended controlled sequence. This does
not reopen prior qualification or invalidate the selected response.

The canonical response remains
`rsp_99ebb3a5b1dc4c0bae94413bab2c4992` with digest
`sha256:7a29b37c8ea7c95e112697791cacc1e4096b5e8bdb9d0c84fbf557839ada9dfa`.
Independent owner readback and projection matched the exact package, request,
structural receipt, candidate and transformation identities documented above.
The payload validates against Writer's response contract. Its quotes resolve
to full-document Unicode-codepoint offsets `[2151,2185)`. It remains a
synthetic, qualification-only `NO_CHANGE` assessment; no semantic truth,
reviewer independence, author approval or application eligibility is implied.

The Writer event `wsrr_6bb2b92b5b744bdb8404b493beaab025` has a valid digest and
record integrity. Writer's owner resolver returns `STRUCTURE_VERIFIED` and
`BLOCKED`, with `application_eligible=false`. The event is bound to the exact
R4Q-04 package, request, structural receipt and candidate identities, and its
six dimensions match the selected response. However, both
`capsule_response_id` and `capsule_response_digest` are null. A matching
package digest and dimensions cannot establish which of the four immutable
response rows was its origin. Although the selected response predates this
event, temporal proximity is not proof. The event's creator/process origin is
**UNKNOWN**: retained event and Capsule import data contain no actor identity,
and no matching Workbench operation record or local handoff artifact was
found. Do not infer misconduct or invalidate the integrity-valid event.

The associated `response_for_request` event names this Writer review but does
not add a Capsule-response binding. Therefore this review is not reusable as
the exact R4Q-06 receipt. Preserve it as an unbound, blocked historical record.
R4Q-06 can proceed as a targeted completion using only the pinned response
`rsp_99ebb3a5b1dc4c0bae94413bab2c4992` and the existing Writer request. Before
any new receipt is issued, the owner-bound flow must explicitly bind that
response ID and digest, must not select by latest timestamp, and must inspect
and handle the existing `response_for_request` relation so it does not create
an ambiguous or duplicate linkage. Retain `qualification_only=true`; the
result must remain blocked from application. This is a next-stage operation,
not performed by R4Q-05A.

#### Bounded findings for a future correction

- **QF-01 — inherited findings projection:** The authoritative receipt exposes
  `inherited_findings_remain_visible=true`, no introduced findings, and the
  warning in both `validation.before.findings` and
  `validation.candidate.findings`; it has no `assessment.inherited_findings`
  field. The qualification projection read that absent field and produced an
  empty list. This establishes a defect in that qualification projection, not
  a production Writer or Workbench defect. A future owner-level mapping should
  derive the inherited set from the before/candidate finding sets and the
  introduced-findings field. The warning itself remained available from the
  receipt and the response marked it `PRESERVED_UNRESOLVED`.
- **QF-02 — prompt schema:** The generated prompt describes the response shape
  in prose but does not include the full versioned machine schema. The
  authoritative Writer `SemanticReviewResponse` schema and exported sidecar
  remain available. No package or prompt was edited here.
- **QF-03 — quote resolution:** Writer verifies supplied quote coordinates by
  slicing the full normalized source or recomputed candidate; the response
  uses absolute Unicode-codepoint offsets. The narrow Writer semantic-review
  and Workbench bridge search found no suitable deterministic exact-quote
  resolver. Future work should resolve exact quotations deterministically,
  require unique matches or context disambiguation, and store resolved
  coordinates as derived verification without rewriting the immutable raw
  response.
- **Verdict precision:** `technical_correctness=PASS` coexists with partial
  coverage and a limitation that independent correctness is not established.
  Preserve the raw response; treat this as a policy-precision example for a
  future distinction between claims being unchanged/preserved and claims being
  independently verified.

Qualification status after reconciliation: R4Q-05A **PASS** for read-only
reconciliation; R4Q-05 remains functionally accepted with execution discipline
**PARTIAL**; R4Q-06 has a bounded exact-response completion path and has not
been performed in this step. No tests were run; the requested action was a
read-only evidence reconciliation and ledger update.

### R4Q-06 completion — exact response-bound Writer receipt (**PASS**)

R4Q-06 completed against the guarded test databases. The qualification script
pinned Capsule to `capsule_ck05c_test_20261128` (role `capsule`, schema v5);
Writer's explicit guard verified `writer_test` (role `writer`) before any
Writer persistence. The selected Capsule response was retrieved through its
owner projection as `VERIFIED` / `PROJECTED` and matched response ID
`rsp_99ebb3a5b1dc4c0bae94413bab2c4992`, digest
`sha256:7a29b37c8ea7c95e112697791cacc1e4096b5e8bdb9d0c84fbf557839ada9dfa`,
package digest, Writer request and structural receipt, and all candidate,
transformation and source identities. No Capsule response was created.

Before this step, Writer held one review and one `response_for_request` event
for the target request. The link referenced only historical unbound review
`wsrr_6bb2b92b5b744bdb8404b493beaab025` /
`sha256:8d240d90e65f6890ae804508369ce92860ccdc6c86588c514367882d6fc3ec59`.
That immutable record was preserved. Its response ID/digest remain null.

The first owner import correctly validated the selected response and committed
one exact-bound review, then raised `DetachedInstanceError` while returning the
committed ORM event: `SemanticReviewStore.append()` accessed expired attributes
after its session closed. The review was verified durable before retrying; no
second review was issued. A narrowly scoped fix snapshots immutable event
fields before transaction/session closure. With the fixed store, the matching
append-only `response_for_request` event was added for the new review. There are
now two review rows and two request-link events: one unchanged historical
unbound pair and one exact-bound pair. Both link payloads identify their review
ID and digest, so the relationship is explicit rather than silently replaced.

The new authoritative Writer receipt is:

| Artifact | Identity / state |
|---|---|
| Review | `wsrr_f6bef2a6397f4c01a0679dd8cb5d2a84` |
| Review digest | `sha256:4256cec62ad445efe316ae80c58f5486bc4c16521030eb5c3eb3d7ec6916fe05` |
| Exact Capsule response binding | `rsp_99ebb3a5b1dc4c0bae94413bab2c4992` / `sha256:7a29b37c8ea7c95e112697791cacc1e4096b5e8bdb9d0c84fbf557839ada9dfa` |
| Package / Writer request | `sha256:1771a6bc27ff917bb378dd64407e02fae51b2337e747e801907dd4cd4f7435c9` / `wsr_47c6dd3351a64450b36d52df096162c5` |
| Integrity / state / policy | `PASS` / `STRUCTURE_VERIFIED` / `BLOCKED` |
| Independence / recommendation | `UNVERIFIED` / `NO_CHANGE` |
| Qualification / application | `qualification_only=true` / application ineligible |

All six dimensions are present; intellectual improvement is
`NO_ESTABLISHED_BENEFIT`. Evidence remains limited and unverified. Reviewer
independence remains unknown. There is no author approval. This is the
expected successful negative policy outcome, not an authorization to edit.

A separate fresh Python process connected under the same Writer test guard,
loaded the receipt from Writer's owner store, verified its digest and exact
Capsule response ID/digest, resolved the linked Capsule projection again, and
resolved the Writer candidate/request bindings. It re-read the registered
`distillation/03-chapter.md` source and recomputed the exact request source
fingerprint; freshness was `CURRENT`. It confirmed the old review digest and
null response binding were unchanged. Counts after independent retrieval:
**2 reviews, 2 target-request links** (1 historical unbound; 1 exact-bound).

The append-return correction and focused regression test are on the uncommitted
Writer branch `codex/r4q06-owner-append-return` at `C:\Projects\writer-r4q06`.
Focused short verification ran
`tests/runtime/test_semantic_review_store.py` and
`tests/runtime/test_semantic_review.py`: **4 passed**, 2.16 seconds total;
the new regression case took 0.73 seconds. One existing AnyIO/Pytest deprecation
warning appeared. The ten slowest durations were reported; no individual test
exceeded two seconds. Long, integration, model and broad suites were not run.
No paid inference, author approval, Apply/Undo, manuscript edit, operational
database write, commit, merge or push occurred. The Writer code change remains
uncommitted as directed.

R4Q-06 is **PASS** for durable exact-response-bound receipt creation and
independent retrieval. R4Q-07 may begin using this receipt and the explicit
historical/current link pair; it must continue to respect the blocked policy
outcome. The append-return fix is available on the isolated Writer branch and
has not been promoted to `main`.

### R4Q-07 execution update — Fixture B not yet admissible (**PARTIAL**)

Fixture A's exact-bound negative outcome remains **BLOCKED**, as required:
Writer receipt `wsrr_f6bef2a6397f4c01a0679dd8cb5d2a84` is integrity-valid but
qualification-only, independence is unverified, recommendation is
`NO_CHANGE`, and no author approval exists. The earlier Workbench result
document is not relied on for this finding because it resolved the historical
unbound receipt instead of the R4Q-06 receipt.

The R4Q-07 disposable source and exact-edit response are retained in the
Capsule test database. Capsule package `sha256:63dc2ac666de491780c32643c8fa4659432dd494a27bf1280dd80810f8230859`
and response `rsp_8f0ae722287c4b0fa5986165eecc057d` (digest
`sha256:45bf310e037bdbfb20cf5b9f7b9ce236100349e1bb55872818b8d5c13de51b5b`)
were independently re-read. Source fingerprint before/after is
`sha256:4305ed9e22a40f257efc1eaf678cc0b892ca7f90b945767ef3ba20e1ba23a9e3`;
the 102-byte disposable file is unchanged. No model was called.

The attempt to admit that candidate through the actual Workbench path failed
closed before creating a proposal or Writer record. Workbench's canonical
chapter catalogue accepts only filenames matching `^\\d+-chapter\\.md$`,
while the Capsule candidate is bound to document ID
`distillation-r4q07-fixture-b` and source subject `distillation-r4q07-fixture-b`.
Its current path `r4q07-fixture-b.md` is not a canonical Workbench chapter;
renaming it alone would break the immutable document identity. This is a
fixture-identity mismatch, not a production gate failure. No workaround,
identity override, fake reviewer independence, or eligibility override was
used. The empty Workbench conversation shell remains under the disposable
fixture state directory.

Therefore Fixture B has **not** demonstrated owner-backed Workbench admission,
structural validation, semantic-review package/response, Writer review
receipt, or positive test-boundary eligibility. No Apply/Undo is qualified.
No product code was changed and no tests were run. The Workbench repository
was not modified; its three pre-existing untracked R4Q-08 documents remain
untouched. The Writer append-return fix remains uncommitted and independently
unreviewed on `C:\\Projects\\writer-r4q06` at
`codex/r4q06-owner-append-return` (`a41683b4198c5de23294483e9ebe83bb7b8ac0ec`).

To continue R4Q-07 safely, Fixture B needs to be recreated with a canonical
Workbench chapter filename (for example `03-chapter.md`) and a Capsule
document identity that exactly matches Workbench's `project_id + '-' +
chapter_stem` rule. Then repeat the owner-backed chain using fresh, exact-bound
records. R4Q-08 **cannot begin** until that chain and the isolated test-authority
pre-mutation check are demonstrated. No commit, merge or push occurred.

### R4Q-07A correction — canonical Fixture B and isolated pre-mutation gate (**PASS, test scope only**)

The failed first Fixture B artifacts remain untouched as historical identity-
mismatch evidence: Capsule package
`sha256:63dc2ac666de491780c32643c8fa4659432dd494a27bf1280dd80810f8230859`,
response `rsp_8f0ae722287c4b0fa5986165eecc057d`, and the original disposable
source/conversation. The old response was not rebound or reused.

Before creating the corrected Capsule package, read-only preflight confirmed
that Workbench discovers one canonical chapter, pins the actual disposable
path in the tray, and Writer's project registry resolves that same path. The
isolated project is `r4q07-positive`; its chapter is
`C:\Temp\ck05c-r4q07-positive-canonical\content\03-chapter.md`; the canonical
Capsule document ID is `r4q07-positive-03-chapter`. Writer's temporary project
registry and Workbench settings agree on project and chapter identity. No
authoritative manuscript is registered or involved.

The 102-byte fixture remains unchanged. Its logical source fingerprint is
`sha256:4305ed9e22a40f257efc1eaf678cc0b892ca7f90b945767ef3ba20e1ba23a9e3`.
The exact Unicode-codepoint span is `[45, 101)`, replacing “The student
receives receives the teacher's predictions.” with “The student receives the
teacher's predictions.” The proposed document fingerprint is
`sha256:1eb514a5d36c287d73d73121346ab874fdc4812f14c17d045714583446d0b907`.

The corrected owner-backed chain is:

| Record | Exact identity and observed result |
|---|---|
| Capsule exact-edit run | `run_0c2e46456c75434a917b985b4ceb634b` |
| Capsule exact-edit package | `sha256:3ae69be204543a5c84666ac0425942e0757a3638ebe46e31a2f99ec008c425cf` |
| Synthetic exact-edit response | `rsp_377c9b08eb8142f7b2f77861d9e4596a` / `sha256:45bf310e037bdbfb20cf5b9f7b9ce236100349e1bb55872818b8d5c13de51b5b`; Capsule owner projection `VERIFIED/PROJECTED` |
| Workbench conversation / proposal | `20261130-002347-8120` / `capsule.24e94dc30a498b161a5c674717c57d4e`; proposal `pending`, operation `null` |
| Writer structural receipt | `wcv_6ae5523869e64027ba4b72c7fb7c46e4` / `sha256:d4b61ceb3d3195352f2743dff578c7b189ba001156fa5e5d311d013a7a8bff76`; current, `candidate_delta_gate=PASS` |
| Writer review request | `wsr_efd8f1c349144d2f8276369ffdfff7a4` / `sha256:8284c038ca7317b2a0d6d723ec8d70cb24e0d78b52e882bee3d8931a184fa48c` |
| Capsule semantic-review run / package | `run_0d0a72721a974f829ad3b9042ffeedc2` / `sha256:39317bf544d4b6b8e6887d8931ac9b54741e29bfbeeddcfeb90344ee9cd89fbd`; manual package, inference not dispatched |
| Synthetic semantic response | `rsp_f22d215025a048ffb1fdd48ad4e91b5d` / `sha256:2f578e9bf7f4443d17b839fabe8f1458643859abd219c8797de9bfdd8d8a8473` |
| Writer semantic-review receipt | `wsrr_0067fd5243c242c49737e0287ab8839a` / `sha256:29b7cb2e78dd9e0e94241f48b082307e812f0fb5e9f06f1e50ccd7d0cd70ef06`; `STRUCTURE_VERIFIED`, `BLOCKED`, `UNVERIFIED`, `qualification_only=true`, `NO_CHANGE` |

The real Workbench owner path independently re-resolved the Capsule candidate,
current Writer receipt, exact request, Capsule response/package and Writer
review. Its production canonical gate correctly refused the candidate:
“independent semantic review does not verify and bind this candidate; nothing
was applied.” The five Writer blockers remain: independence is not owner-
verified; required dimensions are unresolved; the response did not recommend
this exact candidate; the six-dimension policy is not satisfied; and a
qualification-only assessment cannot authorize an operational candidate.
The existing P5 Fixture A was not repeated.

For the separate test-only path, the existing untracked
`workbench.test-approval.v1` contract was used without modifying its files. A
single-use `qualification_test` approval (`tap-r4q07a-b515111844a6`) is scoped
to the exact disposable path and raw-byte SHA-256
`4305ed9e22a40f257efc1eaf678cc0b892ca7f90b945767ef3ba20e1ba23a9e3`; it is
not manuscript approval and does not authorize operational Apply/Undo. The
separate test-decision binding at
`C:\Temp\ck05c-r4q07-positive-canonical\test-decision-binding.json` binds the
approval to the proposal, transformation, source/proposed fingerprints, both
Capsule responses/packages, and both Writer receipts/requests.

With that exact-scope approval, a one-call in-memory test dependency injection
ran Workbench's canonical eligibility method and returned a **test-boundary
pre-mutation PASS**. The synthetic overlay was not persisted. It makes no
semantic-truth, reviewer-independence or author-approval claim. The actual
Writer review and normal production owner remain BLOCKED. No cached
`application_eligible` value was set or trusted. No author approval was
recorded; no Apply or Undo method was called; proposal operation remains null;
the source fingerprint is unchanged. This qualifies test-only gate mechanics,
not production eligibility or a transaction.

Focused checks run:

- Six selected tests in `tests/test_capsule_candidate_admission.py` passed
  (1.03 s): canonical blocked admission, wrong document/projection identity,
  stale/altered/ambiguous source, reviewed-replacement refusal, forged review
  refusal, and owner-resolved review binding.
- `tests/test_test_approval.py`: **4 passed** (0.36 s foreground), covering
  exact path/content scope, expired/reused approvals, and refusal of
  manuscript-approval masquerade.
- The AnyIO/Pytest deprecation warning and Pytest collection warnings for the
  imported `TestApproval`/`TestApprovalError` names appeared in the existing
  test-authority suite. No tests or repository code were changed. Broad suites
  and long tests were deliberately not run.

The actual Writer implementation was imported from
`C:\Projects\writer-r4q06\packages` (runtime, core, contracts and web), branch
`codex/r4q06-owner-append-return`, base `a41683b4198c5de23294483e9ebe83bb7b8ac0ec`.
The append-return correction remains uncommitted and independently
unreviewed. Qualification databases were `writer_test` and
`capsule_ck05c_test_20261128`; no operational database was used. No code,
commit, merge or push was performed in this continuation. Existing untracked
Workbench/Capsule files and Mission's other pre-existing edits were preserved.

R4Q-07A is **PASS for the explicitly isolated pre-mutation test-boundary
qualification**. The production application gate remains correctly BLOCKED.
R4Q-08 was not started. Its exact Fixture B inputs are project
`r4q07-positive`, chapter `03-chapter.md`, Workbench proposal
`capsule.24e94dc30a498b161a5c674717c57d4e`, source fingerprint
`sha256:4305ed9e22a40f257efc1eaf678cc0b892ca7f90b945767ef3ba20e1ba23a9e3`,
proposed fingerprint
`sha256:1eb514a5d36c287d73d73121346ab874fdc4812f14c17d045714583446d0b907`,
Writer structural receipt `wcv_6ae5523869e64027ba4b72c7fb7c46e4`, semantic
receipt `wsrr_0067fd5243c242c49737e0287ab8839a`, and test approval
`tap-r4q07a-b515111844a6`. Re-resolve each before use. The local Workbench
milestone gate requires independent review before the next milestone begins;
R4Q-07R has now completed that review, but the gate remains open because the
qualification-authority changes are not closed; R4Q-08 must not start yet. The existing
untracked R4Q-08 script performs gitops Apply/Undo and explicitly does not run
the Workbench UI/Writer apply-gate path; it was not executed and is not
evidence for R4Q-08.

### R4Q-07R — independent review and transaction readiness (2026-11-30)

Independent reviewer `/root/r4q07r_independent_review` completed the bounded
review recorded in Workbench's
`docs/reviews/CK-05C-WB-R4Q-07-INDEPENDENT-REVIEW.md`; closure is recorded in
`CK-05C-WB-R4Q-07-REVIEW-CLOSURE.md`. **The review is complete; the milestone
gate is OPEN / NOT PASSED and R4Q-08 is NOT AUTHORIZED.**

- **Writer R4Q-06 append-return:** ACCEPT WITH LIMITATIONS. The explicit event
  fields are captured before session close and returned after commit; the
  regression covers default ORM expiration. Separate review/link commits and
  ambiguous-ack retry idempotency remain outside the demonstrated behavior.
- **Workbench test authority:** ACCEPT WITH CHANGES. The contract validates
  test authority, source path/hash, expiry and a used marker, but it is not
  integrated with ordinary Workbench Apply/Undo; `mark_used` is in-memory,
  candidate binding is only in a separate unused JSON, and path comparison is
  case-sensitive. A supported test-only mutation seam and durable exact-bound
  single-use consumption are required.
- **Fixture B owner records:** current at read-only re-resolution. Capsule
  exact-edit and semantic response projections are `VERIFIED / PROJECTED` in
  `capsule_ck05c_test_20261128`. Writer's structural receipt digest verifies
  in `writer_test`; its semantic review resolves to
  `STRUCTURE_VERIFIED / BLOCKED`, qualification-only, independence
  unverified. Source file remains 102 bytes with raw SHA-256
  `4305ed9e22a40f257efc1eaf678cc0b892ca7f90b945767ef3ba20e1ba23a9e3`.
  Proposal `capsule.24e94dc30a498b161a5c674717c57d4e` remains pending, commit
  and operation null.
- **Transaction path:** normal Workbench accept is
  `/api/conversations/{cid}/proposals/{pid}/accept` through
  `Conversation.accept` → `_canonical_editorial` → journaled `_transact`;
  undo uses the ordinary undo route and conflict-aware journal path. The
  production gate correctly refuses the retained synthetic review. R4Q-07A's
  one-call in-memory gate injection did not qualify this mutation path.
- **Approval:** `tap-r4q07a-b515111844a6` had `used_at=null` and remained
  within its expiry when observed at 2026-11-30 01:00 UTC, but is scoped only
  to R4Q-07A's pre-mutation gate evaluation. It cannot authorize R4Q-08; do
  not reuse it. A fresh approval is needed after the supported seam exists.
- **Production isolation:** ACCEPT. Production Apply does not consult the
  test approval and remains fail-closed.

The existing direct-GitOps R4Q-08 script is not sufficient. Before R4Q-08,
close the Workbench test-authority integration and durable-consumption
findings, then issue a fresh approval bound to the exact fixture, proposal,
candidate/transformation and source bytes. No tests were run by the independent
reviewer; earlier short checks (Writer semantic-review tests 4/4, candidate
admission checks 6/6, test-approval checks 4/4) are prior evidence only. Root
performed read-only Capsule/Writer owner resolution and in-memory byte-hash
calculation. No Apply/Undo, approval consumption, database write, commit,
merge or push occurred. Broad and long test suites were deliberately not run.

### R4Q-07C corrective integration — accepted with limitations (2026-11-30)

Workbench implemented the missing test-only authority connection in isolated
worktree `C:\Projects\workbench-r4q07c`, branch
`codex/r4q07c-test-authority`, based on
`839521208f18e696715fcf51747794f94cd47d76`. Independent reviewer
`/root/r4q07r_independent_review` recommends PARTIAL overall but reports no
remaining code-level blocker for this bounded integration. Findings B, D and E
are closed for the code-plumbing scope with limitations; R4Q-08 remains
**NOT AUTHORIZED** pending its own Fixture B preflight and a fresh exact-bound
approval.

The injected `QualificationTestContext` reaches the ordinary in-process
Workbench `Conversation.accept()` / `Conversation.undo()` path. Approval
binding covers project/conversation/proposal, candidate/transformation,
source/replacement, Capsule responses/packages, and Writer receipts/request.
Canonical disposable-root checks reject traversal and symlink/junction
redirection. A deterministic single-use journal claim is reserved under a
cross-process lock before mutation; expiry is rechecked inside the lock.
Workbench recovery classifies interrupted operations from recorded before/after
bytes, and the approval remains consumed after a durable intent. Undo is bound
to its Apply and must restore the exact prior bytes. Production construction
does not inject this test context, and the retained semantic review remains
`STRUCTURE_VERIFIED / BLOCKED`, qualification-only, independence-unverified.

Focused verification in Workbench:

```text
pytest -q tests/test_test_approval.py tests/test_qualification_transaction.py tests/test_capsule_candidate_admission.py tests/test_service.py
62 passed, 2 warnings, 8.56s
```

The transaction test uses a disposable Git-backed fixture and mocked Capsule
and Writer owner responses with synthetic IDs. It verifies ordinary Apply,
conflict-checked Undo, journal records, commits and exact byte restoration; it
does not resolve or transact against retained Fixture B. Concurrency was
exercised with threads, not separate OS processes; the full Workbench restart
and recovery of a committed operation was not tested. Two warnings were a
third-party AnyIO deprecation and a Windows asyncio pipe-transport warning in
the adjacent service suite. Broad and marked-slow tests were not run. No
database, retained owner record or operational manuscript was accessed or
changed. No commits, merges or pushes were made.

The prior `tap-r4q07a-b515111844a6` approval remains historical evidence only;
it does not authorize Apply/Undo and must not be reused. Issue a fresh approval
only during authorized R4Q-08 preparation, after re-resolving Fixture B owner
records and verifying source bytes. Do not run R4Q-08 as part of R4Q-07C.

### R4Q-08 — authorized preflight blocked before transaction (2026-11-30)

The user authorized the bounded actual-owner Apply/Undo commission. Read-only
preflight re-resolved canonical Fixture B, Capsule projections, and Writer
receipt/review records in `capsule_ck05c_test_20261128` and `writer_test`.
The pending proposal remains `capsule.24e94dc30a498b161a5c674717c57d4e`;
its 102-byte source remains at SHA-256
`4305ed9e22a40f257efc1eaf678cc0b892ca7f90b945767ef3ba20e1ba23a9e3`.

Execution stopped before issuing a fresh approval because the reviewed Writer
web application import fails with
`ModuleNotFoundError: No module named 'writer_runtime.statistics.models'`;
the requested `statistics/models/model_store.py` is absent from the reviewed
`writer-r4q06` worktree. This is a code-level blocker under the commission's
stop condition. No approval was issued or consumed, no Apply/Undo or Git
initialization occurred, and no database, fixture, or production manuscript
was changed. R4Q-08 is authorized but blocked before approval; the historical
“not authorized” text in earlier records is superseded by this status update.
The detailed result and machine-readable evidence are in Workbench's
`docs/reviews/CK-05C-WB-R4Q-08-RESULTS.md` and
`CK-05C-WB-R4Q-08-PREFLIGHT-2026-11-30.json`. R4Q-09 has not started.

### R4Q-08 continuation — bounded transaction completed (2026-11-30)

Following the initial preflight blocker, the user authorized the Writer runtime
repair and continuation under the same R4Q-08 commission. Root cause was the
broad `models/` ignore rule excluding source packages still imported by tracked
Writer code. Seven existing local model source files were recovered into the
reviewed `writer-r4q06` worktree; five statistics files match both `writer`
main and `writer-mission01`, and two scoring files match `writer` main. The
independent reviewer recommended PASS with the limitation that these ignored
source copies have no tracked historical revision. Existing Writer changes
were preserved and no Writer commit, merge, or push occurred.

The guarded Writer app imported and started under `writer_test`; targeted
startup smoke passed, and live read-only project, candidate receipt, and
semantic-review endpoints resolved the expected owner identities. `/desk/health`
was degraded for `artifact report missing`; `/jobs/health` was okay with no
workers started and process-local job/event storage. No inference or mutating
Writer endpoint was called. A formal migration command was not run; the lazy
Models domain uses checkfirst ORM table creation, and no pre-start inventory
exists to prove whether any DDL was issued.

After the fresh actual-owner preflight, the isolated Fixture B repository was
initialized at `content` on `codex/r4q08-fixture`. One approval
`tap-r4q08-b08917700ad043da8cc2bb4cc4bb8eec` was bound to 21 exact fields.
Ordinary Workbench `Conversation.accept()` produced 93 bytes with hash
`1eb514a5d36c287d73d73121346ab874fdc4812f14c17d045714583446d0b907`; ordinary
`Conversation.undo()` restored the exact original 102-byte file and hash
`4305ed9e22a40f257efc1eaf678cc0b892ca7f90b945767ef3ba20e1ba23a9e3`. The
Apply, Undo, and baseline commits are confined to that disposable fixture
repository; Git is clean. The two journal entries bind one approval, and a
replay probe was refused by the durable journal.

Qualification limitation: the retained proposal uses paragraph ID `P1`, but
the live Writer readthrough adapter emits `S1.P1`, so reloading the saved
conversation through default `WriterSource` marks it invalid. The bounded
test harness used Workbench's supported `LocalSource` while Capsule CLI and
Writer HTTP owner calls remained actual and were repeated at Apply. Therefore
R4Q-08 **passes for the actual-owner disposable transaction path** but does not
qualify normal UI readthrough paragraph-ID interoperability or Writer's full
general health. The Writer semantic review remains `STRUCTURE_VERIFIED /
BLOCKED`, qualification-only, independence unverified; it supplied no semantic
or author endorsement. R4Q-09 has not started.

### R4Q-09 — Practical usability and interoperability (2026-11-30)

R4Q-09 is implemented in three isolated worktrees based on the consolidated
baselines: Mission `5c0b1c7`, Workbench `149a9f4`, Writer `a72b9d181`.
Mission's Chapter Editor now opens the current Chapter 03 in Workbench's normal
writing view in the same browser tab. The user-facing action was clicked and
the navigation reached `http://127.0.0.1:7420/#chapter=03-chapter.md`.
Mission's sidebar health badge was stale at that time; its backend health and
ensure-open request succeeded.

Writer readthrough responses now bind spans to the complete normalized
chapter digest. Workbench maps to its local paragraph IDs only when the full
document revision, source span and full text match uniquely. Missing, stale or
ambiguous identity disables Writer-backed editing. Full-byte cache comparison
detects same-size changes with preserved timestamps. Normal Workbench History
loads in the application page and shows the retained Capsule projection,
source identity, Writer structural receipt, semantic review, author-approval
state and blockers as distinct records.

The live Mission Chapter Editor reports the source and metadata digests,
repository CLEAN, unsaved editor state UNOBSERVED, metadata VALIDATED, pattern
observations 42, cruft observations 0, complexity observations 59,
MRI UNKNOWN/BLOCKED, Evidence and knowledge-state NOT_ASSESSED, workflow
DESIGN_ONLY. The normal Workbench Chapter 03 view rendered 67 editable
Writer paragraphs and reported Writer connected. The read-only Fixture B
history view showed four records (conversation, proposal, Applied, Undone),
the exact projected source/replacement and rationale, and its current blocked
status: semantic review BLOCKED / independence UNVERIFIED, author approval
PENDING, application ineligible. Its original paragraph bytes remain restored.
No transaction was repeated.

Limitations are material. Fixture B's retained proposal uses historical ID
`P1`; it is not rewritten, and Fixture B's project is absent from the Writer
catalogue. The original raw Capsule response is unavailable; the recorded
package digest fails Capsule integrity verification. A prior Writer receipt
report is refused because its retained `workbench.editorial-link/2` record
does not match Writer's current schema; it was not retried. No controlled
reassessment, assessment-reuse check, new proposal application, semantic
endorsement or author approval was performed. Therefore the identity,
startup/communication and normal browser workflow are demonstrated, while
assessment freshness/reassessment is NOT QUALIFIED. The editor prepares a
practical read-only path toward the real question but does not authorize
R4Q-10.

Focused verification: Mission Publishing/handoff/sidebar tests 17 passed;
Mission production frontend build passed; Workbench
`test_writer_source.py` + `test_history.py` 29 passed (one Pytest
deprecation warning); Writer readthrough/concern tests 11 passed (AITest
reused verified evidence for this snapshot/plan). Long and broad suites were
deliberately deferred. Full details and runtime notes:
`C:\Projects\workbench-r4q09\docs\reviews\CK-05C-WB-R4Q-09-RESULTS.md`.

Independent review completed with recommendation **ACCEPT WITH CHANGES**.
The reviewer found no code-level blocker in paragraph identity handling,
history display or Mission handoff. The reviewer left P2 open because the
requested desktop and narrow screenshots were shown inline but were not saved
or linked as persistent evidence files. The browser's URL policy blocked the
proposed local save route, and the local capture receiver could not bind.
This deliverable remains outstanding; R4Q-09 is not yet accepted. See
`C:\Projects\workbench-r4q09\docs\reviews\CK-05C-WB-R4Q-09-INDEPENDENT-REVIEW.md`.

No commits, merges, pushes, operational database writes, migrations,
authoritative manuscript changes, model inference, external submissions, or
approval bypass occurred. R4Q-10 has not commenced.

Detailed evidence: Workbench `docs/reviews/CK-05C-WB-R4Q-08-RESULTS.md` and
`CK-05C-WB-R4Q-08-PREFLIGHT-2026-11-30.json`. The initial
`BLOCKED BEFORE APPROVAL` section above is historical and is superseded by this
continuation result.

### R4Q-09C continuation update (2026-11-30)

The preceding R4Q-09 text records the initial findings and is superseded by
the following current outcomes:

- **Capsule:** The raw exact-edit response and retained package are intact in
  `capsule_ck05c_test_20261128`. The stored package digest matches the earlier
  canonicalization profile that included `local_capsule_artifact` and
  `retention`. Capsule's later implementation intentionally excludes those
  host-local envelope fields, which explained the mismatch. A narrow legacy
  hash verifier was added in `C:\Projects\capsule-r4q09`; owner resolution and
  exact-edit projection return `VERIFIED / PROJECTED` when the read-only owner
  adapter is explicitly configured for the test database. The existing
  Workbench :7420 process still has a DSN naming operational `capsule` while
  expecting `capsule_ck05c_test_20261128`, so its safety guard refuses the
  owner call. Its Workbench home also points at Fixture B while its book root
  is Distillation. That mixed state was not restarted or repointed; live UI
  integration is not yet repaired. No history was mutated and no migration
  was run.
- **Writer:** Current Workbench Capsule candidates emit
  `workbench.editorial-link/2`, which differed from Writer's supported `/1`
  finding/evidence chain. Writer now has a separate strict `/2` receipt shape
  with source freshness and candidate-hash binding. It records actual Capsule
  and Writer identities without inventing Writer finding fields. Focused
  receipt and route checks passed; no historical event was replayed.
- **Mission:** A stale observation with last-known healthy state had been
  displayed as “Unavailable.” The sidebar now describes it as “Last seen
  healthy,” and successful Workbench open refreshes the health observation.
  A live health check returned HTTP 200 and Mission reported
  `running/healthy`, `stale=false`.
- **Assessment freshness:** Still NOT QUALIFIED. The known disposable Fixture
  B is absent from Mission and Writer project catalogues; there is no shared
  registered disposable chapter. No new project/fixture was fabricated and
  authoritative Distillation was not edited.
- **Screenshots:** Still outstanding. No PNGs were persisted. The owner can
  capture desktop 1440×900 and narrow 390×844 from
  `http://127.0.0.1:5173/projects/distillation/publishing?tab=chapter-editor`
  and save them as `CK-05C-WB-R4Q-09-desktop.png` and
  `CK-05C-WB-R4Q-09-narrow.png` in
  `C:\Projects\workbench-r4q09\docs\reviews\evidence`.
- **Author operation:** Chapter 03 revision remains
  `sha256:04681e7525cd275c57a1b26453b1a28752be130de420b78bed4c7362b7c10bab`.
  The candidate passage is the opening compatibility paragraph (lines 40–46),
  covering signal, interface/output compatibility, capacity, budget, and
  source/artifact permission. Mission can hand off metadata and research
  prompts; it does not yet expose the exact-edit `chapter.improve_readability`
  process. Workbench resolves an already-retained response and can prepare a
  semantic-review package, but the workflow remains `DESIGN_ONLY`.

Independent delta review recommends **ACCEPT WITH CHANGES** for code, with no
code blocker. Its schema-precision suggestion was incorporated: receipt
freshness now requires both typed SHA-256 source fingerprints; review status
fields are bounded. Persistent screenshots, assessment freshness, and the
exact-edit prompt handoff remain open. **R4Q-09 remains unaccepted; R4Q-10 is
not authorized to begin.** Focused test/build details and the walkthrough are
in the linked R4Q-09 results report above.

### Cross-application readiness practice — recorded for future integration work

Component tests alone do not establish that an application can start and
communicate with its actual owner/store. For future cross-application
acceptance, record the smallest relevant application-level startup, health,
store-identity, and owner-interface check. Report degraded health explicitly;
keep the smoke narrow and avoid enabling background inference or unrelated
workers.

| Application | Minimum readiness evidence |
|---|---|
| Writer | Complete web app import/startup, health, actual database identity, and required owner endpoints |
| Capsule | Package imports, guarded database identity, and response projection |
| Workbench | Application construction, project catalogue, and transaction availability |
| Worker | Health, executor availability, and configured model routes |
| ALIVE | Journal availability, ingestion, and replay |
| Next | Application startup, store connectivity, and research interfaces |
| Improve | Application startup and assessment handoff |
| Stephanie | Startup, memory connectivity, and supported operation discovery |
| Mission | Backend availability and actual application connectivity |

This is a recorded acceptance practice, not a claim that these checks have
already been implemented as AITest/Mission Control automation. R4Q-08 exercised
the Writer, Capsule, and Workbench portions only.

### R4Q-MASTER continuation (2026-11-30)

The new commission authorized a shared disposable project and separate
qualification runtime. `r4q-master-qualification` is registered in Mission's
existing `mc_qualification` database at schema 54 and in the isolated Writer
and Workbench configurations. Its chapter is
`C:\Temp\r4q-master-qualification\book\content\03-chapter.md`, final byte SHA-256
`35ac86b7dc6cb2f3ff89d5c78029de4bd837adb5e1814fdb5f8ce1bc6dd2f372`.
The existing operational databases and Distillation manuscript were not edited.

Mission 8791 retained a controlled assessment sequence against that fixture:
`pubass:eeb614b12659` was current, became stale after a direct disposable edit,
`pubass:f3acb04b6c4e` bound the changed source, and
`pubass:6df7d1cb992e` bound the exactly restored source. The changed result
became stale after restoration. All three assessments are
`NOT_YET_ASSESSED` for publication readiness; this is freshness evidence, not
an editorial quality verdict. Evidence is in
`C:\Projects\workbench-r4q09\docs\reviews\evidence\R4Q-MASTER-assessment-current-revision.json`.
The older running Mission code reused stale matching records unless `force=true`;
the corrected implementation retains stale history and creates a new result.
Its freshness refresh also recomputes Workbench's input manifest, so changed
metadata or other reported dependencies cannot stay current through comparison
of two stored fields. Focused lifecycle tests passed, but the corrected version has not run as a
server because automatic approval review rejected both stopping 8791 and
launching a replacement process. The review supplied only “blocked by policy.”
The chosen freshness policy is conservative: once an assessment has been
observed stale, that record and its approvals remain historical. Restoring the
same chapter bytes creates a new assessment because other dependencies may have
changed. Idempotence applies only to a currently verified assessment.

Mission's updated Chapter Editor code resolves the shared fixture and metadata,
and a direct read-only owner check found Writer chapter and metadata identities
`AVAILABLE` with matching SHA-256 values. Writer 8011 is live with a temporary
qualification registry shim. A bounded Writer owner fix in
`C:\Projects\writer-r4q-master` makes its frozen metadata registry setting honor
`WRITER_PROJECTS_FILE`; focused tests passed, but this code is not the live
8011 process. The reusable Writer/Workbench and Mission qualification launchers
are `C:\Projects\workbench-r4q09\scripts\start_r4q_master_qualification.ps1`
and `C:\Projects\workbench-r4q09\scripts\start_r4q_master_mission.ps1`.
They are syntax checked but have not run together with the corrected code.

Workbench now has a selected-paragraph Capsule exact-edit prompt and manual
response import path. Preparation refuses local fallback paragraphs when
Writer-backed identity is unavailable. A direct isolated call retained package
`sha256:d904a89c33f04ad4aab1241a449e2190c292aaa84628ee26412b90b410ded49c`
for the fixture's P1 and current chapter revision, without inference. The
corrected HTTP route, import, pending proposal, and browser flow remain unrun:
automatic approval review rejected restarting isolated Workbench 7422 after
its old process stopped. The existing 7420/7421 instances were untouched.
See `C:\Projects\workbench-r4q09\docs\reviews\R4Q-MASTER-WORKBENCH-RESULTS.md`.

The independent review accepts the bounded code changes, including the fix that
refuses a freshness refresh when Workbench preflight is temporarily unavailable
instead of falsely and permanently staling the assessment. Four directly
targeted publication lifecycle tests passed after that correction. The reviewer
also noted a pre-existing inconsistency when the manuscript snapshot itself is
unavailable: assessment staleness was recorded without staling its approvals.
That path now stales the linked approvals too; a targeted test passed and a
narrow independent review found no new material issue. The desktop and narrow screenshots are still not
persisted. **R4Q-09 remains operationally unaccepted and R4Q-10 has not begun.**
The R4Q-MASTER code was subsequently merged into the four local `main` branches
at the owner's request. This does not constitute operational acceptance: the
normal `mc` processes were already running from their earlier imports, and the
qualification ports 8011/7422/8792 remain down. No paid inference,
authoritative manuscript edits, database recreation, restoration, or migration
were made under this commission.
