"""Read-only Inspect consumer-map projection for REIN (REIN-UI-03).

The map is produced by ``C:\\Projects\\inspect\\scripts\\build_consumer_map.py``
from the actual Inspect capability/usage/opportunity projections. This module
only validates and indexes it; it never invents an edge or a consumer.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from mission_control.config import RuntimeSettings

CONSUMER_CONTRACT = "inspect-consumer-map-v1"
OPPORTUNITY_CONTRACT = "inspect-integration-opportunities-v1"


def _read(path: Path) -> tuple[dict[str, Any] | None, str | None]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None, "source missing"
    except Exception as exc:
        return None, f"source unreadable: {str(exc)[:200]}"
    return data if isinstance(data, dict) else None, None


def load_consumer_evidence(settings: RuntimeSettings) -> dict[str, Any]:
    root = settings.inspect_dir
    map_path = root / "consumer-map.json"
    opp_path = root / "integration-opportunities.json"
    map_data, map_error = _read(map_path)
    opp_data, opp_error = _read(opp_path)
    errors = [message for message in (map_error, opp_error) if message]
    if map_data is None or map_data.get("contract") != CONSUMER_CONTRACT:
        return {
            "available": False,
            "reason": "; ".join(errors) or "consumer map unavailable",
            "contract": CONSUMER_CONTRACT,
            "records": [],
            "by_capability": {},
            "counts": {},
            "integration_opportunities": [],
            "opportunity_counts": {},
            "limitations": [
                "The capability consumer map is an additive Inspect projection. Missing data is "
                "not replaced with inferred consumers."
            ],
        }
    records = map_data.get("records") if isinstance(map_data.get("records"), list) else []
    by_capability: dict[str, dict[str, Any]] = {}
    for record in records:
        if isinstance(record, dict) and record.get("capability_id"):
            key = f"{record.get('repository', '')}:{record['capability_id']}"
            by_capability[key] = record
    opportunities: list[dict[str, Any]] = []
    if isinstance(opp_data, dict) and opp_data.get("contract") == OPPORTUNITY_CONTRACT:
        opportunities = [
            item for item in (opp_data.get("items") or []) if isinstance(item, dict)
        ]
    counts = map_data.get("counts") if isinstance(map_data.get("counts"), dict) else {}
    opportunity_counts = (
        opp_data.get("counts") if isinstance(opp_data, dict) and isinstance(opp_data.get("counts"), dict) else {}
    )
    return {
        "available": True,
        "reason": "ok",
        "contract": CONSUMER_CONTRACT,
        "generated_at": map_data.get("generated_at"),
        "records": records,
        "by_capability": by_capability,
        "counts": counts,
        "integration_opportunities": opportunities,
        "opportunity_counts": opportunity_counts,
        "opportunity_contract": OPPORTUNITY_CONTRACT if opportunities else None,
        "source": {
            "consumer_map": str(map_path),
            "integration_opportunities": str(opp_path),
            "consumer_map_source": map_data.get("source", {}),
        },
        "limitations": list(map_data.get("limitations") or [])
        + ([opp_error] if opp_error else [])
        + [
            "Observed consumers require explicit source/config/API evidence in the consuming repository.",
            "A potential consumer is not an existing consumer.",
        ],
    }


def annotate_catalogue(catalogue: dict[str, Any], evidence: dict[str, Any]) -> dict[str, Any]:
    """Attach consumer evidence to capability records without changing provenance."""
    if not catalogue.get("available") or not evidence.get("available"):
        return catalogue
    by_capability = evidence.get("by_capability") or {}
    annotated = 0
    catalogue_index: dict[str, dict[str, Any]] = {}
    for item in catalogue.get("items", []) if isinstance(catalogue.get("items"), list) else []:
        if isinstance(item, dict) and item.get("kind") == "capability":
            catalogue_index[f"{item.get('repository', '')}:{item.get('id', '')}"] = item
    for opportunity in evidence.get("integration_opportunities", []) if isinstance(
        evidence.get("integration_opportunities"), list
    ) else []:
        if not isinstance(opportunity, dict):
            continue
        cap = catalogue_index.get(
            f"{opportunity.get('owner_repository', '')}:{opportunity.get('capability_id', '')}"
        )
        if cap is not None:
            opportunity["capability_revision"] = str(cap.get("revision") or "")
            opportunity["capability_status"] = str(cap.get("status") or opportunity.get("capability_status") or "")
            opportunity["capability_stale"] = bool(cap.get("stale"))
            opportunity["capability_stale_reason"] = str(cap.get("stale_reason") or "")
    for item in catalogue.get("items", []) if isinstance(catalogue.get("items"), list) else []:
        if not isinstance(item, dict) or item.get("kind") != "capability":
            continue
        key = f"{item.get('repository', '')}:{item.get('id', '')}"
        record = by_capability.get(key)
        if record is None:
            item["consumer_map"] = {
                "available": False,
                "reason": "capability not present in the consumer-map projection",
            }
            continue
        item["consumer_map"] = {
            "available": True,
            "observed_consumers": record.get("observed_consumers", []),
            "potential_consumers": record.get("potential_consumers", []),
            "actual_use": record.get("actual_use", {}),
            "utilisation_status": record.get("utilisation_status", ""),
            "confidence": record.get("confidence", ""),
            "limitations": record.get("limitations", []),
            "interface": record.get("interface", {}),
            "implementation": record.get("implementation", {}),
        }
        annotated += 1
    catalogue["consumer_map"] = {
        "available": True,
        "contract": evidence.get("contract"),
        "counts": evidence.get("counts", {}),
        "annotated_capabilities": annotated,
        "integration_opportunities": evidence.get("integration_opportunities", []),
        "opportunity_counts": evidence.get("opportunity_counts", {}),
        "source": evidence.get("source", {}),
        "limitations": evidence.get("limitations", []),
    }
    return catalogue
