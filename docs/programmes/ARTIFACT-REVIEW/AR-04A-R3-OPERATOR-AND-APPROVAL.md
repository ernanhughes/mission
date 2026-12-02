# AR-04A-R3 — Operator and approval contract

## Current authority finding

Workbench's local pairing mechanism demonstrates possession of a paired session. It does not authenticate a named human, establish current human presence, or prove authorization to approve a manuscript change. Localhost access and a Worker critic's recommendation are not approval. No real approval was created in AR-04A-R3.

Existing Workbench qualification approval tests are test-only, bind a different operation shape, and explicitly do not establish manuscript approval. They cannot be treated as production editorial authority. Mission's unrelated proposal approval APIs are out of scope.

## Required isolated principal

Before AR-04B consumes an approval, identity must come from an existing supported authenticated principal or a narrowly scoped isolated qualification principal. The application boundary must verify the principal and authorization for the named isolated workspace. It must not grant canonical manuscript mutation permission. A browser session, service credential, IP address, or paired token alone is insufficient proof of human identity.

If only a synthetic test principal is available, mark it `synthetic=true` and `human_verified=false`; its approval receipt is test-only and must be rejected by every production apply path.

## Exact receipt contract

Version: `workbench.review-studio-approval.v1`. The receipt's canonical digest must bind:

- Proposal ID, proposal revision and candidate revision.
- Conversation and isolated workspace ID/root.
- Current source capture/reference and complete-source SHA-256.
- Selected paragraph SHA-256 and exact replacement SHA-256.
- Writer validation result ID, receipt digest, policy/version and allowed outcome.
- Verified principal ID, authentication method, authorization scope, and `synthetic` / `human_verified` flags.
- Explicit action (`approve_exact_proposal`), timestamp, expiry, idempotency key and single-use nonce.
- Permitted operation and target workspace; canonical targets are prohibited at this stage.

The consumer must load the durable pending proposal itself, recompute current source, paragraph and replacement identities, independently verify the Writer receipt and policy, verify principal/scope and expiry, then atomically consume the single-use nonce. Any proposal, source, replacement, candidate, validation, policy, workspace or authorization change invalidates approval. Critique `ACCEPT` is advisory and never sets approval state. Replays and conflicting payloads fail closed.

## Qualification status and AR-04B exit checks

This is a contract for implementation and tests, not evidence that the approval feature exists. AR-04B must implement it through Workbench's existing transaction and mutation executor, add test-only synthetic approvals that cannot reach a real apply path, and prove rejection for unauthenticated, out-of-scope, expired, changed-digest, stale-validation and replay cases. Actual application remains disabled until separate AR-04B authorization permits the isolated action. No canonical scope is allowed.
