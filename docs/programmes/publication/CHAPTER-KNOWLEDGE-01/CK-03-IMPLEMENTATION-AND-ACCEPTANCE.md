# CK-03 — Practical Chapter Editor implementation record

**Status:** CK-03Q bounded operational qualification complete; deterministic failure contracts pass. A live browser outage was not manufactured.  
**Author gate:** accepted on 2026-11-27 (“Accept with those limits”).  
**Pilot scope:** Distillation `03-chapter.md` and `metadata/03-chapter.yaml`.  
**Changes:** Mission, Stephanie, Capsule. Workbench and the manuscript were not changed.

## Implemented experience

Mission adds a **Chapter Editor** tab to the existing project Publishing view.
The pilot is limited in both UI and backend to Distillation Chapter 03. The
tab binds source identity to raw file SHA-256 values and shows actual current
Writer metadata, pattern, cruft, and complexity observations. Statuses separate
validated, observed, stale, unverified, unavailable, and not assessed results.
Writer's decoded-text fingerprints are compared using the same UTF-8/newline
normalization as the owning command. Missing digests are unverified; mismatches
are stale. Findings remain observations, not confirmed defects, and no
composite score is calculated.

Each observation refresh runs only the fixed, allowlisted Writer interfaces:

- `GET /api/metadata/check` for Writer metadata validation.
- `POST /api/artifacts/observe` for deterministic patterns (reported by Writer
  as no model calls, no embedding calls, and no writes).
- `writer cruft review` and `writer complex review` with a fixed project,
  chapter, and resolved repository root. These commands are read-only.

Mission's handoff API accepts only `chapter.metadata.generate` and
`chapter.research.discover`. It attaches the current chapter and metadata, plus
the versioned CK-03 qualification/acceptance evidence record; Capsule verifies
each attachment digest and the document revision before compiling the prompt.
Mission source URIs remain host-supplied provenance claims. Capsule identifies
Mission as the source system and binds each recorded revision to the verified
content digest. Stephanie reuses its existing document prompt interface,
selects the requested process from the Capsule catalogue, retains its explicit
external handoff confirmation, and never dispatches a model on panel open.

The Workbench link opens the existing general Design/Knowledge workspace using
`#workspace=design`. It is explicitly labeled as book-wide navigation rather
than a chapter-filtered graph. The graph and its joins remain partial and
unqualified.

The editor also projects Writer's current authored declaration counts into
four explicit dimensions: concepts, pedagogy declarations (definitions,
questions, and koans), arguments, and evidence declarations. These are
authored metadata, not observed truth or verified claims. The 20 stable
workflow stages are presented in the four requested activity groups from the
trusted YAML using a safe, read-only loader. The UI labels this definition
`DESIGN_ONLY`; it displays capability qualification and operations for
inspection but does not execute YAML, resolve arbitrary capability references,
or persist execution, validation, review, author-acceptance, or stage-freshness
state. Current owner-system observation freshness remains visible in the
separate observation cards.

## Actual Ch03 owner-system evidence

Observed during CK-03 implementation on 2026-11-27:

- Chapter: `C:\books\distillation\content\books\distillation\03-chapter.md`
  — raw SHA-256 `04681e7525cd275c57a1b26453b1a28752be130de420b78bed4c7362b7c10bab`.
- Metadata: `C:\books\distillation\metadata\03-chapter.yaml` — raw SHA-256
  `d3ab7fbc8598b2c21d91775cb905c158011d4e3f0c5a1cc498b7ddbcff90af1e`.
  Writer's canonical metadata fingerprint was
  `159704f040d7a7dc2d1e197a92610d846471514e2b653281de6bec0ac3a7e503` and
  matched Writer's documented BOM/newline-normalized source digest; result
  `valid`.
- Writer patterns: 42 matches, fingerprint equals the current chapter file;
  deterministic execution recorded `model_calls=none`,
  `embedding_calls=none`, `writes=none`.
- Writer cruft: 0 findings; two preserved-honesty records and seven
  needs-evidence records; current source fingerprint matches Ch03.
- Writer complexity: 59 signals (50 medium, seven high, two low), across 78
  assessed blocks and 4,126 words; current normalized-text fingerprint matches
  Ch03. These remain workload observations, not a quality score or confirmed
  defects.
- MRI: `UNKNOWN/BLOCKED` for no-model acceptance.
- Evidence join and knowledge-state join: `NOT_ASSESSED`.
- Workbench declaration graph: partial; no joined graph is claimed.

The chapter and metadata file hashes remained unchanged during the real-source
checks. The separately controlled freshness exercise used a disposable copy at
`C:\books\_mission_ck03q_disposable`, mapped only in the isolated
`mc_qualification` database. It began with byte-identical Ch03 inputs, then
appended fixture-only markers to the chapter and metadata. The live Chapter
Editor endpoint reported the changed chapter SHA
`8c7eeaafa3aa4175c222163b0bf48cf2abdc201c8e5cacf0b137dbb66c04bae5` and changed
metadata SHA
`a1ac4c8df649d9c5c90d6ccb81587b58800893580dbb4da06f4eca4af48b0bf3`;
metadata validation and writing-pattern observations became `STALE`. The
metadata handoff attached the new metadata SHA. Writer cruft and complexity
rescanned the fixture and reported current `OBSERVED` states. The original
qualification database mapping was restored and the disposable directory was
removed in a `finally` path. The operational Distillation files were not
modified.

## Capsule and Stephanie evidence

Actual Capsule prompt preparation used the current Ch03 chapter, metadata, and
qualification attachment. For both process IDs, Stephanie's
`stephanie.context.v1` Pydantic contract accepted the Mission handoff and
Capsule returned `dispatch.status=not_dispatched`:

| Process | Process run / prompt identity | Capsule snapshot identity | Prompt content digest | Dispatch |
|---|---|---|---|---|
| `chapter.metadata.generate` v1.0 | `run_9d0bfb4a09d64450990da8510ab79c97` | `cap_d518e772b4ca4d54b9726c0a3622e9da`, `sha256:e70374a461a4f4b64a24a1d0dbc78dc60741a052f7fe37f0115ad13a610280a1` | `sha256:e0532318e51dd037676ca8cabb65b1792acecf563e2950944fc2905e7e7f0d35` | `not_dispatched` |
| `chapter.research.discover` v1.0 | `run_fdbd0dbef7174691802e88b2edfb7c7f` | `cap_67297434dc3648ab9eb5e5efdaa3b67e`, `sha256:df202a28480c30750351c6b9a32b9a5e77e2a06bac995b562f12f886c763a4ed` | `not separately captured in the visible provenance record` | `not_dispatched` |

The durable local Capsule artifact IDs were `cap_94cda904904f4eeaa01d6f49e1ec88dc`
(metadata, digest `sha256:162e1946efc3bbd62ecff2980e99c5681c51fda111346a80628621e09efc3e93`)
and `cap_81f3451af25646e08e79478f8974997b` (research, digest
`sha256:cc614fcb4acd1bd609df84ee4702a56e0668c32919bbc3c8f3a11d3885c4641a`).
The research prompt's process-run ID and durable Capsule artifact are verified;
its separate rendered-prompt digest was not exposed by the captured provenance.

These are prompt packages, not generated metadata, research findings, external
submissions, or completed editorial operations. Internal classification still
requires the existing human external-handoff confirmation before Stephanie
prepares an export.

## Focused checks

Operational acceptance checks on 2026-11-27:

- Controlled Mission backend `127.0.0.1:8792` reports DB `ok`, migration
  version 54, `ai_enabled=true`, and monitoring disabled. It uses the isolated
  `mc_qualification` database and `data\qualification` runtime directory;
  operational Mission on 8790 was not restarted. Capsule history DB is not the
  Mission DB.
- Browser: `http://127.0.0.1:5173/projects/distillation/publishing?tab=chapter-editor`.
  The current Ch03 raw chapter/metadata digests, Writer results, declaration
  counts, four group headings and all 20 stages were visible. Workflow remains
  `DESIGN_ONLY`; MRI is `UNKNOWN/BLOCKED`; Evidence and knowledge-state joins
  are `NOT_ASSESSED`. Chapter content SHA-256 is verified, while repository
  revision remains `host-attested`, not a resolved commit identity.
- Stephanie: `http://127.0.0.1:8766/stephanie`, embedded from Mission with the
  exact Ch03 and metadata inputs above. Both processes generated locally with
  no projection omissions and `not_dispatched`. Prompt preparation does not
  establish completed research or accepted metadata.
- Workbench: `http://127.0.0.1:7420/#workspace=design` opened its general,
  book-wide Design/Knowledge graph; Mission labels it as not chapter-filtered.
  No Workbench document was changed.
- Live negative probes: unsupported `99-chapter.md` returned HTTP 404;
  unsupported `repository.review` returned HTTP 422. Workflow fail-closed
  coverage is described below.

Failure-case matrix:

| Case | Result |
|---|---|
| Writer unavailable | Not injected live. Snapshot code catches owner errors and returns `UNAVAILABLE`; outage presentation remains unverified. |
| Capsule unavailable | Not injected; actual deterministic prompt preparation succeeded. |
| Stephanie unavailable | The controlled prompt-host listener on `127.0.0.1:8766` was stopped briefly; `/health` connection was refused. Reloading Mission closed the embedded panel before its unavailable state could be observed. The host was restored and `/health` returned ready in prompt-only mode. UI outage presentation remains inconclusive. |
| Missing source identity | Not injected. Content digest is verified; repository revision is unresolved and displayed as `host-attested`. |
| Missing observation digest | Focused backend regression test returns `UNVERIFIED`; long handoff test was deliberately deferred. |
| Stale observation | Demonstrated in the live application against changed disposable source; metadata and patterns returned `STALE`. |
| Unsupported chapter | Live endpoint returned HTTP 404. |
| Unavailable process | Live handoff endpoint returned HTTP 422 for `repository.review`. |
| Invalid workflow | Four focused fixtures (duplicate ID, unresolved prerequisite, cycle, ungrouped stage) returned `INVALID` with execution disabled. |

- Mission `backend/tests/test_chapter_editor.py -m "not long"`: 6 passed,
  1 deselected in 0.47s foreground test time (4.7s command wall time). This includes workflow ID/reference/cycle/grouping
  rejection and verifies the metadata action depends on the source snapshot,
  not chapter-integrity execution. The bounded attachment handoff test remains
  marked `long` and was deliberately not rerun in this delta.
- Adjacent Mission `backend/tests/test_publication.py`: 18 passed in 19.19s
  during this acceptance pass; its module is now marked `@pytest.mark.long`
  and is deferred from routine loops.
- Mission frontend `src/test/Publishing.test.tsx`: 8 tests passed in 2.53s total
  test-run time; includes
  the Ch03 tab, current-observation display, four-dimension profile,
  design-only workflow presentation, deep link, and Stephanie process
  selection (2.48s file runtime).
- Stephanie `tests/test_sis_context_handoff.py` and
  `tests/test_sis_security.py`: 18 passed.
- Capsule `tests/test_process_execution.py`: focused process/attachment tests
  passed; the selected non-long suite also passed. The configuration-defined
  process integration test and the Workbench-source process parameter exceeded
  two seconds in measured runs and are marked `long`.
- Mission frontend `npm run build` passed. Existing bundle-size warning remains.
- `git diff --check` passed in Mission, Stephanie, and Capsule.
- No full repository suites were run. The long suites were otherwise deferred.

## CK-03Q2 final qualification — 2026-11-27

The final qualification reused the controlled instance and did not stop Writer,
Capsule, Stephanie, Workbench, Worker, or either Mission backend to induce a
failure. Failure conditions were injected in focused tests:

| Requirement | Qualification evidence | Result and boundary |
|---|---|---|
| Writer unavailable | `test_writer_unavailable_is_not_reported_as_an_empty_success` injects connection/CLI failures across all four owner calls; a frontend test supplies the resulting `UNAVAILABLE` snapshot. | All four states are `UNAVAILABLE`; no result count is supplied. The rendered card shows `UNAVAILABLE` and the recovery reason, with no count. Deterministic backend and UI fixtures; no live Writer outage. |
| Capsule unavailable | Stephanie route test injects `CapsulePromptError` during process discovery. | HTTP 502 with the dependency error; no prompt package or dispatch. Deterministic route contract; no live Capsule outage. |
| Stephanie unavailable | `StephaniePanel.test.tsx` injects a network failure, verifies an unavailable message and Retry, then a successful probe restores the iframe. | Deterministic component contract. A real listener outage was not re-created in the browser. The probe only establishes local host reachability; Stephanie's own page handles application readiness. |
| Missing source identity | Snapshot fixture has no Git repository and retains a byte digest. | Content SHA-256 is available; repository revision remains `host-attested`. No missing commit is invented. |
| Repository revision | Read-only local Git comparison for the Ch03 and metadata paths. | HEAD is `f46bc8aae958c7892d5db3c70bead10e3f5ceb6c`; chapter blob and current `hash-object` both `c34b4a055c369d9a257cb7b1fc51699bbbd81325`; metadata blob and current `hash-object` both `f071742284c55c707db351ff9745196324d9e935`; both paths are clean in `git status`. This independently establishes that these current file bytes match those committed blobs at check time. The Mission UI remains `host-attested`; this check does not bind arbitrary unsaved editor buffers or host-supplied Capsule URIs. |

The focused runs were Mission `test_chapter_editor.py -m "not long"` (8 passed,
1 long test deselected; 0.81s pytest duration), Mission
`StephaniePanel.test.tsx` (5 passed; 1.01s Vitest duration), Mission
`Publishing.test.tsx -t "renders Writer unavailability"` (one selected test
passed in 0.872s; the whole file is annotated `@vitest-long` because its full
run took 2.03s), and Stephanie `test_sis_context_handoff.py` (8 passed; 1.54s
pytest duration). The long Mission attachment handoff test and broad publication
suites were deliberately not rerun. No model inference or external submission
occurred. The separate backend and frontend checks are contract-level
qualification, not a live cross-service outage drill.

## Controlled environment and operational verdict

At final verification, all requested local endpoints returned HTTP 200:

| Service | URL | Verified state |
|---|---|---|
| Chapter Editor frontend | `http://127.0.0.1:5173/projects/distillation/publishing?tab=chapter-editor` | Vite served the application. |
| Controlled Mission backend | `http://127.0.0.1:8792/api/health` | DB `ok`, migration 54, AI enabled, monitoring disabled. |
| Stephanie prompt host | `http://127.0.0.1:8766/health` and `/stephanie` | Health ready, prompt-only mode. |
| Workbench | `http://127.0.0.1:7420/#workspace=design` | Application served; navigation remains book-wide. |
| Operational Mission | `http://127.0.0.1:8790/api/health` | Healthy and left untouched. |

Mission connects as user `mc` to database `mc_qualification`, schema `public`.
The same PostgreSQL server also contains separately named `mc` and `capsule`
databases. Mission qualification data uses `C:\Projects\mission\data\qualification`.
This is database and runtime-directory separation on the existing PostgreSQL
server, not a separate PostgreSQL cluster. The qualification backend and
frontend, Stephanie host, and Workbench were left running. Worker was not
started or restarted.

The Stephanie panel is in-memory UI state, so a full Mission page reload closes
it; this is expected behavior. Reopen it through the Chapter Editor action. If
its local host cannot be reached, the Mission panel now shows an explicit
unavailable message with Retry; if reachable, the existing embedded page
continues to show its own setup or readiness errors.

**Verdict: CK-03Q operational qualification complete at the bounded level
authorized by CK-03Q2.** Live use and desktop evaluation are available. The
failure states are qualified using deterministic injected fixtures, not by
interrupting healthy shared services. The real-source Git comparison is
independent evidence but is not promoted into Mission's host-attested identity
field. The following remain visibly unqualified: MRI, Evidence and
knowledge-state joins, a live browser outage capture, arbitrary unsaved-buffer
identity, and chapter-filtered Workbench joins. These do not block the bounded
CK-03Q objective; no claim is made that they are complete.

### Start and stop

From `C:\Projects\mission` start the controlled Mission API and frontend:

```powershell
$env:MC_DSN = 'postgresql://mc:mc@localhost:5432/mc_qualification'
$env:MISSION_CONTROL_DATA_DIR = 'C:\Projects\mission\data\qualification'
$env:MISSION_CONTROL_MONITOR = '0'
.\scripts\dev.ps1 -Port 8792
```

Stephanie's already configured loopback prompt host starts with:

```powershell
Set-Location C:\Projects\stephanie
$env:SIS_AUTH_DISABLED = '1'
$env:SIS_HOST = '127.0.0.1'
$env:SIS_PORT = '8766'
$env:STEPHANIE_CONTEXT_ORIGINS = 'http://127.0.0.1:5173,http://127.0.0.1:8790'
& 'C:\Projects\stephanie\venv\Scripts\python.exe' -m sis.prompt_host
```

Workbench starts from `C:\Projects\workbench` with:

```powershell
& '.\.venv\Scripts\python.exe' -m workbench --port 7420
```

To stop only the controlled development listeners (not operational Mission
8790), run in PowerShell:

```powershell
5173,8792,8766,7420 | ForEach-Object {
  Get-NetTCPConnection -State Listen -LocalPort $_ -ErrorAction SilentlyContinue |
    Select-Object -ExpandProperty OwningProcess -Unique |
    ForEach-Object { Stop-Process -Id $_ }
}
```

Because the Mission backend uses `--reload`, also stop its remaining supervisor
process if it rebinds port 8792. Identify only the matching process before
stopping it:

```powershell
Get-CimInstance Win32_Process |
  Where-Object { $_.CommandLine -match 'mission_control.*--port 8792' } |
  Select-Object ProcessId, ParentProcessId, CommandLine
```

Stop only the displayed 8792 Mission process IDs. Do not stop the PostgreSQL
service, operational Mission on 8790, or Worker as part of this qualification
shutdown.

### Generate the chapter research prompt

1. Open the Chapter Editor URL above and choose **Prepare research discovery prompt**.
2. Stephanie receives the current Ch03 and metadata snapshot and opens the
   `chapter.research.discover` Capsule process.
3. Keep the destination **Local** for a local prompt. If choosing an external
   destination, review the explicit handoff confirmation before preparing it.
4. Use Stephanie's **Generate prompt** action. Prompt preparation remains local
   and not dispatched; copy/export or external submission is a separate user
   action. No research result is created by this step.

## Independent review and operational acceptance

The read-only independent Capsule review found and prompted fixes for missing
metadata decoding, document/attachment revision mismatches, and Mission
evidence being mislabeled as Workbench. A second read-only review confirmed
those digest/provenance fixes. No reviewer edited files or ran tests.

A separate read-only CK-03 review confirmed that the accepted safety limits
remain intact. It identified the missing workflow presentation and
four-dimension profile; both are now implemented as read-only presentation
features. The reviews predate this live browser acceptance. Mission's workflow
YAML remains design-only and no workflow runtime is claimed. A second read-only
pass confirmed the profile freshness label and added configuration-failure
regression coverage; no material implementation issue remains from those
findings. Reviewers did not edit files or run tests.

## Limits retained

MRI remains unknown/blocked. Evidence and knowledge-state joins remain
unqualified. Workbench is a general graph link, not a chapter-specific joined
projection. No external inference, submission, response import, manuscript or
metadata mutation, automatic repair, publication release, or production FABRIC
is authorized by CK-03. CK-04 and CK-05 remain outstanding.
