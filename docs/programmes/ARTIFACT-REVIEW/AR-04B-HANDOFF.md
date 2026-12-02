# AR-04B — Gated handoff

**Status: HOLD. AR-04A is not accepted. No isolated or canonical application is authorised by this handoff.**

## Entry conditions

1. Register a clearly named isolated copy of a real book chapter through supported ALIVE and Writer mechanisms. Record project/book/chapter IDs, source root, copy relationship, revision and complete-file SHA-256. Prove that the isolated source root cannot resolve to `C:\books\distillation`.
2. Ensure Review Studio can select that isolated Writer record and shows its ALIVE source mode as current/live. Use the visible source control for mode switching. Capture durable screenshots in the established evidence directory.
3. Start the intended AR-04A Workbench branch only in a named isolated runtime. Verify the process identity and `/api/review-studio/candidates` route. Keep the existing 7420 Workbench listener untouched.
4. Route Mission's normal runtime to that isolated Workbench without opening a second writer to Mission's operational database. Exercise the actual browser flow with one bounded Worker generation and critique under AGENTS.md, including live quota preflight and the `$5.00` ceiling.
5. Admit a pending proposal from the browser, navigate away, reload through Workbench, and verify exact immutable source/replacement identities, provenance, idempotency behavior, and pending status. Do not apply it.
6. Demonstrate a read-only Writer validation result bound to that exact proposal/replacement digest and specify stale-result invalidation. Define the Workbench consumption contract for AR-04B.
7. Resolve operator identity without treating localhost as identity. Bind any future approval receipt to a verified principal and exact proposal; keep production application blocked otherwise.
8. Complete the material AR-03 async, storage, download and ambiguity cases, run the focused suites required by `AGENTS.md`, retain the actual downloaded file and Writer parser result, and obtain an independent Worker review.
9. Save durable screenshots and update all AR-04A-R1 gate records. Obtain AR-04A acceptance before beginning isolated application.

## Existing implementation context

- Mission: `C:\Projects\mission`, base `90295020a30dfa886229c03b03486b4d0e1cc9a7`; pre-existing dirty changes must be preserved.
- Workbench: `C:\Projects\workbench-ar04a`, branch `codex/ar04a-review-studio-candidates`, base `f2710bd0cb63583bbe0bd1a0a6b5f640d0760f60`; its candidate admission implementation is in the isolated branch working tree.
- ALIVE Distillation source was returned to `pinned` after this qualification. Current active pin is `bcc4dbc7-092e-49ef-869a-0706de9d78a6`; initial observed pin was `a632c716-f82b-42a0-85eb-e275caea0e96`.
- Worker remains the only model route. Do not use Ollama or direct provider calls. Budget unknowns are not zero and subscription estimates are not invoices.

No source or proposal application is authorised by this handoff.

## AR-04A-R2 status

The intended isolated Workbench runtime was qualified on port 7426 and Mission routing was restored to 7420 through the supported restart endpoint. The end-to-end isolated workflow now has a durable pending proposal and Writer's non-mutating deterministic verification. AR-04A remains unaccepted pending the specific gates in `AR-04A-R2-ACCEPTANCE.md`. AR-04B remains HOLD; no application is authorized.

## AR-04A-R3 status — 2026-12-02

AR-04A-R3 has closed specific source-digest and delayed-critique defects and retained equivalent exact-byte export-boundary evidence. It has **not** accepted AR-04A: operator identity, exact approval consumption, Writer-to-Workbench receipt verification, remaining reliability/parser checks, and independent Worker engineering review are still open. Worker was unavailable and the supported Worker-only launcher was rejected by policy. No application was performed. AR-04B remains HOLD; use the R3 acceptance and contract records for exit criteria. Do not repeat deployment qualification or generate another proposal.

## AR-04-FINAL follow-through — 2026-12-02

Implementation and focused transaction tests now cover Writer receipt verification, explicit exact approval, apply, idempotency, undo, and durable state readback. The live deployment is still stale/unmanaged, so the retained proposal was not applied to the on-disk qualification chapter. See `AR-04-FINAL-ACCEPTANCE.md`; do not claim live acceptance until its deployment and source evidence gates pass.
