# REIN-UI-01 — Acceptance Report

**Task:** Redesign `/rein` as a restrained engineering dashboard and add a governed action centre with a safe fallback.
**Repository:** `C:\Projects\mission`
**Acceptance date:** 2026-12-03
**Live app:** `http://127.0.0.1:5173/rein` (Vite dev server, `/api` proxied to Mission Control on `127.0.0.1:8790`)

## Outcome

Stage A is implemented and live-verified against the real REIN snapshot. `/rein` is now a tabbed,
read-only dashboard with source/age restrictions, derived metrics, structured attention and
portfolio views, workflow stage evidence, aggregate opportunity/research summaries, and an
action centre.

Stage B is implemented only as the permitted safe fallback: **deterministic, editable,
copyable engineering-prompt previews**. Pending proposal retention is explicitly **BLOCKED**
because no qualified REIN action store contract exists. No proposal store, execution engine,
model call, write, approval, or dispatch was added. Stage B should not be described as complete
beyond preview/copy.

## Exact commands and results

Run in `C:\Projects\mission\frontend`.

| Check | Command | Actual result |
| --- | --- | --- |
| Baseline tests (before changes) | `npm test -- --reporter=verbose` | 2 failed files / 37 passed files (39 total); 6 failed tests / 226 passed tests (232 total) |
| Baseline build (before changes) | `npm run build` | **success** (`tsc -b && vite build`) |
| Focused REIN tests (final) | `npx vitest run src/test/ReinPage.test.tsx` | **1/1 file passed; 10/10 tests passed** |
| Full test suite (final) | `npm test -- --reporter=dot` | 2 failed files / 38 passed files (40 total); 6 failed tests / 236 passed tests (242 total) |
| Production build (final) | `npm run build` | **success**, 1.07 s; same pre-existing chunk-size warning only |
| Live dev app | PowerShell: `$env:MISSION_CONTROL_PORT="8790"; $env:MISSION_CONTROL_IDENTITY_PORT="8790"; npx vite --port 5173 --strictPort` | Running; `/api/rein/status` through 5173 returned the real 8790 response |
| Production build at Mission port | Opened `http://127.0.0.1:8790/rein` after build | New page rendered (6 metric cards, 9 tabs) |

The six full-suite failures are the **same pre-existing unrelated failures** seen in the baseline:
three in `src/test/Publishing.test.tsx` and three in `src/test/StephaniePanel.test.tsx`. No REIN
test fails. The full suite exit code remains non-zero because of those existing failures.

**Parent verification (2026-12-03):** the focused REIN suite was independently re-run at
**10/10 passed**. The production build initially failed on two unrelated `LivingBookPage.tsx`
calls to `toast.push("warning", ...)` because the shared Toast type did not include `warning`.
The shared component was extended with a warning kind and style, then `npm run build` succeeded
in 1.03 s. The final logs are `parent-build.log` and `parent-focused-tests.log`. A later full-suite run reported 9 failures / 234 passed: the six baseline failures
above plus three unrelated timeouts (`InspectPage`, `LivingBookPage`, `ReviewStudioPage`) under
the concurrent working tree. The production page at `http://127.0.0.1:8790/rein` rendered the
real snapshot with 0 console errors and the workflow metric loaded as 11. The temporary Vite
dev server was stopped.

Logs are saved beside this report:

- `baseline-tests.log`, `baseline-build.log`
- `after-tests.log`, `after-build.log`
- `rein-focused-tests.log`

## Baseline vs after screenshots

| Baseline (old page, Mission build served on 8790) | After (live API on 5173) |
| --- | --- |
| `before.png` — flat research-ledger dump | `after-overview.png` — dashboard overview |
| | `after-attention.png` — default open/actionable attention |
| | `after-attention-detail.png` — full-note drawer |
| | `after-portfolio.png` — searchable, sortable portfolio table |
| | `after-portfolio-detail.png` — verdict/detail drawer |
| | `after-workflows.png` — workflow stage progression |
| | `after-workflows-detail.png` — expanded evidence |
| | `after-actions.png` — action centre and contract status |
| | `after-action-prompt.png` — copied prompt preview |
| | `after-operations.png` — activation matrix and restrictions |
| | `after-overview-dark.png` — dark theme |
| | `after-mobile-attention.png` — 390 px responsive view |

## Live snapshot values (actual, not fixtures)

Header metadata from `/api/rein/status`:

- Source: `REIN-C10Q-R1 oracle qualification 2026-11-30; Worker only; no heldout execution; history preserved`
- Observed: `2026-11-30`
- Digest: `81f185647eb167d2`
- Snapshot age at acceptance: `3 days old`
- Snapshot contract value: `rein-mc-readonly-v1` (stored in the snapshot; not repeated in the envelope)
- Read-only restriction: no writes, execution, model calls, approvals, or purchases

Pages/views rendered from the real data:

| View | Actual numbers |
| --- | --- |
| Overview primary metrics | 43 repositories inventoried; 3 confirmed defects; 0 open repairs; 2 integration limitations; 393 underutilised capabilities; 11 workflows needing attention |
| Overview integrity summary | 43 inventoried / 43 profiled; 37 inventoried-only / 6 with recorded verdicts; 18 open attention / 28 historical; 11 workflows record a blocker; 0 production-complete of 13 attempted |
| Attention | 46 total; 18 open/actionable; 28 historical/resolved; default view shows the 18 open records |
| Portfolio | 43 rows; 37 inventoried-only; 6 verdict rows; distinct `inventoried`, `methodological_defect`, `unresolved`, `unresolved+gap`, `original_justified-caveated`, `original_justified+blocked`, and `confirmed_clean` verdicts |
| Investigations | 6 non-inventoried records; 5 prompt-eligible; 1 confirmed clean |
| Workflows | 11 records; 2 test-qualified; 1 oracle-qualified; 2 approval-pending; 3 research-executed; 3 negative/blocked; **0 live-verified**; source reports 13 attempted and 0 production-complete |
| Opportunities | 393 underutilised capabilities, 3 deferred opportunities, 26 improvement records; individual opportunity records not exposed |
| Research | 9 discoveries, 15 outcomes, 4 W2 experiments, 32 retrieval evaluation queries; individual research records not exposed |
| Actions | 23 eligible findings (18 open attention + 5 non-inventoried portfolio); retention blocked; execution absent |
| Operations | 5 lanes: 2 active, 1 qualified, 2 blocked; no live service-health probe performed |

No fabricated `assessed` count, integrity score, capability list, opportunity list, or research
record list is shown.

## What was implemented

### Changed files

- `frontend/src/pages/ReinPage.tsx` — complete dashboard rewrite and action centre.
- `frontend/src/styles.css` — scoped REIN styles, responsive rules, light/dark-compatible tokens.
- `frontend/src/features/rein/rein-model.ts` — types, attention/verdict/workflow state mapping,
  project inference, deterministic prompt generation, snapshot age, eligibility rules.
- `frontend/src/test/ReinPage.test.tsx` — 10 focused tests.
- `docs/acceptance/REIN-UI-01/` — screenshots, logs, this report.

No backend file and no unrelated Mission Control tab was changed.

### Stage A

- Header: title `REIN — Portfolio Integrity & Improvement`, purpose subtitle, actual source,
  observed date, digest, snapshot age, historical-data warning, read-only/execution boundary,
  and a working refresh control (re-issues the four GETs only).
- URL-backed tabs: `Overview`, `Attention`, `Portfolio`, `Investigations`, `Workflows`,
  `Opportunities`, `Research`, `Actions`, `Operations` under `?view=...`.
- Overview: six reliable primary metric cards, current-integrity summary, highest-priority
  open attention, workflow blockers, historical/resolved count, and aggregate
  opportunity/research cards. Metric cards navigate to the relevant tab.
- Attention: search, open/historical/all grouping, exact-state filtering, deterministic
  priority ordering, derived human labels, affected-project inference (marked inferred),
  preserved raw state strings, full-note drawer, and prompt action for eligible records.
  Default is open/actionable; historical records remain accessible.
- Portfolio: searchable and sortable table; verdict and depth filters; neutral `inventoried`
  badge (never green/verified merely for having a profile); distinct verdict tones; row detail
  drawer with repository, revision, verdict, coverage, detail, interpretation, and snapshot
  provenance.
- Investigations: all non-inventoried records, severity ordering, progressive evidence
  disclosure using the exact fields the snapshot exposes, and portfolio links.
- Workflows: stage progression as `system → state` using the actual state strings; status and
  classification badges; blockers; expandable per-step evidence; explicit warning that no
  separate L0–L7 maturity field is exposed; negative/incomplete records retained.
- Opportunities/Research: aggregate cards plus explicit contract-limitation panels and
  clearly labelled derived lists from workflows/portfolio/attention. No invented records.
- Operations: activation matrix with actual lane states, snapshot provenance, explicit
  no-live-health claim, and recorded blockers.
- Loading, API error/retry, unavailable, partial-source, and empty states are implemented for
  every API. Unavailable data renders as unavailable/Not reported, never as zero.

### Stage B — safe fallback

Existing contracts inspected:

- `/api/praxis/proposals` — capability-bound governed proposal import/approve/execute path.
- `/api/inspect/opportunities/{id}/proposal-draft` — Inspect-snapshot-only bridge.
- `/api/work-envelopes` — requires an existing Work episode/objective and pre-authorised intent.

None accepts a REIN finding without inventing a capability/acceptance or episode binding, so
none was reused. The page shows the actual inspected contracts and why they do not apply.

The real action is **Draft engineering prompt**. It deterministically includes:

- source finding id; project/repo/revision where available;
- observed snapshot, source, and digest;
- reason and the recorded evidence note;
- derived category (one of INVESTIGATE / REPAIR / VERIFY / REASSESS / REVIEW / REPRODUCE /
  INTEGRATE / EXPERIMENT / IMPROVE / REQUEST_APPROVAL / DEFER / NO_ACTION);
- scope, restrictions, required tests/evidence, and completion criteria;
- an explicit retention-status block.

The prompt is editable and copyable. The live check copied W1's prompt through the Clipboard
API, showed `Copied to clipboard.`, and clipboard read-back matched apart from browser CRLF
normalization. Prompt generation performed **no fetch and no POST**.

## Checklist

| Area | Status |
| --- | --- |
| Visual dashboard redesign | **IMPLEMENTED · TEST VERIFIED · LIVE VERIFIED** |
| Data integrity (actual source/digest/age, no invented scores) | **IMPLEMENTED · TEST VERIFIED · LIVE VERIFIED** |
| Navigation/usability (URL tabs, filters, drawers, sorting) | **IMPLEMENTED · TEST VERIFIED · LIVE VERIFIED** |
| Attention/portfolio/workflow semantics | **IMPLEMENTED · TEST VERIFIED · LIVE VERIFIED** |
| Action preview generation and clipboard copy | **IMPLEMENTED · TEST VERIFIED · LIVE VERIFIED** |
| Pending proposal retention | **BLOCKED — no qualified REIN action store contract** |
| Execution integration | **BLOCKED — read-only boundary; no execution route used** |
| Governance (GET-only; no write/model/approval/action call) | **IMPLEMENTED · TEST VERIFIED · LIVE VERIFIED** |
| Loading/empty/partial/error states | **IMPLEMENTED · TEST VERIFIED** (unavailable/empty/error tested in Vitest; live path had data) |
| Light/dark compatibility | **LIVE VERIFIED** (`after-overview-dark.png`) |
| Responsive/no horizontal overflow | **LIVE VERIFIED** at 1920, 1280, 1024, 768, 390 px |
| Full Stage B proposal retention/execution | **BLOCKED / NOT COMPLETE** |

## Limitations and honest non-claims

- **Opportunities and Research are aggregate-only.** The snapshot/API exposes no individual
  opportunity or research record arrays. Derived lists in those views come from existing
  workflows, portfolio verdicts, and attention records, and are labelled as derived.
- **No REIN retention store.** The action centre can draft and copy a prompt; it cannot retain
  it as a proposal. No competing store was created. Proposal retention remains blocked.
- **No execution.** There is no execute, approve, dispatch, write, deployment, purchase, or
  automatic model-call action on `/rein`.
- **Snapshot age.** The snapshot is three days old at acceptance (observed 2026-11-30) and is
  labelled historical/historical snapshot, not live.
- **Aggregate mismatch is intentional and visible.** `confirmed_defects=3` is a source
  aggregate; the portfolio exposes 6 non-inventoried verdict records, not three confirmed-defect
  rows. The UI labels the metric as an aggregate and links to the 6-record investigations view.
- **Workflow records vs attempted.** Source reports 13 workflows attempted, but only 11
  workflow records are exposed; both numbers are shown.
- **Maturity field.** The snapshot does not expose a separate L0–L7 maturity field. The UI
  preserves the recorded status strings and states this limitation.
- **Pre-existing test failures.** Full-suite tests still fail only in
  `Publishing.test.tsx` (3) and `StephaniePanel.test.tsx` (3), identical to baseline and
  unrelated to REIN.
- **Known local config mismatch.** `frontend/.env.local` sets Mission ports to 8792, while the
  live Mission instance is on 8790. Acceptance used an explicit `MISSION_CONTROL_PORT=8790`
  override; `.env.local` was not modified to avoid changing unrelated local setup.
- **Screenshots are from the live API.** `after-*.png` were captured from
  `http://127.0.0.1:5173/rein` proxied to 8790, not from mocked responses. Vitest mocks were
  used only for empty/unavailable/error behavior and focused regression tests.
