# AR-04A-R2 — Live evidence

**Result: isolated live-to-pending-proposal workflow demonstrated.**

## Source and selection

- Mission Review Studio route: `http://127.0.0.1:8790/review-studio?project=ar04a-r2-isolated-distillation&chapter=06-chapter.md`.
- Source mode: live/current.
- ALIVE capture: `e01ee754-4efb-491b-b87f-24cd5abb15e6`.
- Raw source SHA-256: `0652cd1f1fbf3eda0108b4720c96c43e5b5699a179bfeaa42c29c7e98eb0f539`.
- Selected paragraph SHA-256: `2297f94f381f5abcba0b8ae16d5c3cfd15f0d84815e66bd0a4e42bd9363de063`.
- Project/book/binding: `ar04a-r2-isolated-distillation` / `c4c0d29b-cfa0-56a6-9c23-37fc014dfde3` / `8d667fd7-15dc-464a-a962-fefc73f6000f`.

## Worker calls

| Operation | Worker request | Observed model | Estimate |
| --- | --- | --- | ---: |
| Alternative generation | `wrq_bceceda5d23f4dfe7cdb53d2a0e948a9` | `deepseek-v4.1-flash` | `$0.0005346` |
| Separate critique | `wrq_13ce767b332d5c212e76129d971b4071` | `gpt-6-luna` | `$0.0001638` |

The critique returned ACCEPT with meaning and protected-content checks true and no identified issues. Review Studio showed estimated total usage `$0.0084`, `$0.00` reserved, of the authorized `$5.00` investigation ceiling. These are allowance-equivalent estimates, not invoices; quota/billing was not observable. No direct provider call or local model was used.

## Durable Workbench proposal and reload

- Conversation: `20261202-012526-55f6`.
- Proposal: `rs-90220e2783264259`, status `pending`.
- Candidate PID: `P3`.
- Source SHA-256: `0652cd1f1fbf3eda0108b4720c96c43e5b5699a179bfeaa42c29c7e98eb0f539`.
- Original paragraph SHA-256: `2297f94f381f5abcba0b8ae16d5c3cfd15f0d84815e66bd0a4e42bd9363de063`.
- Replacement SHA-256: `264928ff38f9d5fbc1140662b0034a1806931146dd1c28c8c038e079b6847a54`.
- Idempotency key: `77ca8c01-14f7-47e9-87a4-655e05c305a6`.
- Worker provenance and source binding are present in Workbench's returned durable record.
- Workbench checks passed: proposal validity, structure unchanged, only target changed, numbers/links/code spans preserved, and length delta (28 to 27 words, 4%).

A GET of `/api/conversations/20261202-012526-55f6` after admission returned the same pending proposal with matching source, original and replacement identities. This establishes persistence and read-after-write/reload through the Workbench API. No application or proposal mutation was performed.

## Writer validation

The non-mutating Writer command `quality verify` ran against the exact candidate and isolated chapter. Result: `passed_with_semantic_unknown`; source integrity, declaration consistency, edit scope, structural preservation, and deterministic regression status were reported passed; `finding_specific` was unknown.

The validation request had no Writer finding/report for this isolated chapter. The command therefore did not establish semantic quality or a Writer accepted finding. The CLI's regression check was run with no original findings file and currently supplies no revised finding comparison, so its “passed” value is limited to that CLI contract. The result is not an application authorization. Durable input and output artifacts are in `data/ar04a-r2/writer-validation/`.

## Mutation check and evidence limits

The isolated source and canonical source were both re-hashed after validation and remain identical at `0652cd1f…0f539`. The proposal remains pending; no source bytes changed and no apply occurred.

The live screen was inspected in the Mission browser, but the browser automation session could not export/save its screenshot to a file. No screenshot is claimed. Existing generic screenshots in `docs/acceptance/screenshots/` are not AR-04A-R2 evidence. No actual browser export download was generated or retained. The evidence manifest records these gaps.
