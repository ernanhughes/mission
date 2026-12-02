# AR-04A-R1 — Proposal qualification

**Result: not demonstrated. No Worker call or Workbench proposal was created.**

Review Studio showed the live Distillation chapter and an exact selection. Its preflight reported the configured private-data routes, an investigation estimate of `$0.0069`, `$0.00` reserved, and quota not observed. This was an allowance-equivalent estimate, not an invoice; request admissibility remained unknown.

The Mission process was configured for Workbench at `http://127.0.0.1:7420`. Review Studio identified the responding listener as an application it did not own. The AR-04A branch is isolated at `C:\Projects\workbench-ar04a`, branch `codex/ar04a-review-studio-candidates`, base `f2710bd0cb63583bbe0bd1a0a6b5f640d0760f60`, with candidate-admission changes in its working tree. The running 7420 instance is not that branch and does not expose `/api/review-studio/candidates`.

No request was sent to Worker, no candidate was critiqued, and no proposal was admitted or reloaded. Consequently there are no Worker request IDs, candidate revisions, idempotency keys, or Proposal IDs to report. Idempotency, immutability, stale-source rejection, and pending status remain implementation/test evidence only; they are not live-qualified here.

Do not treat the current live canonical source as the isolated test workspace. Register an isolated manuscript through supported ALIVE/Writer mechanisms and run the candidate-admission Workbench on an isolated listener/configuration before repeating the Mission browser workflow. Do not stop or replace the existing 7420 listener.

## AR-04A-R2 addendum

The deployment blocker is resolved for the isolated runtime, and a pending proposal was admitted and reloaded through the intended Mission/Workbench path. Exact evidence and current status are in `AR-04A-R2-RUNTIME-INTEGRATION.md` and `AR-04A-R2-LIVE-EVIDENCE.md`. R1's historical “not demonstrated” result remains accurate for that earlier run; it is superseded for programme status by R2. AR-04A is still not accepted because the remaining gates listed in `AR-04A-R2-ACCEPTANCE.md` are open.
