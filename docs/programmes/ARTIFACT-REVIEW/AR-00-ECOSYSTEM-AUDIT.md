# AR-00 Ecosystem audit

Status: discovery complete for the primary code paths; runtime qualification and several external contracts remain open. No runtime, database, manuscript, or external system was changed. No tests were run.

## Finding

Mission Control already has the beginnings of an integrated review experience: `/inbox`, `/writer`, `/projects/:projectId/read`, `/check`, `/rein`, `/improvement`, `/publishing`, `/workflows`, and integration workspaces all live in its React application. It has read models, persistent local decisions, action execution records, Worker-backed experiments, and ALIVE reading-room integration. This is substantial reuse, but it does not yet constitute the proposed portfolio-wide artifact review queue or a unified proposal/apply/verify journey.

The named **Reader** repository is an AI voice and audio production engine (narration jobs, speech synthesis, voice registry, subtitles and a minimal UI), not the manuscript reading/rendering application implied by the commission. Mission Control's living-book reader is instead implemented in Mission Control and ALIVE. Do not assign document parsing/rendering ownership to `C:\Projects\reader` without new evidence.

## Repositories observed

All repository identities below were read from local working copies on 2026-12-01. The commit is abbreviated. Dirty counts are `git status --short` line counts; unrelated edits were left untouched.

| Repository | HEAD | Dirty entries | Inspection evidence / role |
|---|---:|---:|---|
| mission | `90295020a30dfa886229c03b03486b4d0e1cc9a7` | 1 | `PROJECT-INTELLIGENCE.md` (stale, prior HEAD differs); `backend/mission_control`, `frontend/src`, `docs/MC-WRITER-01-WRITER-INTEGRATION.md` |
| reader | `6c6f356` | 1 | `README.md`: narration engine; `reader/` package location not verified |
| writer | `022fc74de` | 3 | `README.md`; `packages/writer-runtime`, `packages/writer-cli`, Markdown parser and runtime domains |
| workbench | `f2710bd` | 2 | `README.md`; paragraph proposal/check/apply/undo workflow |
| worker | `be452f4` | 0 | `README.md`; gateway to Work execution runtime |
| alive | `9d317835247166bd13acf47abfb7b6e62a15a7dd` | 1 | `README.md`, `alive/admission`, `living_book`, `alive/fabric`, `docs/fabric/FABRIC-00/02/03-*` |
| stephanie | `71b1cddc` | 0 | Writer handoff tests; `services/bus`, `memory/bus_event_store.py` |
| next | `4fd7547` | 0 | repository exists; code-level capability mapping not completed |
| improve | `de8294a` | 0 | `src/improve/change`, `apply`, event and verification tests |
| check | `61cf259` | 3 | repository exists; current code-level mapping not completed |
| rein | `7cb1ba8` | 8 | README and programme status; exact Mission Control contract not verified |
| bookbuilder | `1a65c10` | 4 | repository exists; project/config files observed, workflow not fully traced |
| hugo-bookkit | `c64dcc0` | 0 | README: reusable Hugo module, book/chapter rendering and navigation |
| video | `e28695b` | 31 | README: structured VideoProject → validate → preview/render → revise pipeline |
| inspect | `a9371ff` | 7 | source/output directory present; current catalogue not re-run |
| zeromodel | not recorded | not recorded | directory exists; no source inspection in this pass |

Working-tree state matters: findings describe the files as read, not necessarily the committed revision. `PROJECT-INTELLIGENCE.md` explicitly says stale and cites a different Mission Control revision. The Inspect catalogue was not regenerated. Full commit hashes, branch names and complete per-file diffs remain to be captured before implementation.

## Existing Mission Control surface

Evidence: `frontend/src/app/App.tsx`, `frontend/src/components/Layout.tsx`, `frontend/src/components/CommandPalette.tsx`; backend modules and tests referenced in the capability matrix. The routes already place inbox, Writer, living-book reading, CHECK, Rein, improvement, publishing and experiments inside the same shell. `/review-studio` is absent. Existing pages are specialist workspaces, not a joined artifact studio.

Mission Control claims PostgreSQL-backed durable operational state and local-first coordination in `README.md`; it also documents read-only Writer summary/evidence, local decisions for external integrations, and an ALIVE reading-room integration. This does not establish a single authoritative review-session store or durable event delivery across all participating apps.

## Inspection limits

This was bounded source inspection, not exhaustive line-by-line auditing. We did not open service/database connections, launch services, inspect every repo's instructions/tests, run tests, search every registered application capability, validate deployment configuration, or exercise any workflow. Worker, CHECK, Next, Rein, Bookbuilder, video and Stephanie are not all traced to their complete API/persistence boundary. ALIVE Fabric has a sequenced durable journal, authenticated HTTP ingest/history, replay/checkpoints, outbox and a ZeroMQ wakeup transport documented in its FABRIC-02/03 evidence; however, production is explicitly NO-GO, live recovery qualification has limits, and a Review Studio event mapped into Mission Control has not been demonstrated. External browsing established Draftmux's repository README and MIT license; the supplied HN URL could not be opened and alternatives were not systematically researched.

The evidence, classification boundaries, workflow gaps and staged work are in sibling AR-00 documents. Do not treat uninspected capability as missing; use `UNVERIFIED` until inspected.
