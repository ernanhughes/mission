# AR-04A-R1 — Live-source evidence

**Result: partial pass for a real live read and exact selection. The prescribed UI mode switch and durable screenshot requirements remain open.**

## Runtime and source

- Mission Control revision: `90295020a30dfa886229c03b03486b4d0e1cc9a7` (working tree already contained unrelated and AR-04 changes; preserved).
- ALIVE: `http://127.0.0.1:8000`; Mission API: `http://127.0.0.1:8790`.
- Project/book: `distillation` / `72b95337-795f-5327-87c6-ad67e4246086`.
- Registered root: `C:\books\distillation`; chapter: `content/books/distillation/06-chapter.md`.
- Initial mode/capture observed in Review Studio: `pinned` / `a632c716-f82b-42a0-85eb-e275caea0e96`.
- Source was switched to live through the Mission source-mode API during the earlier qualification attempt. After the backend restart, Review Studio visibly showed `live · current` and the `04e03eb3-9136-4879-959f-8976c397101d` capture. The actual click from pinned to live in the visible UI was not performed, so that sub-requirement is not claimed complete.

## Identity and exact selection

The chapter API returned raw-file SHA-256 `0652cd1f1fbf3eda0108b4720c96c43e5b5699a179bfeaa42c29c7e98eb0f539`; `Get-FileHash` over the registered file returned the same digest. The returned live Markdown body's SHA-256 was `ba1ef58c82ef23ca2030aad4b6b65c2cf6d83a792963b8452602ac46fbcfd014` (body identity is separate from the complete-file hash).

Review Studio showed live mode, the complete raw-file hash, 4,075 words, and a selected prose paragraph at body-relative Unicode-code-point span `0–556`. The visible selected-text SHA-256 was `893a512d038776549ed3fa49e9ddc919f107e9c2846a860e99021dc6afc2515b`. The selection began “Add 5 to every logit a student produces…” and ended “…each representation keeps some information and throws the rest away.”

The live source and selection were observed in the actual Mission Control browser. The service initially served a backend without `markdown_sha256`; a normal Mission restart loaded the current source, after which the browser displayed the chapter and selection. The focused backend test and frontend test/build are recorded in prior AR-04A implementation history, not rerun in this live qualification.

## Restoration and mutation boundary

After the live read, Mission's source-mode endpoint restored `pinned`. ALIVE created pinned capture `bcc4dbc7-092e-49ef-869a-0706de9d78a6` at `2026-12-02T00:23:54.300608Z`; the original capture ID `a632c716-f82b-42a0-85eb-e275caea0e96` was not retained as the active pin. The pinned chapter response returned raw identity `be204b098254c7892d5db3c70bead10e3f5ceb6c` (as displayed by the prior UI) and a separate body digest. The live file's raw hash remained `0652CD1F1FBF3EDA0108B4720C96C43E5B5699A179BFEAA42C29C7E98EB0F539` after restoration.

No canonical manuscript write, editorial application, or proposal application occurred. Writer's report was marked stale/unmatched against the live source; its findings were not represented as current-source evidence.

## Evidence limits

The source identity, hashes, selection span, and browser state are recorded here. No screenshot was saved under the evidence directory, so the screenshot deliverable remains outstanding. This record does not establish isolated-workspace registration or a durable proposal workflow.

## AR-04A-R2 addendum — runtime and proposal qualification

AR-04A-R2 resolved the runtime deployment blocker for the isolated qualification: intended Workbench ran on 7426, Mission was routed to it for candidate admission, and Mission was restored to the existing 7420 listener afterward. The live isolated source, two Worker calls, durable pending proposal `rs-90220e2783264259`, API reload and non-mutating Writer verification are recorded in `AR-04A-R2-LIVE-EVIDENCE.md` and `AR-04A-R2-RUNTIME-INTEGRATION.md`.

This supersedes only the R1 statement that no proposal workflow had been demonstrated. The full gate remains partial: Writer semantic validation, authenticated operator identity, independent engineering review, material AR-03 reliability/export checks, and durable screenshot evidence remain open. See `AR-04A-R2-ACCEPTANCE.md`; AR-04B remains HOLD.
