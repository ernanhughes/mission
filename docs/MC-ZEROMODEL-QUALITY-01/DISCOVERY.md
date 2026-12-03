# MC-ZEROMODEL-QUALITY-01 — Integration discovery

Date: 3 December 2026
Scope: read-only inspection of the local repositories; one authorised section-scoring pilot. No commits, pushes or deployments.

## 1. What already exists

| System | Reusable capability found | Where |
| --- | --- | --- |
| ZeroModel | Adapter-first report compilation, content-addressed artifacts, aggregate closure checks, VPM layout/order/normalisation | `packages/artifacts/src/zeromodel/artifacts/*`, `packages/core/src/zeromodel/core/artifact.py` |
| ZeroModel | Writer-style positive/negative report demo; adapters belong in the consuming application, not in `zeromodel.artifacts` | `examples/writer_report_adapters_demo.py` |
| Mission | Section-scoped quality fields already exist on `QualityEvaluation`: `section_id`, `section_title`, `char_span`, `section_sha` | `backend/mission_control/models.py`, `schemas.py`, migrations 013/014 |
| Mission | Six-dimension prose rubric (`clarity`, `argument`, `precision`, `economy`, `voice`, `structure`) with append-only observations | `backend/mission_control/quality/service.py` |
| Mission | Living Book reader, ALIVE chapter proxy, chapter-level quality rail, source SHA display | `frontend/src/pages/LivingBookPage.tsx`, `backend/mission_control/living_book/*` |
| Mission | `BookMarkdown` already computes exact paragraph source spans in Unicode code points, normalising CRLF first | `frontend/src/features/living-book/BookMarkdown.tsx` |
| Workbench | Six-dimension chapter scoring, paragraph identities, controlled proposal/apply/undo | `src/workbench/score.py`, chapter reader |
| Writer | Editorial findings, rubrics, source fingerprints, readability dimensions | Writer report contracts |
| ALIVE | Approved source custody, pinned editions, chapter text and SHA-256 | Living Book source records |

## 2. Findings that changed the design

1. **ZeroModel's compiler is strict about missing values.** `compile_report` raises when a
   `(subject, dimension)` cell is absent and the contract says `missing_value_semantics="error"`.
   The `"absent"` path is declared but has no sparse VPM representation yet. Therefore the VPM
   contains only complete, current rows. Missing sections stay as explicit
   `NOT_EVALUATED` reader rows and never become zero.

2. **Mission already has section columns but no production section evaluator.** The four
   distinct section subjects (eight rows, two runs each) for Inference chapters 01 and 44
   were genuine, but their
   chapter revisions were from 11–12 November while the live files changed on 16 November.
   Their content-addressed `section_id` values also did not identify current headings. They
   were historical evidence, not a current map.

3. **The existing “CURRENT” prose state is relative to the latest observation, not the live
   source.** `quality.service.workspace` marks a row current when it is the newest scored row;
   it does not compare the recorded revision with the file or the reader’s text. A true
   current/stale distinction had to be implemented in the new map.

4. **A pinned Living Book edition can be current while the live manuscript is not.** The
   Distillation Living Book is pinned; its chapter SHA-256 is
   `c9680db5…` while the live file is `09e485…`. The pilot therefore evaluated the pinned
   text, and the map reports the source revision and rendered-text revision separately.

5. **Rendered Markdown is not the source file.** ALIVE returns the chapter body without Hugo
   front matter. The file hash and the rendered-markdown hash differ. The design uses:
   - source file SHA-256 for chapter identity;
   - exact rendered section spans for alignment;
   - exact section SHA-256 to prove the evaluated bytes are the displayed bytes.
   The pilot observations initially used file-relative spans. They were aligned to rendered
   spans by an append-only coordinate-normalisation observation, **without a second model
   call**, because the section SHA proved the evaluated section bytes were identical.

6. **A chapter-wide Workbench score cannot be painted down the margin.** The six-dimension
   Workbench score is chapter-scoped. The map rejects that shortcut. A section is `CURRENT`
   only when it has a section-scoped observation whose source revision, rendered span and
   section SHA all match.

7. **ZeroModel normalisation is intentionally relative.** `per_metric_minmax` makes the best
   evaluated row in each metric 1.0 and the worst 0.0. That is useful for relative visual
   analysis, but it is not an editorial grade. The reader colours cells from declared,
   fixed rubric thresholds over raw scores, while preserving the authentic VPM underneath.

## 3. Minimum changes required

### ZeroModel

No changes. Reuse:

- `ReportAdapterContractDTO`, `AdaptedReportDTO`, `SourceBindingDTO`;
- `LayoutRecipe`, `ScoreTable`, `build_vpm`;
- `compile_report`;
- `load_compiled_report_aggregate`;
- `build_compiled_report_closure_receipt`.

### Mission

- Add a Mission-owned ZeroModel adapter and durable file artifact store.
- Add a read-only section-map service with exact Markdown section splitting, source/revision
  checks, coverage, stale/unmapped handling, and overview.
- Add `GET /api/living-book/projects/{project_id}/quality-map`.
- Add the optional narrow reader strip, summary, text equivalent, and selected-passage detail.
- Add a Workbench chapter link; no editing authority is added.
- Add focused backend and frontend tests.

### Writer / Workbench / ALIVE

No production changes in this vertical slice.

- Writer remains the editorial findings/rubric authority for its own report families.
- Workbench remains the governed editing authority; the reader only links to it.
- ALIVE remains the source/reading-state provider.

## 4. Deliberately excluded from this slice

- A production “evaluate this section” button or endpoint. The pilot used an explicit,
  owner-authorised script that records existing quality observations.
- Workbench embedding of the same component.
- A whole-book cross-chapter heatmap.
- Negative-indicator report families (generic phrasing, over-explanation) as a second VPM.
- Rendered PNG/SVG artifacts. The verified VPM artifact is compiled and exposed; the reader
  currently draws the fingerprinted strip in HTML/CSS from raw scores and fixed thresholds.
- Any migration or competing quality ledger.
