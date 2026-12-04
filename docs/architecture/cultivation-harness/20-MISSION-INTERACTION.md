# 20 — First Mission Control interaction

**Design only. No UI implemented in HARNESS-01.**

## Reuse before adding

Reuse Mission's existing Harness area for the active execution/trace and project scope; the Living Book reading room for source chapter context; Writer for current reports/findings; and the Writer decision queue/Workbench deep link for author review. Do not duplicate source text or replace the existing book/Writer workspaces with a new dashboard.

The current H6 Harness path has useful approval, Worker catalogue, Work Envelope and trace patterns, but only accepts existing Mission episode/objective IDs and sends no chapter context/workspace. HARNESS-02 must add or select a suitable contract; it must not pretend H6 already performs the proposed slice.

## Interaction sequence

1. User opens a Harness-book chapter from its Mission project/book workspace.
2. Mission shows purpose, draft status, exact source revision/hash, learning objective and current Writer report state. If report is missing or stale, it says so and asks to run the bounded read-only baseline step; no quality value is invented.
3. User selects one specific Writer finding and sees the linked evidence, source locator, scope and uncertainty. A stale report cannot be submitted.
4. Mission proposes the workflow, why it serves the book objective, selected participants/roles, evidence to be disclosed, permitted effect (candidate artifact only), evaluator, resource estimate/reservation, stop conditions and cost ceiling.
5. User acknowledges exact passage/source and authorizes one bounded Worker execution. A preview is shown before any model call.
6. Mission shows stage/participant timeline, route and reported usage, candidate diff and validation state. Worker failure/timeout with unknown outcome pauses for reconciliation; no automatic retry.
7. Writer checks the candidate snapshot and reports domain evidence, preserving NOT_RUN/STALE/PARTIAL/ERROR. An independent reviewer assesses the actual diff; disagreement is visible.
8. Workbench is opened at the exact candidate/finding for author Accept/Reject/Undo. Mission records the Workbench decision reference; it does not apply the manuscript itself.
9. Mission shows final result, costs/unknowns, evidence and what remains unverified. A separate author action is required to apply accepted text.
10. Learning note is drafted as an artifact; a human decides whether it becomes accepted project knowledge or book prose.

## Required UI information

Objective and parent purpose; chapter identity/revision; participant and role; capability contract/version; context/evidence manifest; data scope; approvals; execution state; request/run/Work IDs; observed model/policy; reserved/actual/unknown cost; artifacts/diffs; domain and independent evaluation; human decision; freshness and recovery state.

## Failure presentation

Unavailable is not zero; timeout is not failure if execution might still have occurred; an absent artifact is not a clean result; and a generated proposal is not author acceptance. Show the authoritative owner and next safe action at each blocked state.
