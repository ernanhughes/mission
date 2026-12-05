"""Deterministic R1 lifecycle qualification using synthetic service ports."""
from __future__ import annotations

import copy
import hashlib
import json
import re

import pytest

from mission_control import harness_book_purpose as purpose
from mission_control import harness_cultivation as cultivation

pytestmark = pytest.mark.long


@pytest.fixture
def lifecycle_fixture(monkeypatch, tmp_path):
    candidate_id = "candidate-17-durable-journal"
    source_bytes = "\n".join("Synthetic source sentence." for _ in range(419)).encode()
    bindings = copy.deepcopy(purpose.CANDIDATE_BINDINGS)
    bindings[candidate_id].update({
        "source_sha256": hashlib.sha256(source_bytes).hexdigest(),
        "source_path": "content/books/harness/03-chapter.md",
        "writer_chapter_path": "books/harness/03-chapter.md",
    })
    registered_root = tmp_path / "registered-harness"
    source_path = registered_root / bindings[candidate_id]["source_path"]
    source_path.parent.mkdir(parents=True)
    source_path.write_bytes(source_bytes)
    monkeypatch.setattr(purpose, "CANDIDATE_BINDINGS", bindings)
    monkeypatch.setattr(cultivation, "CANDIDATE_BINDINGS", bindings)
    episode_id = "episode-12345678"
    objective_id = "objective-12345678"
    envelope_id = "envelope-12345678"
    authorization_ref = "human:owner:separate-execution-approval"
    scope = cultivation.cultivation_envelope_scope(
        candidate_id=candidate_id, purpose_revision="1.0.0")
    objective_text = "Retain candidates for author review without applying manuscript changes."
    digest = cultivation.commission_digest_of(
        objective_text, [], scope, cultivation.ENVELOPE_ACCEPTANCE,
        authorization_ref, [], cultivation.ENVELOPE_ACCEPTANCE_POLICY)
    envelope = {
        "id": envelope_id, "episode_id": episode_id, "status": "active",
        "objective_ref": objective_id,
        "programme_id": cultivation.ENVELOPE_PROGRAMME_ID,
        "stage_id": cultivation.ENVELOPE_STAGE_ID,
        "requirement_refs": [], "repositories": [],
        "originating_findings": [bindings[candidate_id]["finding_id"]],
        "acceptance_policy_ref": cultivation.ENVELOPE_ACCEPTANCE_POLICY,
        "authorization_ref": authorization_ref, "commission_digest": digest,
    }

    class Store:
        claims = {}

        def list_envelopes(self, *, episode_id, limit):
            assert (episode_id, limit) == (self.episode_id, 500)
            return self.envelopes

        def list_objectives(self, *, episode_id, limit):
            assert (episode_id, limit) == (self.episode_id, 500)
            return self.objectives

        def claim_harness_cultivation_dispatch(self, **claim):
            prior = self.claims.get(claim["submission_id"])
            digest = hashlib.sha256(repr(sorted(claim.items())).encode()).hexdigest()
            if prior:
                return ({"status": "duplicate", "execution_id": prior["execution_id"]}
                        if prior["digest"] == digest else {"status": "rejected"})
            execution_id = "wx:hc:" + hashlib.sha256(claim["submission_id"].encode()).hexdigest()[:32]
            self.claims[claim["submission_id"]] = {"digest": digest, "execution_id": execution_id}
            return {"status": "claimed", "execution_id": execution_id}

        def settle_harness_cultivation_reservation(self, **settlement):
            self.settlements = getattr(self, "settlements", {})
            self.settlements[settlement["submission_id"]] = settlement
            return {"status": "settled"}

        def record_harness_worker_output(self, **evidence):
            self.worker_outputs = getattr(self, "worker_outputs", {})
            self.worker_outputs[evidence["execution_id"]] = evidence
            return {"status": "recorded"}

        def record_harness_cultivation_outcome(self, **record):
            self.cultivation_outcomes = getattr(self, "cultivation_outcomes", {})
            self.cultivation_outcomes[record["execution_id"]] = record["outcome"]
            return {"status": "recorded"}

        def mark_harness_worker_outcome_unresolved(self, **evidence):
            self.unresolved_outcomes = getattr(self, "unresolved_outcomes", {})
            self.unresolved_outcomes[evidence["execution_id"]] = evidence["stage"]
            return {"status": "marked_unresolved", "execution_id": evidence["execution_id"]}

    store = Store()
    store.claims = {}
    store.episode_id = episode_id
    store.envelopes = [envelope]
    store.objectives = [{"id": objective_id, "status": "current", "text": objective_text}]
    candidates = {"candidates": [
        {"text": "The journal records each synthetic event.", "rationale": "Clearer."},
        {"text": "Each synthetic event is written to the journal.", "rationale": "Direct."},
        {"text": "The system records every synthetic event in its journal.", "rationale": "Explicit."},
    ]}
    kwargs = dict(
        candidate_id=candidate_id, purpose_revision="1.0.0", source_bytes=source_bytes,
        registered_root=registered_root,
        envelope_service=store, intent_service=store, envelope_id=envelope_id,
        episode_id=episode_id, objective_id=objective_id,
        submission_id="submission-12345678", correlation_id="correlation-12345678",
    )
    return kwargs, candidates, bindings[candidate_id]


def authorized(**scope):
    return {**{key: scope[key] for key in (
                "project_id", "purpose_revision", "candidate_id", "finding_id",
                "source_sha256", "writer_report_id", "writer_report_fingerprint",
                "envelope_id", "commission_digest", "submission_id", "correlation_id",
                "allowed_effects", "route", "policy", "data_policy",
                "data_disclosure_scope", "result_retention", "max_invocations", "max_input_tokens",
                "max_output_tokens", "timeout_ms", "fallback")},
            "status": "authorized", "stage_id": "HARNESS-02B",
            "authorization_id": "proposal-12345678", "revoked": False,
            "proposal_id": "proposal-12345678",
            "expires_at": "2999-01-01T00:00:00+00:00",
            "budget": {"reserved": True, "reservation_id": "reserve-12345678",
                       "authorization_id": "proposal-12345678",
                       "investigation_id": "proposal-12345678",
                       "submission_id": scope["submission_id"], "revoked": False,
                       "ceiling_usd": 5.0, "reserved_usd": 1.0,
                       "cumulative_committed_usd": 1.0, "estimated_cost_usd": 0.25}}


def authorization_scope(kwargs):
    binding = cultivation.CANDIDATE_BINDINGS[kwargs["candidate_id"]]
    envelope = cultivation.resolve_active_cultivation_envelope(
        envelope_service=kwargs["envelope_service"], intent_service=kwargs["intent_service"],
        envelope_id=kwargs["envelope_id"], episode_id=kwargs["episode_id"],
        objective_id=kwargs["objective_id"], candidate_id=kwargs["candidate_id"],
        purpose_revision=kwargs["purpose_revision"])
    return {
        "project_id": "harness", "purpose_revision": kwargs["purpose_revision"],
        "candidate_id": kwargs["candidate_id"], "finding_id": binding["finding_id"],
        "source_sha256": binding["source_sha256"], "writer_report_id": binding["report_id"],
        "writer_report_fingerprint": binding["report_fingerprint"],
        "envelope_id": kwargs["envelope_id"], "commission_digest": envelope["commission_digest"],
        "submission_id": kwargs["submission_id"], "correlation_id": kwargs["correlation_id"],
        "allowed_effects": ["candidate_artifact"], "route": cultivation.GENERATOR_ROUTE,
        "policy": cultivation.GENERATOR_POLICY, "data_policy": cultivation.DATA_POLICY,
        "data_disclosure_scope": "selected_frozen_passage_only", "max_invocations": 1,
        "result_retention": {"opt_in": True,
                              "policy": cultivation.RESULT_RETENTION_POLICY,
                              "max_result_bytes": cultivation.RESULT_RETENTION_MAX_BYTES,
                              "ttl_seconds": cultivation.RESULT_RETENTION_TTL_SECONDS},
        "max_input_tokens": cultivation.MAX_INPUT_TOKENS,
        "max_output_tokens": cultivation.MAX_OUTPUT_TOKENS,
        "timeout_ms": cultivation.TIMEOUT_MS, "fallback": False,
    }


def worker_response(candidates, request_id="wrq_1234567890abcdef"):
    model = "opencode-go/deepseek-v4.1-flash"
    return {"schema": "worker.work-result.v1", "request_id": request_id,
            "status": "AWAITING_ACCEPTANCE", "model_execution": {
                "status": "SUCCEEDED", "execution_id": "worker-execution-synthetic-123456",
                "requested": {"route": cultivation.GENERATOR_ROUTE,
                              "policy": cultivation.GENERATOR_POLICY, "model": model},
                "model": model,
                "observed": {"provider": "opencode-go", "model": "deepseek-v4.1-flash",
                             "id": model, "family": "deepseek",
                             "family_source": "verified_mapping"},
                "cost": {"amount": 0.25, "currency": "USD", "kind": "estimated", "status": "known"}},
            "output": candidates, "execution": {"backend": "model", "model": model}}


def writer_receipt(request, receipt_id, source_bytes):
    return {"schema": "writer.editorial-candidate-validation/1", "receipt_id": receipt_id,
            "project_id": request["project_id"], "chapter_path": request["chapter"],
            "source": {"text_fingerprint": request["source_text_fingerprint"],
                       "raw_bytes_fingerprint": "sha256:" + hashlib.sha256(source_bytes).hexdigest()},
            "candidate": {"span": {"unit": request["span_unit"], "start": request["start"],
                                    "end": request["end"]},
                          "original_text": request["original_text"],
                          "original_fingerprint": "sha256:" + hashlib.sha256(request["original_text"].encode()).hexdigest(),
                          "replacement_text": request["replacement_text"],
                          "replacement_fingerprint": "sha256:" + hashlib.sha256(request["replacement_text"].encode()).hexdigest(),
                          "transformation_identity": request["transformation_identity"]},
            "origin": {**request["origin"], "resolution": "NOT_RESOLVED_BY_WRITER"},
            "finding_refs": list(request["finding_refs"]),
            "assessment_refs": list(request["assessment_refs"]),
            "validation": {"profile": request["validation_profile"]},
            "receipt_digest": "sha256:" + "a" * 64,
            "assessment": {"source_identity": "PASS", "exact_span": "PASS",
                           "candidate_delta_gate": "PASS"}}


def test_complete_lifecycle_reaches_only_pending_workbench_candidates(lifecycle_fixture, monkeypatch):
    kwargs, candidates, _binding = lifecycle_fixture
    calls = {"worker": 0, "writer": 0, "workbench": 0}
    learning_queries = []

    def learning_context(**query):
        learning_queries.append(query)
        return {"reference": "docs/architecture/cultivation-harness/21-BOOK-LEARNING-RECORD.md",
                "sha256": "a" * 64, "context": "Objective-specific synthetic learning."}

    monkeypatch.setattr(cultivation, "load_harness_learning_context", learning_context)

    def worker(request):
        calls["worker"] += 1
        assert request["execution"]["model"] == "default_deepseek_go"
        assert request["execution"]["policy"] == "harness.cultivation.generator"
        assert request["metadata"]["dispatch_authorized"] is True
        assert request["metadata"]["execution_authorization_id"] == "proposal-12345678"
        assert request["metadata"]["cost_reservation_id"] == "reserve-12345678"
        assert request["metadata"]["learning_record_ref"].endswith("21-BOOK-LEARNING-RECORD.md")
        assert "Objective-specific synthetic learning" not in request["objective"]
        assert request["metadata"]["instruction_sha256"]
        return worker_response(candidates, request["request_id"])

    writer_requests = {}
    def writer(request):
        calls["writer"] += 1
        receipt_id = f"writer-receipt-{calls['writer']:02}"
        writer_requests[receipt_id] = request
        return {"status": "valid", "receipt_id": f"writer-receipt-{calls['writer']:02}",
                "persisted": True}

    def writer_get(receipt_id):
        return {"ok": True, "receipt": writer_receipt(writer_requests[receipt_id], receipt_id, kwargs["source_bytes"]),
                "freshness": {"state": "CURRENT"}}

    def workbench(request):
        calls["workbench"] += 1
        assert request["source_mode"] == "mission_cultivation"
        assert "alive_capture_ref" not in request
        assert request["mission_writer_receipt_id"].startswith("writer-receipt-")
        return {"duplicate": False, "proposal": {"id": f"proposal-{calls['workbench']:02}",
                                                   "status": "pending"}}

    result = cultivation.run_cultivation_lifecycle(
        **kwargs, execution_authorizer=authorized, worker_dispatch=worker,
        writer_validate=writer, writer_receipt_get=writer_get, workbench_admit=workbench)
    assert result["status"] == "complete_pending_author_review"
    assert result["canonical_source_mutation"] is False
    assert result["author_decision"] == "pending"
    assert result["evaluation_boundary"].startswith("Writer deterministic")
    assert result["outcome_persistence"]["status"] == "recorded"
    assert result["outcome_record"]["outcome_classification"] == "operational_pending_author_review"
    assert len(result["writer_receipts"]) == len(result["workbench_proposals"]) == 3
    assert len(result["evidence"]) == 15
    assert learning_queries == [{"project_id": "harness", "objective_id": kwargs["objective_id"]}]
    assert calls == {"worker": 1, "writer": 3, "workbench": 3}


def test_outcome_persistence_failure_is_reported_as_partial_without_losing_handoff(
        lifecycle_fixture, monkeypatch):
    kwargs, candidates, _binding = lifecycle_fixture
    kwargs["envelope_service"].record_harness_cultivation_outcome = lambda **_kwargs: {
        "status": "unavailable"}
    writer_requests = {}
    writer_call = {"count": 0}
    def writer_validate(request):
        writer_call["count"] += 1
        receipt_id = f"writer-receipt-{writer_call['count']:02}"
        writer_requests[receipt_id] = request
        return {"status": "valid", "receipt_id": receipt_id, "persisted": True}
    def writer_get(receipt_id):
        request = writer_requests[receipt_id]
        return {"ok": True,
                "receipt": writer_receipt(request, receipt_id, kwargs["source_bytes"]),
                "freshness": {"state": "CURRENT"}}
    result = cultivation.run_cultivation_lifecycle(
        **kwargs, execution_authorizer=authorized,
        worker_dispatch=lambda request: worker_response(candidates, request["request_id"]),
        writer_validate=writer_validate,
        writer_receipt_get=writer_get,
        workbench_admit=lambda body: {"proposal": {"id": "proposal-" + body["idempotency_key"],
                                                       "status": "pending"}},
    )
    assert result["status"] == "partial_outcome_persistence_failed"
    assert result["stage"] == "outcome_persistence_incomplete"
    assert len(result["workbench_proposals"]) == 3
    assert result["outcome_persistence"]["status"] == "unavailable"


def test_outcome_classification_requires_worker_provenance():
    assert cultivation._trusted_outcome_classification({}) == "unresolved_pending_author_review"
    assert cultivation._trusted_outcome_classification({"model_execution": {"status": "SUCCEEDED"}}) == \
        "synthetic_or_unverified_pending_author_review"
    assert cultivation._trusted_outcome_classification({"model_execution": {
        "status": "SUCCEEDED", "execution_id": "worker-execution-123",
        "requested": {"route": cultivation.GENERATOR_ROUTE,
                      "policy": cultivation.GENERATOR_POLICY,
                      "model": "opencode-go/deepseek-v4.1-flash"},
        "model": "opencode-go/deepseek-v4.1-flash",
        "observed": {"model": "deepseek-v4.1-flash",
                     "id": "opencode-go/deepseek-v4.1-flash", "family": "deepseek"},
    }, "request_id": "worker-request-12345678",
        "schema": "worker.work-result.v1", "status": "AWAITING_ACCEPTANCE",
        "execution": {"backend": "model", "model": "opencode-go/deepseek-v4.1-flash"}}) == \
        "operational_pending_author_review"


def test_repeated_submission_is_blocked_by_durable_claim(lifecycle_fixture):
    kwargs, candidates, _binding = lifecycle_fixture
    calls = []
    writer_requests = {}
    writer_count = 0
    def writer(request):
        nonlocal writer_count
        writer_count += 1
        receipt_id = f"writer-receipt-{writer_count:02}"
        writer_requests[receipt_id] = request
        return {"status": "valid", "receipt_id": receipt_id, "persisted": True}
    ports = dict(
        execution_authorizer=authorized,
        worker_dispatch=lambda request: calls.append(request) or worker_response(candidates, request["request_id"]),
        writer_validate=writer,
        writer_receipt_get=lambda ident: {"ok": True,
            "receipt": writer_receipt(writer_requests[ident], ident, kwargs["source_bytes"]),
            "freshness": {"state": "CURRENT"}},
        workbench_admit=lambda request: {"proposal": {
            "id": "proposal-" + request["idempotency_key"], "status": "pending"}},
    )
    first = cultivation.run_cultivation_lifecycle(**kwargs, **ports)
    second = cultivation.run_cultivation_lifecycle(**kwargs, **ports)
    assert first["status"] == "complete_pending_author_review"
    assert second["status"] == "duplicate_submission_no_dispatch"
    assert len(calls) == 1


def test_work_envelope_without_separate_execution_authorization_never_dispatches(lifecycle_fixture):
    kwargs, _candidates, _binding = lifecycle_fixture
    calls = []
    with pytest.raises(PermissionError, match="separate HARNESS-02B"):
        cultivation.run_cultivation_lifecycle(
            **kwargs,
            execution_authorizer=lambda **_: {"status": "authorized", "stage_id": "HARNESS-02B",
                                               "authorization_id": kwargs["envelope_id"],
                                               "allowed_effects": ["candidate_artifact"],
                                               "budget": {"reserved": True, "reservation_id": "reserve-12345678",
                                                          "ceiling_usd": 5.0, "reserved_usd": 1.0,
                                                          "estimated_cost_usd": 0.25}},
            worker_dispatch=lambda request: calls.append(request),
            writer_validate=lambda request: {}, writer_receipt_get=lambda ident: {},
            workbench_admit=lambda request: {},
        )
    assert calls == []


def test_request_preparation_failure_precedes_dispatch_claim(lifecycle_fixture, monkeypatch):
    kwargs, _candidates, _binding = lifecycle_fixture
    store = kwargs["envelope_service"]
    calls = []
    monkeypatch.setattr(
        cultivation, "build_worker_request",
        lambda **_kwargs: (_ for _ in ()).throw(ValueError("synthetic prompt limit")),
    )

    with pytest.raises(ValueError, match="synthetic prompt limit"):
        cultivation.run_cultivation_lifecycle(
            **kwargs, execution_authorizer=authorized,
            worker_dispatch=lambda request: calls.append(request),
            writer_validate=lambda request: {}, writer_receipt_get=lambda ident: {},
            workbench_admit=lambda request: {},
        )

    assert store.claims == {}
    assert calls == []


def test_authorization_and_reservation_are_revalidated_unchanged_at_claim_boundary(lifecycle_fixture):
    kwargs, _candidates, _binding = lifecycle_fixture
    authorizations = []
    def changes_reservation(**scope):
        value = authorized(**scope)
        authorizations.append(value)
        if len(authorizations) == 2:
            value = copy.deepcopy(value)
            value["budget"]["reservation_id"] = "reserve-changed-123456"
        return value

    with pytest.raises(PermissionError, match="identity changed"):
        cultivation.run_cultivation_lifecycle(
            **kwargs, execution_authorizer=changes_reservation,
            worker_dispatch=lambda request: pytest.fail("must not dispatch"),
            writer_validate=lambda request: {}, writer_receipt_get=lambda ident: {},
            workbench_admit=lambda request: {},
        )
    assert len(authorizations) == 2
    assert kwargs["envelope_service"].claims == {}


def test_investigation_reservation_over_five_dollars_never_dispatches(lifecycle_fixture):
    kwargs, _candidates, _binding = lifecycle_fixture
    calls = []
    over_budget = authorized(**authorization_scope(kwargs))
    over_budget["budget"] = {**over_budget["budget"], "ceiling_usd": 5.01}
    with pytest.raises(PermissionError, match=r"\$5 investigation ceiling"):
        cultivation.run_cultivation_lifecycle(
            **kwargs, execution_authorizer=lambda **_: over_budget,
            worker_dispatch=lambda request: calls.append(request),
            writer_validate=lambda request: {}, writer_receipt_get=lambda ident: {},
            workbench_admit=lambda request: {},
        )
    assert calls == []


@pytest.mark.parametrize("amount", [True, float("nan"), float("inf"), -0.01])
def test_invalid_reservation_amount_never_dispatches(lifecycle_fixture, amount):
    kwargs, _candidates, _binding = lifecycle_fixture
    calls = []
    invalid = authorized(**authorization_scope(kwargs))
    invalid["budget"] = {**invalid["budget"], "estimated_cost_usd": amount}
    with pytest.raises(PermissionError, match=r"\$5 investigation ceiling"):
        cultivation.run_cultivation_lifecycle(
            **kwargs, execution_authorizer=lambda **_: invalid,
            worker_dispatch=lambda request: calls.append(request),
            writer_validate=lambda request: {}, writer_receipt_get=lambda ident: {},
            workbench_admit=lambda request: {},
        )
    assert calls == []


@pytest.mark.parametrize("failure", ["dispatch_exception", "malformed_response"])
def test_worker_ambiguous_failure_is_durably_unresolved_and_not_retried(
    lifecycle_fixture, failure,
):
    kwargs, _candidates, _binding = lifecycle_fixture
    calls = []

    def worker(request):
        calls.append("called")
        if failure == "dispatch_exception":
            raise TimeoutError("synthetic timeout")
        return {"schema": "malformed.synthetic.response"}

    result = cultivation.run_cultivation_lifecycle(
        **kwargs, execution_authorizer=authorized, worker_dispatch=worker,
        writer_validate=lambda request: {}, writer_receipt_get=lambda ident: {},
        workbench_admit=lambda request: {})
    assert result["status"] == "worker_outcome_unknown"
    assert result["stage"] == ("worker_dispatch" if failure == "dispatch_exception"
                               else "worker_response")
    assert result["retry_permitted"] is False
    assert result["dispatch_attempts"] == 1
    assert result["outcome_record"]["status"] == "marked_unresolved"
    assert kwargs["envelope_service"].unresolved_outcomes[
        result["outcome_record"]["execution_id"]] == result["stage"]
    assert calls == ["called"]
    duplicate = cultivation.run_cultivation_lifecycle(
        **kwargs, execution_authorizer=authorized,
        worker_dispatch=lambda _request: calls.append("duplicate-called"),
        writer_validate=lambda request: {}, writer_receipt_get=lambda ident: {},
        workbench_admit=lambda request: {})
    assert duplicate["status"] == "duplicate_submission_no_dispatch"
    assert duplicate["retry_permitted"] is False
    assert calls == ["called"]


def test_retained_worker_result_recovers_duplicate_claim_and_continues_downstream(lifecycle_fixture):
    kwargs, candidates, _binding = lifecycle_fixture
    calls = {"worker": 0, "writer": 0, "workbench": 0}

    def first_dispatch(_request):
        calls["worker"] += 1
        raise TimeoutError("synthetic response lost after Worker persisted result")

    first = cultivation.run_cultivation_lifecycle(
        **kwargs, execution_authorizer=authorized, worker_dispatch=first_dispatch,
        writer_validate=lambda request: {}, writer_receipt_get=lambda ident: {},
        workbench_admit=lambda request: {},
    )
    assert first["status"] == "worker_outcome_unknown"

    writer_requests = {}
    def writer(request):
        calls["writer"] += 1
        receipt_id = f"writer-receipt-{calls['writer']:02}"
        writer_requests[receipt_id] = request
        return {"status": "valid", "receipt_id": receipt_id, "persisted": True}

    def writer_get(receipt_id):
        return {"ok": True,
                "receipt": writer_receipt(writer_requests[receipt_id], receipt_id, kwargs["source_bytes"]),
                "freshness": {"state": "CURRENT"}}

    def workbench(request):
        calls["workbench"] += 1
        return {"duplicate": False, "proposal": {"id": f"proposal-{calls['workbench']:02}",
                                                   "status": "pending"}}

    def retained(**identity):
        assert identity["request_id"].startswith("wrq_")
        assert identity["authorization_id"] == "proposal-12345678"
        assert identity["reservation_id"] == "reserve-12345678"
        result = worker_response(candidates, identity["request_id"])
        return {"schema": "worker.harness-result-retention.v1",
                "request_id": identity["request_id"],
                "operation_id": kwargs["envelope_id"],
                "authorization_id": identity["authorization_id"],
                "reservation_id": identity["reservation_id"],
                "result_sha256": "a" * 64, "result": result}

    recovered = cultivation.run_cultivation_lifecycle(
        **kwargs, execution_authorizer=authorized,
        worker_dispatch=lambda _request: calls.__setitem__("worker", calls["worker"] + 100),
        worker_result_get=retained, writer_validate=writer,
        writer_receipt_get=writer_get, workbench_admit=workbench,
    )
    assert recovered["status"] == "complete_pending_author_review"
    assert recovered["worker_result_recovered"] is True
    assert recovered["dispatch_attempts"] == 0
    assert calls == {"worker": 1, "writer": 3, "workbench": 3}


def test_writer_retention_failure_stops_before_workbench(lifecycle_fixture):
    kwargs, candidates, _binding = lifecycle_fixture
    calls = {"writer": 0, "workbench": 0}

    writer_requests = {}
    def writer(request):
        calls["writer"] += 1
        if calls["writer"] == 2:
            raise OSError("synthetic receipt-store outage")
        writer_requests["writer-receipt-01"] = request
        return {"status": "valid", "receipt_id": "writer-receipt-01",
                "persisted": True}

    def writer_get(receipt_id):
        return {"ok": True, "receipt": writer_receipt(writer_requests[receipt_id], receipt_id, kwargs["source_bytes"]),
                "freshness": {"state": "CURRENT"}}

    result = cultivation.run_cultivation_lifecycle(
        **kwargs, execution_authorizer=authorized,
        worker_dispatch=lambda request: worker_response(candidates, request["request_id"]),
            writer_validate=writer, writer_receipt_get=writer_get,
        workbench_admit=lambda request: calls.__setitem__("workbench", calls["workbench"] + 1))
    assert result["status"] == "writer_retention_failed"
    assert result["retained_count"] == 1
    assert result["retry_permitted"] is False
    assert calls == {"writer": 2, "workbench": 0}


def test_workbench_failure_preserves_writer_receipts_and_does_not_retry_worker(lifecycle_fixture):
    kwargs, candidates, _binding = lifecycle_fixture
    calls = {"worker": 0, "workbench": 0}

    def worker(request):
        calls["worker"] += 1
        return worker_response(candidates, request["request_id"])

    def workbench(_request):
        calls["workbench"] += 1
        raise ConnectionError("synthetic handoff outage")

    writer_requests = {}
    writer_call = 0
    def writer(request):
        nonlocal writer_call
        writer_call += 1
        receipt_id = f"writer-receipt-{writer_call:02}"
        writer_requests[receipt_id] = request
        return {"status": "valid", "receipt_id": receipt_id, "persisted": True}

    def writer_get(receipt_id):
        return {"ok": True, "receipt": writer_receipt(writer_requests[receipt_id], receipt_id, kwargs["source_bytes"]),
                "freshness": {"state": "CURRENT"}}

    result = cultivation.run_cultivation_lifecycle(
        **kwargs, execution_authorizer=authorized, worker_dispatch=worker,
        writer_validate=writer,
        writer_receipt_get=writer_get,
        workbench_admit=workbench)
    assert result["status"] == "workbench_handoff_failed"
    assert result["retained_count"] == 3
    assert result["retry_permitted"] is False
    assert calls == {"worker": 1, "workbench": 1}


def test_stale_writer_receipt_is_not_handed_to_workbench(lifecycle_fixture):
    kwargs, candidates, _binding = lifecycle_fixture
    calls = []
    result = cultivation.run_cultivation_lifecycle(
        **kwargs, execution_authorizer=authorized,
        worker_dispatch=lambda request: worker_response(candidates, request["request_id"]),
        writer_validate=lambda _request: {"status": "valid", "receipt_id": "writer-receipt-01"},
        writer_receipt_get=lambda ident: {
            "ok": True,
            "receipt": {"receipt_id": ident, "assessment": {
                "source_identity": "PASS", "exact_span": "PASS", "candidate_delta_gate": "PASS"}},
            "freshness": {"state": "STALE"},
        },
        workbench_admit=lambda request: calls.append(request),
    )
    assert result["status"] == "writer_evaluation_rejected"
    assert result["stage"] == "writer_receipt_retrieval"
    assert calls == []


def test_writer_receipt_for_different_replacement_is_rejected(lifecycle_fixture):
    kwargs, candidates, _binding = lifecycle_fixture
    calls = []
    requests = {}
    def writer(request):
        requests["writer-receipt-01"] = request
        return {"status": "valid", "receipt_id": "writer-receipt-01", "persisted": True}
    def get_receipt(receipt_id):
        request = dict(requests[receipt_id])
        request["replacement_text"] = "different candidate"
        return {"ok": True, "receipt": writer_receipt(request, receipt_id, kwargs["source_bytes"]),
                "freshness": {"state": "CURRENT"}}
    result = cultivation.run_cultivation_lifecycle(
        **kwargs, execution_authorizer=authorized,
        worker_dispatch=lambda request: worker_response(candidates, request["request_id"]),
        writer_validate=writer, writer_receipt_get=get_receipt,
        workbench_admit=lambda request: calls.append(request))
    assert result["status"] == "writer_evaluation_rejected"
    assert calls == []


def test_learning_is_retrieved_from_existing_programme_record(lifecycle_fixture):
    learning = cultivation.load_harness_learning_context()
    assert learning["reference"].endswith("21-BOOK-LEARNING-RECORD.md")
    assert len(learning["sha256"]) == 64
    assert learning["context"] == ""
    outcome = cultivation.load_harness_learning_context(
        project_id="harness", objective_id="r1-lifecycle-contract-qualification")
    assert "r1-lifecycle-contract-qualification" in outcome["context"]
    assert "Synthetic contract test outcome" in outcome["context"]
    assert "Independent semantic/editorial evaluation is `not_run`" in outcome["context"]
    recovery = cultivation.load_harness_learning_context(
        project_id="harness", objective_id="r1-worker-result-recovery-qualification")
    assert "r1-worker-result-recovery-qualification" in recovery["context"]
    assert "Synthetic service and lifecycle qualification" in recovery["context"]
    unrelated = cultivation.load_harness_learning_context(
        project_id="harness", objective_id="another-objective-12345678")
    assert unrelated["context"] == ""


def test_independent_evaluator_contract_binds_synthetic_assessment_to_candidate(lifecycle_fixture):
    kwargs, worker_output, _binding = lifecycle_fixture
    candidate = cultivation.validate_worker_candidates(
        worker_output, source_excerpt=cultivation._cultivation_excerpt(
            kwargs["candidate_id"], kwargs["source_bytes"]),
        submission_id=kwargs["submission_id"])[0]
    request = cultivation.build_independent_evaluation_request(
        candidate_id=kwargs["candidate_id"], purpose_revision=kwargs["purpose_revision"],
        source_bytes=kwargs["source_bytes"], candidate=candidate,
        generation_request_id="worker-request-12345678",
        evaluation_request_id="evaluation-request-12345678",
        correlation_id=kwargs["correlation_id"], generation_result={
            "schema": "worker.work-result.v1", "request_id": "worker-request-12345678",
            "status": "AWAITING_ACCEPTANCE",
            "execution": {"backend": "model", "model": "opencode-go/deepseek-v4.1-flash"},
            "output": worker_output,
            "model_execution": {"status": "SUCCEEDED", "execution_id": "exec-generator-test-123",
                "model": "opencode-go/deepseek-v4.1-flash",
                "requested": {"route": cultivation.GENERATOR_ROUTE,
                              "policy": cultivation.GENERATOR_POLICY,
                              "model": "opencode-go/deepseek-v4.1-flash"},
                "observed": {"model": "deepseek-v4.1-flash",
                             "id": "opencode-go/deepseek-v4.1-flash", "family": "deepseek",
                             "family_source": "verified_mapping"}},
        })
    assert request["execution"] == {
        "backend": "model", "model": cultivation.EVALUATOR_ROUTE,
        "policy": cultivation.EVALUATOR_POLICY}
    assert request["metadata"]["dispatch_authorized"] is False
    assert request["metadata"]["worker_prior"] == {
        "models": ["opencode-go/deepseek-v4.1-flash"], "families": ["deepseek"]}
    assert re.fullmatch(r"wrq_[a-f0-9]{32}", request["request_id"])
    criteria = purpose.candidate_scope_preflight(
        candidate_id=kwargs["candidate_id"], purpose_revision=kwargs["purpose_revision"],
        candidate_effects=["candidate_artifact"])["evaluation_rubric"]
    approved_scope = purpose.candidate_scope_preflight(
        candidate_id=kwargs["candidate_id"], purpose_revision=kwargs["purpose_revision"],
        candidate_effects=["candidate_artifact"])
    assert request["metadata"]["educational_objective"] == "How to recover from failures."
    assert request["metadata"]["educational_subobjective"] == approved_scope["educational_subobjective"]
    assert request["metadata"]["evaluation_rubric"] == criteria
    scope_digest = hashlib.sha256(json.dumps({
        "educational_objective": approved_scope["educational_objective"],
        "educational_subobjective": approved_scope["educational_subobjective"],
        "evaluation_rubric": criteria,
    }, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    assert request["metadata"]["instruction_sha256"] == scope_digest
    assert approved_scope["educational_subobjective"] in request["objective"]
    assert all(criterion in request["objective"] for criterion in criteria)
    synthetic = {
        "candidate_sha256": candidate["sha256"], "overall_verdict": "mixed",
        "rubric": [{"criterion": criterion, "rating": "partial",
                    "rationale": "Synthetic qualification result."}
                   for criterion in criteria],
        "summary": "Synthetic assessment only; not an editorial recommendation.",
    }
    evaluator_result = {
        "schema": "worker.work-result.v1", "request_id": request["request_id"],
        "status": "AWAITING_ACCEPTANCE", "output": synthetic,
        "execution": {"backend": "model", "model": "opencode-go/gpt-6-luna"},
        "model_execution": {"status": "SUCCEEDED", "execution_id": "exec-synthetic-12345678",
            "requested": {"route": cultivation.EVALUATOR_ROUTE,
                          "policy": cultivation.EVALUATOR_POLICY,
                          "model": "opencode-go/gpt-6-luna"},
            "model": "opencode-go/gpt-6-luna",
            "observed": {"model": "gpt-6-luna", "id": "opencode-go/gpt-6-luna", "family": "gpt",
                         "family_source": "verified_mapping"}},
    }
    assessment = cultivation.validate_independent_evaluation(evaluator_result, request=request)
    assert assessment["candidate_sha256"] == candidate["sha256"]
    assert len(assessment["assessment_sha256"]) == 64
    assert assessment["evaluator_family"] == "gpt"
    assert len(assessment["result_sha256"]) == 64
    generation_request = cultivation.build_worker_request(
        candidate_id=kwargs["candidate_id"], purpose_revision=kwargs["purpose_revision"],
        source_bytes=kwargs["source_bytes"], authorization_ref=kwargs["envelope_id"],
        episode_id=kwargs["episode_id"], submission_id=kwargs["submission_id"],
        correlation_id=kwargs["correlation_id"],
    )
    workbench_request = cultivation.build_workbench_candidate_request(
        candidate_id=kwargs["candidate_id"], source_bytes=kwargs["source_bytes"],
        registered_root=kwargs["registered_root"], envelope_id=kwargs["envelope_id"],
        writer_receipt_id="writer-receipt-12345678",
        worker_request_id="worker-request-12345678", candidate=candidate,
        worker_request_metadata=generation_request.metadata,
        idempotency_key="idempotency-12345678", independent_assessment=assessment,
    )
    assert workbench_request["independent_evaluation_state"] == "completed"
    assert workbench_request["evaluation_candidate_sha256"] == candidate["sha256"]
    assert workbench_request["evaluation_verdict"] == "mixed"
    mismatched_metadata = {**generation_request.metadata, "educational_subobjective": "changed"}
    with pytest.raises(ValueError, match="approved objective and evaluation rubric"):
        cultivation.build_workbench_candidate_request(
            candidate_id=kwargs["candidate_id"], source_bytes=kwargs["source_bytes"],
            registered_root=kwargs["registered_root"], envelope_id=kwargs["envelope_id"],
            writer_receipt_id="writer-receipt-12345678",
            worker_request_id="worker-request-12345678", candidate=candidate,
            worker_request_metadata=mismatched_metadata,
            idempotency_key="idempotency-12345678",
        )
    altered = {**synthetic, "candidate_sha256": "0" * 64}
    with pytest.raises(ValueError, match="exact candidate digest"):
        cultivation.validate_independent_evaluation({**evaluator_result, "output": altered}, request=request)
    wrong_family = {**evaluator_result, "model_execution": {
        **evaluator_result["model_execution"], "observed": {
            "model": "deepseek/another", "family": "deepseek", "family_source": "verified_mapping"}}}
    with pytest.raises(ValueError, match="not independent"):
        cultivation.validate_independent_evaluation(wrong_family, request=request)
    with pytest.raises(ValueError, match="successful generator result's observed DeepSeek identity"):
        cultivation.build_independent_evaluation_request(
            candidate_id=kwargs["candidate_id"], purpose_revision=kwargs["purpose_revision"],
            source_bytes=kwargs["source_bytes"], candidate=candidate,
            generation_request_id="worker-request-12345678",
            evaluation_request_id="evaluation-request-12345678",
            correlation_id=kwargs["correlation_id"], generation_result={})


def test_lifecycle_dispatches_three_separately_authorized_candidate_evaluations(lifecycle_fixture):
    kwargs, candidates, _binding = lifecycle_fixture
    evaluator_calls = []
    writer_requests = {}
    workbench_bodies = []
    reservation_ids = set()

    def generation(request):
        return {**worker_response(candidates, request["request_id"]),
                "execution": {"backend": "model", "model": "opencode-go/deepseek-v4.1-flash"},
                "model_execution": {"status": "SUCCEEDED",
                    "execution_id": "exec-generation-synthetic01",
                    "requested": {"route": cultivation.GENERATOR_ROUTE,
                                  "policy": cultivation.GENERATOR_POLICY,
                                  "model": "opencode-go/deepseek-v4.1-flash"},
                    "model": "opencode-go/deepseek-v4.1-flash",
                    "observed": {"model": "deepseek-v4.1-flash",
                                 "id": "opencode-go/deepseek-v4.1-flash",
                                 "family": "deepseek", "family_source": "verified_mapping"},
                    "usage": {"input_tokens": 30, "output_tokens": 60},
                    "cost": {"amount": 0.0009, "currency": "USD",
                             "kind": "estimated", "status": "known"}}}

    def evaluator_authorizer(**scope):
        rid = "reservation-eval-" + scope["submission_id"][-1]
        reservation_ids.add(rid)
        return {**{key: scope[key] for key in (
                    "project_id", "purpose_revision", "candidate_id", "candidate_sha256",
                    "generation_request_id", "worker_request_id", "envelope_id",
                    "commission_digest", "submission_id", "correlation_id",
                    "allowed_effects", "route", "policy", "data_policy",
                    "data_disclosure_scope", "max_invocations", "max_input_tokens",
                    "max_output_tokens", "timeout_ms", "fallback", "result_retention")},
                "status": "authorized", "stage_id": "HARNESS-02B",
                "proposal_id": "proposal-12345678", "authorization_id": "proposal-12345678",
                "revoked": False, "expires_at": "2999-01-01T00:00:00+00:00",
                "budget": {"reserved": True, "reservation_id": rid,
                    "authorization_id": "proposal-12345678", "investigation_id": "proposal-12345678",
                    "submission_id": scope["submission_id"], "revoked": False,
                    "ceiling_usd": 5.0, "reserved_usd": 0.5,
                    "estimated_cost_usd": 0.00072, "cumulative_committed_usd": 2.5}}

    def evaluation_dispatch(request):
        evaluator_calls.append(request)
        rubric = purpose.candidate_scope_preflight(
            candidate_id=kwargs["candidate_id"], purpose_revision=kwargs["purpose_revision"],
            candidate_effects=["candidate_artifact"])["evaluation_rubric"]
        verdict = ["improves", "mixed", "regresses"][len(evaluator_calls) - 1]
        return {"schema": "worker.work-result.v1", "request_id": request["request_id"],
            "status": "AWAITING_ACCEPTANCE",
            "output": {"candidate_sha256": request["metadata"]["candidate_sha256"],
                "overall_verdict": verdict,
                "rubric": [{"criterion": criterion, "rating": "meets",
                            "rationale": "Synthetic evaluator evidence."} for criterion in rubric],
                "summary": "Synthetic assessment only."},
            "execution": {"backend": "model", "model": "opencode-go/gpt-6-luna"},
            "model_execution": {"status": "SUCCEEDED",
                "execution_id": f"exec-evaluator-synthetic{len(evaluator_calls):02}",
                "requested": {"route": cultivation.EVALUATOR_ROUTE,
                              "policy": cultivation.EVALUATOR_POLICY,
                              "model": "opencode-go/gpt-6-luna"},
                "model": "opencode-go/gpt-6-luna",
                "observed": {"model": "gpt-6-luna", "id": "opencode-go/gpt-6-luna", "family": "gpt",
                             "family_source": "verified_mapping"},
                "usage": {"input_tokens": 20, "output_tokens": 30},
                "cost": {"amount": 0.00072, "currency": "USD",
                         "kind": "estimated", "status": "known"}}}

    def writer(request):
        receipt_id = f"writer-eval-{len(writer_requests) + 1:02}"
        writer_requests[receipt_id] = request
        return {"status": "valid", "receipt_id": receipt_id, "persisted": True}

    result = cultivation.run_cultivation_lifecycle(
        **kwargs, execution_authorizer=authorized, worker_dispatch=generation,
        evaluator_authorizer=evaluator_authorizer, evaluator_dispatch=evaluation_dispatch,
        writer_validate=writer,
        writer_receipt_get=lambda ident: {"ok": True,
            "receipt": writer_receipt(writer_requests[ident], ident, kwargs["source_bytes"]),
            "freshness": {"state": "CURRENT"}},
        workbench_admit=lambda body: workbench_bodies.append(body) or {"proposal": {
            "id": "proposal-" + body["idempotency_key"], "status": "pending"}},
    )
    assert result["status"] == "complete_pending_author_review"
    assert result["evaluation_dispatch_attempts"] == 3
    assert [item["state"] for item in result["evaluations"]] == ["completed"] * 3
    assert len({call["request_id"] for call in evaluator_calls}) == 3
    assert len(reservation_ids) == 3
    assert [body["evaluation_verdict"] for body in workbench_bodies] == ["improves", "mixed", "regresses"]
    assert all(body["independent_evaluation_state"] == "completed" for body in workbench_bodies)
    assert all(body["evaluation_assessment"]["candidate_sha256"] == body["generation_candidate_sha256"]
               for body in workbench_bodies)


@pytest.mark.parametrize("evaluation_mode, expected_state", [
    ("missing", "unavailable"), ("invalid_result", "rejected"),
])
def test_lifecycle_preserves_unavailable_and_rejected_evaluator_outcomes(
        lifecycle_fixture, evaluation_mode, expected_state):
    kwargs, candidates, _binding = lifecycle_fixture
    generator_calls = []
    evaluator_calls = []
    workbench_bodies = []
    writer_requests = {}

    def generation(request):
        generator_calls.append(request)
        return {**worker_response(candidates, request["request_id"]),
            "execution": {"backend": "model", "model": "opencode-go/deepseek-v4.1-flash"},
            "model_execution": {"status": "SUCCEEDED", "execution_id": "exec-generator-family-123",
                "requested": {"route": cultivation.GENERATOR_ROUTE,
                              "policy": cultivation.GENERATOR_POLICY,
                              "model": "opencode-go/deepseek-v4.1-flash"},
                "model": "opencode-go/deepseek-v4.1-flash",
                "observed": {"model": "deepseek-v4.1-flash",
                             "id": "opencode-go/deepseek-v4.1-flash", "family": "deepseek",
                             "family_source": "verified_mapping"},
                "cost": {"amount": 0.0009, "currency": "USD", "kind": "estimated", "status": "known"}}}

    def writer_validate(body):
        receipt_id = f"writer-unavailable-{len(writer_requests) + 1}"
        writer_requests[receipt_id] = body
        return {"status": "valid", "receipt_id": receipt_id}

    def writer_get(receipt_id):
        return {"ok": True,
            "receipt": writer_receipt(writer_requests[receipt_id], receipt_id, kwargs["source_bytes"]),
            "freshness": {"state": "CURRENT"}}

    def evaluate_authorization(**scope):
        reservation_id = f"reservation-eval-{len(evaluator_calls) + 1}"
        values = {key: scope[key] for key in (
            "project_id", "purpose_revision", "candidate_id", "candidate_sha256",
            "generation_request_id", "worker_request_id", "envelope_id", "commission_digest",
            "submission_id", "correlation_id", "allowed_effects", "route", "policy",
            "data_policy", "data_disclosure_scope", "max_invocations", "max_input_tokens",
            "max_output_tokens", "timeout_ms", "fallback", "result_retention")}
        return {**values, "status": "authorized", "stage_id": "HARNESS-02B",
            "authorization_id": "proposal-12345678", "proposal_id": "proposal-12345678",
            "revoked": False, "expires_at": "2999-01-01T00:00:00+00:00",
            "budget": {"reserved": True, "reservation_id": reservation_id,
                "authorization_id": "proposal-12345678", "investigation_id": "proposal-12345678",
                "submission_id": scope["submission_id"], "revoked": False,
                "ceiling_usd": 5.0, "reserved_usd": 0.5,
                "estimated_cost_usd": 0.00072, "cumulative_committed_usd": 2.5}}

    def evaluator_dispatch(request):
        evaluator_calls.append(request)
        return {"schema": "worker.work-result.v1", "request_id": request["request_id"],
            "status": "AWAITING_ACCEPTANCE",
            "output": {"candidate_sha256": "0" * 64, "overall_verdict": "improves",
                       "rubric": [], "summary": "Deliberately invalid synthetic fixture."},
            "execution": {"backend": "model", "model": "opencode-go/gpt-6-luna"},
            "model_execution": {"status": "SUCCEEDED", "execution_id": "exec-evaluator-invalid-123",
                "requested": {"route": cultivation.EVALUATOR_ROUTE,
                              "policy": cultivation.EVALUATOR_POLICY,
                              "model": "opencode-go/gpt-6-luna"},
                "model": "opencode-go/gpt-6-luna",
                "observed": {"model": "gpt-6-luna", "id": "opencode-go/gpt-6-luna", "family": "gpt",
                             "family_source": "verified_mapping"},
                "cost": {"amount": 0.00072, "currency": "USD", "kind": "estimated", "status": "known"}}}

    result = cultivation.run_cultivation_lifecycle(
        **kwargs, execution_authorizer=authorized, worker_dispatch=generation,
        writer_validate=writer_validate, writer_receipt_get=writer_get,
        evaluator_authorizer=(None if evaluation_mode == "missing" else evaluate_authorization),
        evaluator_dispatch=(None if evaluation_mode == "missing" else evaluator_dispatch),
        workbench_admit=lambda body: workbench_bodies.append(body) or {"proposal": {
            "id": "proposal-" + body["idempotency_key"], "status": "pending"}},
    )
    assert result["status"] == "complete_pending_author_review"
    assert len(generator_calls) == 1
    assert len(evaluator_calls) == (0 if evaluation_mode == "missing" else 3)
    assert [item["state"] for item in result["evaluations"]] == [expected_state] * 3
    assert [body["independent_evaluation_state"] for body in workbench_bodies] == [expected_state] * 3
    assert result["author_decision"] == "pending"
    assert result["canonical_source_mutation"] is False
