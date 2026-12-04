# 24 — HARNESS-02A implementation and preflight

**Date:** 2026-12-04 · **State:** implementation complete; HARNESS-02B not authorized

## Decision and boundary

The CULTIVATION-HARNESS-01 conditional-go commission authorized HARNESS-02A. This report records its implementation and preflight. It does not authorize manuscript disclosure to a model, Worker inference, canonical manuscript changes, production restart/deployment, commit or push.

## Implemented

- Mission now exposes a read-only `mission.harness-project-understanding.v1` projection for registered project IDs `mission`, `worker` and `harness`. For application profiles, only a confirmed `SoftwareCharter` is owner intent; draft text and project descriptions remain non-authoritative. The book has no book-specific owner-purpose record yet, so its intent is explicitly unknown. Repository and book state are separate observations.
- The Harness book profile allows only `candidate_artifact` effects. A Worker launch whose verified Work Outcome project key is `harness` now returns `409 HARNESS_02B_REQUIRED` before Worker catalogue access or envelope registration. The canonical source mutation policy is false.
- The Mission Harness page has a **Project Understanding** tab showing the profiles and the candidate-only/live-approval gate.
- Writer's clean project registry received one `harness` entry, with `training.enabled: false` and `content/books/harness/*.md` as the sole editing-audit source. No Writer application source was changed.

## Baseline

Writer's deterministic read-only audit was stored as `edit-20261204T005824203220Z-2fddb251c810` (profile `technical-nonfiction-v1@1.0.0`). It covers 30 chapter files at clean Harness-book revision `b27b6a59ea1d69f676c2a54a5ec69a6f93a50ebd`, canonical fingerprint `2fddb251c810768e32830a9bdd98bae0ee80c8e34f8545b0f761ca76753b0138`. The report contains 65 review signals (5 high, 47 medium, 12 low, 1 informational); these are mechanical review prompts, not editorial findings or a quality score. The audit reports `model_calls: 0`, `network_required: false`, and read-only mode. It wrote a Writer report only; no chapter file was changed.

No chapter or finding has been selected with the author. Selection must account for the book's purpose and the limits of mechanical readability signals.

## Worker preflight and cost

`D:\tools\mc.bat status` reported Mission, Worker, Writer, Workbench and ALIVE healthy before preflight. Worker catalogue and availability were inspected with GET requests only.

| Route | Catalogue data policy | Catalogue state | Observed allowance-equivalent schedule |
|---|---|---|---|
| `opencode-go/deepseek-v4.1-flash` | private | active; verification unverified; last observed available | $0.15/M input, $0.60/M output |
| `opencode-go/gpt-6-luna` | private | active; verification unverified; last observed available | $0.10/M input, $0.50/M output at listed context tier |

For both model IDs, `GET /v1/models/availability` returned no current discovered models and warned that past success does not establish remaining quota or production approval. Therefore current availability and remaining quota are **unknown**; neither route is qualified for chapter cultivation. The listed subscription schedule is an allowance-equivalent estimate, not an invoice. No output/input caps for a selected passage have been agreed, so no complete investigation estimate or reservation was made. The project hard ceiling remains **$5.00**. No inference occurred; model usage and investigation spend for this stage are **$0.00**.

The existing Mission `/api/harness/executions` adapter only accepts configured free, `local_only` routes and sends a Work Outcome objective; it does not carry a chapter passage or create an isolated candidate artifact. It therefore cannot currently execute the preferred private-data route or the commissioned chapter-cultivation task. HARNESS-02A did not loosen those existing restrictions.

## Verification

- `backend/tests/test_harness_api.py` and `backend/tests/test_harness_project_understanding.py`: 17 passed together before the final launch-gate test was added; the two profile tests subsequently passed after the application/book intent distinction was tightened. Observed wall time exceeded two seconds, so both files are marked `pytest.mark.long` for future routine-loop exclusion.
- Targeted `test_book_project_launch_is_blocked_until_harness_02b`: 1 passed; the check proved blocking occurs before Worker access and envelope registration.
- `frontend/src/test/HarnessPage.test.tsx`, project-understanding test only: 1 passed, 9 skipped; Vitest duration 0.87 seconds.
- No full backend/frontend suite, Writer test suite, or unrelated long suite was run.

## Outstanding 02B gates

1. Select the chapter, bounded passage and Writer signal with the author; freeze the exact scope and rubric.
2. Obtain independent source-level review of the Mission/Worker/Writer contract and isolation boundary; this remains pending.
3. Qualify an exact Worker route for the selected book context, including a synthetic non-book probe, provider/fallback behavior, and current data policy/availability; define the narrow Worker request that carries only approved context.
4. Prove a candidate-only isolated workspace and exact read/write scope; this implementation only enforces the project-level execution stop and does not yet create a candidate workspace.
5. Estimate and reserve total usage under $5.00 using selected token/output bounds.
6. Present the proposed service operations, evaluation and evidence artifacts for explicit operational approval.

There is no first workflow trace, failure/recovery trace, independent assessment, retained-learning retrieval demonstration, candidate evaluation or author decision yet. The code changes are source-only; the current healthy Mission process was not restarted. No canonical manuscript content, schema, or database was changed.

## Repository identities and preservation

- Mission: `main` at `9070595`; existing dirty/untracked programme and REIN work remains present. HARNESS-02A changes are limited to the Harness API, focused tests, Harness UI/test and planning package.
- Worker: `main` at `b588d80`, clean.
- Writer: `main` at `47f6f647d`; only `config/web/projects.yaml` is changed by this stage. No Writer source changes were overwritten.
- Harness book: `main` at `b27b6a5`; clean. No manuscript file was modified.

No repository commit or push was made.
