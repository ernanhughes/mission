# AR-01 implementation

Status: **implemented as a read-only workspace; AR-01L live qualification BLOCKED**. The persisted Writer report is byte-exact to its recorded Git snapshot but stale against current book files; live ALIVE/UI verification remains unavailable. AR-02 is not authorized to start until its intermediate gate passes.

## User-visible changes

- Added `/review-studio` to the existing Mission Control React router, Workspace navigation and `Ctrl+K` command palette.
- Added a chapter artifact rail from the existing Writer workspace records, showing the owning book, chapter status and finding count without invented data.
- Added a two-column Artifact Studio: the existing ALIVE-backed chapter content renderer and a contextual Writer findings/evidence panel.
- Added report ID, Writer Git source revision, Writer source fingerprint, ALIVE SHA-256 and exact-match state. Findings are only revision-linked when the Writer fingerprint exactly equals the fetched chapter SHA-256. Mismatches remain visible as stale report evidence without an anchor.
- Added read-only text selection for inspection. The selection is explicitly not an edit target; no editing controls, model calls, writes or new persistence were introduced.
- Added routes back to the existing Living Book and Writer pages. The Review Studio query string stores the selected `project` and source chapter ID, so a detail can be bookmarked/reopened.
- Added a direct **Open in Review Studio** link from the selected chapter in `WriterPage`.
- Reused the exported `BookMarkdown` renderer rather than adding a second Markdown parser/viewer.
- Missing, malformed, unavailable, stale and ambiguous source states are shown explicitly. A chapter opens only after its exact source chapter ID uniquely matches the ALIVE chapter inventory.

## Source-backed request path

1. `GET /api/writer/books` supplies the existing Writer report read model and chapter locators.
2. The chapter filename is derived from the Writer's reported relative/source path and matched exactly against `GET /api/living-book/projects/{project_id}` chapter IDs. Multiple matches fail closed.
3. `GET /api/living-book/projects/{project_id}/chapters/{chapter_id}` returns the approved ALIVE source content and `sha256`.
4. The UI renders that returned content with the shared living-book renderer; it does not read manuscript files from the browser or store a copy.
5. Writer finding identity, report ID, locator, excerpt, severity, reason, recommendation and limitations are preserved from the read model.

The APIs and content pipeline are implemented, but no live artifact was demonstrated because Mission Control/ALIVE endpoints were not listening during acceptance checks. Tests use synthetic responses only to verify UI handling; they are not represented as a live demonstration.

## Changed files

- `frontend/src/pages/ReviewStudioPage.tsx`
- `frontend/src/test/ReviewStudioPage.test.tsx`
- `frontend/src/app/App.tsx`
- `frontend/src/components/Layout.tsx`
- `frontend/src/components/CommandPalette.tsx`
- `frontend/src/pages/WriterPage.tsx`
- `frontend/src/styles.css`
- AR-01 programme records in this directory.

No backend source or database schema changed. The pre-existing dirty `backend/mission_control/rein_data/rein_snapshot.json` was preserved.

## Preflight inventory

Ran the deterministic Inspect repository discovery (`python inspect.py discover`) on 2026-12-01; it refreshed `C:\Projects\inspect\output\projects.json` with 143 discovered repositories. The listing includes nested Check corpus and Rein evidence/test worktrees, so 143 is a repository-discovery count, not a count of deployed applications. The semantic capability inventories were not regenerated: Inspect is configured to run its Pi investigation through `opencode-go` / `deepseek-v4.1-flash`, and AR-01 prohibits paid inference. The implementation and reuse records below are source-inspected; no inference was run.

Repository identity and baseline dirty paths at AR-01 start:

| Repository | Branch | HEAD SHA | Pre-existing dirty paths |
|---|---|---|---|
| mission | `main` | `90295020a30dfa886229c03b03486b4d0e1cc9a7` | `backend/mission_control/rein_data/rein_snapshot.json` |
| reader | `hardening/closure-01` | `6c6f3561654e2b9d45f6bb2703c5627938f555da` | untracked `.vale.ini` |
| writer | `main` | `022fc74debcb0e15286fb727d055b5737a485ac3` | untracked `scripts/c07_admit.py`, `scripts/c07_build_handoff.py`, `tests/runtime/test_origin_contract.py` |
| workbench | `main` | `f2710bd0cb63583bbe0bd1a0a6b5f640d0760f60` | untracked `conversations/`, `instance.json` |
| worker | `main` | `be452f4183e643e753fa24b36ae7323376fd2b75` | none |
| alive | `main` | `9d317835247166bd13acf47abfb7b6e62a15a7dd` | untracked `alive.cmd` |
| stephanie | `main` | `71b1cddcf1d7e79adbb69324210cb06b98db2a0b` | none |
| next | `main` | `4fd754769648b6d3eedbe34e2980b108dac40303` | none |
| improve | `main` | `de8294a59ac793554ce690f1d2cc109f8fb523e3` | none |
| check | `main` | `61cf259070d8a308f4649a6cdfc9b8b7ec5909bd` | `src/check/migrate.py`, `src/check/pgstore.py`, `tests/test_pgstore.py` modified |
| rein | `main` | `7cb1ba84375651a69ae7701dfec464d8666f960e` | `docs/programme/REIN-C02C03-CAMPAIGN.md` and `docs/programme/REIN-C02C03-WORKSTREAM-C.md` modified; `docs/programme/REIN-C10-MATURITY-MATRIX.md`, `REIN-C10-PLAN.md`, `REIN-C10-REPORT.md`, `REIN-C10Q-MATURITY-MATRIX.md`, `REIN-C10Q-PLAN.md`, `REIN-C10Q-REPORT.md` untracked |
| bookbuilder | `main` | `1a65c10c818ef6c26bed0e3a2faf394972983fb8` | untracked `fine-tuning.toml`, `harness.toml`, `machine-coding.toml`, `thinking.toml` |
| hugo-bookkit | `release/v0.6.1` | `c64dcc004eaf87d8cb4d728f62b636b05e32b451` | none |
| video | `main` | `e28695bc1c70a413d2342d0cd5333b15d6e2df54` | Modified: `docs/research/VIDEO-ANIME-LEDGER.md`, `renderers/remotion/package.json`, `renderers/remotion/src/index.tsx`, `src/video_runtime/evaluators.py`, `src/video_runtime/library.py`, `tools/anime02/puppet.py`, `tools/anime07/build_library.py`, `tools/anime07/library/catalogue.json`, `tools/anime07/manifests/ab_method_b.json`, `tools/anime07/manifests/shot_b_walk.json`. Untracked: `docs/research/VIDEO-ANIME-07/`, `VIDEO-ANIME-08/`, `VIDEO-INFOGRAPHIC-01/`, `VIDEO-INFOGRAPHIC-03/`, `examples/infographics/`, `renderers/remotion/package-lock.json`, `renderers/remotion/src/infographic/`, `renderers/remotion/src/render-infographic.ts`, `tests/test_anime07.py`, `tests/test_anime08.py`, `tests/test_infographic.py`, `tools/anime07/compare_ab.py`, `tools/anime07/manifests/shot_cupv2.json`, `shot_knowledgecand.json`, `shot_randomcand.json`, `tools/anime07/render_search_winners.py`, `search_guided.py`, `version_cup.py`, `tools/anime08/`, `tools/infographic/`, `tools/svg01/` |
| zeromodel | `main` | `6387c857d6b78b95776d7751c54a12ea1dddd761` | none |

The list records the relevant ecosystem repos named by the commission. All sibling dirty paths were left untouched. Mission Control's implementation files in this report are AR-01 changes, not baseline dirt.

## Run / rollback

Run the existing Mission Control backend and frontend using the repository's normal startup process, then open `/review-studio`. The read panel requires the existing Writer integration data and the project's ALIVE-backed reading source.

Rollback: remove the `/review-studio` route and Workspace/palette entries, remove the WriterPage link, and remove `ReviewStudioPage.tsx`, its test and its CSS block. No migration or external owner rollback is needed.

Independent review returned CONDITIONAL GO. The review findings were fixed and covered by the final focused tests: malformed chapter content is rejected before rendering, Writer dimension and measured values appear with findings, and the Writer return link restores book/chapter context. Live screenshots and source-backed acceptance remain outstanding; see `AR-01-ACCEPTANCE.md`.
