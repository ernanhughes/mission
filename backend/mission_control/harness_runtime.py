"""Production adapters for the approved HARNESS-02B coordinator path."""
from __future__ import annotations

import hashlib
import json
import uuid
from typing import Any
from urllib.parse import quote

import httpx

from mission_control.api.harness import _worker_base
from mission_control.harness_book_purpose import CANDIDATE_BINDINGS
from mission_control.harness_cultivation import (
    DATA_POLICY,
    RESULT_RETENTION_MAX_BYTES,
    RESULT_RETENTION_POLICY,
    RESULT_RETENTION_TTL_SECONDS,
    TIMEOUT_MS,
    _worker_cost_evidence_digest,
    _worker_cost_settlement,
    cultivation_envelope_scope,
    resolve_active_cultivation_envelope,
    run_cultivation_lifecycle,
)


def _writer_report_matches(response: httpx.Response, binding: dict[str, Any]) -> bool:
    """Verify Writer's current Editing evidence through its read API.

    Writer's Editing chapter endpoint returns report metadata plus the selected
    chapter and findings, not the full report artifact. The artifact digest is
    verified during evidence recovery; this runtime gate binds the live result
    to that report identity, fingerprint, chapter source and approved finding.
    """
    if response.status_code != 200:
        return False
    try:
        envelope = response.json()
    except ValueError:
        return False
    if not isinstance(envelope, dict):
        return False
    report = envelope.get("report")
    chapter = envelope.get("chapter_detail")
    findings = envelope.get("findings")
    if (
        not isinstance(report, dict)
        or not isinstance(chapter, dict)
        or not isinstance(findings, list)
    ):
        return False
    finding_matches = any(
        isinstance(item, dict)
        and item.get("finding_id") == binding.get("finding_id")
        and isinstance(item.get("locator"), dict)
        and item["locator"].get("line_start") == binding.get("start_line")
        and item["locator"].get("line_end") == binding.get("end_line")
        for item in findings
    )
    return (
        envelope.get("ok") is True
        and envelope.get("state") == "current"
        and envelope.get("stale") is False
        and report.get("report_id") == binding.get("report_id")
        and report.get("canonical_fingerprint") == binding.get("report_fingerprint")
        and report.get("chapter_count") == 30
        and report.get("partial") is False
        and not report.get("errors")
        and chapter.get("chapter_id") == binding.get("chapter_id")
        and chapter.get("source_fingerprint") == binding.get("source_sha256")
        and finding_matches
    )


def build_harness_cultivation_runtime(app):
    """Compose Mission-owned authorization and loopback application ports.

    Every gate is checked before invoking the coordinator. The route probe
    record is intentionally independent from the editorial-call reservations.
    """
    def run(**kwargs: Any) -> dict[str, Any]:
        envelope_service = kwargs["envelope_service"]
        settings = getattr(app.state, "settings", None)
        blockers: list[str] = []

        qualification_getter = getattr(
            envelope_service, "get_harness_cultivation_route_qualification", None)
        qualification = qualification_getter() if callable(qualification_getter) else None
        if (not isinstance(qualification, dict)
                or qualification.get("status") != "qualified"
                or qualification.get("routes") != {
                    "default_deepseek_go": "passed", "default_luna_go": "passed"}):
            blockers.append("both_passage_free_route_probes_not_qualified")

        writer_url = str(getattr(settings, "writer_base_url", "http://127.0.0.1:8010")).rstrip("/")
        binding = CANDIDATE_BINDINGS[kwargs["candidate_id"]]
        try:
            with httpx.Client(timeout=httpx.Timeout(3.0, connect=1.0), trust_env=False) as client:
                report_response = client.get(
                    f"{writer_url}/api/editing/chapter",
                    params={"project_id": "harness",
                            "chapter": binding["writer_chapter_path"]})
            if not _writer_report_matches(report_response, binding):
                blockers.append("approved_writer_report_unavailable")
        except httpx.HTTPError:
            blockers.append("writer_report_service_unavailable")

        workbench_url = str(getattr(settings, "workbench_url", "")).rstrip("/")
        try:
            with httpx.Client(timeout=httpx.Timeout(3.0, connect=1.0), trust_env=False) as client:
                config_response = client.get(f"{workbench_url}/api/chapter-improve/config")
            config = config_response.json() if config_response.status_code == 200 else {}
            if not isinstance(config, dict) or config.get("enabled") is not True:
                blockers.append("workbench_author_pairing_or_chapter_improvement_disabled")
        except (httpx.HTTPError, ValueError):
            blockers.append("workbench_configuration_unavailable")

        result_getter = getattr(app.state, "harness_worker_result_getter", None)
        if not callable(result_getter):
            blockers.append("worker_result_recovery_unavailable")

        if blockers:
            return {"schema_version": "mission.harness-cultivation-lifecycle.v1",
                    "status": "blocked_operational_preflight",
                    "stage": "operational_preflight", "dispatch_attempts": 0,
                    "evaluation_dispatch_attempts": 0, "retry_permitted": False,
                    "dispatch_started": False, "blockers": blockers}

        base = _worker_base(type("Request", (), {"app": app})())
        writer_base = writer_url
        workbench_base = workbench_url

        def post_json(url: str, body: dict[str, Any], *, timeout: float = 95.0,
                      headers: dict[str, str] | None = None) -> dict[str, Any]:
            with httpx.Client(timeout=httpx.Timeout(timeout, connect=1.0),
                              trust_env=False) as client:
                response = client.post(url, json=body, headers=headers)
            if response.status_code != 200:
                raise RuntimeError(f"application returned HTTP {response.status_code}")
            value = response.json()
            if not isinstance(value, dict):
                raise RuntimeError("application returned a non-object response")
            return value

        def worker_dispatch(body: dict[str, Any]) -> dict[str, Any]:
            return post_json(f"{base}/v1/work", body)

        def writer_validate(body: dict[str, Any]) -> dict[str, Any]:
            value = post_json(f"{writer_base}/api/editorial-candidate-validations", body)
            receipt = value.get("receipt")
            if not isinstance(receipt, dict) or not isinstance(receipt.get("receipt_id"), str):
                raise RuntimeError("Writer validation receipt is missing")
            return {"status": "valid", "receipt_id": receipt["receipt_id"], "persisted": True}

        def writer_receipt_get(receipt_id: str) -> dict[str, Any]:
            with httpx.Client(timeout=httpx.Timeout(5.0, connect=1.0), trust_env=False) as client:
                response = client.get(
                    f"{writer_base}/api/editorial-candidate-validations/{quote(receipt_id, safe='')}",
                    params={"project_id": "harness",
                            "chapter": binding["writer_chapter_path"]})
            if response.status_code != 200:
                return {"ok": False}
            value = response.json()
            return {"ok": True, "receipt": value.get("receipt"),
                    "freshness": value.get("freshness")}

        def workbench_admit(body: dict[str, Any]) -> dict[str, Any]:
            return post_json(
                f"{workbench_base}/api/review-studio/service-candidates", body,
                timeout=10.0,
                headers={"X-Review-Studio-Service-Caller": "mission-control"})

        def authorize(**scope: Any) -> dict[str, Any]:
            return envelope_service.authorize_harness_cultivation_operation(**scope)

        return run_cultivation_lifecycle(
            **kwargs,
            execution_authorizer=authorize,
            worker_dispatch=worker_dispatch,
            writer_validate=writer_validate,
            writer_receipt_get=writer_receipt_get,
            workbench_admit=workbench_admit,
            worker_result_get=result_getter,
            evaluator_authorizer=authorize,
            evaluator_dispatch=worker_dispatch,
        )

    def run_probes(*, proposal_id: str, envelope_id: str, episode_id: str,
                   objective_id: str, envelope_service: Any,
                   intent_service: Any) -> dict[str, Any]:
        settings = getattr(app.state, "settings", None)
        getter = getattr(app.state, "harness_worker_result_getter", None)
        if not callable(getter):
            return {"status": "blocked_operational_preflight",
                    "dispatch_attempts": 0,
                    "blockers": ["worker_result_recovery_unavailable"]}
        binding = CANDIDATE_BINDINGS["candidate-17-durable-journal"]
        writer_url = str(getattr(settings, "writer_base_url", "http://127.0.0.1:8010")).rstrip("/")
        try:
            with httpx.Client(timeout=httpx.Timeout(3.0, connect=1.0), trust_env=False) as client:
                report_response = client.get(
                    f"{writer_url}/api/editing/chapter",
                    params={"project_id": "harness",
                            "chapter": binding["writer_chapter_path"]})
            if report_response.status_code != 200:
                return {"status": "blocked_operational_preflight", "dispatch_attempts": 0,
                        "blockers": ["approved_writer_report_unavailable"]}
            if not _writer_report_matches(report_response, binding):
                return {"status": "blocked_operational_preflight", "dispatch_attempts": 0,
                        "blockers": ["approved_writer_report_identity_mismatch"]}
        except (httpx.HTTPError, ValueError):
            return {"status": "blocked_operational_preflight", "dispatch_attempts": 0,
                    "blockers": ["writer_report_service_unavailable"]}

        workbench_url = str(getattr(settings, "workbench_url", "")).rstrip("/")
        try:
            with httpx.Client(timeout=httpx.Timeout(3.0, connect=1.0), trust_env=False) as client:
                response = client.get(f"{workbench_url}/api/chapter-improve/config")
            config = response.json() if response.status_code == 200 else {}
            if not isinstance(config, dict) or config.get("enabled") is not True:
                return {"status": "blocked_operational_preflight", "dispatch_attempts": 0,
                        "blockers": ["workbench_owner_pairing_or_chapter_improvement_disabled"]}
        except (httpx.HTTPError, ValueError):
            return {"status": "blocked_operational_preflight", "dispatch_attempts": 0,
                    "blockers": ["workbench_configuration_unavailable"]}

        try:
            base = _worker_base(type("Request", (), {"app": app})())
            with httpx.Client(timeout=httpx.Timeout(3.0, connect=1.0), trust_env=False) as client:
                health_response = client.get(f"{base}/health")
            health = health_response.json() if health_response.status_code == 200 else {}
            if not isinstance(health, dict) or health.get("harness_result_retention_enabled") is not True:
                return {"status": "blocked_operational_preflight", "dispatch_attempts": 0,
                        "blockers": ["worker_retention_not_ready"]}
        except (httpx.HTTPError, ValueError):
            return {"status": "blocked_operational_preflight", "dispatch_attempts": 0,
                    "blockers": ["worker_health_unavailable"]}

        plan = envelope_service.get_harness_cultivation_probe_plan(
            proposal_id=proposal_id, envelope_id=envelope_id)
        if plan.get("status") != "available":
            return {"status": "blocked_authorization_or_reservation",
                    "dispatch_attempts": 0, "blockers": [plan.get("reason", "probe reservation plan unavailable")]}
        try:
            envelope = resolve_active_cultivation_envelope(
                envelope_service=envelope_service,
                intent_service=intent_service,
                envelope_id=envelope_id, episode_id=episode_id,
                objective_id=objective_id,
                candidate_id="candidate-17-durable-journal",
                purpose_revision="1.0.0")
            expected_scope = cultivation_envelope_scope(
                candidate_id="candidate-17-durable-journal", purpose_revision="1.0.0")
        except (ValueError, PermissionError) as exc:
            return {"status": "blocked_authorization_or_reservation",
                    "dispatch_attempts": 0, "blockers": [str(exc)]}

        model_ids = {
            "default_deepseek_go": "opencode-go/deepseek-v4.1-flash",
            "default_luna_go": "opencode-go/gpt-6-luna",
        }
        results: dict[str, dict[str, Any]] = {}
        dispatch_attempts = 0
        for route in ("default_deepseek_go", "default_luna_go"):
            item = plan["probes"][route]
            operation_kind = "route_probe"
            submission_id = item["submission_id"]
            correlation_id = item["correlation_id"]
            policy = item["policy"]
            scope = {
                "candidate_id": "candidate-17-durable-journal",
                "purpose_revision": "1.0.0",
                "finding_id": binding["finding_id"],
                "source_sha256": binding["source_sha256"],
                "writer_report_id": binding["report_id"],
                "writer_report_fingerprint": binding["report_fingerprint"],
                "commission_digest": envelope["commission_digest"],
                "allowed_effects": ["route_admission_evidence"],
                "data_policy": DATA_POLICY,
                "data_disclosure_scope": "synthetic_passage_free_route_probe",
                "max_invocations": 1,
                "max_input_tokens": 256,
                "max_output_tokens": 64,
                "timeout_ms": TIMEOUT_MS,
                "fallback": False,
                "result_retention": {"opt_in": False, "policy": RESULT_RETENTION_POLICY,
                                     "max_result_bytes": RESULT_RETENTION_MAX_BYTES,
                                     "ttl_seconds": RESULT_RETENTION_TTL_SECONDS},
            }
            grant = envelope_service.authorize_harness_cultivation_operation(
                envelope_id=envelope_id, submission_id=submission_id,
                correlation_id=correlation_id, route=route, policy=policy,
                operation_kind=operation_kind, **scope)
            if (not isinstance(grant, dict) or grant.get("status") != "authorized"
                    or grant.get("budget", {}).get("reservation_id") != item["reservation_id"]):
                return {"status": "blocked_authorization_or_reservation",
                        "dispatch_attempts": dispatch_attempts,
                        "blockers": ["exact route-probe authorization or reservation is missing"]}
            claim = envelope_service.claim_harness_cultivation_dispatch(
                envelope_id=envelope_id, proposal_id=proposal_id,
                expected_scope=expected_scope,
                expected_commission_digest=envelope["commission_digest"],
                submission_id=submission_id, correlation_id=correlation_id,
                authorization_id=proposal_id,
                reservation_id=item["reservation_id"],
                expected_model_route=route, expected_policy=policy,
                estimated_cost_usd=float(item["estimated_cost_usd"]),
                reserved_usd=float(item["reserved_usd"]))
            if not isinstance(claim, dict) or claim.get("status") != "claimed":
                return {"status": "route_probe_claim_rejected",
                        "dispatch_attempts": dispatch_attempts,
                        "blockers": [claim.get("error", "durable probe claim rejected")]}

            request_id = "wrq_" + uuid.uuid4().hex
            worker_request = {
                "schema": "worker.work-request.v1",
                "request_id": request_id,
                "app": "mission-control",
                "task_id": submission_id,
                "episode_id": episode_id,
                "objective": (
                    "Passage-free route-admission probe. Return one JSON object with probe=ready. "
                    "This is synthetic test text, not book content. Do not infer or discuss a manuscript."),
                "execution": {"backend": "model", "model": route, "policy": policy},
                "parameters": {
                    "timeout_ms": TIMEOUT_MS, "max_output_tokens": 64,
                    "data_policy": DATA_POLICY,
                    "output_schema": {"type": "object", "additionalProperties": False,
                                      "required": ["probe"],
                                      "properties": {"probe": {"type": "string"}}},
                },
                "options": {"acceptance": "human"},
                "metadata": {
                    "operation_id": envelope_id,
                    "stage_id": "HARNESS-02B", "operation_kind": operation_kind,
                    "dispatch_authorized": True,
                    "execution_authorization_id": proposal_id,
                    "cost_reservation_id": item["reservation_id"],
                    "investigation_ceiling_usd": 5.0,
                    "reserved_cost_usd": float(item["reserved_usd"]),
                    "estimated_cost_usd": float(item["estimated_cost_usd"]),
                    "data_disclosure_scope": "synthetic_passage_free_route_probe",
                    "max_invocations": 1, "fallback": False,
                },
            }
            try:
                dispatch_attempts += 1
                with httpx.Client(timeout=httpx.Timeout(TIMEOUT_MS / 1000 + 5,
                                                        connect=1.0), trust_env=False) as client:
                    response = client.post(f"{base}/v1/work", json=worker_request)
                if response.status_code != 200:
                    raise RuntimeError(f"Worker returned HTTP {response.status_code}")
                worker_result = response.json()
            except Exception as exc:
                envelope_service.mark_harness_worker_outcome_unresolved(
                    execution_id=claim["execution_id"], stage="worker_dispatch")
                return {"status": "route_probe_outcome_unknown",
                        "dispatch_attempts": dispatch_attempts,
                        "retry_permitted": False,
                        "route": route, "error_type": type(exc).__name__}

            execution = worker_result.get("model_execution") if isinstance(worker_result, dict) else None
            observed = execution.get("observed") if isinstance(execution, dict) else None
            if (not isinstance(worker_result, dict)
                    or worker_result.get("schema") != "worker.work-result.v1"
                    or worker_result.get("request_id") != request_id
                    or worker_result.get("status") != "AWAITING_ACCEPTANCE"
                    or not isinstance(execution, dict)
                    or execution.get("status") != "SUCCEEDED"
                    or not isinstance(execution.get("execution_id"), str)
                    or not isinstance(observed, dict)
                    or observed.get("model") != model_ids[route]
                    or not isinstance(worker_result.get("output"), (dict, str))):
                envelope_service.mark_harness_worker_outcome_unresolved(
                    execution_id=claim["execution_id"], stage="worker_response")
                return {"status": "route_probe_failed",
                        "dispatch_attempts": dispatch_attempts,
                        "retry_permitted": False, "route": route,
                        "reason": "Worker response did not confirm the requested model route"}

            output = worker_result["output"]
            if isinstance(output, str):
                try:
                    output = json.loads(output)
                except ValueError:
                    output = None
            if not isinstance(output, dict) or output.get("probe") != "ready":
                envelope_service.mark_harness_worker_outcome_unresolved(
                    execution_id=claim["execution_id"], stage="worker_response")
                return {"status": "route_probe_failed",
                        "dispatch_attempts": dispatch_attempts,
                        "retry_permitted": False, "route": route,
                        "reason": "Worker did not complete the synthetic passage-free probe"}

            output_blob = worker_result["output"] if isinstance(worker_result["output"], str) else json.dumps(
                worker_result["output"], ensure_ascii=False, sort_keys=True, separators=(",", ":"))
            output_digest = hashlib.sha256(output_blob.encode("utf-8")).hexdigest()
            cost_digest = _worker_cost_evidence_digest(worker_result)
            recorded = envelope_service.record_harness_worker_output(
                execution_id=claim["execution_id"], worker_request_id=request_id,
                output_digest=output_digest, cost_evidence_digest=cost_digest)
            settlement = _worker_cost_settlement(
                worker_result, float(item["reserved_usd"]))
            if recorded.get("status") not in {"recorded", "duplicate"} or settlement.get("status") != "settle":
                return {"status": "route_probe_settlement_blocked",
                        "dispatch_attempts": dispatch_attempts,
                        "retry_permitted": False, "route": route}
            settled = envelope_service.settle_harness_cultivation_reservation(
                proposal_id=proposal_id, reservation_id=item["reservation_id"],
                submission_id=submission_id,
                allowance_equivalent_cost_usd=settlement["allowance_equivalent_cost_usd"],
                cost_basis=settlement["cost_basis"], execution_id=claim["execution_id"],
                worker_request_id=request_id, output_digest=output_digest,
                cost_evidence_digest=cost_digest,
                actual_billed_cost_usd=settlement["actual_billed_cost_usd"],
                provider_billing_status=settlement["provider_billing_status"])
            if settled.get("status") not in {"settled", "duplicate"}:
                return {"status": "route_probe_settlement_blocked",
                        "dispatch_attempts": dispatch_attempts,
                        "retry_permitted": False, "route": route}
            results[route] = {
                "status": "passed", "request_id": request_id,
                "execution_id": claim["execution_id"],
                "result_sha256": output_digest,
                "reservation_id": item["reservation_id"],
            }

        persisted = envelope_service.record_harness_cultivation_route_qualification(
            proposal_id=proposal_id, envelope_id=envelope_id, results=results)
        if persisted.get("status") != "recorded":
            return {"status": "route_qualification_persistence_failed",
                    "dispatch_attempts": dispatch_attempts,
                    "retry_permitted": False,
                    "evidence": results}
        return {"status": "qualified", "dispatch_attempts": dispatch_attempts,
                "retry_permitted": False, "routes": persisted["routes"],
                "evidence": results, "application_reserved_usd": 1.0,
                "provider_billing_status": "unknown"}

    run.run_probes = run_probes
    return run
