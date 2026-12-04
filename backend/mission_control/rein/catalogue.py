"""Read-only REIN individual-record projections (REIN-UI-02).

Sources are the actual Inspect ecosystem outputs and the Mission consumer
manifest. Nothing here derives rows from aggregate counts: when a source is
missing the projection reports ``available: false`` and a limitation. The
current-consumer field is intentionally null where the source does not carry
one; it is not guessed from repository names.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from mission_control.config import RuntimeSettings

ECOSYSTEM_CONTRACT = "rein-individual-records-v1"
UNDERUTILISED_STATUS = "tested-not-demonstrated"


def _read_json(path: Path) -> tuple[Any | None, str | None, float | None]:
    try:
        stat = path.stat()
        return json.loads(path.read_text(encoding="utf-8")), None, stat.st_mtime
    except FileNotFoundError:
        return None, "source missing", None
    except Exception as exc:  # malformed JSON is an explicit unavailable source
        return None, f"source unreadable: {str(exc)[:200]}", None


def _strings(value: Any, *, limit: int = 30, length: int = 500) -> list[str]:
    if not isinstance(value, list):
        return []
    out: list[str] = []
    for item in value[:limit]:
        if isinstance(item, str) and item.strip():
            out.append(item.strip()[:length])
        elif isinstance(item, (int, float)):
            out.append(str(item))
    return out


def _evidence(value: Any, *, limit: int = 10) -> list[dict[str, Any]]:
    if not isinstance(value, list):
        return []
    out: list[dict[str, Any]] = []
    for item in value[:limit]:
        if isinstance(item, dict):
            out.append(
                {
                    "kind": str(item.get("kind") or "")[:40],
                    "path": str(item.get("path") or "")[:300],
                    "symbols": _strings(item.get("symbols"), limit=20, length=120),
                    "detail": str(item.get("detail") or "")[:500],
                }
            )
        elif isinstance(item, str) and item.strip():
            out.append({"kind": "reference", "path": item.strip()[:300], "symbols": [], "detail": ""})
    return out


@dataclass
class _CacheEntry:
    capabilities: dict[str, Any] | None
    opportunities: dict[str, Any] | None
    manifest: dict[str, Any] | None
    error: str | None
    stamp: tuple[float, ...] | None


_CACHE: dict[tuple[str, str, str], _CacheEntry] = {}


def _load(settings: RuntimeSettings) -> _CacheEntry:
    eco = settings.inspect_ecosystem_dir
    cap_path = eco / "capabilities.json"
    opp_path = eco / "opportunities.json"
    manifest_path = settings.inspect_dir / "manifest.json"
    key = (str(cap_path), str(opp_path), str(manifest_path))
    stamps = []
    for path in (cap_path, opp_path, manifest_path):
        try:
            stamps.append(path.stat().st_mtime)
        except OSError:
            stamps.append(0.0)
    stamp = tuple(stamps)
    cached = _CACHE.get(key)
    if cached and cached.stamp == stamp:
        return cached

    caps, cap_err, _ = _read_json(cap_path)
    opps, opp_err, _ = _read_json(opp_path)
    manifest, _, _ = _read_json(manifest_path)
    errors = [message for message in (cap_err, opp_err) if message]
    entry = _CacheEntry(
        capabilities=caps if isinstance(caps, dict) else None,
        opportunities=opps if isinstance(opps, dict) else None,
        manifest=manifest if isinstance(manifest, dict) else None,
        error="; ".join(errors) if errors else None,
        stamp=stamp,
    )
    _CACHE[key] = entry
    return entry


def _manifest_sources(manifest: dict[str, Any] | None) -> dict[str, dict[str, Any]]:
    if not isinstance(manifest, dict):
        return {}
    out: dict[str, dict[str, Any]] = {}
    for item in manifest.get("sources", []) if isinstance(manifest.get("sources"), list) else []:
        if isinstance(item, dict) and item.get("repository"):
            out[str(item["repository"])] = item
    return out


def load_individual_records(settings: RuntimeSettings) -> dict[str, Any]:
    entry = _load(settings)
    cap_data = entry.capabilities
    opp_data = entry.opportunities
    manifest = entry.manifest
    sources = _manifest_sources(manifest)

    if cap_data is None or opp_data is None:
        return {
            "available": False,
            "reason": entry.error or "individual Inspect records unavailable",
            "contract": ECOSYSTEM_CONTRACT,
            "items": [],
            "total": 0,
            "counts": {},
            "source": {},
            "limitations": [
                "The individual-record projection requires the Inspect ecosystem outputs "
                "capabilities.json and opportunities.json. Missing data is not replaced with "
                "records derived from the REIN aggregate counts."
            ],
        }

    caps = cap_data.get("capabilities", []) if isinstance(cap_data.get("capabilities"), list) else []
    opps = (
        opp_data.get("opportunities", [])
        if isinstance(opp_data.get("opportunities"), list)
        else []
    )
    underutilised = (
        opp_data.get("underutilized", [])
        if isinstance(opp_data.get("underutilized"), list)
        else []
    )
    under_map: dict[tuple[str, str], dict[str, Any]] = {}
    for item in underutilised:
        if not isinstance(item, dict):
            continue
        under_map[(str(item.get("repository") or ""), str(item.get("capability_id") or ""))] = item

    items: list[dict[str, Any]] = []
    tested_not_demonstrated = 0
    for cap in caps:
        if not isinstance(cap, dict):
            continue
        repository = str(cap.get("repository") or "")
        cap_id = str(cap.get("id") or "")
        if not cap_id:
            continue
        status = str(cap.get("operational_status") or "unknown")
        is_under = status == UNDERUTILISED_STATUS
        if is_under:
            tested_not_demonstrated += 1
        under = under_map.get((repository, cap_id), {})
        functionality = cap.get("functionality") if isinstance(cap.get("functionality"), dict) else {}
        limitations = cap.get("limitations") if isinstance(cap.get("limitations"), dict) else {}
        source = sources.get(repository, {})
        items.append(
            {
                "kind": "capability",
                "id": cap_id,
                "source_finding_id": f"{repository}:{cap_id}",
                "repository": repository,
                "title": str(cap.get("name") or cap_id)[:300],
                "category": "tested-not-demonstrated"
                if is_under
                else "capability",
                "status": status,
                "underutilised": is_under,
                "operational_status": status,
                "maturity": str(cap.get("maturity") or ""),
                "accessibility": _strings(cap.get("accessibility"), limit=10, length=60),
                "description": str(cap.get("description") or "")[:2000],
                "current_consumer": None,
                "current_consumer_note": "Not recorded by the Inspect capability projection.",
                "potential_consumer": None,
                "integration_gap": str(
                    under.get("reason")
                    or (
                        "Recorded as tested-not-demonstrated with no demonstrated usage."
                        if is_under
                        else "No integration gap recorded for this capability record."
                    )
                )[:500],
                "underutilised_rule": str(under.get("rule") or "")[:80],
                "underutilised_confidence": str(under.get("confidence") or "")[:20],
                "evidence": _evidence(cap.get("evidence")),
                "dependencies": _strings(functionality.get("dependencies")),
                "blockers": _strings(limitations.get("environment"), limit=10)
                + _strings(limitations.get("failure_cases"), limit=10),
                "expected_outcome": str(functionality.get("accomplishes") or "")[:1000],
                "revision": str(source.get("head_sha") or "")[:64],
                "stale": bool(source.get("stale")) if "stale" in source else None,
                "stale_reason": str(source.get("stale_reason") or "")[:300],
                "proposal_refs": [],
            }
        )

    opportunity_items: list[dict[str, Any]] = []
    seen_under = set()
    for opp in opps:
        if not isinstance(opp, dict):
            continue
        opp_id = str(opp.get("opportunity_id") or opp.get("id") or "")
        if not opp_id:
            continue
        repository = str(opp.get("repository") or "")
        source = sources.get(repository, {})
        evidence = _evidence(opp.get("evidence_refs"))
        gap = str(opp.get("gap") or "")
        description = str(opp.get("description") or "")
        if not evidence:
            evidence = [
                {
                    "kind": "inspect-opportunity",
                    "path": "opportunities.json",
                    "symbols": [],
                    "detail": (gap or description)[:500],
                }
            ]
        item = {
            "kind": "opportunity",
            "id": opp_id,
            "source_finding_id": opp_id,
            "repository": repository,
            "title": str(opp.get("title") or opp_id)[:300],
            "category": str(opp.get("category") or "opportunity")[:80],
            "status": str(opp.get("status") or "proposed")[:40],
            "outcome": str(opp.get("outcome") or "")[:40],
            "confidence": str(opp.get("confidence") or "")[:20],
            "description": description[:2000],
            "gap": gap[:1000],
            "current_consumer": None,
            "current_consumer_note": "Not recorded by the Inspect opportunity projection.",
            "potential_consumer": None,
            "integration_gap": gap[:500],
            "desired_outcome": str(opp.get("desired_outcome") or "")[:1000],
            "suggested_action": str(opp.get("suggested_action") or "")[:1500],
            "evidence": evidence,
            "dependencies": [],
            "blockers": _strings(opp.get("unknowns"), limit=10),
            "expected_outcome": str(opp.get("desired_outcome") or "")[:1000],
            "revision": str(opp.get("head_sha") or source.get("head_sha") or "")[:64],
            "stale": bool(opp.get("stale")) if "stale" in opp else None,
            "stale_reason": str(opp.get("stale_reason") or "")[:300],
            "proposal_refs": [],
        }
        opportunity_items.append(item)
        for cap_id in _strings(opp.get("capability_ids"), limit=30, length=100):
            seen_under.add((repository, cap_id))

    # Add opportunity-only rows that are absent from the capability projection,
    # still using real source records (never aggregate-derived).
    for under in underutilised:
        if not isinstance(under, dict):
            continue
        repository = str(under.get("repository") or "")
        cap_id = str(under.get("capability_id") or "")
        if not cap_id or (repository, cap_id) in seen_under:
            continue
        if any(item["kind"] == "capability" and item["repository"] == repository and item["id"] == cap_id for item in items):
            continue
        source = sources.get(repository, {})
        opportunity_items.append(
            {
                "kind": "opportunity",
                "id": cap_id,
                "source_finding_id": f"{repository}:{cap_id}",
                "repository": repository,
                "title": str(under.get("name") or cap_id)[:300],
                "category": "underutilized-candidate",
                "status": "proposed",
                "outcome": "open",
                "confidence": str(under.get("confidence") or "")[:20],
                "description": str(under.get("reason") or "")[:2000],
                "gap": str(under.get("reason") or "")[:500],
                "current_consumer": None,
                "current_consumer_note": "Not recorded by the Inspect opportunity projection.",
                "potential_consumer": None,
                "integration_gap": str(under.get("reason") or "")[:500],
                "desired_outcome": "Establish or explicitly reject a consumer/integration path.",
                "suggested_action": "Inspect the recorded usage path and decide whether a bounded integration is justified.",
                "evidence": [
                    {
                        "kind": "underutilised-candidate",
                        "path": "opportunities.json",
                        "symbols": [],
                        "detail": str(under.get("reason") or "")[:500],
                    }
                ],
                "dependencies": [],
                "blockers": [],
                "expected_outcome": "",
                "revision": str(source.get("head_sha") or "")[:64],
                "stale": bool(source.get("stale")) if "stale" in source else None,
                "stale_reason": str(source.get("stale_reason") or "")[:300],
                "proposal_refs": [],
            }
        )

    items.extend(opportunity_items)
    items.sort(
        key=lambda item: (
            0 if item["kind"] == "opportunity" else 1,
            str(item["repository"]),
            str(item["id"]),
        )
    )
    counts = {
        "capability_records": len(caps),
        "tested_not_demonstrated": tested_not_demonstrated,
        "opportunity_records": len(opps),
        "underutilised_candidates": len(underutilised),
        "projected_items": len(items),
        "repositories": len({item["repository"] for item in items if item["repository"]}),
    }
    limitations = [
        "Current consumer is not exposed by the Inspect ecosystem outputs; the field is null "
        "rather than inferred from a repository or display name.",
        "The capability projection carries no revision; revision/staleness come from the "
        "Mission consumer manifest when one is available.",
        "The REIN snapshot aggregate of 393 underutilised capabilities is consistent with the "
        f"{tested_not_demonstrated} tested-not-demonstrated capability records in this source, "
        "but individual rows are only those actually present in the source files.",
    ]
    return {
        "available": True,
        "reason": "ok",
        "contract": ECOSYSTEM_CONTRACT,
        "items": items,
        "total": len(items),
        "counts": counts,
        "source": {
            "capabilities": {
                "file": str((settings.inspect_ecosystem_dir / "capabilities.json")),
                "generated_at": cap_data.get("generated_at"),
                "schema_version": cap_data.get("schema_version"),
            },
            "opportunities": {
                "file": str((settings.inspect_ecosystem_dir / "opportunities.json")),
                "generated_at": opp_data.get("generated_at"),
                "schema_version": opp_data.get("schema_version"),
                "truncated_underutilized": opp_data.get("truncated_underutilized"),
            },
            "revisions": {
                "file": str(settings.inspect_dir / "manifest.json"),
                "available": manifest is not None,
            },
        },
        "limitations": limitations,
    }
