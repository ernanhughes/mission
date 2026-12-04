"""Accurate REIN portfolio coverage and per-repository blocker matrix.

The projection separates five states that are commonly conflated:

- inventoried: the repository has a snapshot portfolio record;
- profiled: the snapshot carries a verdict/detail/depth record;
- observed: a read-only refresh observed the current git HEAD;
- assessed: a deep portfolio assessment exists (at the recorded snapshot
  revision, not necessarily the current revision);
- independently verified: an independent verifier reproduced the assessment.

Only ``assessed`` and ``independently verified`` are evidence of an assessment.
A HEAD observation or a survey record never upgrades those states.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from mission_control.config import RuntimeSettings
from mission_control.rein.refresh import CAMPAIGN_REPOS, snapshot_path

COVERAGE_CONTRACT = "rein-coverage-v1"
DEEP_DEPTH = "deep"
BLOCKERS = (
    "configuration",
    "missing_profile",
    "missing_instrument",
    "activation_restriction",
    "unavailable_repo",
    "unsupported_structure",
    "missing_evidence",
    "implementation_defect",
)
BLOCKER_LABELS = {
    "configuration": "Configuration / scheduling",
    "missing_profile": "Missing profile",
    "missing_instrument": "Missing assessment instrument",
    "activation_restriction": "Activation restriction",
    "unavailable_repo": "Repository unavailable",
    "unsupported_structure": "Unsupported structure",
    "missing_evidence": "Missing evidence",
    "implementation_defect": "Implementation defect",
    "none": "No blocker",
}


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _read_snapshot() -> dict[str, Any] | None:
    try:
        data = json.loads(snapshot_path().read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else None
    except Exception:
        return None


def _artifact_index(settings: RuntimeSettings) -> tuple[dict[str, dict[str, Any]], str | None]:
    """Bounded REIN-OPS-01 survey evidence, if retained.

    The survey counts eval artefacts and claim documents. It is evidence of
    survey coverage, never a deep assessment.
    """
    path = settings.rein_checkout_dir / "evidence-local" / "campaign37.json"
    try:
        rows = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}, str(path)
    if not isinstance(rows, list):
        return {}, str(path)
    out: dict[str, dict[str, Any]] = {}
    for row in rows:
        if isinstance(row, dict) and row.get("repo"):
            out[str(row["repo"])] = row
    return out, str(path)


def _head_matches(left: str, right: str) -> bool:
    if not left or not right:
        return False
    return left.startswith(right) or right.startswith(left)


def _observed_entry(receipt: dict[str, Any] | None, repo: str) -> dict[str, Any] | None:
    if not isinstance(receipt, dict):
        return None
    for item in receipt.get("repos", []) if isinstance(receipt.get("repos"), list) else []:
        if isinstance(item, dict) and item.get("repo") == repo:
            return item
    return None


def classify_repo(
    *,
    repo: str,
    verdict: str,
    depth: str,
    snapshot_head: str,
    exists: bool,
    is_git: bool,
    observed: dict[str, Any] | None,
    survey: dict[str, Any] | None,
) -> dict[str, Any]:
    """Classify one repository from actual filesystem/observation evidence."""
    observed_head = str((observed or {}).get("head") or "")
    observed_status = str((observed or {}).get("status") or "not_observed")
    is_observed = observed_status == "observed" and bool(observed_head)
    revision_changed = bool(
        is_observed and snapshot_head and observed_head and not _head_matches(snapshot_head, observed_head)
    )
    current_head = observed_head or snapshot_head
    assessed = depth == DEEP_DEPTH
    assessed_current = bool(assessed and is_observed and not revision_changed)

    eval_files = int((survey or {}).get("eval_files") or 0) if survey else None
    claim_docs = int((survey or {}).get("claim_docs") or 0) if survey else None

    if not exists:
        observation_blocker = "unavailable_repo"
        observation_detail = "The repository directory is not present in the configured workspace."
    elif not is_git:
        observation_blocker = "unsupported_structure"
        observation_detail = "The directory exists but is not a git repository; HEAD observation is unsupported."
    elif not is_observed:
        observation_blocker = "implementation_defect"
        observation_detail = (
            "No read-only observation exists for this repository. The previous Mission refresh "
            "was hard-coded to the six-repo campaign instead of the snapshot portfolio."
        )
    else:
        observation_blocker = "none"
        observation_detail = "The current git HEAD was observed read-only."

    if not exists:
        blocker = "unavailable_repo"
        blocker_detail = "The repository directory is not present in the configured workspace."
    elif not is_git:
        blocker = "unsupported_structure"
        blocker_detail = "The directory exists but is not a git repository; assessment is unsupported."
    elif repo == "stephanie" and assessed:
        blocker = "activation_restriction"
        blocker_detail = (
            "The deep assessment requires a session re-execution; protected/hosted execution "
            "lanes remain blocked, and the snapshot revision has moved."
        )
    elif assessed and repo == "next":
        blocker = "configuration"
        blocker_detail = (
            "A deep assessment exists at the snapshot revision, but the repository has moved and "
            "the recorded methodological repair is approval_pending; reassessment is not scheduled."
        )
    elif assessed and revision_changed:
        if repo in {"writer", "bookbuilder"}:
            blocker = "missing_evidence"
            blocker_detail = (
                "The deep assessment at the snapshot revision is blocked on retained evidence "
                f"({verdict}), and the current revision has moved."
            )
        else:
            blocker = "configuration"
            blocker_detail = (
                "The deep assessment covers the snapshot revision only; the current HEAD moved "
                "and a reassessment is not scheduled."
            )
    elif assessed:
        blocker = "none"
        blocker_detail = "A deep assessment covers the current observed revision."
    elif (eval_files or 0) > 0 or (claim_docs or 0) > 0:
        blocker = "missing_instrument"
        blocker_detail = (
            "Survey evidence exists, but no qualified deep-assessment instrument/packet has been "
            "run for this repository. Survey presence is not assessment."
        )
    else:
        blocker = "missing_evidence"
        blocker_detail = (
            "No evaluation artefact or claim document is recorded in the bounded survey; there "
            "is no evidence base for a deep assessment yet."
        )

    if blocker not in BLOCKERS and blocker != "none":
        blocker = "missing_evidence"
    if observation_blocker not in BLOCKERS and observation_blocker != "none":
        observation_blocker = "implementation_defect"
    primary_blocker = blocker if blocker != "none" else observation_blocker
    primary_detail = blocker_detail if blocker != "none" else observation_detail

    if assessed:
        level = "assessed"
    elif is_observed:
        level = "observed"
    else:
        level = "profiled"

    return {
        "repo": repo,
        "snapshot_head": snapshot_head,
        "current_head": current_head,
        "verdict": verdict,
        "depth": depth,
        "exists": exists,
        "is_git_repo": is_git,
        "observed": is_observed,
        "observed_status": observed_status,
        "observed_at": str((observed or {}).get("observed_at") or ""),
        "revision_changed": revision_changed,
        "inventoried": True,
        "profiled": bool(verdict or depth),
        "assessed": assessed,
        "assessed_at_current_revision": assessed_current,
        "independently_verified": False,
        "coverage_level": level,
        "primary_blocker": primary_blocker,
        "blocker_label": BLOCKER_LABELS.get(primary_blocker, primary_blocker),
        "blocker_detail": primary_detail,
        "assessment_blocker": blocker,
        "assessment_blocker_detail": blocker_detail,
        "observation_blocker": observation_blocker,
        "observation_blocker_detail": observation_detail,
        "survey": {
            "eval_files": eval_files,
            "claim_docs": claim_docs,
            "recorded": survey is not None,
        },
        "gates": {
            "inventoried": True,
            "profiled": bool(verdict or depth),
            "observed": is_observed,
            "assessed": assessed,
            "assessed_at_current_revision": assessed_current,
            "independently_verified": False,
        },
        "next_gate": (
            "Independent verification is blocked for all current portfolio records."
            if assessed
            else "A qualified deep assessment (not another HEAD observation or survey) is required."
        ),
    }


def coverage_from_receipt(
    snapshot: dict[str, Any],
    receipt: dict[str, Any] | None,
    *,
    survey_index: dict[str, dict[str, Any]] | None = None,
    workspace: Path | None = None,
) -> dict[str, Any]:
    survey_index = survey_index or {}
    workspace = workspace or Path(r"C:\Projects")
    rows: list[dict[str, Any]] = []
    for profile in snapshot.get("portfolio", []) if isinstance(snapshot.get("portfolio"), list) else []:
        if not isinstance(profile, dict) or not profile.get("repo"):
            continue
        repo = str(profile["repo"])
        path = workspace / repo
        rows.append(
            classify_repo(
                repo=repo,
                verdict=str(profile.get("verdict") or ""),
                depth=str(profile.get("depth") or ""),
                snapshot_head=str(profile.get("head") or ""),
                exists=path.is_dir(),
                is_git=(path / ".git").exists(),
                observed=_observed_entry(receipt, repo),
                survey=survey_index.get(repo),
            )
        )

    counts = {
        "repos_total": len(rows),
        "inventoried": sum(1 for row in rows if row["inventoried"]),
        "profiled": sum(1 for row in rows if row["profiled"]),
        "observed": sum(1 for row in rows if row["observed"]),
        "assessed": sum(1 for row in rows if row["assessed"]),
        "assessed_at_current_revision": sum(1 for row in rows if row["assessed_at_current_revision"]),
        "independently_verified": sum(1 for row in rows if row["independently_verified"]),
        "survey_only": sum(1 for row in rows if not row["assessed"]),
        "stale_assessment": sum(
            1 for row in rows if row["assessed"] and row["revision_changed"]
        ),
        "observation_blocker_implementation_defect": sum(
            1 for row in rows if row["observed"] is False and row["exists"] and row["is_git_repo"]
        ),
    }
    counts["coverage_pct"] = {
        "inventoried": round(100.0 * counts["inventoried"] / max(1, counts["repos_total"]), 2),
        "profiled": round(100.0 * counts["profiled"] / max(1, counts["repos_total"]), 2),
        "observed": round(100.0 * counts["observed"] / max(1, counts["repos_total"]), 2),
        "assessed": round(100.0 * counts["assessed"] / max(1, counts["repos_total"]), 2),
        "assessed_at_current_revision": round(
            100.0 * counts["assessed_at_current_revision"] / max(1, counts["repos_total"]), 2
        ),
        "independently_verified": round(
            100.0 * counts["independently_verified"] / max(1, counts["repos_total"]), 2
        ),
    }
    blocker_counts = {key: 0 for key in (*BLOCKERS, "none")}
    assessment_blocker_counts = {key: 0 for key in (*BLOCKERS, "none")}
    observation_blocker_counts = {key: 0 for key in (*BLOCKERS, "none")}
    for row in rows:
        blocker_counts[row["primary_blocker"]] = blocker_counts.get(row["primary_blocker"], 0) + 1
        assessment_blocker_counts[row["assessment_blocker"]] = (
            assessment_blocker_counts.get(row["assessment_blocker"], 0) + 1
        )
        observation_blocker_counts[row["observation_blocker"]] = (
            observation_blocker_counts.get(row["observation_blocker"], 0) + 1
        )
    return {
        "receipt_observed_at": str((receipt or {}).get("observed_at") or ""),
        "receipt_digest": str((receipt or {}).get("digest") or ""),
        "receipt_campaign": str(((receipt or {}).get("coverage") or {}).get("campaign") or ""),
        "counts": counts,
        "blockers": blocker_counts,
        "assessment_blockers": assessment_blocker_counts,
        "observation_blockers": observation_blocker_counts,
        "rows": rows,
    }


def build_coverage(settings: RuntimeSettings) -> dict[str, Any]:
    from mission_control.rein.refresh import load_status

    snapshot = _read_snapshot()
    if snapshot is None:
        return {
            "available": False,
            "reason": "REIN assessment snapshot unavailable",
            "contract": COVERAGE_CONTRACT,
            "rows": [],
            "counts": {},
        }
    survey, survey_path = _artifact_index(settings)
    status = load_status(settings)
    latest = status.get("latest_success") if isinstance(status.get("latest_success"), dict) else None
    previous = status.get("previous") if isinstance(status.get("previous"), dict) else None
    before = coverage_from_receipt(
        snapshot,
        previous,
        survey_index=survey,
        workspace=settings.rein_workspace_dir.resolve(),
    )
    after = coverage_from_receipt(
        snapshot,
        latest,
        survey_index=survey,
        workspace=settings.rein_workspace_dir.resolve(),
    )
    campaign_repos = list(CAMPAIGN_REPOS)
    limitations = [
        "Observed means a read-only git HEAD was read. It is not an assessment.",
        "Assessed means a deep portfolio record exists at the snapshot revision. All six deep "
        "assessments have moved from their snapshot revisions, so assessed_at_current_revision is 0.",
        "Independent verification is not recorded for any portfolio repository; zero is not a claim "
        "that every record is false, only that no independent reproduction exists.",
        "The 37 survey repositories have inventory/profile records from REIN-OPS-01; survey artefacts "
        "are not treated as deep assessment.",
    ]
    return {
        "available": True,
        "reason": "ok",
        "contract": COVERAGE_CONTRACT,
        "generated_at": _now(),
        "source": {
            "assessment_snapshot": {
                "file": str(snapshot_path()),
                "digest": snapshot.get("digest"),
                "observed_at": snapshot.get("observed_at"),
                "counts": snapshot.get("counts", {}),
            },
            "survey_evidence": {"file": survey_path, "records": len(survey)},
            "latest_refresh": str(latest.get("observed_at") if latest else ""),
            "previous_refresh": str(previous.get("observed_at") if previous else ""),
            "workspace": str(settings.rein_workspace_dir.resolve()),
            "legacy_campaign_repos": campaign_repos,
        },
        "before": {
            "counts": before["counts"],
            "blockers": before["blockers"],
            "assessment_blockers": before["assessment_blockers"],
            "observation_blockers": before["observation_blockers"],
            "receipt_observed_at": before["receipt_observed_at"],
            "receipt_campaign": before["receipt_campaign"],
        },
        "after": {
            "counts": after["counts"],
            "blockers": after["blockers"],
            "assessment_blockers": after["assessment_blockers"],
            "observation_blockers": after["observation_blockers"],
            "receipt_observed_at": after["receipt_observed_at"],
            "receipt_campaign": after["receipt_campaign"],
        },
        "counts": after["counts"],
        "blockers": after["blockers"],
        "assessment_blockers": after["assessment_blockers"],
        "observation_blockers": after["observation_blockers"],
        "rows": after["rows"],
        "matrix": [
            {
                key: row[key]
                for key in (
                    "repo",
                    "current_head",
                    "snapshot_head",
                    "verdict",
                    "depth",
                    "coverage_level",
                    "primary_blocker",
                    "blocker_label",
                    "blocker_detail",
                    "assessment_blocker",
                    "assessment_blocker_detail",
                    "observation_blocker",
                    "observation_blocker_detail",
                    "observed",
                    "revision_changed",
                    "assessed",
                    "assessed_at_current_revision",
                    "independently_verified",
                    "survey",
                    "gates",
                )
            }
            for row in after["rows"]
        ],
        "limitations": limitations,
    }


def validate_coverage(payload: dict[str, Any]) -> list[str]:
    """Focused contract validation used by tests and the API."""
    errors: list[str] = []
    if payload.get("contract") != COVERAGE_CONTRACT:
        errors.append("coverage contract mismatch")
    counts = payload.get("counts") if isinstance(payload.get("counts"), dict) else {}
    rows = payload.get("rows") if isinstance(payload.get("rows"), list) else []
    if counts.get("repos_total") != len(rows):
        errors.append("repos_total does not match rows")
    if counts.get("assessed_at_current_revision", 0) > counts.get("assessed", 0):
        errors.append("assessed_at_current_revision exceeds assessed")
    if counts.get("independently_verified", 0) > counts.get("assessed", 0):
        errors.append("independently_verified exceeds assessed")
    return errors
