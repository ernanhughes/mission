# AR-01L-R1 operational qualification

## Verdict: CONDITIONAL PASS — source-backed Review Studio and exact read-only selection demonstrated

The live gate is met. Mission Control and ALIVE were started through the operator's established `mc` launcher, the existing service set became ready, and Review Studio opened a real Writer artifact and the matching chapter from ALIVE's pinned capture. The built UI displayed exact source identity and a selected paragraph's raw source span. Remaining limitations are listed below; none prevents read-only source inspection and selection.

## Preflight and startup record

| Check | Observation |
|---|---|
| Established startup | `Get-Command mc` resolved to `D:\tools\mc.bat`. It starts the existing Worker (7317), Writer (8010), Workbench (7420), ALIVE (8000), and Mission Control (8790) services. Mission Control serves its production frontend; Vite was not needed. |
| Mission Control application start | Ran `& 'D:\tools\mc.bat' --no-browser` with `MISSION_CONTROL_MONITOR=0`. The launcher reported each dependency READY and Mission Control startup complete at `127.0.0.1:8790`. Started process/session was retained; no unrelated process was terminated. |
| PostgreSQL target | Loopback PostgreSQL on port 5432, configured Mission Control database `mc`. No disposable database was created. |
| Mission Control schema | Migration/schema version 54; local migration head 054; no pending Mission Control migrations. Normal startup reported no newly applied schema migrations (`[]`). |
| ALIVE schema | Database was at 0019. Local 0020 was inspected and remains unapplied: it introduces Fabric credential/event/checkpoint/ack/failure structures and sequence machinery. `alive.cmd` starts the service; this migration is an explicit separate operation, not a required startup migration. Production Fabric activation remains prohibited. |
| Backup/recovery preflight | No pending Mission Control migration required a recovery decision. The separate ALIVE 0020 migration was not run. No reset, truncation, destructive migration or manual SQL was performed. |
| Existing synchronization | Mission Control performed its authorized normal default/registry synchronization and one existing blog sync during startup. No Writer refresh or new report run was issued. |
| Source registration | Live ALIVE book inventory returned Distillation, Language, Math, Machine Coding and Fine Tuning. Distillation ID `72b95337-795f-5327-87c6-ad67e4246086`; its registered content resolved to the pinned capture recorded below. |
| Existing listeners | PostgreSQL 5432 and the launched ecosystem endpoints were operational after startup. Health check `GET /api/health` returned 200 / `ok`. |
| Repository state | Existing Rein snapshot edit was preserved. Other pre-existing dirty/untracked paths in Mission Control, Writer, Workbench and ALIVE were left untouched. No source revision was committed. |

## Runtime and source qualification

Mission Control exposed 35 Writer books and 587 chapter records in the browser's artifact list. The selected Distillation report was `edit-20261127T204534922742Z-43659031edd8`, report source revision `f46bc8aae958c7892d5db3c70bead10e3f5ceb6c`. The actual ALIVE chapter endpoint returned chapter `06-chapter.md`, path `content/books/distillation/06-chapter.md`, title “Response-Based and Logit Distillation”, 4,230 words, and SHA-256 `be204b098254b83b622e6e01849b2eb0c97e8f92955facdcd522b6034c8d8314`.

ALIVE reports mode `pinned`, status `current`, capture ref `a632c716-f82b-42a0-85eb-e275caea0e96`, captured at `2026-11-19T21:25:39.402190+00:00`. The Writer fingerprint equals that pinned chapter SHA. It is an exact match to the immutable capture, and not a claim about the current manuscript tree: the local 06 chapter SHA recorded in the identity investigation differs. Review Studio displays that distinction.

## Limits

- The run is a CONDITIONAL PASS because palette launch, some return-navigation behavior, and live ALIVE failure/recovery were not re-exercised in the browser. Existing focused tests cover navigation, palette, context links, unavailable/malformed states and stale Writer fingerprints.
- Live failure injection was deliberately skipped to avoid stopping an in-use service. No unrelated process was terminated.
- The ALIVE chapter response supplies the source body and digest but not paragraph spans. Review Studio derives supported paragraph spans in the existing shared BookMarkdown parser over that exact ALIVE response. Workbench's current-document span API cannot be safely joined to this historical pinned capture; see `AR-02-REUSE-EVIDENCE.md`.
- No manuscript content changed. Normal application startup/synchronization was authorized by AR-01L-R1; no destructive database administration, Writer refresh, model call, inference expenditure, Fabric activation, merge or push occurred.

## Evidence pointers

Check-by-check live versus test evidence is in `AR-01L-R1-LIVE-EVIDENCE.md`. Two actual browser screenshots were captured in the task transcript: the real source and identity strip, and the selected source paragraph with path, `[0, 556)` Unicode code-point span, 556-code-point length, ALIVE capture ref and SHA. The computer-use screenshot output is inline in that transcript and was not saved as a repository image file.
