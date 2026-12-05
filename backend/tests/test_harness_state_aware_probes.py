"""Synthetic qualification for evidence-aware, no-duplicate route probes."""
from __future__ import annotations

import copy
import hashlib
import json
import threading
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import pytest

from mission_control import harness_runtime as runtime
from mission_control.harness_book_purpose import CANDIDATE_BINDINGS
from mission_control.harness_cultivation import (
    ENVELOPE_ACCEPTANCE, ENVELOPE_ACCEPTANCE_POLICY,
    ENVELOPE_PROGRAMME_ID, ENVELOPE_STAGE_ID, GENERATOR_POLICY,
    GENERATOR_ROUTE, WORKER_ROUTE_MODEL_IDS, cultivation_envelope_scope,
)
from mission_control.work_observation.envelopes import commission_digest_of


PROPOSAL = "wp:prospective:c7c59fc9e738641141b4bc78"
ENVELOPE = "we:44ccc3ebd17749fa"
EPISODE = "ep:prospective:c7c59fc9e738641141b4bc78"
OBJECTIVE = "obj:prospective:c7c59fc9e738641141b4bc78"
DEEPSEEK_REQUEST = "wrq_bed821dc77e642b388d345c1f4cf6395"
DEEPSEEK_WORKER_EXECUTION = "1669f978-5677-49d0-9eeb-b9c7752b1de6"
DEEPSEEK_CALL = "clc_5a5c0b0e9346"
DEEPSEEK_RESERVATION = "hcr-deepseek-settled"
LUNA_RESERVATION = "hcr-luna-probe"


def _json_bytes(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode()


def _result(route, request_id, execution_id, *, started_at=None, output=None):
    model = WORKER_ROUTE_MODEL_IDS[route]
    alias = model.rsplit("/", 1)[-1]
    started_at = started_at or datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    output = output if output is not None else '{"probe":"ready"}'
    return {
        "schema": "worker.work-result.v1", "request_id": request_id,
        "status": "AWAITING_ACCEPTANCE", "output": output,
        "execution": {"backend": "model", "model": model},
        "model_execution": {
            "status": "SUCCEEDED", "execution_id": execution_id,
            "requested": {"route": route,
                          "policy": GENERATOR_POLICY if route == GENERATOR_ROUTE else "harness.cultivation.evaluator",
                          "model": model},
            "model": model,
            "observed": {"provider": model.split("/", 1)[0], "model": alias,
                         "id": model,
                         "family": "deepseek" if route == GENERATOR_ROUTE else "gpt",
                         "family_source": "verified_mapping",
                         "mapping_version": "worker-families/test",
                         "matches_request": True},
            "attempts": [{"started_at": started_at, "status": "SUCCEEDED",
                          "route": route, "request_dispatched": True}],
            "execution_state": "MODEL_OUTPUT_OBSERVED",
            "fallback_path": [route],
            "independence": ({"required": True,
                              "state": "distinct_family_observed",
                              "prior_families": ["deepseek"],
                              "selected_family": "gpt"}
                             if route == "default_luna_go" else
                             {"required": False, "state": "not_required",
                              "prior_families": []}),
            "selection": ({"role": "reviewer",
                           "policy": "harness.cultivation.evaluator",
                           "prior_families": ["deepseek"],
                           "independence_required": True,
                           "same_family_fallback": False}
                          if route == "default_luna_go" else
                          {"role": "generator",
                           "policy": GENERATOR_POLICY,
                           "prior_families": [],
                           "independence_required": False,
                           "same_family_fallback": False}),
            "cost": {"amount": 0.00004065, "currency": "USD", "kind": "estimated",
                     "status": "known", "economic_tier": "subscription"},
            "usage": {"input_tokens": 99, "output_tokens": 43,
                      "reasoning_tokens": 35, "total_tokens": 142},
        },
    }


def _usage(request_id, route, call_id, started_at):
    model = WORKER_ROUTE_MODEL_IDS[route]
    return {"schema_version": "worker.usage-call.v1", "call": {
        "call_id": call_id, "job_id": request_id, "operation_id": ENVELOPE,
        "stage_id": "HARNESS-02B", "app": "mission-control", "backend": "model",
        "provider": model.split("/", 1)[0], "requested_model": model,
        "observed_model": model, "route": route,
        "policy": GENERATOR_POLICY if route == GENERATOR_ROUTE else "harness.cultivation.evaluator",
        "status": "SUCCEEDED", "request_dispatched": True,
        "started_at": started_at, "recorded_at": started_at,
    }}


def _digests(result):
    output = result["output"]
    return (hashlib.sha256(output.encode()).hexdigest(),
            runtime._worker_cost_evidence_digest(result))


def _deepseek_recovery():
    started = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    result_bytes = _json_bytes(_result(
        GENERATOR_ROUTE, DEEPSEEK_REQUEST, DEEPSEEK_WORKER_EXECUTION,
        started_at=started))
    usage_bytes = _json_bytes(_usage(
        DEEPSEEK_REQUEST, GENERATOR_ROUTE, DEEPSEEK_CALL, started))
    result = json.loads(result_bytes)
    output_digest, cost_digest = _digests(result)
    rec = {
        "event_type": "original_worker_result_reconciled_without_redispatch",
        "execution_id": "wx:hc:4a450f295c65c3029cf6417812b81100",
        "proposal_id": PROPOSAL, "envelope_id": ENVELOPE,
        "reservation_id": DEEPSEEK_RESERVATION,
        "submission_id": "h02b-probe-deepseek-20261205-01",
        "worker_request_id": DEEPSEEK_REQUEST,
        "worker_execution_id": DEEPSEEK_WORKER_EXECUTION,
        "usage_call_id": DEEPSEEK_CALL, "route": GENERATOR_ROUTE,
        "output_sha256": output_digest, "cost_evidence_sha256": cost_digest,
        "worker_result_sha256": hashlib.sha256(result_bytes).hexdigest(),
        "usage_record_sha256": hashlib.sha256(usage_bytes).hexdigest(),
        "authority_ref": "57-HARNESS-02B-CONTRACT-CORRECTION-RECOVERY-AUTHORIZATION.md",
        "provider_billing_status": "unknown", "provider_billed_cost_usd": None,
        "route_qualification": "not_established", "redispatched": False,
    }
    persisted = {
        "status": "available", "proposal_id": PROPOSAL, "envelope_id": ENVELOPE,
        "reservation_id": DEEPSEEK_RESERVATION,
        "submission_id": rec["submission_id"], "route": GENERATOR_ROUTE,
        "policy": GENERATOR_POLICY, "execution_id": rec["execution_id"],
        "request_id": DEEPSEEK_REQUEST, "output_sha256": output_digest,
        "cost_evidence_sha256": cost_digest,
        "worker_execution_id": DEEPSEEK_WORKER_EXECUTION,
        "reconciliation": rec,
    }
    return persisted, result_bytes, usage_bytes


class _Response:
    def __init__(self, value=None, *, content=None, status=200):
        self.status_code = status
        self.content = content if content is not None else _json_bytes(value)

    def json(self):
        return json.loads(self.content)


class _Store:
    def __init__(self, *, states=None, expiry=None):
        persisted, result_bytes, usage_bytes = _deepseek_recovery()
        expiry = expiry or (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat()
        self.probes = {
            GENERATOR_ROUTE: {"reservation_id": DEEPSEEK_RESERVATION,
                              "operation_kind": "route_probe", "route": GENERATOR_ROUTE,
                              "policy": GENERATOR_POLICY, "state": "settled",
                              "revoked": False, "submission_id": persisted["submission_id"],
                              "correlation_id": "h02b-probe-deepseek-corr-01",
                              "estimated_cost_usd": 0.0001536, "reserved_usd": 0.5,
                              "expires_at": expiry},
            "default_luna_go": {"reservation_id": LUNA_RESERVATION,
                                "operation_kind": "route_probe", "route": "default_luna_go",
                                "policy": "harness.cultivation.evaluator", "state": "reserved",
                                "revoked": False, "submission_id": "h02b-probe-luna-20261205-01",
                                "correlation_id": "h02b-probe-luna-corr-01",
                                "estimated_cost_usd": 0.00072, "reserved_usd": 0.5,
                                "expires_at": expiry},
        }
        if states:
            for route, state in states.items():
                self.probes[route]["state"] = state
        self.recoveries = {GENERATOR_ROUTE: persisted}
        self.results = {DEEPSEEK_REQUEST: result_bytes}
        self.usages = {DEEPSEEK_CALL: usage_bytes}
        self.calls = []
        self.claimed = set()
        self.lock = threading.Lock()
        self.qualification = None
        self.envelope = self._envelope()
        self.objective = "Retain candidates for owner review without manuscript mutation."

    @staticmethod
    def _envelope():
        candidate = "candidate-17-durable-journal"
        auth_ref = f"proposal:{PROPOSAL}@v1:9fcafe90d5fd15432663de2b"
        scope = cultivation_envelope_scope(candidate_id=candidate, purpose_revision="1.0.0")
        objective = "Retain candidates for owner review without manuscript mutation."
        from mission_control.work_observation.proposals import scope_hash_of
        proposal_scope = scope
        scope_hash = scope_hash_of("REQUEST_USER_DECISION", proposal_scope,
                                   [], "Criteria", 1)
        auth_ref = f"proposal:{PROPOSAL}@v1:{scope_hash}"
        return {
            "id": ENVELOPE, "episode_id": EPISODE, "status": "active",
            "objective_ref": OBJECTIVE, "programme_id": ENVELOPE_PROGRAMME_ID,
            "stage_id": ENVELOPE_STAGE_ID, "requirement_refs": [], "repositories": [],
            "originating_findings": [CANDIDATE_BINDINGS[candidate]["finding_id"]],
            "acceptance_policy_ref": ENVELOPE_ACCEPTANCE_POLICY,
            "authorization_ref": auth_ref,
            "commission_digest": commission_digest_of(
                objective, [], scope, ENVELOPE_ACCEPTANCE, auth_ref, [],
                ENVELOPE_ACCEPTANCE_POLICY),
        }

    def get_harness_cultivation_probe_plan(self, **_kwargs):
        return {"status": "available", "proposal_id": PROPOSAL,
                "envelope_id": ENVELOPE,
                "probes": {route: copy.deepcopy(item) for route, item in self.probes.items()}}

    def get_harness_cultivation_settled_probe(self, *, route, **_kwargs):
        if route in self.recoveries:
            return copy.deepcopy(self.recoveries[route])
        return {"status": "unavailable", "reason": "no settled evidence"}

    def list_envelopes(self, **_kwargs):
        return [self.envelope]

    def list_objectives(self, **_kwargs):
        return [{"id": OBJECTIVE, "status": "current", "text": self.objective}]

    def authorize_harness_cultivation_operation(self, *, route, **_kwargs):
        if getattr(self, "unauthorized", False):
            return {"status": "rejected"}
        item = self.probes[route]
        return {"status": "authorized", "budget": {"reservation_id": item["reservation_id"]}}

    def claim_harness_cultivation_dispatch(self, *, route=None, expected_model_route=None,
                                            reservation_id, **_kwargs):
        route = route or expected_model_route
        with self.lock:
            if reservation_id in self.claimed or self.probes[route]["state"] != "reserved":
                return {"status": "duplicate", "execution_id": "wx:hc:" + "a" * 32}
            self.claimed.add(reservation_id)
            self.probes[route]["state"] = "claimed"
            return {"status": "claimed", "execution_id": "wx:hc:" + hashlib.sha256(
                reservation_id.encode()).hexdigest()[:32]}

    def record_harness_worker_output(self, **_kwargs):
        return {"status": "recorded"}

    def settle_harness_cultivation_reservation(self, *, reservation_id, submission_id,
                                                execution_id, worker_request_id,
                                                output_digest, cost_evidence_digest,
                                                **_kwargs):
        route = next(route for route, item in self.probes.items()
                     if item["reservation_id"] == reservation_id)
        item = self.probes[route]
        item.update(state="settled", execution_id=execution_id)
        result = json.loads(self.results[worker_request_id])
        self.recoveries[route] = {
            "status": "available", "proposal_id": PROPOSAL, "envelope_id": ENVELOPE,
            "reservation_id": reservation_id, "submission_id": submission_id,
            "route": route, "policy": item["policy"], "execution_id": execution_id,
            "request_id": worker_request_id, "output_sha256": output_digest,
            "cost_evidence_sha256": cost_evidence_digest,
            "worker_execution_id": result["model_execution"]["execution_id"],
        }
        return {"status": "settled"}

    def record_harness_cultivation_route_qualification(self, *, results, **_kwargs):
        if self.qualification is not None:
            if self.qualification == results:
                return {"status": "duplicate", "routes": {
                    GENERATOR_ROUTE: "passed", "default_luna_go": "passed"}}
            return {"status": "conflict"}
        self.qualification = copy.deepcopy(results)
        return {"status": "recorded", "routes": {
            GENERATOR_ROUTE: "passed", "default_luna_go": "passed"}}

    def mark_harness_worker_outcome_unresolved(self, **_kwargs):
        self.unresolved = True
        return {"status": "marked_unresolved"}


class _Transport:
    def __init__(self, store, *, fail_luna=False):
        self.store = store
        self.fail_luna = fail_luna
        self.posts = []

    def client(self, *args, **kwargs):
        transport = self

        class Client:
            def __enter__(self): return self
            def __exit__(self, *_args): return False

            def get(self, url, params=None):
                if url.endswith("/api/editing/chapter"):
                    binding = CANDIDATE_BINDINGS["candidate-17-durable-journal"]
                    return _Response({"ok": True, "state": "current", "stale": False,
                                      "report": {"report_id": binding["report_id"],
                                                 "canonical_fingerprint": binding["report_fingerprint"],
                                                 "chapter_count": 30, "partial": False, "errors": []},
                                      "chapter_detail": {"chapter_id": binding["chapter_id"],
                                                         "source_fingerprint": binding["source_sha256"]},
                                      "findings": [{"finding_id": binding["finding_id"],
                                                    "locator": {"line_start": binding["start_line"],
                                                                "line_end": binding["end_line"]}}]})
                if url.endswith("/api/chapter-improve/config"):
                    return _Response({"enabled": True})
                if url.endswith("/health"):
                    return _Response({"harness_result_retention_enabled": True})
                if url.endswith("/v1/models/catalogue"):
                    return _Response({"approved": [
                        {"id": GENERATOR_ROUTE, "model": WORKER_ROUTE_MODEL_IDS[GENERATOR_ROUTE],
                         "data_policy": "private", "lifecycle": "active"},
                        {"id": "default_luna_go", "model": WORKER_ROUTE_MODEL_IDS["default_luna_go"],
                         "data_policy": "private", "lifecycle": "active"}],
                        "policies": {
                            GENERATOR_POLICY: {"routes": [GENERATOR_ROUTE],
                                               "required_data_policy": "private",
                                               "attempts_per_route": 1,
                                               "allow_direct_paid": False},
                            "harness.cultivation.evaluator": {"routes": ["default_luna_go"],
                                                              "required_data_policy": "private",
                                                              "attempts_per_route": 1,
                                                              "allow_direct_paid": False}}})
                if "/v1/work/" in url:
                    request_id = url.rsplit("/", 1)[-1]
                    raw = transport.store.results.get(request_id)
                    return _Response(content=raw, status=200 if raw else 404)
                if "/v1/models/calls/" in url:
                    call_id = url.rsplit("/", 1)[-1]
                    raw = transport.store.usages.get(call_id)
                    return _Response(content=raw, status=200 if raw else 404)
                raise AssertionError(f"Unexpected GET {url}")

            def post(self, url, json=None):
                if not url.endswith("/v1/work"):
                    raise AssertionError(f"Unexpected POST {url}")
                transport.posts.append(json)
                if transport.fail_luna and json["execution"]["model"] == "default_luna_go":
                    return _Response({"error": "synthetic failure"}, status=503)
                route = json["execution"]["model"]
                model_execution_id = "worker-synthetic-" + str(len(transport.posts))
                result = _result(route, json["request_id"], model_execution_id)
                raw = _json_bytes(result)
                transport.store.results[json["request_id"]] = raw
                transport.store.calls.append(route)
                return _Response(content=raw)

        return Client()


def _runtime(store, monkeypatch, *, fail_luna=False):
    transport = _Transport(store, fail_luna=fail_luna)
    monkeypatch.setattr(runtime.httpx, "Client", transport.client)
    settings = SimpleNamespace(worker_base_url="http://127.0.0.1:7317",
                               writer_base_url="http://127.0.0.1:8010",
                               workbench_url="http://127.0.0.1:7420")
    app = SimpleNamespace(state=SimpleNamespace(settings=settings,
                                               harness_worker_result_getter=lambda **_kw: {}))
    runner = runtime.build_harness_cultivation_runtime(app).run_probes
    args = {"proposal_id": PROPOSAL, "envelope_id": ENVELOPE,
            "episode_id": EPISODE, "objective_id": OBJECTIVE,
            "envelope_service": store, "intent_service": store}
    return runner, args, transport


def test_recovered_deepseek_is_reused_and_only_luna_is_dispatched(monkeypatch):
    store = _Store()
    runner, args, transport = _runtime(store, monkeypatch)
    result = runner(**args)
    assert result["status"] == "qualified", result
    assert result["dispatch_attempts"] == 1
    assert [request["execution"]["model"] for request in transport.posts] == ["default_luna_go"]
    assert transport.posts[0]["metadata"]["worker_prior"] == {
        "families": ["deepseek"],
        "model_ids": [WORKER_ROUTE_MODEL_IDS[GENERATOR_ROUTE]],
        "routes": [GENERATOR_ROUTE],
        "execution_ids": [DEEPSEEK_WORKER_EXECUTION],
    }
    assert result["reused_routes"] == [GENERATOR_ROUTE]
    assert result["routes"] == {GENERATOR_ROUTE: "passed", "default_luna_go": "passed"}


def test_luna_probe_requires_exact_verified_distinct_family_and_single_attempt():
    result = _result("default_luna_go", "wrq_" + "c" * 32, "worker-luna-test")
    prior = {"families": ["deepseek"]}
    assert runtime._luna_probe_policy_errors(
        result, request_id=result["request_id"], prior=prior) == []
    same_family = copy.deepcopy(result)
    same_family["model_execution"]["observed"]["family"] = "deepseek"
    assert runtime._luna_probe_policy_errors(
        same_family, request_id=result["request_id"], prior=prior)
    two_attempts = copy.deepcopy(result)
    two_attempts["model_execution"]["attempts"].append(
        copy.deepcopy(two_attempts["model_execution"]["attempts"][0]))
    assert runtime._luna_probe_policy_errors(
        two_attempts, request_id=result["request_id"], prior=prior)


def test_correlated_preprovider_block_releases_exact_claim_and_creates_one_successor(runtime):
    from mission_control import models as orm
    from mission_control.persistence.db import Database, now_iso
    from mission_control.persistence.migrations import apply_migrations
    from mission_control.work_observation.envelopes import EnvelopeService

    database = Database(runtime)
    apply_migrations(database)
    service = EnvelopeService(database)
    execution_id = "wx:hc:d58599df092bc67ce3530f71b608f622"
    proposal_id = "wp:prospective:c7c59fc9e738641141b4bc78"
    envelope_id = "we:44ccc3ebd17749fa"
    reservation_id = "hcr-original-luna"
    submission_id = "h02b-probe-luna-20261205-01"
    request_id = "wrq_cc9cc1c1d6d046629a5b2a8549498f4d"
    result = {
        "schema": "worker.work-result.v1", "request_id": request_id,
        "status": "BLOCKED", "error": "independence_unavailable",
        "model_execution": {
            "execution_id": "e9ef2069-c7c3-4d7e-af0b-8aab4cfd320a",
            "requested": {"route": "default_luna_go",
                          "policy": "harness.cultivation.evaluator"},
            "status": "BLOCKED", "execution_state": "NOT_STARTED_POLICY_BLOCKED",
            "attempts": [], "provider_events": [],
        },
    }
    result_digest = hashlib.sha256(_json_bytes(result)).hexdigest()
    with database.session() as session:
        session.add(orm.WoExecutionLink(
            id=execution_id, proposal_id=proposal_id, route="harness-cultivation",
            external_ref="harness-cultivation://claimed/outcome-unresolved/worker_response",
            model="default_luna_go", status="outcome_unresolved",
            started_at=now_iso(), finished_at="", cost_usd=0.0,
            envelope_id=envelope_id, created_at=now_iso()))
        session.add(orm.Setting(
            key=f"harness.cultivation.budget.v1:{proposal_id}",
            value={"schema_version": "harness.cultivation-budget.v1",
                   "investigation_id": proposal_id, "ceiling_usd": 5.0,
                   "settled_allowance_usd": 0.00004,
                   "provider_billing_status": "unknown", "actual_billed_cost_usd": None,
                   "reservations": {reservation_id: {
                       "operation_kind": "route_probe", "route": "default_luna_go",
                       "policy": "harness.cultivation.evaluator",
                       "submission_id": submission_id, "correlation_id": "old-correlation",
                       "authorization_id": proposal_id, "reserved_usd": 0.5,
                       "estimated_cost_usd": 0.00072, "revoked": False,
                       "state": "claimed", "execution_id": execution_id,
                       "expires_at": "2026-12-05T03:08:16+00:00"},
                       "hcr-editorial": {"operation_kind": "generation", "route": "default_deepseek_go",
                                         "reserved_usd": 2.0, "state": "reserved"}}},
            updated_at=now_iso()))
    with database.session() as session:
        execution_row = session.get(orm.WoExecutionLink, execution_id)
        budget_value = session.get(orm.Setting, f"harness.cultivation.budget.v1:{proposal_id}").value
        assert (execution_row.status, execution_row.route, execution_row.proposal_id,
                execution_row.envelope_id, execution_row.external_ref,
                budget_value["reservations"][reservation_id].get("route"),
                budget_value["reservations"][reservation_id].get("state"),
                budget_value["reservations"][reservation_id].get("execution_id"),
                budget_value["reservations"][reservation_id].get("reserved_usd")) == (
            "outcome_unresolved", "harness-cultivation", proposal_id, envelope_id,
            "harness-cultivation://claimed/outcome-unresolved/worker_response",
            "default_luna_go", "claimed", execution_id, 0.5)
    kwargs = {
        "proposal_id": proposal_id, "envelope_id": envelope_id,
        "execution_id": execution_id, "reservation_id": reservation_id,
        "submission_id": submission_id, "worker_request_id": request_id,
        "worker_result": result, "worker_result_sha256": result_digest,
        "successor_submission_id": "h02b-luna-successor-test",
        "successor_correlation_id": "h02b-luna-correlation-test",
        "expires_at": (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat(),
        "authorization_ref": "65-HARNESS-02B-POLICY-INTEGRATION-AUTHORIZATION.md",
    }
    outcome = service.reconcile_harness_preprovider_block_and_create_successor(**kwargs)
    assert outcome["status"] == "reconciled", outcome
    duplicate = service.reconcile_harness_preprovider_block_and_create_successor(**kwargs)
    assert duplicate["status"] == "duplicate"
    with database.session() as session:
        execution = session.get(orm.WoExecutionLink, execution_id)
        budget = session.get(orm.Setting, f"harness.cultivation.budget.v1:{proposal_id}").value
        assert execution.status == "policy_blocked_pre_provider"
        assert budget["reservations"][reservation_id]["state"] == "released"
        successor = budget["reservations"][outcome["successor_reservation_id"]]
        assert successor["operation_kind"] == "route_probe_successor"
        assert successor["reserved_usd"] == 0.5
        assert successor["successor_of"] == reservation_id


def test_original_two_reserved_probe_workflow_remains_supported(monkeypatch):
    store = _Store(states={GENERATOR_ROUTE: "reserved"})
    store.recoveries.pop(GENERATOR_ROUTE)
    runner, args, transport = _runtime(store, monkeypatch)
    result = runner(**args)
    assert result["status"] == "qualified", result
    assert result["dispatch_attempts"] == 2
    assert [request["execution"]["model"] for request in transport.posts] == [
        GENERATOR_ROUTE, "default_luna_go"]


@pytest.mark.parametrize("corruption", ["missing", "stale", "altered", "contradictory", "unverified_family"])
def test_invalid_recovered_evidence_fails_closed_before_luna(monkeypatch, corruption):
    store = _Store()
    persisted = store.recoveries[GENERATOR_ROUTE]
    result_bytes = store.results[DEEPSEEK_REQUEST]
    usage_bytes = store.usages[DEEPSEEK_CALL]
    if corruption == "missing":
        persisted["reconciliation"] = None
    elif corruption == "altered":
        persisted["output_sha256"] = "0" * 64
    elif corruption == "stale":
        stale = (datetime.now(timezone.utc) - timedelta(days=2)).isoformat().replace("+00:00", "Z")
        altered = json.loads(result_bytes)
        altered["model_execution"]["attempts"][0]["started_at"] = stale
        result_bytes = _json_bytes(altered)
        persisted["reconciliation"]["worker_result_sha256"] = hashlib.sha256(result_bytes).hexdigest()
        old_usage = json.loads(usage_bytes)
        old_usage["call"]["started_at"] = stale
        old_usage["call"]["recorded_at"] = stale
        usage_bytes = _json_bytes(old_usage)
        persisted["reconciliation"]["usage_record_sha256"] = hashlib.sha256(usage_bytes).hexdigest()
    elif corruption == "unverified_family":
        altered = json.loads(result_bytes)
        altered["model_execution"]["observed"]["family_source"] = "caller_asserted"
        result_bytes = _json_bytes(altered)
        persisted["reconciliation"]["worker_result_sha256"] = hashlib.sha256(result_bytes).hexdigest()
    else:
        altered_usage = json.loads(usage_bytes)
        altered_usage["call"]["route"] = "default_luna_go"
        usage_bytes = _json_bytes(altered_usage)
        persisted["reconciliation"]["usage_record_sha256"] = hashlib.sha256(usage_bytes).hexdigest()
    store.results[DEEPSEEK_REQUEST] = result_bytes
    store.usages[DEEPSEEK_CALL] = usage_bytes
    runner, args, transport = _runtime(store, monkeypatch)
    result = runner(**args)
    assert result["status"] == "blocked_recovery_evidence"
    assert result["dispatch_attempts"] == 0
    assert transport.posts == []


def test_expired_or_unauthorized_luna_reservation_cannot_dispatch(monkeypatch):
    expired = (datetime.now(timezone.utc) - timedelta(seconds=1)).isoformat()
    store = _Store(expiry=expired)
    runner, args, transport = _runtime(store, monkeypatch)
    result = runner(**args)
    assert result["status"] == "blocked_authorization_or_reservation"
    assert transport.posts == []

    store = _Store()
    store.unauthorized = True
    runner, args, transport = _runtime(store, monkeypatch)
    result = runner(**args)
    assert result["status"] == "blocked_authorization_or_reservation"
    assert transport.posts == []


def test_failed_luna_stops_without_qualification_or_retry(monkeypatch):
    store = _Store()
    runner, args, transport = _runtime(store, monkeypatch, fail_luna=True)
    result = runner(**args)
    assert result["status"] == "route_probe_outcome_unknown"
    assert result["dispatch_attempts"] == 1
    assert [request["execution"]["model"] for request in transport.posts] == ["default_luna_go"]
    assert store.qualification is None
    assert store.unresolved is True


def test_concurrent_and_reentered_continuations_never_repeat_completed_probes(monkeypatch):
    store = _Store()
    barrier = threading.Barrier(2)
    original_plan = store.get_harness_cultivation_probe_plan

    def concurrent_plan(**kwargs):
        plan = original_plan(**kwargs)
        barrier.wait(timeout=5)
        return plan

    store.get_harness_cultivation_probe_plan = concurrent_plan
    runner, args, transport = _runtime(store, monkeypatch)
    with ThreadPoolExecutor(max_workers=2) as pool:
        outcomes = list(pool.map(lambda _i: runner(**args), range(2)))
    assert sum(outcome.get("status") == "qualified" for outcome in outcomes) == 1
    assert len(transport.posts) == 1
    assert transport.posts[0]["execution"]["model"] == "default_luna_go"

    store.get_harness_cultivation_probe_plan = original_plan
    again = runner(**args)
    assert again["status"] == "qualified", again
    assert again["dispatch_attempts"] == 0
    assert len(transport.posts) == 1
