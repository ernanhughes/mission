# CK-05C-WB-R3 — Convergence report

**Disposition: CK-05 remains BLOCKED. CK-06 has not started.** The original
R3 convergence assessment below preserved the retained synthetic P5 candidate
as engineering evidence and redirected editorial work to a real, bounded
question in Distillation Chapter 03. The 2026-11-29 implementation addendum at
the end records a bounded Writer/Workbench receipt implementation and an
additive migration on `writer_test`; it does not claim CK-05 acceptance.

## Evidence retained

The positive Workbench admission of the retained Capsule response remains valid
engineering evidence: the exact response was owner-resolved and bound to
canonical P5 as a pending proposal, while Writer validation, semantic review,
author approval and application stayed blocked. The P5 inversion is retained as
a synthetic regression fixture. The author recommends the original wording;
the inversion has no established editorial benefit and was not re-reviewed or
submitted to a model.

The paired full-book Writer reports remain `WARN / REVIEW` with the same Medium
`SUSPICIOUS_FENCE_CAPTURE` at lines 438–475, outside P5. They do not establish
candidate-specific validation, and the warning has not been converted to
`PASS`. The candidate remains `NOT_RUN` / NOT QUALIFIED. Existing receipts and
review records are linked from the CK-05 implementation ledger and the
Workbench R1/R2 dossier; no evidence was reproduced here.

## Missing Writer/Workbench contract

Writer's current `ValidationDomainFacade.validate_text_to_report` validates a
text snapshot and records its source hash. `ValidationReportDTO` has generic
`meta`, but no candidate-specific identity contract or owner-side checks for a
transformation. A caller-populated `meta` object would not be authoritative.
Writer's PUB-06 `publication_transformation` record is hash-bound to its own
plan workflow; it is not a general receipt for external candidates. Workbench's
`_canonical_editorial` re-resolves a current Writer finding/report and requires
`finding_id`, `report_id`, `code`, `chapter_id`, `canonical_fingerprint` and
`source_fingerprint`. A Capsule/author/knowledge-origin candidate may have no
Writer finding, so attaching a fabricated finding or setting a caller-owned
eligibility flag would be invalid.

### Minimal compatible contract proposed

Add a Writer-owned, immutable candidate-validation receipt and a read endpoint.
Creation must happen through Writer after Writer reads its own canonical
project/chapter source. Use a versioned additive migration for receipt storage;
do not overload generic validation-report metadata as an authority record.

The receipt binds canonical project/chapter IDs, source and resulting document
fingerprints, exact original span (declared coordinate system), exact original
and replacement text/byte fingerprints, a transformation identity over those
fields, a typed origin envelope and resolved owner reference, optional Writer
finding references, validation profile/version, assessment and Evidence
references, per-dimension results, an overall candidate result, limitations
and an immutable receipt ID.

Writer verifies that the source is current, the exact span matches, the
replacement produces the declared resulting document, and the same profile has
run on the candidate. It reports structural validation separately from
technical correctness, semantic preservation, Evidence grounding, reader
benefit and editorial value. Unknown dimensions stay `UNKNOWN`; deterministic
preflight cannot claim them. Paired reports retain all inherited findings and
the original `WARN / REVIEW` state. Candidate-specific deltas may classify the
fence warning as inherited and unchanged, but must not erase it or recast it as
a pass.

Workbench adds a receipt-backed branch to the existing canonical editorial
check: it fetches the receipt from Writer, compares every bound identity with
the immutable proposal and current source, and resolves the origin with its
owner. Capsule, Worker, Workbench author-observation and knowledge-assessment
origins each require owner-specific resolution; an unsupported resolver yields
`UNKNOWN` and blocks application. A real Writer finding remains optional. The
branch rejoins the same exact-snapshot journaled Apply/Undo transaction; it
does not add a mutation path.

The receipt is only the Writer-owned structural/identity gate. A separately
stored independent semantic review and a real author approval must bind the
same transformation identity. Existing Workbench gates remain required; a
Writer receipt or positive detector/verdict flag is not sufficient to apply.
Worker-origin resolution remains separate and must use the Worker owner, not
caller-asserted provenance.

This is the bounded design deliverable allowed by the commission, not an
implementation or acceptance claim. The cross-owner persistence and Apply
boundary need implementation with disposable fixtures, focused tests and the
existing independent-review gates before the contract can be considered
qualified.

## Ch03 opportunity review

The chapter remains frozen at logical SHA-256
`04681e7525cd275c57a1b26453b1a28752be130de420b78bed4c7362b7c10bab`.
Metadata raw-byte SHA-256 is
`d3ab7fbc8598b2c21d91775cb905c158011d4e3f0c5a1cc498b7ddbcff90af1e`.
The recorded 42 pattern matches, 59 complexity signals and seven needs-evidence
records are diagnostic/evidence-join observations, not defects. Rechecked
complexity is 50 medium, 7 high and 2 low (30 observations, 29 candidates).
Six high CX10 signals land on short reference entries at lines 557–567; the
remaining high CX10 signal is the formula introduction at lines 153–157 (“A
simple descriptive ratio is”). Neither is a strong editing target.

| Candidate | Exact passage/location | Existing observation | Why inspect it; confidence and acceptance |
|---|---|---|---|
| **Selected: five-condition overview** | Ch03 lines 40–44: “A viable pair needs a teaching signal that / the student can use, architectures and output spaces that can be connected, a / student with enough effective capacity for the target behaviour, a training / budget that makes the comparison meaningful, and permission for every source and / artefact involved.” | Medium `expository_overload` observation spanning lines 35–52; the opening sentence is excluded from the task. | The sentence combines usable signal, interface compatibility, capacity, budget and permission. Later sections treat them in distinct places (compatibility lines 270–331; capacity lines 143–150 and 205 onward; query/training constraints in cases A/C; rights lines 495 onward). Author-identified conceptual question; detector is a lead, not confirmation. Accept only a precise, justified improvement to scope/grouping/signposting, preserving all five conditions; otherwise return identical text as `NO_CHANGE`. |
| Opening setup | Lines 12–25: “Two models can each be excellent and still be useless as a pair. If token id 42 is `cat` in the teacher's vocabulary and `the` in the student's, a loss that matches teacher logit 42 to student logit 42 compares different units, however good either model is. If the teacher is reachable only through a service whose terms restrict using its outputs to train a competing model, its accuracy does not settle whether it can be used at all. A distillation system has two roles. The teacher supplies supervision, and the student is trained to acquire the target behaviour. The words sound simple, but a distillation project can fail at the pair rather than at the loss. The teacher may be accurate but inaccessible; the student may be too small for the teacher's function; the output spaces may not line up; the tokenisers may assign different meanings to the same index; or the teacher may be technically available but not permitted for the intended use.” | High `EXPO_COMPRESSION` observation at lines 12–35; a stable observation ID was not present in the retained report excerpt. | It introduces technical and permission examples before defining teacher/student, but previews the chapter thesis. Review whether the sequence helps; no defect is confirmed. Accept only with a concrete comprehension problem and bounded remedy. |
| Teacher-property explanation | Lines 54–77, starting “The teacher role carries several properties that must be recorded separately” and listing identity/version, architecture/parameter count, task accuracy, calibration/error structure, access regime and rights, followed by paragraphs distinguishing accuracy from quality and role from rank. | High `expository_overload` observation around lines 54–77; exact stable observation ID was not recovered. | A list may be deliberate taxonomy work and later paragraphs explain distinctions. Review only for a missing connection or ordering problem, not the presence of many items. No defect or remedy is established. |

The seven needs-evidence records remain unresolved joins, not verified
unsupported claims: repository example at lines 430–434 needs `repo_files`;
E1 table at 342–350 and compatibility case at 383–388 need `ledger_claims`;
code block at 438–475 and code/test narrative at 482–488 need `ledger_claims`;
rights/data text at 497–500 needs `ledger_claims`; and the figure at 260–261
needs `artifact_revisions`. The chapter metadata's argument/Evidence links are
marked AI-inferred and are not independently verified. MRI remains
`UNKNOWN/BLOCKED`; Evidence/knowledge-state/Workbench joins remain unqualified.

## Prepared Capsule prompt

The existing `chapter.improve_readability` process v1.1 was used with the exact
selected sentence, full chapter and metadata fingerprints, bounded chapter
context, and explicit uncertainty and preservation constraints. The rendered
prompt and JSON package are in `prompts/`:

- `CK-05C-Ch03-compatibility-review-prompt.md` — readable prompt for owner
  inspection and manual use.
- `CK-05C-Ch03-compatibility-capsule-package.json` — Capsule package, source
  snapshot, contributors, limits and rendered prompt.

Package digest: `sha256:763d4254738d0e63f76e724029f64c8170c6f9f492dc8060496eaf013df2e4eb`.
Rendered prompt digest: `sha256:5bed0c489f84f5aa3cdddb5ff492f75f109076cf1f76b5f6b3cde4c4468602ea`.
Selection fingerprint: `sha256:95b3275b9be8d03813a9fc6f05d18772eb77369cbe4e6d94001f430abd776ebf`.
The package reports no omitted contributors and incomplete context `false`.
Capsule retention was explicitly disabled; the full local artifact is in
`C:\Temp\ck05c-wb-r3-20261128\capsule-artifacts`. The package is classified
`internal` and requires a separate explicit decision before external handoff.
It was prepared locally with `--no-persist`; no Capsule database write,
inference, model call, external submission or response import occurred.

## Remaining qualification and next work

- Valid-candidate Workbench browser inspection remains outstanding. The prior
  UI startup was rejected by automatic tool review; no alternate launcher was
  used. Use the manual isolated inspection instructions in the Workbench R2
  review dossier when the UI is available. Narrow-width navigation clipping
  remains recorded.
- The Writer receipt and Workbench receipt-backed Apply boundary are proposals
  only; no code or schema changed. Candidate-specific Apply/Undo remains
  outstanding. Preserve exact-identity, tampering, stale-source, missing
  validation and missing-approval refusal cases in future disposable tests.
- Worker-origin resolution, actual chapter knowledge joins, independent
  semantic assessment and author approval remain separate outstanding gates.
- At the original report stage, the fast Workbench suite remained incomplete
  from an AITest timeout after 18 tests. Later implementation-stage attempts
  are recorded below. No long suites ran.
- No operational database, Capsule history, manuscript, metadata, Worker
  runtime or production service was changed. No commit, merge or push occurred.

**Disposition at original report time:** CK-05 remained **BLOCKED**. CK-06 was
**NOT STARTED**. The following implementation addendum updates engineering
status only; it does not claim an intellectual improvement.

## 2026-11-29 implementation addendum — candidate validation contract

Writer now owns `writer.editorial-candidate-validation/1` receipts. Writer
re-reads the registered source, checks its logical fingerprint and exact
Unicode-codepoint span, derives the candidate document identity, runs the same
preflight profile before and after, and records introduced findings separately
from inherited findings. Profile `WARN / REVIEW` remains visible and is not
rewritten as `PASS`. The receipt carries a typed origin reference and
transformation identity, but explicitly does **not** claim origin resolution,
semantic preservation, technical correctness, Evidence grounding, editorial
benefit or application eligibility.

Workbench can request such a receipt for an already owner-resolved Capsule
candidate. Its Apply-time check re-resolves the Capsule projection and fetches
the immutable Writer receipt with current-source freshness before constructing
the existing canonical editorial journal snapshot. No Writer finding is
fabricated. The existing Workbench Apply/Undo transaction remains the sole
mutation mechanism. Cached `application.eligible` values are ignored. Missing
or unbound independent semantic review still blocks before mutation, and the
author's explicit Accept action remains the approval step.

The additive Writer receipt migration v1/v2 was applied and replayed only on
the authorized `writer_test` database (`writer` remains untouched). Its v2
trigger definition was inspected; PostgreSQL rejected UPDATE, DELETE and
TRUNCATE, and each fixture transaction rolled back with no row remaining.
Separate committed-session PostgreSQL receipt round-trip remains unqualified.
Writer focused tests passed 13/13 when run directly because the AITEST observer
inventory selected zero newly added Writer test nodes. Workbench candidate
tests passed 15/15 under AITEST. The adjacent proposal/apply scope timed out
after 37 passes with no failures. The final required fast-suite attempt timed
out after 19 selected tests passed with no failures; both comprehensive scopes
remain incomplete. Writer app startup
could not be qualified in this local environment because its startup import
chain lacks dependencies; the base worktree also failed its nearest startup
import test on a missing module.

The first independent review rejected the implementation for four findings.
The first re-review found one remaining P2: migration qualification did not
reject disabled triggers or malformed index shapes. The implementation now
checks enabled trigger states, exact valid/ready btree definitions, receipt
uniqueness, primary key and NOT NULL columns. A PostgreSQL refusal test
temporarily disabled the trigger and renamed an index inside rollback-only
transactions; both states were rejected. Final independent delta review
completed with code-scope ACCEPT after all findings were closed. Workbench also
requires an owner-resolved semantic-review record
instead of trusting proposal metadata, fully compares the current Capsule
projection to stored origin identity, and adds receipt tampering/staleness and
forged-review refusals. Capsule is the
only Workbench origin resolver in scope. Writer-finding, Worker,
author-observation and knowledge-assessment owner resolution remain
outstanding. No semantic-review owner is configured, so Apply remains blocked.
No successful Apply/Undo, browser inspection, model inference, external
submission, manuscript change or operational migration occurred. The P5
inversion remains a synthetic regression fixture with no established editorial
benefit. The prepared Ch03 prompt and opportunity review remain the practical
editorial handoff; they do not establish an actual improvement.

**Current disposition:** CK-05 remains **BLOCKED**; CK-06 remains **NOT
STARTED**. See the Workbench `docs/reviews/CK-05C-WB-R3-RESULTS.md` and
`docs/reviews/CK-05C-WB-R3-INDEPENDENT-REVIEW.md` for the code-level results and
review record. Full fast-suite evidence, valid-candidate browser inspection, semantic-review owner integration
and author acceptance remain open.
