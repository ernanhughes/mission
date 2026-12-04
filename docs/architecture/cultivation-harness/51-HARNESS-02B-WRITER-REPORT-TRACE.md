# HARNESS-02B — Writer report retrieval trace

**Recorded:** 2026-12-04  
**Scope:** Read-only investigation of the exact approved Chapter 17 report. No report was regenerated, substituted, or written.

## Identity under investigation

- Project: `harness`
- Report: `edit-20261204T005824203220Z-2fddb251c810`
- Recorded report SHA-256: `c496af870711f8f6bb1b3dd33ddabc478ac21707a978f84b60700cac717257c7`
- Recorded project fingerprint: `2fddb251c810768e32830a9bdd98bae0ee80c8e34f8545b0f761ca76753b0138`
- Finding: `edfinding:946d2a3c2a26dc70`
- Registered source: `C:\books\harness\content\books\harness\17-chapter.md`
- Current source SHA-256: `ca7fcd29f162acb7761aca8a54fe255f5b816b036d15e3d1fd99b5a2af8b591e`, matching the approved baseline.

## Retrieval path and result

Writer's configured project registry resolves `harness` to `C:\books\harness`. The supported route is `GET /api/chapter-improvement/reports/{report_id}?project_id=harness`. It resolves the configured project, constructs `ChapterImprovementWebService`, and calls `get_report(report_id)`.

The service uses `ChapterImprovementStore` rooted at `<project_root>/.writer/chapter-improvement`, unless an explicit workspace root is supplied. `get_report` loads `reports/<report_id>.json`; a missing record is translated to HTTP 404 `CI_NOT_FOUND`. The exact request shape and project key are correct.

Read-only filesystem inspection found the registered Chapter 17 source and confirmed its expected digest. The expected report store directory `C:\books\harness\.writer\chapter-improvement` does not exist. Therefore the exact report artifact is absent from the currently configured store; `CI_NOT_FOUND` is not caused by the API query shape or project-key resolution. No matching artifact can be hash-checked there, so the recorded report digest, project fingerprint, finding payload, and report-to-source binding cannot be independently revalidated from the live store.

## Disposition

The report's historical absence is not repaired by creating a fresh report: that would produce new evidence and could not establish the recorded report hash or fingerprint. Continue searching only an identified Writer backup or previously configured report store for this exact report ID and digest. If no such copy exists, stop editorial execution and ask the programme owner to choose a separately recorded recovery path. The current source identity remains verified; the report evidence gate remains unresolved.
