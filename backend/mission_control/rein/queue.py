"""Deterministic daily action queue over current REIN findings.

Historical/completed findings are excluded from the default queue: closed
attention, confirmed-clean/inventoried repositories, resolved opportunities,
and NO_CHANGE research outcomes. Negative results (regression, no-benefit,
unresolved) are retained with an explicit negative flag and are never mapped
to a repair category. A queue item is a finding, not an approval or command.
"""
from __future__ import annotations

from typing import Any

QUEUE_CONTRACT = "rein-daily-action-queue-v1"

HISTORICAL_ATTENTION_STATES = {
    "7_admitted",
    "8_and_9_admitted",
    "8_and_9_admitted_repeatable",
    "applicable_contract_verified",
    "append_only_records",
    "confirmed_clean",
    "corrected",
    "corrected_retained",
    "fixed",
    "fixed_and_requalified",
    "implemented",
    "implemented_qualified",
    "published_read_only",
    "qualified",
    "qualified_opt_in",
    "reconciled",
    "repaired_verified_adversarially",
    "reproduced_and_improved",
    "resolved",
    "resolved_oracle_qualified",
    "retained",
    "structurally_validated",
    "test_qualified_real_candidate",
    "qualified_oracle_confirmed",
}

ATTENTION_PRIORITY = {
    "blocked": 16,
    "approval_pending": 15,
    "test_qualified_pending_production_approval": 14,
    "pending_capability_approval": 14,
    "regression": 12,
    "experiment_completed_regression": 11,
    "no_benefit_ceiling": 9,
    "benefit_marginal_ceiling": 8,
    "candidate_generator_only": 6,
    "hypothesis_retained": 5,
    "qualified_awaiting_independent_review": 7,
    "manual_target_required": 6,
    "partial": 5,
    "test_only_runtime_qualified": 4,
}

BUCKET_PRIORITY = {
    "blocker_resolution": 70,
    "approval_requirement": 65,
    "corrective": 60,
    "verification": 55,
    "coverage_gap": 52,
    "unresolved_investigation": 50,
    "integration_opportunity": 40,
    "research_opportunity": 30,
}

BUCKET_LABELS = {
    "corrective": "Corrective",
    "verification": "Verification",
    "unresolved_investigation": "Unresolved investigation",
    "blocker_resolution": "Blocker resolution",
    "integration_opportunity": "Integration opportunity",
    "research_opportunity": "Research opportunity",
    "approval_requirement": "Approval requirement",
    "coverage_gap": "Coverage gap",
}

CLOSURE = {
    "corrective": "The recorded defect is corrected and regression evidence is attached; the finding is not closed by a plan alone.",
    "verification": "The recorded claim is independently reproduced with commands, revision, and raw evidence, or remains explicitly unverified.",
    "unresolved_investigation": "The evidence gap is narrowed enough to choose repair, verification, approval, or closure; no completion is inferred.",
    "blocker_resolution": "The named blocker is removed by an authorised owner or remains explicitly open with its owner/reason recorded.",
    "integration_opportunity": "A bounded integration is demonstrated in the target environment, or the opportunity is explicitly rejected with evidence.",
    "research_opportunity": "A bounded experiment or assessment records a positive, negative, or inconclusive result; negative results are retained.",
    "approval_requirement": "An explicit human approval decision with authority, conditions, and time is recorded, or the request is rejected.",
    "coverage_gap": "The named repository gate is closed with actual evidence at the current revision, or the blocker remains explicit and no coverage is claimed.",
}

PERMISSIONS = {
    "corrective": ["Human review before any repository change", "No write during pending retention"],
    "verification": ["Read-only reproduction first", "Human review of the evidence before closure"],
    "unresolved_investigation": ["Read-only investigation", "Human decision on the next state"],
    "blocker_resolution": ["Blocker owner decision", "No automatic approval or execution"],
    "integration_opportunity": ["Human decision on target and scope", "Separate approval before any execution"],
    "research_opportunity": ["Bounded, separately authorised experiment", "No paid inference without approval"],
    "approval_requirement": ["Named human approval authority", "No inferred approval from qualification"],
    "coverage_gap": ["Read-only assessment first", "Do not mark a repository assessed from inventory or HEAD only"],
}


def _historical_attention(state: str) -> bool:
    return state in HISTORICAL_ATTENTION_STATES


def _attention_bucket(state: str) -> tuple[str, str, bool]:
    value = state.lower()
    negative = "regression" in value or "ceiling" in value
    if "blocked" in value:
        return "blocker_resolution", "REVIEW", negative
    if "approval" in value or "pending_capability" in value:
        return "approval_requirement", "REQUEST_APPROVAL", negative
    if "regression" in value or "ceiling" in value:
        return "unresolved_investigation", "REASSESS", True
    if "candidate" in value or "hypothesis" in value or "experiment" in value:
        return "research_opportunity", "EXPERIMENT", negative
    if "qualified" in value or "test_only" in value or "partial" in value:
        return "verification", "VERIFY", negative
    if "manual" in value or "unresolved" in value or "gap" in value:
        return "unresolved_investigation", "INVESTIGATE", negative
    return "unresolved_investigation", "REVIEW", negative


def _portfolio_bucket(verdict: str) -> tuple[str, str, bool]:
    value = verdict.lower()
    negative = "unresolved" in value or "gap" in value or "blocked" in value
    if "defect" in value:
        return "corrective", "REPAIR", negative
    if "blocked" in value:
        return "blocker_resolution", "REVIEW", True
    if "unresolved" in value or "gap" in value:
        return "unresolved_investigation", "INVESTIGATE", True
    if "caveat" in value or "remediated" in value:
        return "verification", "VERIFY", negative
    return "unresolved_investigation", "INVESTIGATE", negative


def _opportunity_bucket(category: str, status: str) -> tuple[str, str, bool]:
    value = category.lower()
    if status.lower() in {"resolved", "rejected", "invalidated"}:
        return "corrective", "NO_ACTION", False
    if value in {"missing-integration", "underutilized-candidate", "duplicate-overlap"}:
        return "integration_opportunity", "INTEGRATE", False
    if value in {"composition"}:
        return "research_opportunity", "EXPERIMENT", False
    if value in {"evaluation-gap"}:
        return "verification", "VERIFY", False
    if value in {"broken-incomplete", "docs-drift", "undocumented"}:
        return "corrective", "IMPROVE", False
    return "integration_opportunity", "INTEGRATE", False


def _research_bucket(disposition: str) -> tuple[str, str, bool]:
    value = disposition.upper()
    if value in {"REGRESSION", "NO_BENEFIT"}:
        return "research_opportunity", "REASSESS", True
    if value in {"BENEFIT_DEMONSTRATED_IN_PILOT"}:
        return "verification", "VERIFY", False
    if value in {"PENDING_ASSESSMENT", "INVESTIGATE_AS_EXPERIMENT", "EXPERIMENT_OPPORTUNITY"}:
        return "research_opportunity", "EXPERIMENT", False
    return "research_opportunity", "INVESTIGATE", False


def _priority(bucket: str, bonus: int, source_order: int, identifier: str) -> tuple[int, str]:
    del source_order
    return (BUCKET_PRIORITY[bucket] + bonus, identifier)


def _item(
    *,
    source_kind: str,
    source_id: str,
    source_state: str,
    repository: str,
    revision: str,
    category: str,
    bucket: str,
    priority: int,
    title: str,
    summary: str,
    why: str,
    eligibility: str,
    evidence: list[str],
    blockers: list[str],
    negative_result: bool,
    stale: bool,
    stale_reason: str,
    pending: dict[str, Any] | None,
    snapshot: dict[str, Any],
    coverage_blocker: str = "",
    defect: bool = False,
    workflow: dict[str, Any] | None = None,
    workflow_blocked: bool = False,
    discovery_state: str = "",
    recommended_disposition: str = "",
) -> dict[str, Any]:
    return {
        "id": f"{source_kind}:{source_id}",
        "source_kind": source_kind,
        "source_finding_id": source_id,
        "source_state": source_state,
        "repository": repository,
        "revision": revision,
        "action_category": category,
        "bucket": bucket,
        "bucket_label": BUCKET_LABELS[bucket],
        "priority": priority,
        "title": title[:300],
        "summary": summary[:1200],
        "why": why[:1000],
        "eligibility": eligibility[:1000],
        "evidence": evidence[:20],
        "blockers": blockers[:20],
        "closure": CLOSURE[bucket],
        "required_permissions": PERMISSIONS[bucket],
        "expected_outcome": CLOSURE[bucket],
        "negative_result": negative_result,
        "stale": stale,
        "stale_reason": stale_reason,
        "pending_action_id": pending["id"] if pending else None,
        "pending_status": pending["status"] if pending else None,
        "pending_stale": bool(pending.get("stale")) if pending else False,
        "coverage_blocker": coverage_blocker[:80],
        "defect": defect,
        "workflow": workflow or None,
        "workflow_blocked": workflow_blocked,
        "discovery_state": discovery_state,
        "recommended_disposition": recommended_disposition,
        "source_snapshot_digest": str(snapshot.get("digest") or ""),
        "source_observed_at": str(snapshot.get("observed_at") or ""),
        "source": str(snapshot.get("source") or ""),
    }


def build_queue(
    *,
    snapshot: dict[str, Any],
    catalogue: dict[str, Any],
    research: dict[str, Any],
    pending_actions: list[dict[str, Any]],
    refresh: dict[str, Any] | None,
    coverage: dict[str, Any] | None = None,
    consumer_evidence: dict[str, Any] | None = None,
) -> dict[str, Any]:
    pending_map: dict[tuple[str, str], dict[str, Any]] = {}
    for action in pending_actions:
        if action.get("status") in {"pending", "deferred"}:
            pending_map[(str(action.get("source_kind")), str(action.get("source_finding_id")))] = action
    refresh_repos = {
        str(item.get("repo")): str(item.get("head") or "")
        for item in (refresh or {}).get("repos", [])
        if isinstance(item, dict)
    }
    workflow_index = {
        str(item.get("id")): item
        for item in snapshot.get("workflows", [])
        if isinstance(item, dict) and item.get("id")
    }
    coverage_rows = {
        str(row.get("repo")): row
        for row in (coverage or {}).get("rows", [])
        if isinstance(row, dict) and row.get("repo")
    }
    catalogue_by_source = {
        (str(item.get("kind")), str(item.get("source_finding_id") or item.get("id"))): item
        for item in catalogue.get("items", [])
        if isinstance(item, dict)
    }

    items: list[dict[str, Any]] = []
    excluded = {"attention_historical": 0, "portfolio_completed": 0, "opportunity_closed": 0, "research_no_change": 0}

    for attention in snapshot.get("attention", []) if isinstance(snapshot.get("attention"), list) else []:
        if not isinstance(attention, dict):
            continue
        state = str(attention.get("state") or "")
        if _historical_attention(state):
            excluded["attention_historical"] += 1
            continue
        bucket, category, negative = _attention_bucket(state)
        identifier = str(attention.get("id") or "")
        pending = pending_map.get(("attention", identifier))
        workflow = workflow_index.get(identifier)
        workflow_blocked = bool(
            workflow
            and str(workflow.get("status") or "").lower()
            in {"blocked", "approval_pending", "pending_capability_approval", "regression", "partial"}
        )
        blockers = []
        if bucket == "blocker_resolution":
            blockers.append(str(attention.get("note") or ""))
        if workflow and workflow.get("blocker"):
            blockers.append(f"Workflow {identifier}: {workflow.get('blocker')}")
        items.append(
            _item(
                source_kind="attention",
                source_id=identifier,
                source_state=state,
                repository="",
                revision="",
                category=category,
                bucket=bucket,
                priority=_priority(bucket, ATTENTION_PRIORITY.get(state, 3), 0, identifier)[0],
                title=identifier.replace("-", " ").replace("_", " ").title(),
                summary=str(attention.get("note") or ""),
                why=(
                    f"The attention state '{state}' is open. It matters because the recorded "
                    "evidence is incomplete, blocked, negative, or awaiting a decision."
                ),
                eligibility="Current open attention finding; eligible for a pending engineering action.",
                evidence=[str(attention.get("note") or "No note recorded."),
                          f"Snapshot digest {snapshot.get('digest')} observed {snapshot.get('observed_at')}.",
                          *([f"Workflow blocker: {workflow.get('blocker')}"] if workflow and workflow.get("blocker") else [])],
                blockers=blockers,
                negative_result=negative,
                stale=False,
                stale_reason="",
                pending=pending,
                snapshot=snapshot,
                workflow=workflow,
                workflow_blocked=workflow_blocked,
            )
        )

    for profile in snapshot.get("portfolio", []) if isinstance(snapshot.get("portfolio"), list) else []:
        if not isinstance(profile, dict):
            continue
        verdict = str(profile.get("verdict") or "")
        if verdict in {"inventoried", "confirmed_clean"}:
            excluded["portfolio_completed"] += 1
            coverage_row = coverage_rows.get(str(profile.get("repo") or ""))
            if (
                coverage_row
                and not coverage_row.get("assessed_at_current_revision")
                and coverage_row.get("primary_blocker") not in {"", "none", None}
            ):
                repository = str(profile.get("repo") or "")
                pending = pending_map.get(("portfolio", repository))
                blocker = str(coverage_row.get("primary_blocker") or "")
                observed_head = str(coverage_row.get("current_head") or "")
                items.append(
                    _item(
                        source_kind="portfolio",
                        source_id=repository,
                        source_state=verdict,
                        repository=repository,
                        revision=observed_head or str(profile.get("head") or ""),
                        category="REASSESS",
                        bucket="coverage_gap",
                        priority=_priority("coverage_gap", 6 if coverage_row.get("observed") else 3, 1, repository)[0],
                        title=f"{repository} - coverage: {coverage_row.get('blocker_label')}",
                        summary=str(coverage_row.get("blocker_detail") or ""),
                        why=(
                            "The portfolio record is inventoried/profiled but not assessed at the "
                            "current revision. Inventory, survey and HEAD observation are not assessment."
                        ),
                        eligibility=(
                            "Current repository record with a recorded coverage blocker. A pending "
                            "action can request the missing assessment; it cannot claim the assessment happened."
                        ),
                        evidence=[
                            str(coverage_row.get("blocker_detail") or ""),
                            f"Coverage level: {coverage_row.get('coverage_level')}; verdict: {verdict}; "
                            f"depth: {profile.get('depth') or 'not recorded'}.",
                            f"Snapshot {snapshot.get('digest')} observed {snapshot.get('observed_at')}; "
                            f"current observed revision {observed_head or 'not observed'}.",
                        ],
                        blockers=[str(coverage_row.get("blocker_detail") or "")],
                        negative_result=False,
                        stale=bool(coverage_row.get("revision_changed")),
                        stale_reason=(
                            f"Repository revision changed ({profile.get('head')} -> {observed_head})."
                            if coverage_row.get("revision_changed") else ""
                        ),
                        pending=pending,
                        snapshot=snapshot,
                        coverage_blocker=blocker,
                    )
                )
            continue
        bucket, category, negative = _portfolio_bucket(verdict)
        repository = str(profile.get("repo") or "")
        revision = str(profile.get("head") or "")
        pending = pending_map.get(("portfolio", repository))
        current_revision = refresh_repos.get(repository, "")
        stale = bool(current_revision and revision and not (
            revision.startswith(current_revision) or current_revision.startswith(revision)
        ))
        stale_reason = (
            f"Repository revision changed ({revision} -> {current_revision}) since the assessment."
            if stale else ""
        )
        coverage_row = coverage_rows.get(repository, {})
        coverage_blocker = str(coverage_row.get("primary_blocker") or "")
        blockers = []
        if bucket in {"blocker_resolution", "corrective"}:
            blockers.append(str(profile.get("detail") or ""))
        if stale_reason:
            blockers.append(stale_reason)
        items.append(
            _item(
                source_kind="portfolio",
                source_id=repository,
                source_state=verdict,
                repository=repository,
                revision=revision,
                category=category,
                bucket=bucket,
                priority=_priority(bucket, 15 if "defect" in verdict else 8, 1, repository)[0],
                title=f"{repository} — {verdict.replace('_', ' ')}",
                summary=str(profile.get("detail") or ""),
                why=(
                    f"The portfolio verdict '{verdict}' is not a clean or inventoried record. "
                    "It matters because it is a recorded assessment outcome that still needs a "
                    "bounded next decision."
                ),
                eligibility="Current non-inventoried, non-clean portfolio finding; eligible for a pending action.",
                evidence=[str(profile.get("detail") or "No detail recorded."),
                          f"Revision {revision or 'not recorded'} · depth {profile.get('depth') or 'not recorded'}.",
                          f"Coverage blocker: {coverage_blocker or 'not recorded'}."],
                blockers=blockers,
                negative_result=negative,
                stale=stale,
                stale_reason=stale_reason,
                pending=pending,
                snapshot=snapshot,
                coverage_blocker=coverage_blocker,
                defect="defect" in verdict.lower(),
            )
        )

    for record in catalogue.get("items", []) if isinstance(catalogue.get("items"), list) else []:
        if not isinstance(record, dict) or record.get("kind") != "opportunity":
            continue
        status = str(record.get("status") or "proposed")
        if status.lower() in {"resolved", "rejected", "invalidated"}:
            excluded["opportunity_closed"] += 1
            continue
        bucket, category, negative = _opportunity_bucket(str(record.get("category") or ""), status)
        identifier = str(record.get("id") or "")
        pending = pending_map.get(("opportunity", identifier))
        confidence_bonus = {"high": 4, "medium": 2, "low": 1}.get(str(record.get("confidence") or ""), 0)
        items.append(
            _item(
                source_kind="opportunity",
                source_id=identifier,
                source_state=status,
                repository=str(record.get("repository") or ""),
                revision=str(record.get("revision") or ""),
                category=category,
                bucket=bucket,
                priority=_priority(bucket, confidence_bonus, 2, identifier)[0],
                title=str(record.get("title") or identifier),
                summary=str(record.get("integration_gap") or record.get("description") or ""),
                why=(
                    f"The Inspect {record.get('category')} opportunity is {status}. It matters "
                    "because the recorded capability/usage gap can be bounded before any work is proposed."
                ),
                eligibility="Current opportunity record from the actual Inspect output; no row is derived from an aggregate.",
                evidence=[
                    str(record.get("integration_gap") or "No gap text recorded."),
                    f"Source revision {record.get('revision') or 'not recorded'}.",
                ],
                blockers=[
                    str(value) for value in record.get("blockers", []) if str(value).strip()
                ],
                negative_result=negative,
                stale=bool(record.get("stale")),
                stale_reason=str(record.get("stale_reason") or ""),
                pending=pending,
                snapshot=snapshot,
            )
        )

    for opportunity in (
        (consumer_evidence or {}).get("integration_opportunities", [])
        if isinstance((consumer_evidence or {}).get("integration_opportunities"), list)
        else []
    ):
        if not isinstance(opportunity, dict):
            continue
        owner = str(opportunity.get("owner_repository") or "")
        cap_id = str(opportunity.get("capability_id") or "")
        source_id = f"{owner}:{cap_id}"
        capability = catalogue_by_source.get(("capability", source_id))
        if capability is None:
            continue
        status = str(capability.get("status") or "unknown")
        identifier = str(opportunity.get("id") or source_id)
        pending = pending_map.get(("capability", source_id))
        confidence_bonus = {"high": 4, "medium": 2, "low": 1}.get(
            str(opportunity.get("confidence") or ""), 0
        )
        evidence = [
            f"{item.get('path')}: {item.get('detail')}"
            for item in (opportunity.get("evidence") or [])
            if isinstance(item, dict)
        ]
        items.append(
            _item(
                source_kind="capability",
                source_id=source_id,
                source_state=status,
                repository=owner,
                revision=str(capability.get("revision") or ""),
                category="INTEGRATE",
                bucket="integration_opportunity",
                priority=_priority("integration_opportunity", 8 + confidence_bonus, 2, identifier)[0],
                title=str(opportunity.get("title") or identifier),
                summary=str(opportunity.get("gap") or ""),
                why=(
                    "The capability consumer map records no observed cross-repository consumer for "
                    f"{owner}:{cap_id}, and an evidence-backed potential consumer ({opportunity.get('potential_consumer')}) exists."
                ),
                eligibility=(
                    "Evidence-backed integration opportunity from the actual Inspect consumer map; "
                    "no producer or consumer change has been made."
                ),
                evidence=evidence,
                blockers=[
                    str(value)
                    for value in (opportunity.get("limitations") or [])
                    if str(value).strip()
                ],
                negative_result=False,
                stale=bool(capability.get("stale")),
                stale_reason=str(capability.get("stale_reason") or ""),
                pending=pending,
                snapshot=snapshot,
            )
        )

    for record in research.get("items", []) if isinstance(research.get("items"), list) else []:
        if not isinstance(record, dict):
            continue
        disposition = str(record.get("disposition") or "UNKNOWN")
        if disposition == "NO_CHANGE":
            excluded["research_no_change"] += 1
            continue
        bucket, category, negative = _research_bucket(disposition)
        identifier = str(record.get("outcome_id") or record.get("id") or "")
        pending = pending_map.get(("research", identifier))
        items.append(
            _item(
                source_kind="research",
                source_id=identifier,
                source_state=disposition,
                repository="",
                revision=str(record.get("research_id") or ""),
                category=category,
                bucket=bucket,
                priority=_priority(bucket, 6 if negative else 3, 3, identifier)[0],
                title=str(record.get("hypothesis") or identifier)[:300],
                summary=str(record.get("reason") or record.get("disposition") or ""),
                why=(
                    f"The research outcome disposition is {disposition}. It matters because "
                    "the recorded result needs an explicit verification or next-experiment decision, "
                    "and negative results must be retained rather than repaired."
                ),
                eligibility="Actual research outcome record; eligible for a bounded decision, not a repair.",
                evidence=[
                    *[str(value) for value in record.get("limitations", [])][:5],
                    f"Independent verification: {record.get('independent_verification', {}).get('status') or 'not recorded'}.",
                    f"Recommended disposition: {record.get('recommended_disposition') or 'not recorded'}.",
                ],
                blockers=[
                    f"Independent verification: {record.get('independent_verification', {}).get('status') or 'not recorded'}."
                ] if record.get("independent_verification", {}).get("status") == "blocked" else [],
                negative_result=negative,
                stale=False,
                stale_reason="",
                pending=pending,
                snapshot=snapshot,
                discovery_state=str(record.get("discovery_state") or ""),
                recommended_disposition=str(record.get("recommended_disposition") or ""),
            )
        )

    items.sort(key=lambda item: (-item["priority"], item["source_kind"], item["source_finding_id"]))
    for index, item in enumerate(items, start=1):
        item["rank"] = index
    bucket_counts: dict[str, int] = {key: 0 for key in BUCKET_LABELS}
    for item in items:
        bucket_counts[item["bucket"]] += 1
    return {
        "available": True,
        "reason": "ok",
        "contract": QUEUE_CONTRACT,
        "items": items,
        "total": len(items),
        "counts": {
            "total": len(items),
            "buckets": bucket_counts,
            "with_pending_action": sum(1 for item in items if item["pending_action_id"]),
            "stale": sum(1 for item in items if item["stale"]),
            "negative_results": sum(1 for item in items if item["negative_result"]),
            "confirmed_defects": sum(1 for item in items if item.get("defect")),
            "coverage_gaps": sum(1 for item in items if item["bucket"] == "coverage_gap"),
            "blocked_workflows": sum(1 for item in items if item.get("workflow_blocked")),
            "capability_integration_items": sum(
                1 for item in items if item["source_kind"] == "capability"
            ),
            "unresolved_research": sum(
                1 for item in items if item["source_kind"] == "research"
            ),
            "excluded_historical": excluded,
        },
        "source": {
            "snapshot_digest": str(snapshot.get("digest") or ""),
            "snapshot_observed_at": str(snapshot.get("observed_at") or ""),
            "catalogue_contract": catalogue.get("contract"),
            "research_contract": research.get("contract"),
            "coverage_contract": (coverage or {}).get("contract"),
            "consumer_map_contract": (consumer_evidence or {}).get("contract"),
            "coverage_counts": (coverage or {}).get("counts", {}),
            "consumer_map_counts": (consumer_evidence or {}).get("counts", {}),
        },
        "rules": [
            "Historical attention, confirmed-clean/inventoried repositories without a current coverage "
            "gap, closed opportunities, and NO_CHANGE research outcomes are excluded by default.",
            "Inventoried/profiled repositories with a recorded coverage blocker are included as coverage "
            "gaps; inventory, survey and HEAD observation are never treated as assessment.",
            "Negative results remain visible with negative_result=true and are never categorised as repair.",
            "Stale findings remain visible with stale=true and are not made executable by new evidence.",
            "Pending actions are not generated by the queue; the queue only links existing pending records.",
        ],
    }
