# HARNESS-02A-R1 — cultivation candidate shortlist

**State:** shortlist prepared for author selection; no candidate is selected or sent to Worker.  
**Source:** Writer report `edit-20261204T005824203220Z-2fddb251c810` (read-only, deterministic).  
**Report SHA-256:** `c496af870711f8f6bb1b3dd33ddabc478ac21707a978f84b60700cac717257c7`  
**Recorded report fingerprint:** `2fddb251c810768e32830a9bdd98bae0ee80c8e34f8545b0f761ca76753b0138`  
**Freshness check:** all 30 registered source-file SHA-256 values match the report. The later unregistered `edition-2/` materials are excluded. This confirms corpus byte identity for the report scope; the current book repository HEAD is recorded separately in the handoff.  
**Evidence limitation:** Writer classified the findings as mechanical readability signals, not defects or quality verdicts. The report made zero model/network calls and supplied no human acceptance.

The proposed work objectives below are derived from the owner-confirmed purpose in document 27. The exact excerpts are included for owner review only; they have not been disclosed to a model.

## Candidate 1: Chapter 6, 6.7 Worked example: a stale base, step by step

- **Chapter:** `chapter:harness:06-chapter` — 6.1 Why the problem exists.
- **Writer signal:** `edfinding:40f89426387269e9` / `READABILITY.LONG_SENTENCE`, severity **high**. The chapter's upper sentence-length tail is high enough to warrant a human look at syntax and nesting.
- **Measurements:** longest sentence 91 words; 7 sentences above the profile review threshold. This is a review trigger, not proof of a defect.
- **Learning objective:** How to govern intelligent execution.
- **Bounded source:** `content/books/harness/06-chapter.md`, lines 305–316, source SHA-256 `a09236f8a27932f7020e08f3d5ab0a64be465f4663a7b560b18d955f6129d468`.
- **Passage size:** 105 words / approximately 198 tokens using a conservative 4-bytes-per-token estimate. With the shared purpose, task instruction and rubric, estimated input is 700–1,200 tokens; proposed output cap 1,200 tokens for three alternatives and rationales.

```text
The adversarial cases also run, each asserting the file is untouched
after refusal: parent-traversal, absolute and device-namespace targets;
a symlink inside the workspace pointing at an outside canary (refused by
real-path binding; canary byte-identical); wrong-task proposals;
out-of-scope files; malformed ranges and oversized replacements; a
postcondition failure that discards staging with the original intact; a
rival writer between staging and publish (`CONFLICT`); a replayed
proposal ID (`REPLAYED`, applied exactly once); self-issued and missing
approvals (`UNAUTHORIZED`); and a genuine approval presented against a
moved base — refused as `STALE_BASE`, because an approval never rebases
an edit by itself. Reproduce all of it with
`npm --prefix examples/pi-harness-lab test`.
```

- **Potential editorial issue:** Clarify the threat-to-refusal chain in the worked example: how each adversarial path is rejected, what remains unchanged, and where stale-base approval differs from rebasing. This tests whether readers can reason about the capability boundary rather than merely shorten a long sentence.
- **Supporting evidence:** Read the flagged sentences aloud and check whether qualification, subordination or parentheticals obscure the main claim. Rewrite only where the sentence's intellectual work requires it. The report explicitly cautions that sentence length alone does not measure grammatical difficulty or clarity. The passage names adversarial cases whose behavior is implemented in `C:\books\harness\examples\pi-harness-lab\src\edit-gates.ts` and exercised by `test/edit-gates.test.ts`; those tests are existing source evidence, not rerun in this pass.
- **Proposed improvement objective:** Preserve technical claims and authorial intent while making the learner-facing causal structure easier to follow. Use a short sequence/table only if it improves the explanation; do not optimize for shorter prose by itself.
- **Evaluation criteria:** Reader can explain why traversal, symlink, replay, unauthorized approval and stale-base cases are rejected; every claim stays aligned with the cited fixture; canonical file remains unchanged on refusal.
- **Change risks:** Risk of collapsing distinct failure classes into one; a table or shorter sequence could hide causal ordering.

## Candidate 2: Chapter 17, 17.7 Worked example: a ledger refusing the fifth request

- **Chapter:** `chapter:harness:17-chapter` — 17.1 What a budget is, and the two ways it is enforced.
- **Writer signal:** `edfinding:946d2a3c2a26dc70` / `READABILITY.LONG_SENTENCE`, severity **high**. The chapter's upper sentence-length tail is high enough to warrant a human look at syntax and nesting.
- **Measurements:** longest sentence 74 words; 4 sentences above the profile review threshold. This is a review trigger, not proof of a defect.
- **Learning objective:** represent objectives, state and knowledge; govern execution; recover from failures.
- **Bounded source:** `content/books/harness/17-chapter.md`, lines 387–400, source SHA-256 `ca7fcd29f162acb7761aca8a54fe255f5b816b036d15e3d1fd99b5a2af8b591e`.
- **Passage size:** 133 words / approximately 240 tokens using a conservative 4-bytes-per-token estimate. With the shared purpose, task instruction and rubric, estimated input is 700–1,200 tokens; proposed output cap 1,200 tokens for three alternatives and rationales.

```text
**The journal behind the ledger.** The spend ledger answers "may I spend?"
The event journal answers "what happened?" Every admission, refusal,
reconciliation and stop reason above is also an event the harness can
persist. D17-JOURNAL-01 (`EventJournal` in the same file) is the
small file-backed journal that demonstrates the discipline: append-only
JSON-lines with explicit event identity, task identity, type, sequence
and payload; reopening replays exactly the persisted prefix; identical
duplicates are idempotent; conflicting duplicates are rejected; sequence
gaps, corrupt lines and torn final lines fail closed with no partial
state; terminal tasks refuse later effect events; unknown event types
stay in the record without entering the projection. That last pair is
Chapter 4's record-versus-projection distinction in miniature: **the
current state is a projection of recorded events; the record and the
projection have different responsibilities.**
```

- **Potential editorial issue:** Make the worked example teach the difference between the spend decision ledger and event journal, and how replay, idempotency, corruption and terminal-state rules support recovery. This evaluates the learner's model of durable state, not sentence length alone.
- **Supporting evidence:** Read the flagged sentences aloud and check whether qualification, subordination or parentheticals obscure the main claim. Rewrite only where the sentence's intellectual work requires it. The report explicitly cautions that sentence length alone does not measure grammatical difficulty or clarity. The passage identifies D17-JOURNAL-01; the book repo maps it to `examples/pi-harness-lab/src/ledger.ts`, with existing tests in `test/ledger.test.ts` and `test/durable-state.test.ts`. Existing book notes say its 12/12 offline tests passed; not rerun in this pass.
- **Proposed improvement objective:** Preserve technical claims and authorial intent while making the learner-facing causal structure easier to follow. Use a short sequence/table only if it improves the explanation; do not optimize for shorter prose by itself.
- **Evaluation criteria:** Reader can distinguish admission state from event history, predict replay/refusal behavior, and identify which claims are demonstrated by D17-JOURNAL-01 versus design guidance.
- **Change risks:** Risk of reducing useful detail or implying power-loss durability beyond the documented qualification.

## Candidate 3: Chapter 27, 27.10 Implementation obligations and the next decision

- **Chapter:** `chapter:harness:27-chapter` — 27.1 The route is more than a model name.
- **Writer signal:** `edfinding:19db364b66aa21c2` / `READABILITY.LONG_SENTENCE`, severity **high**. The chapter's upper sentence-length tail is high enough to warrant a human look at syntax and nesting.
- **Measurements:** longest sentence 66 words; 2 sentences above the profile review threshold. This is a review trigger, not proof of a defect.
- **Learning objective:** govern intelligent execution; evaluate outcomes rather than merely execution; recover from failures.
- **Bounded source:** `content/books/harness/27-chapter.md`, lines 445–454, source SHA-256 `1bbcdf88b24b1a1f7449479b4eca147f65084f256db631b7595b68bea6e41d43`.
- **Passage size:** 79 words / approximately 158 tokens using a conservative 4-bytes-per-token estimate. With the shared purpose, task instruction and rubric, estimated input is 700–1,200 tokens; proposed output cap 1,200 tokens for three alternatives and rationales.

```text
The scripted routing fixture below is executed for the admission
layer — unavailable quotas and exhausted routes skipped, unknown usage
blocking admission, forbidden data egress refused (unauthorized kinds
never eligible), missing capability or compatibility evidence
skipping the route, hard-budget refusal including unknown costs, retry
bounds, ineligible escalation refused, and honest refusal with
journaled recommendation/admission receipts when nothing fits — with
independently specified expected refusals and positive controls. What
remains pending is the live performance evaluation, not the admission
qualification.
```

- **Potential editorial issue:** Clarify how the routing admission fixture maps conditions to skip, refuse, allow or escalate outcomes, preserving the distinction between an admission-layer qualification and pending live performance evaluation. This tests whether readers understand governed routing and honest refusal.
- **Supporting evidence:** Read the flagged sentences aloud and check whether qualification, subordination or parentheticals obscure the main claim. Rewrite only where the sentence's intellectual work requires it. The report explicitly cautions that sentence length alone does not measure grammatical difficulty or clarity. The passage describes the scripted routing fixture; the book repo maps D27-ROUTE-01 to `examples/pi-harness-lab/src/routing.ts` and its test suite. Existing source statements distinguish admission qualification from pending live performance evaluation; tests were not rerun in this pass.
- **Proposed improvement objective:** Preserve technical claims and authorial intent while making the learner-facing causal structure easier to follow. Use a short sequence/table only if it improves the explanation; do not optimize for shorter prose by itself.
- **Evaluation criteria:** Reader can classify each listed condition and explain why unknown cost/data egress block admission; no claim that a scripted fixture proves live model quality or performance.
- **Change risks:** Risk of making the decision table look universally complete or confusing fallback with quality escalation.

## Recommendation

Recommend **Candidate 2 (Chapter 17, D17-JOURNAL-01)** for the first author-selected cultivation target. It connects directly to the confirmed educational objectives of representing state/knowledge and recovering from failures, has a concrete worked example and deterministic behavior claims, and can be evaluated without treating readability metrics as a quality verdict. Candidate 1 is the strongest security-boundary alternative; Candidate 3 is the strongest route-governance alternative.

**No selection has been made.** Author selection is required before any operational request is assembled. Even after selection, model inference, passage disclosure, production restart and canonical manuscript changes remain outside this R1 authorization; HARNESS-02B requires separate approval.

## Frozen identities

- Report ID: `edit-20261204T005824203220Z-2fddb251c810`; generated `2026-12-04T00:58:24.191712Z`; mode `read_only`.
- Reported profile: `technical-nonfiction-v1@1.0.0`.
- Report source-file count: 30; errors: 0; partial: `False`.
- The report records 5 high, 47 medium, 12 low and 1 informational signal; all are considered diagnostic prompts only.


## Deterministic purpose-scope fixture

Mission now has a deterministic, non-dispatch preflight binding for these fixed candidate IDs in `backend/mission_control/harness_book_purpose.py`. It binds each candidate to its exact Writer finding, source path/digest, report fingerprint and an exact educational objective from the confirmed purpose, then derives a rubric from that objective and the confirmed editorial principles. Tests reject stale purpose revisions, unknown/unbound objectives and expanded effects. This fixture proves application-owned intent affects a scope decision; it does not prove a model used or followed the purpose, authorize dispatch, establish current source freshness at runtime, or replace HARNESS-02B.
