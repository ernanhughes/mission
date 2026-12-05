"""Production adapters for the approved HARNESS-02B coordinator path."""
from __future__ import annotations

import hashlib
import json
import re
import uuid
from datetime import datetime, timedelta, timezone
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
    validate_harness_probe_worker_result,
)


def _probe_evidence_digests(worker_result: dict[str, Any]) -> tuple[str, str]:
    output_blob = worker_result["output"] if isinstance(worker_result.get("output"), str) else json.dumps(
        worker_result.get("output"), ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return (hashlib.sha256(output_blob.encode("utf-8")).hexdigest(),
            _worker_cost_evidence_digest(worker_result))


def _fresh_worker_timestamp(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    try:
        observed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return False
    if observed.tzinfo is None:
        return False
    age = datetime.now(timezone.utc) - observed.astimezone(timezone.utc)
    return age.total_seconds() >= -300 and age.total_seconds() <= RESULT_RETENTION_TTL_SECONDS


def _route_policy_matches(catalogue: Any, route: str, policy_id: str,
                          canonical_model_id: str) -> bool:
    if not isinstance(catalogue, dict):
        return False
    models = catalogue.get("approved")
    policies = catalogue.get("policies")
    model = next((item for item in models if isinstance(item, dict)
                  and item.get("id") == route), None) if isinstance(models, list) else None
    policy = policies.get(policy_id) if isinstance(policies, dict) else None
    return bool(
        isinstance(model, dict) and model.get("model") == canonical_model_id
        and model.get("data_policy") == DATA_POLICY and model.get("lifecycle") == "active"
        and isinstance(policy, dict) and route in policy.get("routes", [])
        and policy.get("required_data_policy") == DATA_POLICY
        and policy.get("attempts_per_route") == 1
        and policy.get("allow_direct_paid") is False)


def _luna_probe_policy_errors(worker_result: Any, *, request_id: str,
                              prior: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    execution = worker_result.get("model_execution") if isinstance(worker_result, dict) else None
    observed = execution.get("observed") if isinstance(execution, dict) else None
    independence = execution.get("independence") if isinstance(execution, dict) else None
    attempts = execution.get("attempts") if isinstance(execution, dict) else None
    if (not isinstance(observed, dict)
            or observed.get("id") != "opencode-go/gpt-6-luna"
            or observed.get("family") != "gpt"
            or observed.get("family_source") != "verified_mapping"
            or not isinstance(observed.get("mapping_version"), str)
            or not observed.get("mapping_version")
            or observed.get("matches_request") is not True):
        errors.append("Luna observed identity or verified family mapping is invalid")
    if (not isinstance(independence, dict)
            or independence.get("required") is not True
            or independence.get("state") != "distinct_family_observed"
            or independence.get("prior_families") != ["deepseek"]
            or prior.get("families") != ["deepseek"]):
        errors.append("Luna independence evidence does not prove a distinct GPT family")
    selection = execution.get("selection") if isinstance(execution, dict) else None
    if (not isinstance(selection, dict)
            or selection.get("role") != "reviewer"
            or selection.get("policy") != "harness.cultivation.evaluator"
            or selection.get("prior_families") != ["deepseek"]
            or selection.get("independence_required") is not True
            or selection.get("same_family_fallback") is not False):
        errors.append("Luna selection evidence is missing or contradicts independent routing")
    if (not isinstance(attempts, list) or len(attempts) != 1
            or not isinstance(attempts[0], dict)
            or attempts[0].get("status") != "SUCCEEDED"
            or attempts[0].get("route") != "default_luna_go"
            or attempts[0].get("request_dispatched") is not True
            or worker_result.get("status") != "AWAITING_ACCEPTANCE"
            or not isinstance(execution, dict)
            or execution.get("status") != "SUCCEEDED"
            or execution.get("execution_state") != "MODEL_OUTPUT_OBSERVED"
            or execution.get("fallback_path") != ["default_luna_go"]):
        errors.append("Luna probe did not complete as one successful provider attempt without fallback")
    usage = execution.get("usage") if isinstance(execution, dict) else None
    if (not isinstance(usage, dict)
            or isinstance(usage.get("input_tokens"), bool)
            or not isinstance(usage.get("input_tokens"), int)
            or usage["input_tokens"] < 0 or usage["input_tokens"] > 256
            or isinstance(usage.get("output_tokens"), bool)
            or not isinstance(usage.get("output_tokens"), int)
            or usage["output_tokens"] < 0 or usage["output_tokens"] > 64):
        errors.append("Luna probe usage is missing or exceeds the authorized token bounds")
    cost = execution.get("cost") if isinstance(execution, dict) else None
    if (not isinstance(cost, dict)
            or cost.get("currency") != "USD"
            or cost.get("status") not in {"known", "unknown"}
            or (cost.get("status") == "known"
                and (isinstance(cost.get("amount"), bool)
                     or not isinstance(cost.get("amount"), (int, float))
                     or cost.get("amount") < 0
                     or cost.get("amount") > 0.5))):
        errors.append("Luna probe cost evidence is missing, invalid or above its reservation")
    return errors


def validate_recovered_probe_evidence(*, route: str, policy: str,
                                     canonical_model_id: str,
                                     persisted: dict[str, Any],
                                     result_bytes: bytes,
                                     usage_bytes: bytes | None = None) -> tuple[dict[str, Any] | None, list[str]]:
    """Revalidate a settled Worker result against Mission and Worker records."""
    errors: list[str] = []
    try:
        worker_result = json.loads(result_bytes)
    except (TypeError, json.JSONDecodeError):
        return None, ["recovered Worker result is not valid JSON"]
    request_id = persisted.get("request_id")
    if (persisted.get("status") != "available"
            or persisted.get("route") != route
            or persisted.get("policy") != policy
            or not isinstance(request_id, str)
            or not re.fullmatch(r"wrq_[a-f0-9]{32}", request_id)
            or not isinstance(persisted.get("execution_id"), str)
            or not persisted.get("execution_id")
            or not isinstance(persisted.get("reservation_id"), str)
            or not persisted.get("reservation_id")
            or not isinstance(persisted.get("submission_id"), str)
            or not persisted.get("submission_id")):
        return None, ["recovered Mission authorization, reservation or execution identity is incomplete"]
    output, validation_errors = validate_harness_probe_worker_result(
        worker_result, request_id=request_id, route=route, policy=policy,
        canonical_model_id=canonical_model_id)
    errors.extend(validation_errors)
    model_execution = worker_result.get("model_execution") if isinstance(worker_result, dict) else None
    if not isinstance(model_execution, dict):
        return None, errors or ["recovered Worker model execution is missing"]
    attempts = model_execution.get("attempts")
    attempt = attempts[0] if isinstance(attempts, list) and attempts else None
    if not isinstance(attempt, dict) or not _fresh_worker_timestamp(attempt.get("started_at")):
        errors.append("recovered Worker execution is stale or has no trusted start time")
    worker_execution_id = model_execution.get("execution_id")
    observed = model_execution.get("observed")
    if route == "default_deepseek_go":
        if (not isinstance(observed, dict)
                or observed.get("id") != canonical_model_id
                or observed.get("family") != "deepseek"
                or observed.get("family_source") != "verified_mapping"
                or not isinstance(observed.get("mapping_version"), str)
                or not observed.get("mapping_version")):
            errors.append("recovered DeepSeek family identity is missing or unverified")
    output_digest, cost_digest = _probe_evidence_digests(worker_result)
    expected_worker_execution_id = persisted.get("worker_execution_id")
    if (not isinstance(expected_worker_execution_id, str)
            or worker_execution_id != expected_worker_execution_id
            or output_digest != persisted.get("output_sha256")
            or cost_digest != persisted.get("cost_evidence_sha256")):
        errors.append("recovered Worker result conflicts with the settled Mission execution")

    reconciliation = persisted.get("reconciliation")
    if route == "default_deepseek_go":
        if not isinstance(reconciliation, dict):
            errors.append("DeepSeek reconciliation evidence is missing")
        elif hashlib.sha256(result_bytes).hexdigest() != reconciliation.get("worker_result_sha256"):
            errors.append("recovered DeepSeek response digest does not match reconciliation")
        if usage_bytes is None:
            errors.append("reconciled DeepSeek usage evidence is unavailable")
        else:
            try:
                usage_doc = json.loads(usage_bytes)
            except (TypeError, json.JSONDecodeError):
                usage_doc = None
            call = usage_doc.get("call") if isinstance(usage_doc, dict) else None
            if not isinstance(call, dict):
                errors.append("recovered DeepSeek usage record is malformed")
            else:
                expected = {
                    "call_id": reconciliation.get("usage_call_id") if isinstance(reconciliation, dict) else None,
                    "job_id": request_id,
                    "operation_id": persisted.get("envelope_id"),
                    "stage_id": "HARNESS-02B",
                    "route": route,
                    "policy": policy,
                    "requested_model": canonical_model_id,
                    "observed_model": canonical_model_id,
                    "status": "SUCCEEDED",
                    "request_dispatched": True,
                }
                if (usage_doc.get("schema_version") != "worker.usage-call.v1"
                        or any(call.get(key) != value for key, value in expected.items())
                        or hashlib.sha256(usage_bytes).hexdigest() != reconciliation.get("usage_record_sha256")
                        or not _fresh_worker_timestamp(call.get("recorded_at"))):
                    errors.append("recovered DeepSeek usage record identity, digest or freshness is invalid")
                if call.get("started_at") != (attempt or {}).get("started_at"):
                    errors.append("Worker usage and execution timestamps contradict")
    if errors:
        return None, errors
    return {"status": "passed", "request_id": request_id,
            "execution_id": persisted.get("execution_id"),
            "result_sha256": output_digest,
            "reservation_id": persisted.get("reservation_id"),
            "worker_prior": ({"families": ["deepseek"],
                              "model_ids": [canonical_model_id],
                              "routes": [route],
                              "execution_ids": [worker_execution_id]}
                             if route == "default_deepseek_go" else None),
            "recovered": True}, []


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

        try:
            with httpx.Client(timeout=httpx.Timeout(4.0, connect=1.0), trust_env=False) as client:
                catalogue_response = client.get(f"{base}/v1/models/catalogue")
            catalogue = catalogue_response.json() if catalogue_response.status_code == 200 else None
        except (httpx.HTTPError, ValueError):
            catalogue = None
        model_ids = {
            "default_deepseek_go": "opencode-go/deepseek-v4.1-flash",
            "default_luna_go": "opencode-go/gpt-6-luna",
        }
        for route, policy_id in (("default_deepseek_go", "harness.cultivation.generator"),
                                 ("default_luna_go", "harness.cultivation.evaluator")):
            if not _route_policy_matches(catalogue, route, policy_id, model_ids[route]):
                return {"status": "blocked_operational_preflight", "dispatch_attempts": 0,
                        "blockers": [f"current_worker_route_policy_mismatch:{route}"]}

        plan = envelope_service.get_harness_cultivation_probe_plan(
            proposal_id=proposal_id, envelope_id=envelope_id, allow_spent=True)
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
        luna_plan = plan.get("probes", {}).get("default_luna_go", {})
        if luna_plan.get("state") == "claimed":
            try:
                historical_id = "wrq_cc9cc1c1d6d046629a5b2a8549498f4d"
                blocked_record = getter(
                    request_id=historical_id, operation_id=envelope_id,
                    authorization_id=proposal_id,
                    reservation_id=luna_plan["reservation_id"])
                if (not isinstance(blocked_record, dict)
                        or blocked_record.get("result_sha256") is None
                        or not isinstance(blocked_record.get("result"), dict)):
                    raise RuntimeError("historical Worker retained result is unavailable or unbound")
                blocked_result = blocked_record["result"]
                successor_submission = "h02b-luna-successor-" + uuid.uuid4().hex
                successor_correlation = "h02b-luna-correlation-" + uuid.uuid4().hex
                reconciled = envelope_service.reconcile_harness_preprovider_block_and_create_successor(
                    proposal_id=proposal_id, envelope_id=envelope_id,
                    execution_id="wx:hc:d58599df092bc67ce3530f71b608f622",
                    reservation_id=luna_plan["reservation_id"],
                    submission_id=luna_plan["submission_id"],
                    worker_request_id=historical_id, worker_result=blocked_result,
                    worker_result_sha256=blocked_record["result_sha256"],
                    successor_submission_id=successor_submission,
                    successor_correlation_id=successor_correlation,
                    expires_at=(datetime.now(timezone.utc) + timedelta(hours=2)).isoformat(),
                    authorization_ref="65-HARNESS-02B-POLICY-INTEGRATION-AUTHORIZATION.md")
                if reconciled.get("status") not in {"reconciled", "duplicate"}:
                    return {"status": "blocked_policy_block_reconciliation",
                            "dispatch_attempts": 0,
                            "blockers": [reconciled.get("error", "typed Worker block reconciliation failed")]}
                plan = envelope_service.get_harness_cultivation_probe_plan(
                    proposal_id=proposal_id, envelope_id=envelope_id, allow_spent=True)
                if plan.get("status") != "available":
                    return {"status": "blocked_authorization_or_reservation",
                            "dispatch_attempts": 0,
                            "blockers": [plan.get("reason", "successor reservation is unavailable")]}
            except (httpx.HTTPError, RuntimeError, ValueError, KeyError) as exc:
                return {"status": "blocked_policy_block_reconciliation",
                        "dispatch_attempts": 0,
                        "blockers": [f"authoritative historical Worker evidence unavailable:{type(exc).__name__}"]}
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

        results: dict[str, dict[str, Any]] = {}
        recovered_routes: list[str] = []
        recovered_deepseek_prior: dict[str, Any] | None = None
        dispatch_attempts = 0
        for route in ("default_deepseek_go", "default_luna_go"):
            item = plan["probes"][route]
            if item.get("state") == "settled":
                recovery = envelope_service.get_harness_cultivation_settled_probe(
                    proposal_id=proposal_id, envelope_id=envelope_id, route=route)
                if recovery.get("status") != "available":
                    return {"status": "blocked_recovery_evidence",
                            "dispatch_attempts": dispatch_attempts,
                            "blockers": [recovery.get("reason", f"{route} settled evidence unavailable")]}
                try:
                    with httpx.Client(timeout=httpx.Timeout(5.0, connect=1.0), trust_env=False) as client:
                        result_response = client.get(f"{base}/v1/work/{recovery['request_id']}")
                        if result_response.status_code != 200:
                            raise RuntimeError(f"Worker result returned HTTP {result_response.status_code}")
                        usage_response = None
                        reconciliation = recovery.get("reconciliation")
                        if isinstance(reconciliation, dict):
                            usage_response = client.get(
                                f"{base}/v1/models/calls/{reconciliation['usage_call_id']}")
                            if usage_response.status_code != 200:
                                raise RuntimeError(f"Worker usage record returned HTTP {usage_response.status_code}")
                except (httpx.HTTPError, RuntimeError, KeyError) as exc:
                    return {"status": "blocked_recovery_evidence",
                            "dispatch_attempts": dispatch_attempts,
                            "blockers": [f"{route} recovered result is unavailable:{type(exc).__name__}"]}
                policy_id = item.get("policy")
                recovered, validation_errors = validate_recovered_probe_evidence(
                    route=route, policy=policy_id,
                    canonical_model_id=model_ids[route], persisted=recovery,
                    result_bytes=result_response.content,
                    usage_bytes=(usage_response.content if usage_response is not None else None))
                if validation_errors or not isinstance(recovered, dict):
                    return {"status": "blocked_recovery_evidence",
                            "dispatch_attempts": dispatch_attempts,
                            "blockers": validation_errors or [f"{route} recovered evidence is invalid"]}
                results[route] = {key: recovered[key] for key in (
                    "status", "request_id", "execution_id", "result_sha256",
                    "reservation_id")}
                if route == "default_deepseek_go":
                    recovered_deepseek_prior = recovered.get("worker_prior")
                recovered_routes.append(route)
                continue
            if item.get("state") != "reserved":
                return {"status": "blocked_execution_state",
                        "dispatch_attempts": dispatch_attempts,
                        "blockers": [f"{route} operation is {item.get('state')}; automatic redispatch is prohibited"]}
            try:
                expires_at = datetime.fromisoformat(str(item.get("expires_at", "")).replace("Z", "+00:00"))
            except ValueError:
                expires_at = None
            if (expires_at is None or expires_at.tzinfo is None
                    or expires_at.astimezone(timezone.utc) <= datetime.now(timezone.utc)):
                return {"status": "blocked_authorization_or_reservation",
                        "dispatch_attempts": dispatch_attempts,
                        "blockers": [f"{route} reservation is expired or has invalid expiry"]}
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
                    **({"worker_prior": recovered_deepseek_prior}
                       if route == "default_luna_go"
                       and isinstance(recovered_deepseek_prior, dict) else {}),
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

            output, validation_errors = validate_harness_probe_worker_result(
                worker_result, request_id=request_id, route=route, policy=policy,
                canonical_model_id=model_ids[route])
            if route == "default_luna_go":
                if not isinstance(recovered_deepseek_prior, dict):
                    validation_errors.append("verified DeepSeek prior evidence is unavailable")
                else:
                    validation_errors.extend(_luna_probe_policy_errors(
                        worker_result, request_id=request_id,
                        prior=recovered_deepseek_prior))
            elif route == "default_deepseek_go":
                execution = worker_result.get("model_execution") if isinstance(worker_result, dict) else None
                observed = execution.get("observed") if isinstance(execution, dict) else None
                if (not isinstance(observed, dict)
                        or observed.get("id") != model_ids[route]
                        or observed.get("family") != "deepseek"
                        or observed.get("family_source") != "verified_mapping"
                        or not observed.get("mapping_version")):
                    validation_errors.append("DeepSeek prior family identity is missing or unverified")
                else:
                    recovered_deepseek_prior = {
                        "families": ["deepseek"], "model_ids": [model_ids[route]],
                        "routes": [route],
                        "execution_ids": [execution.get("execution_id")],
                    }
            if validation_errors:
                envelope_service.mark_harness_worker_outcome_unresolved(
                    execution_id=claim["execution_id"], stage="worker_response")
                return {"status": "route_probe_failed",
                        "dispatch_attempts": dispatch_attempts,
                        "retry_permitted": False, "route": route,
                        "reason": "; ".join(validation_errors)}

            output_digest, cost_digest = _probe_evidence_digests(worker_result)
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
        if persisted.get("status") not in {"recorded", "duplicate"}:
            return {"status": "route_qualification_persistence_failed",
                    "dispatch_attempts": dispatch_attempts,
                    "retry_permitted": False,
                    "evidence": results}
        return {"status": "qualified", "dispatch_attempts": dispatch_attempts,
                "retry_permitted": False, "routes": persisted["routes"],
                "evidence": results, "reused_routes": recovered_routes,
                "application_reserved_usd": 1.0,
                "provider_billing_status": "unknown"}

    run.run_probes = run_probes
    return run
