# AR-04A-R2 — Runtime integration

**Result: runtime blocker resolved for this qualification; isolated end-to-end proposal path demonstrated. AR-04A remains conditionally unaccepted.**

## Runtime instances

| Service | Qualification identity | State |
| --- | --- | --- |
| Mission Control | `http://127.0.0.1:8790`, process restarted through `/api/restart`; healthy after restart, schema 54 | Restored to the established Workbench URL `http://127.0.0.1:7420` after the run |
| Existing Workbench | `http://127.0.0.1:7420`, PID 15000 | Left running and untouched |
| Workbench qualification | Configured from the named AR-04A checkout/branch; process PID 48052, `python -m workbench --port 7426` | Separate listener and persistence environment; exact running build/revision was not exposed by a runtime fingerprint |
| ALIVE | `http://127.0.0.1:8000` | Used for isolated live source capture |
| Writer | `http://127.0.0.1:8010` and `D:\tools\writer.bat` CLI | Used for isolated registry and read-only validation |

The qualification Workbench accepted Mission candidate admission and returned the retained conversation/proposal record. A read-only GET to `/api/review-studio/candidates` returned 405 on 7426 (route registered, POST required) and 404 on 7420 (capability absent). Mission was temporarily routed to 7426 through its existing restart/configuration mechanism, then restored to 7420 through the same supported endpoint. PID 15000 on 7420 was never stopped. Mission health returned `ok` after restoration. The runtime exposes no build fingerprint tying PID 48052 to a Git revision; its process command and capability were observed, while exact executing revision remains unverified.

## Persistence and isolation

- Isolated project: `ar04a-r2-isolated-distillation`.
- ALIVE book ID: `c4c0d29b-cfa0-56a6-9c23-37fc014dfde3`.
- ALIVE binding: `8d667fd7-15dc-464a-a962-fefc73f6000f`.
- Live capture: `e01ee754-4efb-491b-b87f-24cd5abb15e6`.
- Isolated source: `C:\Projects\mission\data\ar04a-r2\books\distillation\content\books\distillation\06-chapter.md`.
- Canonical source: `C:\books\distillation\content\books\distillation\06-chapter.md`.
- Both files were read after the workflow and had SHA-256 `0652cd1f1fbf3eda0108b4720c96c43e5b5699a179bfeaa42c29c7e98eb0f539`.
- Writer registry backup: `data/ar04a-r2/writer-projects.yaml.pre-qualification.bak`.

The isolated Writer registration was created for this qualification. The canonical chapter was not edited. Workbench's conversation and proposal record remained scoped to the isolated chapter path and isolated source identity.

## Route outcome

The deployment blocker is resolved for a named qualification instance. Runtime compatibility diagnostics are still absent as a product capability: Mission's configured endpoint and the responding implementation identity are not yet compared automatically. Add this to the existing Mission integration backlog; do not make it an AR-04A prerequisite.

