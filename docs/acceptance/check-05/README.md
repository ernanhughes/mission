# CHECK-05 acceptance evidence

This directory contains read-only browser and API evidence for the Check
integration in Mission Control.

## Method

- Mission Control: isolated instance on `http://127.0.0.1:8791` using temporary
  Mission SQLite state (`MISSION_CONTROL_MONITOR=0`). No production Mission
  database writes.
- Check: live operational PostgreSQL ledger (`CHECK_DSN`, database `check`) via
  read-only transactions. The registered Windows task and existing Check
  execution were not modified.
- Browser: Playwright Chromium, 1440×1000 and 390×844. Console errors: 0.
  Page errors: 0. Narrow viewport document width: 390 px (no horizontal
  overflow).
- Screenshots are actual live records, not mocked data. The UI labels unknown
  cost, missing reports and unsupported operations rather than inventing them.

## Evidence

| File | Content |
|---|---|
| `01-overview.png` | Active Check run, latest completed execution, coverage, cost, attention, recent findings/repairs and qualification limits |
| `02-repositories.png` | Configured repositories with live Git state and review-only actions |
| `03-repository-detail.png` | Actual repository detail: commits, coverage, findings, repairs, limitations |
| `04-finding-detail.png` | Actual finding `CHK-08626DE16AFE` with description and reproduction |
| `05-repairs-pending.png` | Pending-application filter; one actual verified candidate |
| `06-repair-detail.png` | Actual `CHK-B9E041EC0E60`: pending application, candidate commit/branch, verification note |
| `06b-repair-blockers.png` | Changed files, git diff and the real target-changed blocker |
| `07-history.png` | Real history, cost/usage summary and 30-day charts |
| `08-report.png` | Retained `2026-11-30_225518` report (`SUMMARY.md` + `summary.json`) |
| `09-settings.png` | Mode, registered Windows task, bounded settings, read-only configuration and limitations |
| `10-overview-narrow.png` | Overview at 390 px |
| `11-repairs-narrow.png` | Repairs at 390 px |
| `12-dispatch-active.png` | Browser dispatch acknowledgement after starting a real review-only Check run |
| `13-history-after-dispatch.png` | New run `2026-12-04_001537` visible in History with cost/usage |
| `browser-verification.json` | Machine-readable browser checks |
| `live-data.json` | Snapshot of the live read-only Check API used for the capture |
| `dispatch-evidence.json` | Dispatch response, before/after Git state, new run, report and console checks |
| `clipboard-verification.json` | Real browser copy of the full repair record (4,410 characters) with no console/page errors |

The repair detail also offers **Copy full repair**, which copies the complete
plain-text record (finding, reproduction, revisions, branch, target state,
verification, blockers, changed files and diff). The browser check copied
4,410 characters successfully.

The browser dispatch used the Overview run control (review-only, repository
`improve`, 1-hour window). It returned dispatch `82ec6194a127`; Check run
`2026-12-04_001537` completed under Check's own lock in 0.2 s with a retained
report. `improve` HEAD, branch and clean working tree were identical before and
after; no repository was modified. The dispatch is also recorded in Mission
Control's activity trail.

The actual repair is retained safely: the target moved from
`bf5a772690b265d1ec6587ef9376bdb57ac3121a` to `82a4669`, so the UI correctly
reports that Check must revalidate before application. Mission Control does not
merge branches or bypass Check's gates.

The Windows task's last result (`-2147020576`) is shown as a real attention
item. It was not altered by this integration.

See [CHECK-05 results](../../CHECK-05-RESULTS.md) for the implementation, tests,
limitations and local commit record.
