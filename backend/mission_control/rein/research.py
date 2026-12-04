"""Actual REIN research outcome records (research-outcomes.jsonl).

Only rows that exist in the campaign-written JSONL are exposed. Discovery
candidate lists are not fabricated from the REIN snapshot's aggregate count.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from mission_control.config import RuntimeSettings

RESEARCH_CONTRACT = "rein-research-records-v1"
ACTIONABLE_PENDING = {
    "PENDING_ASSESSMENT",
    "INVESTIGATE_AS_EXPERIMENT",
    "EXPERIMENT_OPPORTUNITY",
    "BENEFIT_DEMONSTRATED_IN_PILOT",
    "REGRESSION",
    "NO_BENEFIT",
    "NO_CHANGE",
}


def _load(path: Path) -> tuple[list[dict[str, Any]] | None, str | None]:
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except FileNotFoundError:
        return None, "research outcome source missing"
    except Exception as exc:
        return None, f"research outcome source unreadable: {str(exc)[:200]}"
    rows: list[dict[str, Any]] = []
    for index, line in enumerate(lines, start=1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            return None, f"research outcome line {index} is not valid JSON"
        if isinstance(row, dict):
            row["_line"] = index
            rows.append(row)
    return rows, None


def _recommended_disposition(disposition: str, adoption: str) -> str:
    value = disposition.upper()
    adoption_text = adoption.strip().lower()
    if adoption_text and not adoption_text.startswith("none"):
        return "incorporated; retain the adoption evidence"
    if value in {"REGRESSION", "NO_BENEFIT"}:
        return "reject or defer; preserve the negative result"
    if value == "NO_CHANGE":
        return "defer; no change is recommended by the recorded evidence"
    if value == "BENEFIT_DEMONSTRATED_IN_PILOT":
        return "assess adoption through a separate approval; pilot benefit is not production adoption"
    if value in {"PENDING_ASSESSMENT", "INVESTIGATE_AS_EXPERIMENT", "EXPERIMENT_OPPORTUNITY"}:
        return "investigate as a bounded experiment or defer with a recorded reason"
    return "review the recorded outcome before choosing a disposition"


def _discovery_state(outcome_id: str, disposition: str, adoption: str) -> str:
    adoption_text = adoption.strip().lower()
    if adoption_text and not adoption_text.startswith("none"):
        return "incorporated"
    value = disposition.upper()
    if value in {"REGRESSION", "NO_BENEFIT"}:
        return "rejected_or_deferred"
    if value == "NO_CHANGE":
        return "previously_assessed"
    if outcome_id.startswith("DISC-"):
        return "newly_discovered"
    if value in {"PENDING_ASSESSMENT", "INVESTIGATE_AS_EXPERIMENT", "EXPERIMENT_OPPORTUNITY"}:
        return "investigation_required"
    return "previously_assessed"


def _project_applicability(row: dict[str, Any], actual: dict[str, Any]) -> dict[str, Any]:
    books: list[dict[str, Any]] = []
    raw_books = actual.get("books") if isinstance(actual.get("books"), list) else []
    for book in raw_books[:20]:
        if not isinstance(book, dict):
            continue
        books.append(
            {
                "book_id": str(book.get("book_id") or ""),
                "chapter": str(book.get("chapter") or ""),
                "potential_action": str(book.get("potential_action") or ""),
                "knowledge_delta": str(book.get("knowledge_delta") or "")[:1000],
                "section": str(book.get("section") or ""),
            }
        )
    stephanie = row.get("stephanie") if isinstance(row.get("stephanie"), dict) else {}
    if not stephanie and isinstance(actual.get("stephanie"), dict):
        stephanie = actual["stephanie"]
    return {
        "books": books,
        "stephanie": {
            "target": str(stephanie.get("target") or ""),
            "capability": str(stephanie.get("capability") or ""),
            "classification": str(stephanie.get("classification") or ""),
            "next_action": str(stephanie.get("next_action") or ""),
            "smallest_falsifiable_experiment": str(
                stephanie.get("smallest_falsifiable_experiment") or ""
            )[:1500],
            "uncertainty": [
                str(value)[:300]
                for value in (stephanie.get("uncertainty") or [])
                if str(value).strip()
            ][:10],
        }
        if stephanie
        else {},
        "consumer": str(row.get("consumer") or ""),
    }


def _evidence_level(row: dict[str, Any], actual: dict[str, Any]) -> str:
    limitations = " ".join(str(value) for value in (row.get("limitations") or []))
    if any(isinstance(value, dict) and "success" in value for value in actual.values()):
        return "experiment-result"
    if "abstract-level" in limitations.lower() or "abstract/teaser" in limitations.lower():
        return "abstract-level assessment"
    if isinstance(actual.get("books"), list):
        return "book/abstract assessment"
    return "recorded outcome"


def _discovery_item(row: dict[str, Any], item: dict[str, Any], actual: dict[str, Any]) -> dict[str, Any]:
    disposition = str(row.get("disposition") or "UNKNOWN")
    adoption = str(row.get("adoption") or "")
    outcome_id = str(item["outcome_id"])
    hypothesis = str(row.get("hypothesis") or "").strip()
    title = hypothesis[:300] if hypothesis and hypothesis.lower() not in {"not established.", "not established", "unknown."} else f"{str(row.get('research_id') or outcome_id)} - title not recorded"
    return {
        "kind": "discovery",
        "id": outcome_id,
        "discovery_id": outcome_id,
        "source": str(row.get("research_id") or ""),
        "title": title,
        "hypothesis": hypothesis[:2000],
        "consumer": str(row.get("consumer") or ""),
        "project_applicability": _project_applicability(row, actual),
        "evidence_level": _evidence_level(row, actual),
        "assessment_status": disposition,
        "disposition": disposition,
        "independent_verification": item["independent_verification"],
        "experiment_proposal_refs": {
            "opportunity_id": str(row.get("opportunity_id") or ""),
            "proposal_id": str(row.get("proposal_id") or ""),
            "workflow_id": str((row.get("experiment") or {}).get("workflow_id") or ""),
        },
        "recommended_disposition": _recommended_disposition(disposition, adoption),
        "discovery_state": _discovery_state(outcome_id, disposition, adoption),
        "adoption": adoption,
        "observed_at": str(row.get("observed_at") or ""),
        "reason": str(row.get("reason") or "")[:1000],
        "limitations": item["limitations"],
        "line": item["line"],
    }


def load_research_records(settings: RuntimeSettings) -> dict[str, Any]:
    rows, error = _load(settings.rein_research_outcomes)
    if rows is None:
        return {
            "available": False,
            "reason": error or "research outcome source unavailable",
            "contract": RESEARCH_CONTRACT,
            "items": [],
            "discoveries": [],
            "total": 0,
            "discovery_total": 0,
            "counts": {},
            "limitations": [
                "Individual research outcome records require the actual JSONL written by the "
                "REIN research campaigns. The snapshot aggregate is never expanded into rows."
            ],
        }

    items: list[dict[str, Any]] = []
    discoveries: list[dict[str, Any]] = []
    dispositions: dict[str, int] = {}
    discovery_states: dict[str, int] = {}
    for row in rows:
        outcome_id = str(row.get("outcome_id") or row.get("research_id") or f"line-{row['_line']}")
        disposition = str(row.get("disposition") or "UNKNOWN")
        adoption = str(row.get("adoption") or "")
        dispositions[disposition] = dispositions.get(disposition, 0) + 1
        experiment = row.get("experiment") if isinstance(row.get("experiment"), dict) else {}
        verification = (
            row.get("independent_verification")
            if isinstance(row.get("independent_verification"), dict)
            else {}
        )
        actual = row.get("actual_results") if isinstance(row.get("actual_results"), dict) else {}
        summary: dict[str, Any] = {}
        for arm, value in actual.items():
            if isinstance(value, dict):
                summary[str(arm)] = {
                    "success": value.get("success"),
                    "total": value.get("total"),
                    "cost_usd": value.get("cost_usd"),
                    "regression_rate": value.get("regression_rate"),
                }
        state = _discovery_state(outcome_id, disposition, adoption)
        item = {
            "kind": "research",
            "id": outcome_id,
            "outcome_id": outcome_id,
            "research_id": str(row.get("research_id") or ""),
            "contract": str(row.get("contract") or ""),
            "disposition": disposition,
            "consumer": str(row.get("consumer") or ""),
            "hypothesis": str(row.get("hypothesis") or "")[:2000],
            "reason": str(row.get("reason") or "")[:1000],
            "observed_at": str(row.get("observed_at") or ""),
            "experiment": {
                "workflow_id": str(experiment.get("workflow_id") or row.get("proposal_id") or ""),
                "arms": experiment.get("arms") if isinstance(experiment.get("arms"), list) else [],
                "model": str(experiment.get("model") or ""),
                "tasks": experiment.get("tasks"),
                "arm_c_status": str(experiment.get("arm_c_status") or ""),
            },
            "actual_results": summary,
            "limitations": [
                str(value)[:500]
                for value in (row.get("limitations") or [])
                if str(value).strip()
            ][:20],
            "independent_verification": {
                "required": bool(verification.get("required")),
                "status": str(verification.get("status") or "not recorded"),
            },
            "adoption": adoption,
            "opportunity_id": str(row.get("opportunity_id") or ""),
            "proposal_id": str(row.get("proposal_id") or ""),
            "recommended_disposition": _recommended_disposition(disposition, adoption),
            "discovery_state": state,
            "line": row["_line"],
        }
        items.append(item)
        if outcome_id.startswith("discovery-") or outcome_id.startswith("DISC-"):
            discovery = _discovery_item(row, item, actual)
            discoveries.append(discovery)
            discovery_states[discovery["discovery_state"]] = (
                discovery_states.get(discovery["discovery_state"], 0) + 1
            )
    items.sort(key=lambda item: (item["observed_at"], item["id"]), reverse=True)
    discoveries.sort(key=lambda item: (item["observed_at"], item["id"]), reverse=True)
    return {
        "available": True,
        "reason": "ok",
        "contract": RESEARCH_CONTRACT,
        "items": items,
        "discoveries": discoveries,
        "total": len(items),
        "discovery_total": len(discoveries),
        "counts": {
            "outcomes": len(items),
            "discoveries": len(discoveries),
            "dispositions": dict(sorted(dispositions.items())),
            "discovery_states": dict(sorted(discovery_states.items())),
            "with_independent_verification_blocked": sum(
                1
                for item in items
                if item["independent_verification"]["status"] == "blocked"
            ),
        },
        "source": {
            "file": str(settings.rein_research_outcomes),
            "format": "JSONL",
            "line_count": len(items),
            "discovery_line_count": len(discoveries),
        },
        "limitations": [
            "These are actual research outcome rows. Nine of them carry individual discovery ids "
            "(seven `discovery-arxiv:*` and two `DISC-C09-*`); those exact rows are exposed as "
            "discoveries. No discovery is manufactured from an aggregate count.",
            "Negative dispositions (REGRESSION, NO_BENEFIT, NO_CHANGE) are retained exactly; "
            "they are not converted into repair tasks.",
            "The discovery rows carry the assessment status the campaign recorded; existence of a "
            "discovery row is not an independent assessment.",
        ],
    }
