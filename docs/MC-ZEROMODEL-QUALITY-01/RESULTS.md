# MC-ZEROMODEL-QUALITY-01 — Vertical slice result

Date: 3 December 2026
Base: Mission `945ded7` (`docs: update launch management report`).
Delivery commit: `659d55e` on `main`, pushed to `origin/main`.
Status: merged and pushed; owner review of the operational pilot remains pending.

## 1. Outcome

The Living Book reader now has an optional **Quality map** strip beside the chapter text.

- It is built from section-scoped Mission quality observations, not a chapter score repeated
  down the margin.
- A cell is `CURRENT` only when the source revision, exact rendered-markdown span and section
  SHA-256 all match the text on screen.
- Complete current rows compile into a source-ordered ZeroModel VPM. The full aggregate
  closure is verified before the API reports `VERIFIED`.
- Missing sections are neutral `NOT_EVALUATED` rows. Stale or unmapped evidence is never
  painted as current.
- Clicking a cell opens the companion Quality tab with the raw score, evidence, evaluation
  provenance, source/render revisions and a Workbench chapter link.
- Opening or scrolling the reader makes no model calls and writes no manuscript.

The pilot uses **Distillation From First Principles, chapter 1**, from the pinned ALIVE
edition. Three sections were explicitly authorised for section-excerpt scoring.

Delivered as `659d55e` on `main` (quality map) and `6bff080` (explicit VPM build/evaluation),
both pushed to `origin/main`. The unrelated Rein/AR-06/editorial_ai/lifecycle and Workbench
working-tree changes were not part of those commits.

## 2. Ownership map

| System | Owns | This slice |
| --- | --- | --- |
| Writer | Editorial findings, rubrics, source authority for Writer report families | No change |
| Workbench | Governed proposals, review, apply/undo | No change; reader deep-links to the chapter |
| ZeroModel | Deterministic adaptation, VPM compilation, artifact identity, closure | Reused unchanged |
| Mission | Presentation, coverage, freshness, coordination | Adapter, map service, API, reader strip |
| ALIVE | Book text, pinned source custody, reading state | Read-only chapter text |

Mission does not become a second quality store. Observations remain in the existing
`quality_evaluations` table. ZeroModel does not evaluate prose.

## 3. Changes by repository

### Mission

Backend:

- `backend/mission_control/living_book/zeromodel_bridge.py`
  - Mission-owned `ReportAdapter`-compatible preparation.
  - Source-ordered `LayoutRecipe` with explicit six-column metric order.
  - Durable content-addressed `FileArtifactStore` under `data/zeromodel/<project>/<chapter>`.
  - `compile_report` + `load_compiled_report_aggregate` + closure receipt.
  - Declared polarity support; all six default dimensions are higher-is-better, but the
    adapter honours a declared higher-is-worse dimension for separate families/tests.
- `backend/mission_control/living_book/quality_map.py`
  - Exact Markdown section splitting; fence-aware headings; front matter excluded from the
    reader’s coordinate system; Unicode code-point spans.
  - Stable section identity from chapter + heading + occurrence.
  - Current/stale/partial/not-evaluated/unverified/unmapped classification.
  - Fixed display bands: 4–5 strong, 3 moderate, 1–2 concern.
  - Chapter overview, dimension means, unmapped historical evidence, Workbench link.
- `backend/mission_control/living_book/section_evaluation.py`
  - Preview of section coverage and the bounded evaluation action.
  - Confirmation gate, approved route, maximum three sections per request, current-row reuse,
    blocked-observation recording, no manuscript writes.
- `backend/mission_control/living_book/service.py`
  - `quality_map()` wrapper; reads the ALIVE chapter text and Mission evidence.
- `backend/mission_control/api/living_book.py`
  - `GET /api/living-book/projects/{project_id}/quality-map?chapter_id=…`.
  - `GET /api/living-book/projects/{project_id}/quality-map/evaluate/preview?chapter_id=…`.
  - `POST /api/living-book/projects/{project_id}/quality-map/evaluate`.
- `backend/mission_control/config.py`
  - `MISSION_CONTROL_ZEROMODEL_PATH` and `MISSION_CONTROL_ZEROMODEL_ARTIFACTS`.
- `pyproject.toml` / `uv.lock`
  - Add required `numpy` (ZeroModel Core dependency).

Frontend:

- `frontend/src/features/living-book/QualityMapRail.tsx`
  - 46 px fingerprint rail; six dimension cells; accessible buttons; neutral stale/missing
    treatment; keyboard activation.
- `frontend/src/features/living-book/QualityMapPanels.tsx`
  - Coverage/overview summary, readable text-equivalent table, selected-passage detail,
    provenance, Workbench link, VPM artifact details.
  - Build panel: compile/verify, explicit section picker, route/cost note, approval gate and
    evaluation results.
- `frontend/src/features/living-book/BookMarkdown.tsx`
  - Exact source offsets on every block; groups blocks into quality sections using rendered
    spans; renders the rail beside the matching section.
- `frontend/src/pages/LivingBookPage.tsx`
  - Optional “Quality map” toggle, lazy read-only fetch, selected cell → Quality tab.
- `frontend/src/styles.css`
  - Narrow rail, fixed-band cell colours and patterns, responsive treatment.
- `frontend/src/types/living-book.ts`
  - Typed quality-map response.

Tests and evidence:

- `backend/tests/test_living_book_quality_map.py` (11 tests)
- `frontend/src/test/QualityMap.test.tsx` (2 tests)
- `scripts/zeromodel_quality_map/evaluate_sections.py` (explicit owner-authorised pilot tool)
- `scripts/zeromodel_quality_map/normalize_section_spans.py` (append-only coordinate
  alignment; no inference)
- `docs/MC-ZEROMODEL-QUALITY-01/` (this report, discovery, live response, verification JSON,
  screenshots, test logs, staleness check)

No migrations were added. No ZeroModel, Writer or Workbench files were changed by this
work. The working tree already contained unrelated local edits (for example
`editorial_ai.py`, AR-06 documentation and `workbench.cmd`); those were left untouched.


## 4. Pilot result

Book: **Distillation From First Principles**
Chapter: **01 — What Is Knowledge Distillation?**
Edition: pinned ALIVE source, captured 2 December 2026
Source revision: `c9680db5f436ba85b641b2c55a217e12ea9111fafcb1ccf468b3dd60de53ce5c`
Rendered-text revision: `67c85352de5e0be5ae5bd47e6152b829980133d88251a2b4f0c133af733c251a`
Sections in chapter at pilot capture: 13
Current covered sections at pilot capture: 3 (23.08%)
Not evaluated at pilot capture: 10

Authorised section observations (single-run, section scope, `opencode-go/deepseek-v4.1-flash`):

| Section | Overall | Clarity | Argument | Precision | Economy | Voice | Structure |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Opening | 4.17 | 4 | 4 | 5 | 4 | 4 | 4 |
| Six ways distillation can fail | 3.50 | 4 | 3 | 3 | 4 | 4 | 3 |
| What comes next | 3.67 | 4 | 3 | 4 | 3 | 4 | 4 |

The weaker selected cell is **Argument 3/5** in “Six ways distillation can fail”, with the
recorded evidence line: *“A student that matches a wrong teacher perfectly is not a successful
student.”*

Model spend for the authorised pilot: three section-excerpt calls reported 15,511 input
tokens and 741 output tokens in total. The route reported `cost_usd: 0.0`; no provider
invoice/quote is available, so this is recorded as an allowance-equivalent observation rather
than a provider charge. The coordinate-normalisation records and every reader request made
no additional model calls. The reader session created no new quality observations
(`max(created_at)` stayed at the pilot time). The work stayed inside the project’s USD 5
investigation ceiling.

Pilot capture: `quality-map-live.json` (before ALIVE refreshed the source).
Later live capture after the source changed: `quality-map-after-source-refresh.json` — 0
current, 2 stale, 2 unmapped, 9 not evaluated. This is the freshness rule working; the
build panel is the only way to restore current evidence, and it requires confirmation.

## 5. ZeroModel artifact and verification

Actual compiled report:

- `artifact_kind`: `zeromodel.artifacts.compiled-report/v1`
- `artifact_id`: `sha256:eda8d62c97f7686e9c8b06e59ab71ba028f95ff9fef7f184308dfe967d1ccbdf`

VPM artifact:

- `artifact_kind`: `zeromodel.core.vpm-artifact/v1`
- `artifact_id`: `sha256:2c6370d49e36377ac96462f3b045f7353453b5cad37c3d19b1b19eae1acd1b91`

Closure receipt:

- `receipt_id`: `sha256:fcecc266778bee812720608894bef4511a34487a20795716cce607b4227cc837`
- `closure_checks`: 16
- Rows: 3; columns: 6; row order source; column order explicit six-dimension order.
- Raw matrix order matches source section order: Opening, Six ways, What comes next.
- `normalized_values` is preserved as the authentic per-metric min/max matrix; it is **not**
  used for the reader’s colour bands.

Full artifact record: `vpm-verification.json`. The actual canonical bytes are preserved as
`compiled-report.json` and `vpm-artifact.json`; the store also keeps them under
`data/zeromodel/distillation/01-chapter.md/`. Re-hashing those files reproduces both artifact
IDs exactly.

## 6. UI evidence

- `reader-strip-final.jpeg` — final reader with the quality map enabled,
  coverage/overview and the narrow section rail.
- `reader-strip.jpeg` — wider reader view with the same strip.
- `reader-detail-final.jpeg` — final selected-passage detail, including the weak Argument
  cell, evidence, per-dimension values, source/rendered revisions and provenance.
- `reader-detail.jpeg` — wider reader view with the same detail beside the text.
- `reader-build-panel.jpeg` — explicit VPM build/evaluate panel with section picker,
  route, cost note and approval gate.

The strip is 46 px wide at desktop sizes. It reduces to 34 px on medium screens; below 620 px
the rail is hidden and the summary, text-equivalent table and selected-passage detail remain.
Grey/hatched cells are missing or not current; only `CURRENT` cells use the fixed
green/amber/red bands. The summary includes a readable table equivalent.

### Build / evaluate action

The `VPM …` badge is now a button:

- **Verified** — opens the build panel and offers “Rebuild and verify”; this re-runs the
  deterministic compile and 16-check closure from current rows.
- **Not compiled** — explains that a VPM needs section evidence, lists the chapter’s
  sections, preselects up to three unevaluated sections, shows the model route, and requires
  an explicit approval checkbox before “Evaluate selected sections”.
- **Unavailable/error** — shows the exact ZeroModel or artifact error rather than pretending
  a map exists.
- The API enforces confirmation, a maximum of three sections per request, the approved route,
  existing-current reuse, and records a `BLOCKED` observation if model execution fails.
- The reader never starts this action on its own.

`reader-build-panel.jpeg` shows the chapter-2/current-source state: 0 current sections, the
approved route, the section picker and the confirmation gate. `quality-map-after-source-refresh.json`
records the later live state after ALIVE refreshed the source; the original three pilot
observations became stale and the panel correctly offers re-evaluation instead of showing them
as current.

## 7. Freshness and staleness evidence

The live map reports `CURRENT` only for the three aligned observations. A one-character edit
to the opening sentence in a controlled in-memory copy produces:

```json
{
  "coverage": { "current": 0, "stale": 3, "not_evaluated": 10 },
  "vpm": "NOT_COMPILED",
  "stale_reasons": [
    ["Opening", "The section text changed after it was evaluated."],
    ["Six ways distillation can fail", "The recorded rendered-source span no longer matches this section."],
    ["What comes next", "The recorded rendered-source span no longer matches this section."]
  ]
}
```

See `staleness-check.json`. This is the required “edited passage cannot keep showing its old
quality as current” behaviour. The reader does not rewrite the manuscript; the check was an
in-memory copy.

Existing historical section observations that cannot be mapped to a current section identity
are listed separately as `unmapped_historical` and are never painted.

## 8. Test and verification results

Backend focused suites:

```text
backend/tests/test_living_book_quality_map.py  16 passed
backend/tests/test_quality.py                  14 passed
total                                          30 passed (latest run 52.44s)
```

The new tests cover:

- exact section parsing, front matter, CRLF, Unicode offsets and fenced-code false headings;
- source-order and fixed metric order;
- current, stale, partial, unavailable, missing, unverified and unmapped states;
- exact rendered-span and section-SHA mapping;
- VPM compilation, determinism and 16-check aggregate closure;
- declared dimension polarity (positive vs higher-is-worse) producing distinct artifacts;
- no subprocess/model call from the map path;
- evaluation preview without inference;
- confirmation required before section evaluation;
- confirmed evaluation records an observation, rebuilds the VPM, and reuses current rows
  instead of re-billing;
- unknown sections are rejected.

Frontend:

```text
QualityMap.test.tsx                  3 passed
BookMarkdownSourceSelection.test.tsx 3 passed
LivingBookPage.test.tsx              5 passed
total                                11 passed
```

Production build: `npm run build` succeeded (TypeScript + Vite).

Known existing failure, not caused by this change:

```text
backend/tests/test_living_book.py::test_review_artifacts_lists_registered_alive_chapters_without_writer_findings
```

The test fixture `FakeAlive.list_books(self, manuscript_root)` requires an argument, while
`service.review_artifacts` calls `client.list_books()` without one. Both the service call and
the fixture signature are present at HEAD `945ded7`, so this is a pre-existing baseline
failure. The other 17 tests in that file pass.

The new backend module is marked `pytest.mark.long` because its TestClient setup plus real
ZeroModel compilation exceeds the routine-loop budget. It was run here as an acceptance gate.
No full backend or frontend suite was run, per the repository test policy.

## 9. Limitations

1. **The initial pilot had only 3 current sections.** After the source refresh, the live map
   correctly shows 0 current, 2 stale and 2 unmapped for chapter 1; the build panel is the
   explicit path to restore coverage. The strip is deliberately sparse and never fills gaps
   with guesses.
2. **The section evaluator is a pilot, not production.** It reuses
   `ai.scoring.manuscript_cli` on a section excerpt. It is single-run, section-scoped, and
   lacks full chapter context. It is not a Writer-owned rubric and must not be presented as
   one.
3. **Pinned edition vs live Workbench.** The reader evaluates the pinned text. Workbench
   opens its own selected manuscript revision. The detail panel states this and exposes both
   source and rendered revisions; the author must verify the SHA before treating them as the
   same bytes.
4. **The VPM is compiled and verified, not rendered as PNG/SVG.** The reader strip is an
   HTML/CSS fingerprint over raw scores and fixed thresholds. The authentic VPM artifact is
   available in the detail panel and on disk.
5. **Workbench does not yet embed the component.** The current integration is a chapter deep
   link, not a shared reader surface.
6. **No negative-indicator family yet.** Generic phrasing and over-explanation can become a
   separate VPM family when Writer supplies section-bound observations.
7. **No whole-book heatmap.** The response is chapter-scoped; the same pattern can be lifted
   to book scope later.
8. **ZeroModel remains a local checkout dependency.** `MISSION_CONTROL_ZEROMODEL_PATH`
   defaults to `C:\Projects\zeromodel`; the import boundary is explicit and fails closed.
9. **The global prose “CURRENT” semantics were not rewritten.** The existing chapter-level
   quality workspace still compares observations to each other, not to the live file. This
   slice adds a stricter read-only map rather than changing existing quality semantics.
10. **Lifecycle note:** `mc restart mission` reported a port-ownership conflict because the
    launcher chain presents a venv shim and a uv Python process. The app’s own
    `POST /api/restart` was used and health passed. No port owner was killed.

## 10. Reproduce locally

```powershell
# API (read-only)
Invoke-RestMethod "http://127.0.0.1:8790/api/living-book/projects/distillation/quality-map?chapter_id=01-chapter.md"

# Focused backend acceptance gate
$env:PYTHONPATH = "backend"
.\.venv\Scripts\python.exe -m pytest backend/tests/test_living_book_quality_map.py -q

# Reader tests and build
cd frontend
npx vitest run src/test/QualityMap.test.tsx src/test/BookMarkdownSourceSelection.test.tsx src/test/LivingBookPage.test.tsx
npm run build
```

The reader is at `/projects/distillation/read`; enable **Quality map** in the header.

## 11. Recommended next stage

1. Promote section scoring to an explicit, owner-confirmed evaluation action with a model
   route, cost estimate and no automatic execution.
2. Add Workbench embedding of the same strip and selected-cell deep link into its existing
   proposal workflow.
3. Add a book-level overview using the same row data and ZeroModel alternative layouts.
4. Add a second report family for negative indicators, keeping polarity and artifact family
   separate.
5. Resolve the existing chapter-level “current” semantics against live source hashes.
6. Consider rendering the verified VPM as an inspectable image in the expanded view; keep
   the fixed-threshold reader strip as the default.
