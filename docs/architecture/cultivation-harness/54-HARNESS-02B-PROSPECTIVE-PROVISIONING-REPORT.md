# HARNESS-02B — Prospective Work Outcome provisioning report

**Recorded:** 2026-12-05  
**Authorization:** Owner message preserved in [document 53](53-HARNESS-02B-PROSPECTIVE-PROVISIONING-AUTHORIZATION.md), SHA-256 `9FE9D1127E43768B858ADEBBD78C5BC6903F75A5C5C94EE81875120E6D9BCE2F`.  
**State:** One exact proposal is waiting for a genuine human decision in Mission. No model work has started.

## Result

Mission now has a prospective Work Outcome path using the existing Work Outcome tables. It creates a distinct prospective episode, the explicit owner-directed objective, the imported Writer evidence, and a version-pinned corrective proposal. This does not claim that the prospective episode was observed in historical activity. Reconstruction excludes prospective records from its historical upsert and preserves their source associations.

The live operation created:

| Record | Identifier | State |
|---|---|---|
| Prospective episode | `ep:prospective:c7c59fc9e738641141b4bc78` | `kind=prospective`, `status=candidate`, no observed timestamps (`first_seen_ms=last_seen_ms=0`) |
| Explicit objective | `obj:prospective:c7c59fc9e738641141b4bc78` | “How to recover from failures.”, authority `explicit_user` |
| Imported Writer finding | `wf:imported:c7c59fc9e738641141b4bc78` | Source-bound `READABILITY.LONG_SENTENCE`; retained as a review signal, not a confirmed defect |
| Owner decision proposal | `wp:prospective:c7c59fc9e738641141b4bc78` | `ready_for_review`, version 1, action `REQUEST_USER_DECISION` |

The approved source scope is Candidate 2, Chapter 17, lines 387–400, on the registered 30-chapter corpus. The proposal carries the canonical `mission.harness-cultivation-scope.v1` value, confirmed purpose revision `1.0.0`, candidate-only effect, no canonical source mutation, private data policy, one attempt, and no fallback. It includes the approved seven-criterion rubric. Its explicit associations bind documents 49, 50, 52 and 53 by SHA-256, the original Writer finding and report digest, and the chapter source digest and line range.

## Authority and budget boundary

The proposal event history contains only system-created `draft` and `ready_for_review` events. There is no human approval event, active Work Envelope or reservation plan. Mission's operational status reports `dispatch_enabled: false`, Workbench pairing `owner_action_required`, and route qualification `not_recorded`.

There have been **zero model calls** and **$0.00 spend**. The `$5.00` ceiling is an investigation limit. The approved experiment remains at most six calls and `$3.00` in application reservations; the remaining `$2.00` authorizes no additional inference. No reservation has yet been created. No manuscript passage was sent to a model or changed, and no edition-2 draft was selected.

## Qualification evidence

- Focused Mission tests: `test_work_prospective.py`, `test_harness_runtime_writer.py`, `test_work_episodes.py`, and `test_harness_cultivation_api.py` — **39 passed**.
- Required long cross-application fixture: `test_harness_cross_application_integration.py` — **4 passed**. It required explicit Writer and Workbench package paths in `PYTHONPATH`; without those paths the initial attempts failed during import/setup before exercising the tests.
- Mission was restarted through `D:\tools\mc.bat restart mission`; managed readiness passed, PID `50964`. Mission's source preflight returned the expected source SHA-256 with `dispatch_started: false`.
- Writer's supported `GET /api/editing/chapter?project_id=harness&chapter=17-chapter` returned the exact report as current (`stale: false`), 30 chapters, no partial/error state, the approved report fingerprint, Chapter 17 source SHA-256 and exact finding locator. The report artifact SHA-256 had already been verified from Writer's persisted Editing report file and is recorded in document 51.
- Live Mission records show six Harness episodes total: the five reconstructed historical episodes plus this one prospective episode. The five historical records were preserved.

The application-wide `mc.bat status` reported all five core services healthy. One optional catalogue service (`improve`) was shown as managed but unavailable at its health endpoint; this was not restarted because it is outside this commission. Mission itself is healthy/ready.

## Owner action in Mission

Open Mission at `http://127.0.0.1:8790/`, then choose **Activity → Work Evaluation → Proposals**. Inspect proposal `wp:prospective:c7c59fc9e738641141b4bc78`, including its scope, exclusions, criteria, evidence and budget constraints. Enter the owner's own actor name and decision reason. If the owner accepts that exact scope, use **Approve (human, version-pinned)**. This records the genuine approval event; this implementation did not and cannot do it for the owner.

Separately, complete the normal interactive Workbench author-pairing process using the instructions in `CURRENT-HANDOFF.md`. Approval and pairing do not themselves run a model. After both owner actions, recheck the complete operational preflight. Run the two approved passage-free probes only if every gate passes; stop if any route, cost, identity, quota, pairing or readiness condition is unknown or fails. Passage disclosure and the four editorial calls remain conditional on successful probes.

No commit or push was made.

## Superseding operational continuation

The pending-state record above is the snapshot at the time of document 54. The owner later approved continuation; the exact approval, Work Envelope, reservations, preflight and first route-probe failure are recorded in [document 55](55-HARNESS-02B-ROUTE-PROBE-FAILURE.md). Document 55 is the current operational result and stop disposition.


## Corrective investigation record

The pending-state snapshot and its later document 55 link are historical. Document 56 recovers the first Worker probe result and identifies Mission's response field mismatch: Worker succeeded, but Mission compared the full model ID to the short `observed.model` alias rather than canonical `observed.id`. Mission's original outcome remains unresolved and route qualification remains absent. See document 55's corrective addendum. No additional inference was made.
