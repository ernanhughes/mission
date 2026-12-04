# HARNESS-02A-R1 — Integration continuation implementation

**Date:** 2026-12-04  
**Disposition:** Partial implementation qualified synthetically; R1 remains open.  
**Authority:** Owner's continuation in document 44.  
**Restriction status:** No live inference, production authorization/reservation, production application write/restart, manuscript disclosure/edit, commit or push.

**Historical status:** This report is the point-in-time partial implementation snapshot. Its “outstanding” items are superseded by the consolidated R1 implementation evidence in [47](47-HARNESS-02A-R1-FINAL-ENGINEERING-CLOSURE-REPORT.md). Document 47 does not supply the missing independent review and therefore does not close R1.

## Completed in this continuation

### F11 — Prepare before claiming dispatch

Mission now loads the objective-scoped learning note and constructs the complete deterministic Worker request before claiming dispatch. It rechecks the registered source and the exact authorization/reservation immediately before the claim. Request-construction failure therefore leaves the durable claim store untouched. Worker request IDs are stable for the submission and bound to the returned Worker result ID.

### Priority 2 — Bounded opt-in Worker result retention and Mission recovery

Worker now has a dedicated HARNESS result cache. Retention requires an exact request opt-in and policy, an eligible cultivation-generator operation, the `harness` project and R1 stage, and valid authorization, reservation and operation IDs. Retained data is the exact successful `WorkResult` and usage evidence; prompts and request bodies are excluded.

The cache policy is fixed at 2 MiB per artifact, 20 artifacts, 20 MiB total and 24 hours. Expired and oldest-over-capacity entries are deleted. The retained artifact contains the exact candidate output plus the execution identity and usage/cost fields needed for recovery and settlement; it omits the prompt, duplicate raw model response, provider event history and unrelated result metadata. The retained artifact carries a SHA-256 integrity digest. Retrieval is exposed only for a configured loopback Worker service and requires a constant-time checked key of at least 32 characters. The feature remains disabled unless both retention directory and key are configured; no service was restarted or configured in this work.

Mission now has a GET-only Worker client adapter. It accepts only a literal loopback IP URL, keeps the retention key inside the client closure, and returns a record only when request, operation, authorization and reservation identities all match. A matching retained result can resume a duplicate claimed execution through output evidence, reservation settlement and downstream Writer/Workbench calls without redispatch. If retrieval fails or identity differs, the prior `outcome_unresolved` state and claimed reservation remain. The adapter is injectable and has not been configured or deployed in Mission.

### F13 — Workbench assessment provenance

Workbench's request contract now supports `not_run`, `completed`, `unavailable` and `rejected` states. A completed record requires an opaque retained assessment reference, request ID, evaluator model/family, generator family, exact candidate digest, result digest and verdict. It rejects a candidate-digest mismatch or a matching generator/evaluator family. The assessment remains proposal provenance and does not imply author approval.

Mission's evaluator result validator now requires the exact Worker request ID, successful Worker/model status, verified observed OpenAI identity and a family distinct from the generator. The Workbench request builder can carry that verified assessment to proposal provenance. Synthetic tests exercise this path; the lifecycle still does not dispatch evaluators.

## Focused evidence

| Check | Result |
|---|---:|
| Mission lifecycle and synthetic evaluator identity/provenance: direct success, preparation failure, authorization recheck, ambiguous no-retry, duplicate-claim recovery, candidate-bound evaluation | 7 passed |
| Mission objective-specific learning retrieval and unrelated-objective exclusion | 1 passed |
| Mission durable Work Outcome claim, recovery transition and settlement | 1 passed |
| Worker result retention plus explicit request-ID validation | 18 passed |
| Combined temporary Mission recovery adapter → actual Writer API/store → actual Workbench API/store; synthetic Worker HTTP response and no redispatch | 4 passed |
| Worker TypeScript typecheck | passed |
| Workbench mixed/negative assessment provenance, mismatch refusal and pending-only admission | 3 passed |

All Worker outputs and assessments in these checks are synthetic. No inference or external model provider was called. Focused checks were run with each repository's existing Python/Bun environment; Python emitted the existing Starlette/httpx deprecation warning. The broader 37-test qualification recorded in document 42 predates this continuation and was not repeated as a full suite.

Latest targeted retest after adding Mission's GET adapter: the combined Mission adapter, lifecycle and Work Outcome tests passed **28/28** in 3.49 seconds; the combined Mission/actual Writer/actual Workbench fixture passed **4/4** in 5.49 seconds. Python emitted the existing Starlette/httpx deprecation warning; the cross-application command also reported Workbench's pre-existing unknown pytest `timeout` option. `git diff --check` and Python compilation passed. The fixture's Worker transport remains synthetic.

## Remaining work and limits

- **F12:** Three per-candidate evaluator invocations are not connected to the lifecycle. No evaluator authorization or invocation allowance was added. The proposed allocation is **four actual model calls total**: one generator plus one separate evaluator call for each of the three alternatives. This reuses the four-call maximum, replacing the earlier qualification/evaluation/correction allocation; it does not add a fifth call. A correction, if needed, requires separate authorization. At the recorded 2026-11-08 catalogue rates and current 1,200-token input/output bounds, the allowance-equivalent upper estimate is $0.000900 for generation plus 3 × $0.000720 for evaluation, **$0.003060 total**. The proposed application-side reservation remains $0.50 per call, **$2.00 total**, below the $5 hard ceiling. These are dated catalogue estimates, not provider charges or current quota evidence. The $2 reservation is not provisioned, the four calls are not authorized, and route/account availability remains unknown. Each invocation would require its own exact authorization/reservation and verified observed evaluator identity.
- **F14:** The existing project/objective learning record now contains a synthetic, evidence-linked recovery outcome and the retrieval test checks exact objective matching and unrelated-objective exclusion. This establishes synthetic workflow learning only; it is not genuine editorial experience. The independent assessment remains `not_run`.
- **Production authorization and reservation provisioning:** Still outstanding. This continuation did not create an owner approval or production reservation and did not add an operational approval interface. Existing server-side claim/settlement gates remain required.
- **Integration fixture:** The combined fixture now invokes Mission's GET adapter through a synthetic HTTP transport, then runs the recovered lifecycle through the actual temporary Writer and Workbench APIs/stores. It verifies settlement, three pending proposals, no redispatch and unchanged chapter bytes. Worker retention storage and its keyed GET route are separately qualified with an in-process Worker server, but the combined fixture does not connect to that actual Worker server.
- **Independent review:** Still required. The implementation report is not an independent acceptance review.

## Repositories and operational handling

Mission (`C:\Projects\mission`), Worker (`C:\Projects\worker`) and Workbench (`C:\Projects\workbench`) have uncommitted changes. Existing dirty files, including Worker `worker.models.yaml` and prior Workbench/Mission changes, were preserved. No other repository was modified for this continuation. No services, databases, configuration secrets or manuscript files were changed at runtime.

HARNESS-02A-R1 remains open. HARNESS-02B, live inference, manuscript disclosure/edit, production approval/reservation, deployment/restart and commit/push remain unauthorized.
