# AR-05 — Live evidence (2026-12-02)

## Runtime and database

`mc status` reported Worker `7317`, Writer `8010`, managed Workbench `7420`, and ALIVE `8000` healthy. Mission Control `8790` was restarted through its supported `/api/restart` route and was healthy at the end of the run (PID `47224`, manual). Mission remained routed to the correctly configured isolated Workbench instance at `7426`; managed Workbench `7420` selected a different book and was not a compatible qualification target.

The Writer candidate-receipt migration dry-run connected through Writer process PID `36708`, verified exact database name `writer`, version 0, and no existing receipt table/ledger. After owner authorization, the guarded migration applied version 0 → 2. Postconditions: no missing columns or indexes; immutable row and truncate triggers present. No manuscript database or content was modified by this schema migration.

ALIVE Living Book: `c4c0d29b-cfa0-56a6-9c23-37fc014dfde3`; workspace `33614114-1e22-4c62-a370-cd9f669f0dbf`; initial capture `e01ee754-4efb-491b-b87f-24cd5abb15e6`.

## Candidate and Writer receipt

- Mission conversation: `20261202-161202-734b`
- Workbench proposal: `rs-ec8c1ba6552e42cc`
- Admission idempotency key: `77ca8c01-14f7-47e9-87a4-655e05c305a6`
- Retained Worker generation: `wrq_bceceda5d23f4dfe7cdb53d2a0e948a9`
- Retained Worker critique: `wrq_13ce767b332d5c212e76129d971b4071`
- A repeat admission returned the same proposal and `duplicate=true`; no new Worker inference was issued.
- Writer receipt: `wcv_149c38d50fc84a24a7434d5119721e59`; receipt digest `sha256:6f75222560726f96bca1010653137e08e35ac42bce0698c5ae86ffa4dd1ecf5e`; candidate delta gate `PASS`; profile `preflight`.
- Writer bound source text fingerprint `sha256:0652cd1f1fbf3eda0108b4720c96c43e5b5699a179bfeaa42c29c7e98eb0f539`, exact original and replacement, and span `1462..1663` in Unicode codepoints.
- After undo, Writer's receipt-read endpoint returned the same receipt digest and `freshness=CURRENT` against the restored baseline. The receipt is validation evidence only (`application_eligible=false`); approval remains a separate Workbench record.

## Exact isolated approval and transaction

Workbench recorded approval scope `named_isolated_workspace`, project `ar04a-r2-isolated-distillation`, root `C:\Projects\mission\data\ar04a-r2\books\distillation`, and chapter `06-chapter.md`. Principal was `qualification_test_principal` / `ar04-final-isolated-test`, explicitly marked `human_verified=false`; this is qualification-only authority, not canonical operator authentication.

| Step | Evidence |
|---|---|
| Before apply | Isolated SHA-256 `0652cd1f1fbf3eda0108b4720c96c43e5b5699a179bfeaa42c29c7e98eb0f539` |
| Apply | Workbench operation `c9d59551b7`; commit `e53fd855b5d1a3a3b820c21efbd6638300facbf5` |
| Applied file | SHA-256 `f41af2665140c81768f14a11a611056842fff2b6eb9c8c292086ad6f2e38156e` |
| Mission/ALIVE read-back after apply | `reconciled`; capture `462e86e5-482a-465b-80ab-b5f23f800b18`; ALIVE chapter SHA matched applied file; replacement text present |
| Duplicate apply | Returned the same accepted operation; isolated SHA unchanged; no second write |
| Undo | Restored original bytes; undo commit `66b720f5ce9af134b0ef3e2717a7c17b6e184ded` |
| Mission/ALIVE read-back after undo | `reconciled`; capture `5b1eb8aa-9645-4de3-86a9-38eadacdcaaa`; ALIVE chapter SHA returned to baseline |
| Duplicate undo | Returned `undone`; isolated SHA unchanged; no second write |
| Canonical book | SHA-256 remained `0652cd1f1fbf3eda0108b4720c96c43e5b5699a179bfeaa42c29c7e98eb0f539` throughout |

## Durable ALIVE event and restart evidence

ALIVE journal records for the isolated binding `8d667fd7-15dc-464a-a962-fefc73f6000f`:

- Apply refresh: sequence `56215`, event `55a8bad9-dd1c-4dc1-98f9-a0ab03228919`, capture `462e86e5-482a-465b-80ab-b5f23f800b18`, manifest digest `4e7ca9ad434c591088976b59b2413db991bc037a8833597f4e2ff4c2fe512225`.
- Undo refresh: sequence `56226`, event `2cbe910c-c348-41d3-8d85-88bc366a0e32`, capture `5b1eb8aa-9645-4de3-86a9-38eadacdcaaa`, manifest digest `0d23d7f7b99f8120092631817399f466a41267900697f582c7e3618eebc16f94`.
- The corresponding `source.captured` records were sequence `56214` / event `82d31c74-8196-49d3-a2de-b7b3f0b4cc46` for apply and sequence `56225` / event `ee09088f-c4a9-4cb7-adc8-dd890db7ff42` for undo. Each capture precedes its `source.live.refreshed` record. Duplicate apply/undo refreshes returned the existing capture and emitted no additional source-change record.
- ALIVE was restarted using `D:\tools\mc.bat restart alive` after both transactions. It returned healthy on port 8000, emitted `alive.started` event `0f7da09b-dcc4-47d1-926e-b3807ecf0133` at sequence `56261`, retained both source events, and served the restored baseline chapter digest.
- Mission Control was restarted while the proposal was pending; it recovered the same conversation/proposal and subsequently completed validation, approval, apply and undo.

The journal confirms durable source-change records. No separate external ZeroMQ subscriber receipt was captured. Workbench restart while the proposal was in `accepted` state, deliberate out-of-order delivery, and outage/missed-event replay remain untested. Worker `models status --all` returned an empty availability cache and `models explain` reported the configured default routes as health `UNKNOWN`; no bounded cost estimate was available, so no independent-review inference was issued under the $5 investigation ceiling. No Stephanie conversation was run in this pass.

## Operational follow-up (2026-12-02)

- `D:\tools\mc.bat status` reports Worker `7317`, Writer `8010`, managed Workbench `7420`, and ALIVE `8000` healthy. Stephanie `9000` is healthy through its catalogue lifecycle. Mission `8790` is healthy but currently reports manual ownership, so full managed-environment acceptance is still open.
- Managed Workbench `7420` was restarted with `D:\tools\mc.bat restart workbench`. Its process has no `WORKBENCH_PROJECT` or `WORKBENCH_BOOK_ROOT` override; it loads the saved selection from the standard `C:\Projects\workbench` home. The active project remains the Writer-registered isolated project and resolves to its registered content directory. No manuscript file was changed in this follow-up.
- The earlier proposal conversation remains under the separate qualification home `C:\Projects\mission\data\ar04a-r2\workbench-home`; standard Workbench correctly returns `unknown conversation` after restart. Do not copy state or claim recovery from this attempt.
- Mission's application catalogue still reports Workbench `7420` as `external` rather than managed, and Mission `8790` itself is currently manual. The separate `mc` launcher owns the Workbench service. Mission Control's own catalogue ownership and stop/restart integration therefore remain unaccepted.
- Focused Workbench book-selection and restart-recovery verification: **25 passed**; Stephanie read-tool suites: **13 passed**. No unrelated corpus suites were run.
- Stephanie's live read-only tool slice is recorded in `AR-06-LIVE-EVIDENCE.md`. Chat remains disabled and no model inference was issued.
