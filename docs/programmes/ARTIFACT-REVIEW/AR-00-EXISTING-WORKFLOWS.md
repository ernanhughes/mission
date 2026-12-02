# AR-00 Existing workflow reconstruction

This reconstruction separates verified source paths from inferred composition. Runtime requests were not executed; endpoint availability and operational behavior remain unverified.

## 1. Read a book chapter

Mission Control has a project reading route at `/projects/:projectId/read` (`frontend/src/app/App.tsx`, `LivingBookPage.tsx`). The living-book design describes resolving an approved, hash-identified ALIVE source and chapter, rendering it, recording reading state/notes and offering a bounded ALIVE companion. Source custody and chapter APIs are in `C:\Projects\alive\alive/admission` and `alive/living_book`; Mission Control bridges these in its living-book backend/API. Exact route list and deployed backend version need inspection. This is the relevant document reading path found. `C:\Projects\reader` is a narration/TTS service.

## 2. Review a chapter / create a finding

Writer owns editing analysis and emits `writer-editing-report-v1` through `writer editing` CLI commands. Mission Control adapter validates `writer.editing.cli.v1`, stores a read model with source fingerprints, locators, findings and explicit freshness/error states. `WriterPage.tsx` renders these; the queue groups and prioritizes findings. The captured integration report says the review is read-only and creates Writer-owned report artifacts only. No path from finding to edit proposal is established by this MC integration.

## 3. Propose, validate, approve and apply a paragraph replacement

Workbench README documents the local flow: user-selected context tray → numbered, hashed paragraphs → bounded proposal parser → rejects wrong target, stale base or non-prose replacement → deterministic structure/scope checks → explicit user acceptance → one-file commit → revert-based undo. This is a strong governed editing capability. We did not verify an HTTP API that MC can call, deployed route, Workbench DB schema, auth boundary or whether exact replacement format matches Writer's existing edits-file format.

Improve separately has source-bound change/apply/verification code. `src/improve/apply/writer.py` rejects ambiguous placement and splices exact validated replacement; its tests cover apply verification and change events. Whether this route owns book manuscript mutations or is limited to Improve's corpus must be established before selecting an authority path.

## 4. Publish a document

Mission Control has publishing pages and managed Hugo preview integration. Hugo BookKit owns reusable publication rendering/navigation. The specific prepare/readiness/publish authority, write-through owner, target branch/path, and approval contract were not traced; do not infer publication capability from the preview route.

## 5. Review a software repair

Mission Control's MC10/MC11 workflow is documented: Next evidence → hash/scope-bound proposal and approval → Worker → sandbox/measure → CoCoder review → human decision, with lifecycle events persisted by Mission Control. It is an experiment workflow, not a general repair approval pipeline. CHECK exists as a route/repository but its mutation/authority contract was not inspected here.

## 6. Review research or improvement proposal

Next observations are read through a SELECT-only/read-only adapter when configured; Mission Control stores local-only decisions. Improve has its own research, impact review, proposal, patch review, apply/recovery and publication modules. No generic MC API to submit/approve Improve proposals was evidenced in this pass. Treat cross-application composition as unproven.

## Integration attach points

1. **Discovery/queue:** compose existing MC inbox and owned adapter read models; keep source IDs and freshness visible.
2. **Read/select:** reuse the living-book route and selection/ALIVE bridge for source viewing; avoid implementing another Markdown parser.
3. **Draft/validate:** call a selected owning service (likely Workbench for a book paragraph, subject to API review) with immutable base, target, original and replacement.
4. **Approve/apply:** invoke exactly one authoritative gate; never equate UI acceptance or a bus event with apply authorization.
5. **Verify/status:** read back authoritative revision and durable operation outcome; MC presents a projection and deep link.

No inspected evidence establishes all five stages as one live end-to-end MC workflow today.
