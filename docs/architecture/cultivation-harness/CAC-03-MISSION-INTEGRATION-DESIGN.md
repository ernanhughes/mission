# CAC-03 — Mission Control integration design (read-only, deferred implementation)

**Status:** Design only. **No Mission API or frontend file was modified.** The Mission worktree contains concurrent HARNESS-02B documentation work; this commission preserves it and does not require a clean tree for the offline catalogue.

## 1. Goal

Let Mission Control answer, from real manifests and observations:

- Which applications are available, degraded, stale or blocked?
- Which applications support a capability?
- Which observations are current vs stale?
- Which capabilities are qualified vs merely declared?
- Which applications lack operational evidence?

without creating a second registry, duplicating canonical Check/REIN/Writer
state, or changing domain ownership.

## 2. Projection model

```
cultivation-app.json (per app, v0.2.0)
        │ read-only
        ▼
CAC loader (schema + normalization)
        │
        ├──► Mission /api/harness/project-understanding (additive `cac` block)
        ├──► Mission application registry (link by stable id)
        └──► cultivation_app_repos (existing table; manifest reference only)
```

Rules:

- App-owned data stays in the app. Mission stores only a projection (manifest
  digest, source revision, observed status, freshness, deep link).
- Canonical Check ledger, REIN store and Writer reports are **not** copied.
- A manifest is a declaration; it is not proof of availability or safety.
- Every projected field carries `qualification` and freshness.

## 3. Proposed read-only surface

Additive, behind the existing loopback + `X-Mission-Control-Request` model:

| Route | Returns |
|---|---|
| `GET /api/cac/catalogue` | app rows: id, name, level, readiness, understanding, qualification, freshness, manifest revision |
| `GET /api/cac/catalogue/{app_id}` | full manifest view + last observation |
| `GET /api/cac/capabilities?q=` | capability search with side-effect/approval flags |
| `GET /api/cac/problems` | degraded/stale/blocked problems with evidence |
| `GET /api/cac/contract` | canonical contract version + schema digest |

All are GET-only. No invoke endpoint is proposed in this phase; Level 3 is a
separate decision.

## 4. Projection shape

Add a `cac` block to each existing `mission.harness-project-understanding.v1` profile (no schema removal):

```json
{
  "cac": {
    "manifest_revision": "0.2.0",
    "source_revision": "0603f34",
    "participation_level": 1,
    "qualification": "declared",
    "readiness": "unknown",
    "understanding": "unknown",
    "freshness": {"observed_at": "2026-12-04T00:00:00Z", "expires_at": "2026-12-11T00:00:00Z", "stale": false},
    "capabilities": [{"id": "...", "read_only": true, "requires_approval": false, "qualification": "observed"}],
    "deep_link": "/applications/mission"
  }
}
```

Existing `identity`, `intent`, `unconfirmed_metadata`, `observations`, `decision`
and `cultivation_gate` remain unchanged.

## 5. Query semantics

| Question | Source | Discipline |
|---|---|---|
| Available? | derived readiness | `healthy` only when infrastructure/functional/operational are all healthy and fresh |
| Degraded? | dimension status | `degraded` reported with the exact dimension |
| Stale? | `expires_at` / `source.observed_at` | stale downgrades to `unknown`; never shown current |
| Supports capability? | manifest capabilities | declared vs observed distinguished |
| Qualified? | `conformance.qualification_basis` + capability `operational_status` | `source-inspected-only` is not qualified |
| Blocked? | `needs.blockers` + problems | severity + evidence shown |
| Lacking evidence? | capability `operational_status` | lists the exact capabilities |

## 6. Authority boundaries

- Mission may display a manifest; it may not mark a capability available.
- Only the owning application can report its health/activity.
- Check remains the sole repair-ledger writer; REIN remains read-only; Writer
  remains the editorial-report owner.
- Manifest edits are application-owned; Mission may flag a stale/missing
  manifest but must not rewrite it.

## 7. Concurrency and rollout

- The current Mission tree has pre-existing HARNESS-02B documentation changes.
  A live integration must either wait for a clean tree or be an isolated
  worktree with explicit file-level ownership.
- Recommended order: (1) read-only catalogue route + backend tests; (2)
  additive `cac` block in project-understanding; (3) frontend catalogue view;
  (4) Level 3 invocation only after separate authorization.
- Rollback: remove the additive route/block; no schema migration is required.

## 8. Acceptance criteria for the deferred implementation

- Existing project-understanding tests still pass.
- New route is GET-only, loopback-only, no secrets.
- Every projected status carries source/time/revision/expiry.
- `unsupported`/`unknown` never render as healthy.
- No duplicate canonical records.
- No live invocation or write.
