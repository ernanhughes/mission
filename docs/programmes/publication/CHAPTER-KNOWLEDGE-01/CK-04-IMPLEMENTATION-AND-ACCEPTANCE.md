# CK-04 — Capsule Response Lifecycle and Governed Intellectual Improvement

Date: 2026-11-27  
Status: **Implemented and deterministically qualified with explicit limits.** Genuine external response qualification and author acceptance remain pending.

## Outcome

Capsule now retains exact rendered prompt packages and multiple immutable raw responses in PostgreSQL. Stephanie exposes package inspection, paste/file import, reported provider/model fields, response inspection and lifecycle assessment in the same contextual panel opened from Mission's Chapter Editor. The Chapter Editor labels the return journey and states its no-inference/no-auto-application boundary.

The package digest binds the full immutable package, including its exact prompt and `stage.prompt_digest`. A separate rendered-prompt digest is verified when the package is stored. Responses bind to the selected package digest and have their own content digest. Exact duplicate content for the same package resolves to the existing response; distinct content creates another candidate. Lifecycle assessments append events and never rewrite the package or raw response.

## Persistence and isolation evidence

- Capsule migration 003 adds `prompt_packages`, `prompt_responses` and `response_events`. It is additive and uses the existing `capsule.schema_migrations` mechanism.
- Migration 3 first passed against the isolated `capsule_qualification` database. Migrations 4 and 5 add database triggers rejecting UPDATE, DELETE and TRUNCATE on prompt-package, raw-response and lifecycle-event rows; the isolated PostgreSQL qualification checks all three mutation classes.
- On the operational `capsule` database, migration 3 was applied after confirming database/schema/user identity. Existing Capsule materializations remained at 23 rows, with the same sorted `(capsule_id, content_digest)` identity digest before and after: `sha256:b6438584f7ca69d20ab9ce60c027c9c6c562b2de11165e52eb89d64675078409`.
- The operational package and response tables were empty immediately after migration. CK-04 deterministic reference records described below were then added for the integrated workflow demonstration.
- After independent review, migrations 4 and 5 were applied to the intended operational capsule database (current_database=capsule, schema/user capsule). Versions 1–5 are present. The pre/post migration-5 materialized history remained 30 rows with identity digest sha256:89582599c060350b7881c0a03b9aba1bc6fcc0e91ffd5bddae7edbbce4ed54a2; existing CK-04 package/response records remained present. PostgreSQL trigger rejection of UPDATE/DELETE/TRUNCATE is qualified on the isolated database.
- Isolated PostgreSQL integration qualification confirmed package digest checks, exact duplicate idempotency, two distinct responses for one package, raw content integrity, event history and inert treatment of script-like text. No inference ran.

The historical CK-03 research run remains unqualified for response import because its exact rendered prompt digest cannot be recovered from the retained handoff artifact. CK-04 prepared new packages with exact prompt identity instead of reconstructing the old prompt.

## Retained deterministic reference packages

All packages below were prepared from the controlled local Chapter Editor or local Capsule CLI. Dispatch was `not_dispatched`; no provider was contacted and no inference occurred.

| Process | Subject/revision | Prompt package digest | Rendered prompt digest |
| --- | --- | --- | --- |
| `chapter.metadata.generate` v1.0 | `distillation-03-chapter` / `sha256:04681e7525cd275c57a1b26453b1a28752be130de420b78bed4c7362b7c10bab` | `sha256:bd3fdebb75bf68e5a3f78e494ab1292d7ac072ef1b8ffdda51fe69698de2f227` | `sha256:f8edb5c8d17cd2fd5ee65fa14be9fcdf1a07b5b70a10e72595133b16989e105c` |
| `chapter.research.discover` v1.0 | `distillation-03-chapter` / same source revision | `sha256:05dacdbed3ca876e303f9c3e93a8982791d5f445278fd54798ef48e2aefe69ee` | `sha256:9c4fc42b087d255fae5e2eab83f1624a0c2b0c7304cd1d98708c69e91349b1ce` |
| `repository.review` v1.0 | `capsule` / working tree commit `66dbb2c259320ed739f178e37b6c93499237ec46` | `sha256:c88647f983f4d2f0b8d453e7458d483e72b6044ea0ac284588f44dbd0f697c7d` | `sha256:7124f596cb44a023476484fc65758e6614447a7158baaf30d9b764ed4eb3ab56` |

The two chapter packages came from Mission's live controlled Chapter Editor snapshot. The repository package demonstrates that package/response persistence is not coupled to chapter identifiers.

## Deterministic response demonstration

Synthetic fixtures were imported through the running prompt-only Stephanie host and persisted against the exact selected package. The integrated live Chapter Editor → Stephanie import retained both an invalid-shaped research response (`rsp_4eb4e5d26dc84710bd587b11b5afd5ba`) and a structurally valid three-source candidate (`rsp_55789c89465b4cfc848fac8827d48a8d`) for package `sha256:895366659e880ea531b104a3e15b09c23fb466ac453c57ae4b34632a0f9a1a60`. The valid candidate received a separate content digest, remains inspectable alongside the invalid response, and labels every source `UNVERIFIED` despite one fixture claiming `VERIFIED`. The broader deterministic fixtures cover valid metadata-shaped YAML, malformed YAML, a wrong chapter number, an exact duplicate, a deliberately stale host revision, an incompatible selected process/package pairing, a generic repository review and malicious-looking inert text.

- The metadata candidate parser extracts the contract candidate; Writer is the only semantic metadata authority. The Writer loopback service was not running during the live host demonstration, so the recorded domain status is `UNAVAILABLE`. Writer's deterministic schema/domain validator was separately qualified by focused tests for valid, invalid and wrong-chapter candidates; it reports `writes: false` and `model_calls: 0`. It echoes the supplied source revision and does not verify it against the current chapter.
- Research candidates are retained as `UNVERIFIED`, including candidates whose synthetic response claims `verified`. No URLs were fetched. Writer's response-to-Evidence adapter is unavailable, so evidence authority remains unqualified.
- Freshness remains `UNKNOWN`: a match or mismatch against request-supplied context is recorded only as a diagnostic comparison because the context is not signed or checked against a live source-owner revision. The stale-context fixture does not represent a live manuscript edit. Previous `CURRENT`/`STALE` assertions from all synthetic imports were superseded by appended `UNKNOWN` events after review; all 11 retained responses now report latest freshness `UNKNOWN`.
- The incompatible case retained the raw response against the explicitly selected package and recorded `INCOMPATIBLE`; it did not silently rebind.
- The malicious-looking response is shown and retained as text. It was not evaluated, executed, or interpreted as an instruction.
- Workbench's existing candidate bridge requires a Writer-produced candidate, a passing independent verification result and a Worker dispatch ledger that binds the exact replacement bytes. A manually returned Capsule response supplies none of those attestations. No false dispatch provenance was manufactured; research-aware candidate creation remains blocked pending an owner-backed adapter and valid review evidence. No proposal was applied.

## Independent review and corrections

An independent read-only review identified that freshness was being promoted from unsigned caller-supplied context and that database append-only behavior relied only on application conventions. Both findings were corrected:

- Stephanie now records `UNKNOWN` freshness. Any equality or mismatch against caller-supplied context is retained only as a diagnostic; no live source-owner revision or signed attestation is available.
- Capsule migration 4 installs database triggers rejecting UPDATE/DELETE against prompt packages, raw responses and response lifecycle events. The isolated PostgreSQL integration check attempts UPDATE, DELETE and TRUNCATE mutations and confirms rejection.
- Writer's deterministic metadata endpoint validates candidate YAML and chapter identity, echoes the supplied source revision, and does not compare it with the current chapter. That limit remains explicit.

Freshness and row-level immutability were accepted in independent re-review. The final independent read-only re-review confirmed the truncate guards are installed and effective; no material findings remain.
## Acceptance matrix

| Capability | Implementation | Deterministic qualification | Genuine response | Author acceptance |
| --- | --- | --- | --- | --- |
| Capsule package and raw response persistence | Complete | Isolated PostgreSQL test and operational additive migration; prior Capsule IDs/digests unchanged | Not attempted | Pending |
| Stephanie package selection, paste/file import and inspection | Complete | Live integrated Chapter Editor import retained invalid and valid candidates for one exact package; both inspectable | Pending owner-operated return | Pending |
| Metadata response contract and Writer candidate validation | Complete | Parser tests and Writer route tests; live Writer service was unavailable | Pending | Pending |
| Research dossier and source authority | Complete for structure/retention | Synthetic dossier retained; verification remains `UNVERIFIED`, no network access | Pending evidence-owner adapter | Pending |
| Generic process reuse | Complete | `repository.review` package and response persisted without chapter-specific storage | Pending | Pending |
| Workbench candidate proposal | Adapter not qualified | Explicit bridge preconditions inspected; no proposal fabricated or applied | Blocked on independent verification and exact Worker ledger binding | Pending |
| Revision-aware projections | Partial | Package/context comparisons recorded only as diagnostics; latest freshness remains UNKNOWN | Pending real changed-source return | Pending; broader invalidation is CK-05 |
| Accepted intellectual improvement | Not implemented in this milestone | No manuscript or metadata writes; author/application states remain unaccepted/unapplied | Not attempted | CK-06 |

## Focused verification

- Stephanie: `tests/test_response_assessment.py`, `tests/test_sis_context_handoff.py` and `tests/test_sis_prompt_host.py` — 14 passed after the final fixture correction; these are focused checks. Python compilation passed.
- Capsule: focused process configuration and attachment checks — 3 passed, 18 deselected. The long process execution corpus was intentionally skipped.
- Capsule PostgreSQL: `tests/integration/test_prompt_response_lifecycle.py` against `capsule_qualification` — 1 passed. It is marked `integration` and `long` so it does not enter routine runs.
- The adjacent `tests/integration/test_postgres_store.py` migration/history test was attempted and failed in its process-run listing assertion: the shared qualification database contains earlier test rows with invalid configuration-integrity metadata, which `list_recent()` rejects. This is separate from response migration coverage; no database cleanup was performed. It remains a qualification limitation.
- Writer: `tests/web/test_metadata_technical_routes.py -k candidate` — 2 passed, 11 deselected; focused validation only.
- Mission backend `backend/tests/test_chapter_editor.py -m 'not long'` — 8 passed, 1 deselected. Frontend `Publishing.test.tsx` and `StephaniePanel.test.tsx` — 14 passed. The commission-required long handoff test was intentionally deferred.

## Operating the real return journey

1. In Mission Control, open **Distillation → Chapter Editor** and choose **Prepare research discovery prompt** or **Prepare metadata prompt**.
2. In the contextual Stephanie panel, inspect the original package digest, source revision and rendered-prompt digest. Copy the prompt manually only after reviewing the classification and destination.
3. Run it yourself in the chosen external intelligence. Do not treat provider/model labels as verified; enter them as reported metadata when returning.
4. Return to the same Stephanie panel. Paste the returned text or choose a local `.txt`, `.md`, `.json`, `.yaml` or `.yml` file. The exact package created in this panel is selected explicitly. Historical packages can be loaded and selected by digest.
5. Select **Retain response**. Inspect the raw record and lifecycle events. `VALIDATED` is not acceptance. Research sources remain `UNVERIFIED` until Writer's evidence owner validates them. Metadata remains a candidate until Writer validation and a separate author decision.
6. No response is applied to manuscript or metadata by this workflow. A later governed proposal requires a qualified Workbench path and an explicit author decision.

## Remaining milestones

- **CK-05:** broader revision-aware dependency invalidation, integrated source freshness projections and the evidence/knowledge-state joins that remain unqualified. Do not infer MRI.
- **CK-06:** one independently reviewed, evidence-backed, author-accepted improvement with a governed application and affected reassessment. No whole-chapter rewrite by default.
- **CK-07/08:** only after repeatable single-chapter acceptance, pilot priority books and then portfolio reuse.

The twenty-stage workflow remains design-only. Production FABRIC, publication, broad knowledge-graph completion, inference, external submission, commit and push are outside this milestone.
