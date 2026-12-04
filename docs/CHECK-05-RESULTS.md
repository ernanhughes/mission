# CHECK-05 — Mission Control integration results

Baseline inspected before implementation:

- `C:\Projects\check` @ `1eadfdf` (main), clean tree.
- `C:\Projects\mission` @ `7b49310` (main), which already contained the
  earlier observability-only CHECK-05 commit `9029502`, plus unrelated
  uncommitted author work. The author work was preserved and not committed.
- Live Check PostgreSQL (`CHECK_DSN`, database `check`) and the disposable
  integration database (`CHECK_TEST_DSN`, database `check_test`).
- Registered Windows task `Check daily engineering review` (daily 05:00,
  interactive principal, wrapper `ops\run-daily.ps1`).
- Existing reports under `C:\Temp\check\runs`.

A real Check execution was already active when implementation began
(`2026-12-03_224410`, pid 20472). It was left untouched. It produced the live
pending repair used in the acceptance evidence and was still running at the
time of the read-only browser capture; this is recorded honestly rather than
being presented as a completed overnight run.

## What was implemented

### Mission Control

- First-class **Check** navigation entry (already present from `9029502`) and
  six working tabs: Overview, Repositories, Findings, Repairs, History,
  Settings.
- Overview shows the latest completed execution (not a half-written active
  row), current active-run state, repository/coverage counts, commits/files,
  tests, AI calls, measured cost, verified/pending/applied/blocked/failed
  repairs, attention items, recent findings/repairs, qualification limits and a
  guarded run control. It also exposes resume for the latest interrupted run
  when one exists.
- Repositories first shows the configured set; excluded repositories are one
  explicit toggle away. The table shows live branch/HEAD, mode, review status,
  coverage, finding/repair counts, last successful review and per-repository
  review-only dispatch. Detail shows commits, outstanding findings, repairs,
  execution history, reports, config and limitations.
- Findings is the authoritative ledger view with repository/severity/status/
  confidence/type/repair/date/search filters and pagination. Detail includes
  the retained description, reproduction, source location availability,
  associated execution and repair summary. No status editing is exposed.
- Repairs keeps prepared/unverified, independently verified, pending
  application, applied, failed and blocked distinct. Detail shows original
  defect, verification note, actual candidate branch (discovered from the
  commit), changed files, git diff, target state, application blockers and the
  revalidation requirements. No apply/merge action exists. **Copy full repair**
  places the complete, plain-text repair record on the clipboard for sharing.
- History shows real executions with coverage, findings, repairs, tests, cost,
  retained reports and 30-day charts (cost, findings, verified/applied repairs,
  outstanding, coverage, duration). Cost and usage are shown separately from
  Mission Control's ecosystem-wide usage. Per-repository/model cost remains
  unavailable and is labelled, not estimated.
- Settings displays authoritative mode/repair authority/discovery/AI/store
  configuration read-only, the registered Windows task, pause/enable controls,
  weekly qualification limits and editable execution-envelope settings. It
  also states every unsupported control explicitly.
- Operational actions are recorded in Mission Control's existing activity
  trail (`integration_action`, source `check`) for dispatch/resume/config/
  schedule changes.

### Check

- `check config show` and `check config set --json ...`: a Check-owned,
  validated, atomic TOML writer that preserves unrelated fields and comments.
  It can change only bounded execution settings (window, budgets, timeouts,
  maximum repair attempts). It deliberately refuses `repair.apply_to`,
  `repair.push`, model routing, discovery scope and storage.
- Fixed a pre-existing discovery status-classification bug: worktree-only
  changes reported as `~M` were also being counted as staged. Covered by the
  updated discovery test.
- Strengthened the legacy-schema migration test so it restores the shared
  disposable test schema and cannot poison later integration tests.

### Deliberately not implemented

- No repair-apply endpoint or branch merge. Check's CLI has no post-hoc apply
  operation, and Check's target/verification gates must remain authoritative.
- No finding-status editor, retry-verification, reject/defer or safe
  cancellation operation. Check exposes none of these safely today.
- No second scheduler. Pause/enable operate only on the existing task.
- No write access to Check's PostgreSQL schema from Mission Control.
- No repository priority/cost/transition history invented where Check stores
  none.

## Database integration mechanism

Mission Control uses direct, parameterized, read-only PostgreSQL queries for
reporting (`psycopg`, `default_transaction_read_only=on`, 8-second statement
timeout, short-lived connections, fixed column/sort allowlists). Mission
Control never migrates Check's schema and never inserts/updates/deletes Check
rows. Check remains the sole ledger writer.

Configuration mutations go through Check's own CLI. Run dispatch starts Check's
own CLI detached; Check's single-run lock is authoritative and duplicate
dispatch is additionally guarded in-process. Report access is constrained to
`summary.json`, `SUMMARY.md` and per-repository `.md` files inside the validated
run directory. No credentials are returned by the config API.

## Live acceptance evidence

Environment: isolated Mission Control on `http://127.0.0.1:8791` (temporary
Mission SQLite; no production Mission database writes) reading the **live**
Check PostgreSQL ledger read-only. Check remained independently operational
throughout; its existing run and Windows task were not modified.

- Navigation, six tabs, loading/empty/error states, desktop 1440 px and narrow
  390 px captures: `docs/acceptance/check-05/`.
- Browser console errors: **0**. Page errors: **0**.
- Narrow viewport horizontal overflow: document width 390 px = viewport 390 px.
- Actual finding opened: `CHK-08626DE16AFE` (`rein`, LOW, open), title
  “Claimed 138 Worker calls vs 137 scored tasks in table”.
- Actual repair opened: `CHK-B9E041EC0E60` (`capsule`, MEDIUM), status
  `PENDING_APPLICATION`, candidate commit `b208819`, branch
  `check/2026-12-03_224410/capsule`, verification PASS text retained. The UI
  correctly reports two changed files, the diff and the blocker: the target
  moved from `bf5a772…` to `82a4669`, so Check must revalidate before any
  application. Application remains unavailable and explicitly non-operational.
- Actual report opened: `2026-11-30_225518` `SUMMARY.md` + `summary.json`.
- Schedule displayed from `schtasks`: task
  `Check daily engineering review`, next run `12/4/2026 5:00:00 AM`, last run
  `12/3/2026 9:29:35 AM`, last result `-2147020576` (surfaced as an attention
  item; the pre-existing scheduler failure was **not** altered).
- Qualification limits displayed: precision 83%, corpus recall 50%,
  held-out recall 25%, known silent missing-operation weakness, model
  nondeterminism, and the explicit “clean report does not prove defect-free”
  caveat.
- The completed overnight-style execution `2026-12-03_224410` recorded 8/44
  repositories reviewed, 13 commits / 43 files, 20 findings, 9 tests passed /
  11 failed, 46 AI calls and $0.3435 measured. The live ledger showed 52
  unresolved findings (42 open, 10 blocked) and one independently verified
  repair pending application.

### Manual review-only dispatch through Mission Control

After the existing execution completed and released Check's lock, Mission
Control's Overview run control was used in a browser to dispatch a review-only
execution for `improve`, with an explicit 1-hour review window:

- Dispatch ID `82ec6194a127`; Check run `2026-12-04_001537`.
- Mode `review-only`; selected repository `improve`; window `1` hour.
- Check completed independently in 0.2 s with 1/44 repositories reviewed,
  0 commits, 0 findings, 0 AI calls and a retained report.
- Cost is `unknown` (zero calls, not measured), never shown as billed $0.
- The new execution appeared in History (`13-history-after-dispatch.png`).
- `improve` HEAD `745d0ca2ed6383c4daeaac0623ab899a93c9fe43`, branch `main`
  and clean working tree were identical before and after. No repository was
  changed.
- Mission Control recorded the dispatch in its activity trail
  (`integration_action`, source `check`, dispatch ID above).
- The dispatch log is `C:\Temp\check\runs\mc-dispatch-82ec6194a127-20261204-001536.log`.

Supporting files:

- `docs/acceptance/check-05/browser-verification.json`
- `docs/acceptance/check-05/dispatch-evidence.json` (real browser dispatch)
- `docs/acceptance/check-05/clipboard-verification.json` (real browser copy)
- `docs/acceptance/check-05/live-data.json` (sanitized live API snapshot)
- `docs/acceptance/check-05/01-overview.png` … `11-repairs-narrow.png`
- `docs/acceptance/check-05/06b-repair-blockers.png`
- `docs/acceptance/check-05/12-dispatch-active.png`
- `docs/acceptance/check-05/13-history-after-dispatch.png`

## Verification and tests

- Mission Control Check API: **14/14 passed** against the real disposable
  `check_test` PostgreSQL database, including a real Check CLI review-only
  execution end-to-end (`CHECK_TEST_DSN`; temp repository/config; report written;
  repository HEAD and working tree unchanged).
- Mission Control combined check/integration/security/isolation tests:
  **31/31 passed**.
- Frontend CheckPage: **11/11 passed**; `tsc -b` and production `vite build`
  pass.
- Check repository suite: **78/78 passed** (including new config-update tests
  and the full PostgreSQL integration suite).
- Browser: actual live ledger read-only verification, 0 console/page errors,
  desktop and narrow viewports.

The full Mission Control frontend suite currently reports 243/249 passing with
six pre-existing failures in `StephaniePanel.test.tsx` and `Publishing.test.tsx`
under the author's unrelated uncommitted work (port/config expectations). No
Check test or Check UI test is among those failures. The full Mission backend
suite is large (1,265 discovered); a focused 31-test Check/integration/security
selection passes. The repository-wide test harness stops at its configured
300-second cap, so it is not claimed as a completed full-suite run.

## Follow-up defect repair (Writer)

The live Check ledger exposed a genuine Writer defect in the origin contract:
the test expected Next/Improve origins and workflow/handoff provenance, while
`EditorialOriginReference` still allowed only the legacy owners/kinds and
rejected the extra fields. The model now accepts Next `research_assessment` and
Improve `impact_assessment`, carries optional workflow + handoff provenance,
defaults `authority_scope` to `provenance_only`, rejects approval/mutation
authority and validates the new digests. Existing candidate identities remain
stable by normalising optional new fields out of the identity digest.

Verification: 38 relevant Writer tests pass, including the previously skipped
`build_origin` handoff test. Writer commit: `47f6f647d88b625e91f9eb114c263db6ad577eca`.

## Actual AI costs

Check's ledger now records **$0.5685 measured** over five executions (three
measured, two unknown). The substantive overnight-style execution
`2026-12-03_224410` measured **$0.3435** across 46 AI calls / 725 agent steps;
the earlier runs measured $0.225. The review-only acceptance dispatch made
0 AI calls and its cost is truthfully `unknown`, not $0. The CHECK-05
integration itself made no AI calls.

## Remaining limitations

- Repair application, retry-verification, reject/defer and safe cancellation
  are not exposed because Check has no safe authoritative operation for them.
- Verified repairs remain pending. A future application must revalidate target
  revision, working tree, candidate identity, verification evidence and
  authorisation inside Check.
- Finding status transitions, new-versus-recurring history, expected-behaviour
  fields and occurrence counts are not stored by Check.
- Repository priority and per-repository AI cost are not Check fields.
- Execution trigger, execution mode per historical run and phase-level progress
  are not recorded by Check. Only repository completion checkpoints are shown.
- Daily trigger time, task principal, repository include/exclude/scope,
  per-repository application authority, model routing and storage are read-only
  in Mission Control; changes remain explicit Check configuration decisions.
- Manual execution budget override is unsupported by Check's CLI.
- The live Windows task's last result is a pre-existing failure and remains
  visible under “Needs attention”; CHECK-05 did not silently repair or hide it.
- Qualification precision/recall remain historical corpus measurements, not
  live defect rates.
- Check attributes a finding to the run in which it was first observed. When a
  later run repairs such a prior finding, the finding ledger and candidate
  branch are correct but the later run's summary can undercount pending
  repairs. Mission Control uses the repair ledger for its pending/applied
  counts and resolves the candidate branch from the commit; it does not rewrite
  Check's historical run rows.

## Changed files

Check:

- `src/check/config_update.py` (new)
- `src/check/cli.py`
- `src/check/discovery.py`
- `tests/test_config_update.py` (new)
- `tests/test_discovery.py`
- `tests/test_pgstore.py`
- `README.md`
- `docs/DAILY.md`

Writer:

- `packages/writer-runtime/writer_runtime/domains/validation/editorial_candidate.py`
- `tests/runtime/test_origin_contract.py`
- `tests/runtime/test_improve_handoff.py`

Mission Control:

- `backend/mission_control/api/check.py`
- `backend/tests/test_check_api.py`
- `frontend/src/pages/CheckPage.tsx`
- `frontend/src/features/check/check.css` (new)
- `frontend/src/types/check.ts`
- `frontend/src/test/CheckPage.test.tsx`
- `README.md`
- `docs/CHECK-05-RESULTS.md`
- `docs/acceptance/check-05/*` (new evidence)

## Local commits

- Check: `306a42b` — bounded config interface, atomic TOML writer, discovery
  status fix and tests.
- Writer: `47f6f647d88b625e91f9eb114c263db6ad577eca` — provenance-only Next/Improve
  origin contract and re-enabled handoff test.
- Mission Control: `56a94e6` plus the copy-follow-up commit made after this
  verification; not pushed. Unrelated author work remains uncommitted.

No push was performed. Existing production repair authority was not changed.

