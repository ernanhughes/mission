# AR-00 Target architecture

## Ownership

| Concern | Recommended authority |
|---|---|
| Portfolio UX, route/deep links, queue projection | Mission Control |
| Artifact identity and canonical content | Originating application (book source/ALIVE custody; code repository; Video project, etc.) |
| Reading/rendering/source map | Specialist owner: MC/ALIVE for current book reader; domain renderer for other types |
| Editorial analysis/findings | Writer |
| Draft/proposal/validation/approval/apply/undo | One established authoritative change service per artifact class (Workbench candidate for book prose; confirm contract first) |
| AI execution and model routing | Worker, called through its supported capability contract |
| Event communication | Existing ALIVE/ZeroMQ conventions, only after durability/recovery audit |
| Conversational entry | Stephanie through existing bounded tool/handoff contracts |
| Durable review state | Existing source owners; MC may persist UI/session pointers and projections, not duplicate canonical material or approval state |

## Logical flow

```text
Origin app / existing signals
        → MC Review Centre (projection + source-preserving deep link)
        → Artifact Studio (owner renderer/read-through + stable target)
        → Writer/Worker critique or alternatives
        → authoritative proposal and validation service
        → explicit human approval
        → authoritative apply + read-back verification
        → durable owner state; optional ZeroMQ notification; MC reconciliation
```

Review Centre and Artifact Studio are distinct views in the existing MC SPA, not new applications. The Review Centre aggregates attention reasons, not raw agent output. Artifact Studio hosts a typed artifact adapter with capabilities (read, select, render, propose, validate, approve, apply, verify) declared by owner; unavailable operations are visibly unavailable.

## Reconciliation

Use a source-owned durable state as truth. MC commands carry correlation/idempotency and expected revision. After any action, read back owner state and retain the operation reference. ZeroMQ is an accelerator/notification; reconnect uses owner APIs/ledger cursor to reconcile. At-least-once, order, retention and replay guarantees are unproven, so never rely on bus receipt as transaction completion.

## Security boundaries

No model call from browser. No event equals authority. Approval is an explicit typed action naming exact proposal, artifact, base revision and replacement digest. Fail closed on ambiguous selection, stale source, unsupported protected content, timeout with unknown apply result, or missing evidence. Render untrusted HTML/scripts inert. Keep cross-service credentials server-side and narrow. Preserve the existing MC origin guard and owner service authorization.

## First product slice

From MC open one real book/chapter, obtain an immutable source revision and exact paragraph target, display Writer evidence, request bounded Worker alternatives, run the established deterministic checks, approve one exact replacement, apply through the verified owner endpoint, read back and compare the resulting revision, then return to the same MC deep link. Build it only after the Workbench/ALIVE/Writer source identity and write authority contracts are confirmed. If those contracts cannot be composed, stop before mutation and deliver the read/review portion with clear unavailable state.
