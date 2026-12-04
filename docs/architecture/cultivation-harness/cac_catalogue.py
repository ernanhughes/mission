"""CAC catalogue projection (Phase 2/3) — read-only.

Reads CAC manifests (v0.1.0 or v0.2.0) under C:\\Projects and answers the
programme queries. Uses the shared `cultivation` SDK when available for
manifest normalization and five-dimension health derivation; otherwise falls
back to a local structural reader.

Read-only: never writes, never starts a service, never calls a model.

Usage:
    python cac_catalogue.py matrix
    python cac_catalogue.py query available
    python cac_catalogue.py query degraded
    python cac_catalogue.py query stale
    python cac_catalogue.py query capability --q manuscript
    python cac_catalogue.py query qualified
    python cac_catalogue.py query blockers
    python cac_catalogue.py query lacking-evidence
    python cac_catalogue.py query manuscript
    python cac_catalogue.py query consumers --app check
"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
INVENTORY_PATH = HERE / "CAC-00-INVENTORY.json"
PROJECTS_ROOT = Path(r"C:\Projects")
SDK_SRC = Path(r"C:\Projects\cultivation\src")

if SDK_SRC.exists() and str(SDK_SRC) not in sys.path:
    sys.path.insert(0, str(SDK_SRC))

try:  # optional SDK dependency; fallback keeps the catalogue usable standalone
    from cultivation import CAC_VERSION, health_from_manifest, load_manifest  # type: ignore

    HAVE_SDK = True
except Exception:  # pragma: no cover - fallback path
    HAVE_SDK = False
    CAC_VERSION = "0.2.0"

    def load_manifest(path: Path) -> dict[str, Any]:
        with path.open("r", encoding="utf-8") as fh:
            return json.load(fh)

    def health_from_manifest(manifest: dict[str, Any]):  # type: ignore
        return None


CONSUMER_EDGES: dict[str, list[dict[str, str]]] = {
    "check": [
        {
            "consumer": "mission",
            "mechanism": "CHECK-05 read-only PostgreSQL ledger",
            "evidence": "mission/docs/CHECK-05-RESULTS.md; backend/mission_control/api/check.py",
            "safe_without_approval": "read-only status/findings/repairs/history queries",
        }
    ],
    "rein": [
        {
            "consumer": "mission",
            "mechanism": "REIN-UI-03 portfolio/capability evidence; AR-06 engineering inputs",
            "evidence": "mission/docs/architecture/cultivation-harness/34-REIN-AR06-ENGINEERING-INPUTS.md",
            "safe_without_approval": "read-only evidence reference",
        }
    ],
    "worker": [
        {"consumer": "mission", "mechanism": "HARNESS cultivation coordinator", "evidence": "harness_cultivation.py", "safe_without_approval": "health probe only; work submission is governed"},
        {"consumer": "translator", "mechanism": "Worker HTTP", "evidence": "translator/README.md", "safe_without_approval": "none"},
    ],
    "writer": [
        {"consumer": "mission", "mechanism": "Writer editing adapter", "evidence": "MC-WRITER-01", "safe_without_approval": "read-only reports"},
        {"consumer": "workbench", "mechanism": "Writer-web API", "evidence": "workbench/README.md", "safe_without_approval": "read-only report/metadata reads"},
    ],
    "alive": [
        {"consumer": "mission", "mechanism": "Living Book reading room", "evidence": "MC-LIVING-BOOK-01", "safe_without_approval": "read-only chapter/reading state"},
    ],
}

MANUSCRIPT_KEYWORDS = ("manuscript", "editorial", "chapter", "readability", "book", "prose", "writing")
EVALUATION_KEYWORDS = ("inspect", "evaluate", "evaluation", "review", "audit", "readability", "editorial", "assess", "analyse", "analyze", "check", "finding", "quality")


def _parse_ts(value: str | None) -> datetime | None:
    if not value:
        return None
    text = value[:-1] + "+00:00" if value.endswith("Z") else value
    try:
        dt = datetime.fromisoformat(text)
    except ValueError:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def load_inventory() -> dict[str, Any]:
    with INVENTORY_PATH.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def discover_manifests() -> dict[str, dict[str, Any]]:
    manifests: dict[str, dict[str, Any]] = {}
    if not PROJECTS_ROOT.exists():
        return manifests
    for child in PROJECTS_ROOT.iterdir():
        if not child.is_dir():
            continue
        candidate = child / "cultivation-app.json"
        if candidate.is_file():
            try:
                manifests[child.name] = load_manifest(candidate)
            except Exception:
                continue
    return manifests


def _dimensions(manifest: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return ((manifest.get("health") or {}).get("dimensions") or {})  # type: ignore[return-value]


def readiness(manifest: dict[str, Any]) -> str:
    if HAVE_SDK:
        try:
            return health_from_manifest(manifest).readiness()  # type: ignore[union-attr]
        except Exception:
            pass
    report = health_from_manifest(manifest) if HAVE_SDK else None
    dims = _dimensions(manifest)
    statuses = [str((dims.get(n) or {}).get("status", "unknown")) for n in ("infrastructure", "functional", "operational")]
    for negative in ("blocked", "unavailable", "degraded"):
        if negative in statuses:
            return negative
    if statuses and all(s == "healthy" for s in statuses):
        return "healthy"
    return "unknown"


def understanding(manifest: dict[str, Any]) -> str:
    if HAVE_SDK:
        try:
            return health_from_manifest(manifest).understanding()  # type: ignore[union-attr]
        except Exception:
            pass
    dims = _dimensions(manifest)
    statuses = [str((dims.get(n) or {}).get("status", "unknown")) for n in ("quality", "purpose")]
    for negative in ("blocked", "unavailable", "degraded"):
        if negative in statuses:
            return negative
    if statuses and all(s == "healthy" for s in statuses):
        return "healthy"
    return "unknown"


def is_stale(manifest: dict[str, Any], *, days: int = 30) -> list[str]:
    stale: list[str] = []
    now = datetime.now(timezone.utc)
    for name, dim in _dimensions(manifest).items():
        expiry = _parse_ts((dim or {}).get("expires_at"))
        if expiry and expiry < now:
            stale.append(f"dimension:{name}")
    observed = _parse_ts((manifest.get("source") or {}).get("observed_at"))
    if observed and (now - observed) > timedelta(days=days):
        stale.append("source.observed_at")
    return stale


def qualification(manifest: dict[str, Any]) -> str:
    return str((manifest.get("conformance") or {}).get("qualification_basis", "declared"))


def _app_row(repo: dict[str, Any], manifest: dict[str, Any] | None) -> dict[str, Any]:
    return {
        "repo": repo["name"],
        "kind": repo.get("kind"),
        "category": repo.get("category"),
        "level": repo.get("cac_level_claim"),
        "manifest_present": manifest is not None,
        "readiness": readiness(manifest) if manifest else "unknown",
        "understanding": understanding(manifest) if manifest else "unknown",
        "qualification": qualification(manifest) if manifest else "declared",
        "version": (manifest or {}).get("cac_version"),
    }


def matrix() -> dict[str, Any]:
    inventory = load_inventory()
    manifests = discover_manifests()
    rows = [_app_row(repo, manifests.get(repo["name"])) for repo in inventory["repositories"]]
    return {"count": len(rows), "sdk": HAVE_SDK, "rows": rows}


def query_available() -> dict[str, Any]:
    inventory = load_inventory()
    manifests = discover_manifests()
    rows = []
    for repo in inventory["repositories"]:
        manifest = manifests.get(repo["name"])
        if manifest and readiness(manifest) == "healthy":
            rows.append(_app_row(repo, manifest))
    return {"query": "Which applications are available?", "results": rows, "note": "Availability requires the operational trio to be healthy with fresh observations."}


def query_degraded() -> dict[str, Any]:
    inventory = load_inventory()
    manifests = discover_manifests()
    rows = []
    for repo in inventory["repositories"]:
        manifest = manifests.get(repo["name"])
        if not manifest:
            continue
        dims = _dimensions(manifest)
        degraded = [name for name, dim in dims.items() if str((dim or {}).get("status")) == "degraded"]
        if readiness(manifest) == "degraded" or degraded:
            rows.append({**_app_row(repo, manifest), "degraded_dimensions": degraded})
    return {"query": "Which applications are degraded?", "results": rows}


def query_stale() -> dict[str, Any]:
    inventory = load_inventory()
    manifests = discover_manifests()
    rows = []
    for repo in inventory["repositories"]:
        manifest = manifests.get(repo["name"])
        if not manifest:
            continue
        stale = is_stale(manifest)
        if stale:
            rows.append({**_app_row(repo, manifest), "stale": stale})
    return {"query": "Which observations are stale?", "results": rows, "note": "A stale observation is downgraded to unknown; it is never shown as current."}


def query_capability(needle: str) -> dict[str, Any]:
    inventory = load_inventory()
    manifests = discover_manifests()
    results = []
    needle_l = needle.lower()
    for repo in inventory["repositories"]:
        manifest = manifests.get(repo["name"])
        if not manifest:
            continue
        for cap in manifest.get("capabilities", []):
            text = f"{cap.get('id','')} {cap.get('name','')} {cap.get('description','')}".lower()
            if needle_l in text:
                results.append(
                    {
                        "repo": repo["name"],
                        "capability": cap.get("id"),
                        "name": cap.get("name"),
                        "side_effects": cap.get("side_effects"),
                        "read_only": cap.get("read_only"),
                        "requires_approval": cap.get("requires_approval"),
                        "operational_status": cap.get("operational_status"),
                        "qualification": qualification(manifest),
                    }
                )
    return {"query": f"Which applications support capability '{needle}'?", "results": results}


def query_qualified() -> dict[str, Any]:
    inventory = load_inventory()
    manifests = discover_manifests()
    rows = []
    for repo in inventory["repositories"]:
        manifest = manifests.get(repo["name"])
        if not manifest:
            continue
        basis = qualification(manifest)
        if basis in ("observed", "qualified", "synthetic"):
            rows.append({**_app_row(repo, manifest), "basis": basis})
    return {"query": "Which capabilities are currently qualified?", "results": rows, "note": "Observed means source-proven; it does not mean live-demonstrated."}


def query_blockers() -> dict[str, Any]:
    inventory = load_inventory()
    manifests = discover_manifests()
    rows = []
    for repo in inventory["repositories"]:
        manifest = manifests.get(repo["name"])
        if not manifest:
            continue
        needs = manifest.get("needs") or {}
        blockers = needs.get("blockers") or []
        problems = [p for p in (manifest.get("health") or {}).get("problems", []) if str(p.get("severity")) in ("high", "critical", "medium")]
        if blockers or problems:
            rows.append({**_app_row(repo, manifest), "blockers": blockers, "problems": problems})
    return {"query": "Which applications have unresolved blockers?", "results": rows}


def query_lacking_evidence() -> dict[str, Any]:
    inventory = load_inventory()
    manifests = discover_manifests()
    rows = []
    for repo in inventory["repositories"]:
        manifest = manifests.get(repo["name"])
        if not manifest:
            rows.append({"repo": repo["name"], "reason": "no manifest"})
            continue
        weak = [
            cap.get("id")
            for cap in manifest.get("capabilities", [])
            if str(cap.get("operational_status")) in ("source-inspected-only", "unknown")
        ]
        if weak:
            rows.append({"repo": repo["name"], "reason": "capabilities source-inspected-only/unknown", "capabilities": weak})
    return {"query": "Which applications lack sufficient operational evidence?", "results": rows, "note": "Source-inspected-only is not operational proof."}


def query_manuscript() -> dict[str, Any]:
    inventory = load_inventory()
    manifests = discover_manifests()
    primary, adjacent = [], []
    for repo in inventory["repositories"]:
        manifest = manifests.get(repo["name"])
        text = " ".join(str(repo.get(k, "")) for k in ("purpose", "capabilities_classification", "notes", "category", "kind")).lower()
        if manifest:
            text += " " + " ".join(f"{c.get('id','')} {c.get('name','')} {c.get('description','')}" for c in manifest.get("capabilities", [])).lower()
        if not any(k in text for k in MANUSCRIPT_KEYWORDS):
            continue
        has_eval = any(k in text for k in EVALUATION_KEYWORDS)
        row = {
            "repo": repo["name"],
            "manifest_present": manifest is not None,
            "readiness": readiness(manifest) if manifest else "unknown",
            "qualification": qualification(manifest) if manifest else "declared",
            "purpose_excerpt": str(repo.get("purpose", ""))[:160],
        }
        (primary if has_eval else adjacent).append(row)
    return {"query": "Which apps can inspect and evaluate a manuscript, and what is currently safe to call?", "primary": primary, "adjacent": adjacent}


def query_consumers(app_id: str) -> dict[str, Any]:
    manifests = discover_manifests()
    manifest = manifests.get(app_id)
    safe_ops = []
    if manifest:
        safe_ops = [op.get("id", "") for op in ((manifest.get("operations") or {}).get("read_only") or [])]
    return {
        "query": f"Where is '{app_id}' consumed, and which live capability can be used without approval?",
        "consumers": CONSUMER_EDGES.get(app_id, []),
        "safe_read_only_operations": safe_ops,
        "note": "Consumer edges are source-documented evidence, not a runtime graph.",
    }


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__)
        return 2
    cmd = argv[0]
    if cmd == "matrix":
        print(json.dumps(matrix(), indent=2, sort_keys=True))
        return 0
    if cmd != "query":
        print(f"unknown command: {cmd}")
        return 2
    sub = argv[1] if len(argv) > 1 else ""
    if sub == "available":
        print(json.dumps(query_available(), indent=2, sort_keys=True)); return 0
    if sub == "degraded":
        print(json.dumps(query_degraded(), indent=2, sort_keys=True)); return 0
    if sub == "stale":
        print(json.dumps(query_stale(), indent=2, sort_keys=True)); return 0
    if sub == "qualified":
        print(json.dumps(query_qualified(), indent=2, sort_keys=True)); return 0
    if sub == "blockers":
        print(json.dumps(query_blockers(), indent=2, sort_keys=True)); return 0
    if sub == "lacking-evidence":
        print(json.dumps(query_lacking_evidence(), indent=2, sort_keys=True)); return 0
    if sub == "manuscript":
        print(json.dumps(query_manuscript(), indent=2, sort_keys=True)); return 0
    if sub == "capability":
        needle = "manuscript"
        if "--q" in argv:
            needle = argv[argv.index("--q") + 1]
        print(json.dumps(query_capability(needle), indent=2, sort_keys=True)); return 0
    if sub == "consumers":
        app = "check"
        if "--app" in argv:
            app = argv[argv.index("--app") + 1]
        print(json.dumps(query_consumers(app), indent=2, sort_keys=True)); return 0
    print(f"unknown query: {sub}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
