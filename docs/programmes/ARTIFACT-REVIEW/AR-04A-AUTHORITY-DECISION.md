# AR-04A — Authority decision

**Status: decision recorded; isolated application only.**

## Decision

Mission Control owns the Review Studio interaction and proposal presentation, including the eventual human approval surface. ALIVE remains the registered artifact and source identity provider. Worker remains the sole model execution path. Workbench is the existing durable proposal store and document mutation executor. Writer remains the document validation and policy gate for the governed application path.

The inspected implementation does not support describing Writer as the current paragraph mutation executor: Workbench `Conversation.accept` and `chapter_apply` perform the writes and own their transaction, journal, receipt and recovery behavior. The reconciliation is one logical Writer-authorized application path that may delegate execution to Workbench's existing mechanism. AR-04B must implement and verify that boundary before any application is enabled. No second Mission Control apply engine will be built.

## Authority limits

- Mission Review Studio candidates admitted through `/api/review-studio/candidates` remain immutable and pending. Workbench edit and accept operations reject this origin until AR-04B qualifies the approval and validation gates.
- Existing Workbench acceptance is an application operation, not evidence of authenticated human identity. The current local paired session does not prove a specific human actor or presence.
- Production application remains prohibited. Any AR-04B work must target a named disposable copy, with source-root identity captured before work begins.
- AR-04C still requires approval of one exact real source, original passage, replacement and validation record.

## Evidence and unresolved ownership checks

The code path inspected and changed for this gate is Mission candidate intake → Workbench durable Proposal state. Workbench independently checks the active conversation, pinned chapter bytes, unique exact paragraph match and its own proposal checks. Writer is not yet called during admission or application. The future Writer validation boundary and its contract with Workbench therefore remain an AR-04B implementation gate, not a claimed existing capability.

No merge or push was performed. Existing dirty trees in Mission, Workbench and Writer were preserved. The AR-04A Workbench work is isolated at `C:\Projects\workbench-ar04a` on branch `codex/ar04a-review-studio-candidates`.
