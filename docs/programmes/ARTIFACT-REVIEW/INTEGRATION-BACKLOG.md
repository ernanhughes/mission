# ARTIFACT-REVIEW — Integration backlog

## AR-04A-R2 — runtime compatibility diagnostics

**Deferred; not an AR-04A acceptance prerequisite.** Mission Control should compare each configured application dependency with the implementation actually running. Reuse the application catalogue and health/registration contracts. Candidate metadata: repository and revision, build identity and dirty-tree status, runtime instance, capability identifiers and contract versions, expected and actual dependency capabilities, persistence environment/owner, and last successful integration qualification. The diagnostic should flag a healthy listener whose implementation lacks a required capability. Do not introduce a second launcher or broad deployment-management subsystem. Before implementation, inspect existing catalogue fields, write a focused contract and tests, preserve the current launch path, and document rollback.

## AR-04A-R3 exit blockers

1. Establish a verified isolated human operator principal and authorization scope; localhost/pairing is not human identity.
2. Implement and test a proposal-bound, single-use approval receipt; synthetic approval must be rejected outside tests.
3. Have Writer issue an immutable source/replacement/policy-bound receipt and have Workbench independently verify freshness and exact proposal identity.
4. Close remaining material async, navigation, protected-content and export/parser ambiguity cases with focused deterministic tests; keep ambiguous Markdown exports non-applicable.
5. Obtain independent engineering review through the existing Worker `/v1/work` route. Worker was down for R3 and the supported Worker-only launch was blocked; retry only when the service is available.

The retained pending proposal is the test fixture. No new generation, broad deployment investigation, local model, provider fallback, source application, merge or push is needed for these exit checks.
