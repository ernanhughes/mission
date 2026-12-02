# AR-04A-R3 — Reliability and export evidence

## Retained proposal and restart evidence

The proposal was qualified in the isolated Workbench file-backed runtime on port 7426 (`WORKBENCH_HOME=C:\Projects\mission\data\ar04a-r2\workbench-home`, `WORKBENCH_RUN_STORE=files`, isolated books root `c:\books`). The recorded Workbench instance ID was `wb-8945916fa4c44723`. The saved before/after state files are under `data/ar04a-r3/evidence/restart-before.json` and `restart-after.json`.

The durable state digest was unchanged across the observed process gap: `CE2EE85A58EF2677298F2D74BAD796460409BCA5EA680C8060D62E007500996B`. The same proposal remained pending with exact source and replacement identities and unchanged source hashes. The qualification process was relaunched and the proposal reloaded. A controlled stop was attempted but the process manager rejected it; therefore this evidence demonstrates recovery across an observed process gap, not a clean, operator-controlled graceful restart. Do not restart the operational 7420 instance.

## Admission and source safety checks

- Exact identical retry with the retained idempotency key returned the original proposal `rs-90220e2783264259`; request digest matched durable `37a5e0bb93ee0e31b8631194f26d09899ed126e9a044c95ae286cdcac5033380`. See `idempotency-check.json`.
- Reusing that key with a different candidate was refused with HTTP 400; pending proposal count remained one.
- A stale/incorrect ALIVE source digest was refused with HTTP 400 (`ALIVE source digest does not match the current Workbench chapter`) and did not create a proposal. See `stale-source-check.json`.
- The Workbench branch now compares the supplied ALIVE digest against the current raw chapter bytes before admission. Focused Workbench tests for candidate admission and proposal checks passed 17/17.
- No proposal accept, source write, canonical change, or isolated change occurred in these probes.

## Async, storage and malformed-input evidence

The focused frontend suite covers source-bound generation and critique, browser-session restore, a late generation response after a paragraph switch, and a late critique response after choosing a different candidate. The last case now discards the stale critique; retain remains disabled. The relevant two frontend files pass 16/16 tests.

The Review Studio page tests also cover browser-storage failure messaging, stale Writer fingerprints, malformed Writer/ALIVE responses and malformed chapter content. Existing Mission/Workbench focused tests cover source identity and candidate admission checks. These are bounded results; they do not prove every item in the requested fault matrix.

Still unqualified: out-of-order concurrent generation responses; chapter/capture change while a request is in flight; duplicate UI submission under overlapping requests; a complete malformed Worker envelope and provenance matrix; exhaustive protected-token cases; corrupt restored drafts and provenance; and unsaved-navigation confirmation. No paid calls were used to simulate any fault.

## Export boundary and parser status

The test exercises Review Studio's real click handler, captures the actual `Blob` passed to `URL.createObjectURL`, checks original and replacement text in its bytes, checks the generated `.md` filename and blob URL, and observes the anchor click. The formatter test also covers embedded backtick fences and provenance. This is equivalent exact-byte frontend download-boundary evidence; it is **not** a browser-produced download file.

The retained Writer `quality verify` interface consumes a structured JSON request/result and does not establish a parser for this legacy `Current Text` / `Recommended Change` Markdown. No actual exported file was presented to a Writer parser or isolated preview in R3. Exact matching cannot safely choose one target when the same original paragraph appears multiple times. Until a parser contract provides an unambiguous source identity and span, export is advisory text and must not be represented as unconditionally applicable. Missing original text, historical source mismatch and malformed/empty replacement require fail-closed parser tests before an import path exists.

## Runtime and evidence constraints

At the check, only the qualification Workbench 7426 listener was present. Worker 7317 refused `/health`; Mission, Writer and ALIVE were also not listening. The normal `D:\tools\mc.bat` launcher starts multiple applications, so it was not used for this narrow check. The supported Worker-only command `C:\Projects\worker\worker.cmd serve` was attempted through the process launcher, but that process launch was rejected by execution policy. No alternative process termination/start method was used. No screenshots were produced; API, file-backed persistence and test evidence are retained instead.
