"""Deterministic R1 lifecycle qualification using synthetic service ports."""
from __future__ import annotations

import copy
import hashlib

import pytest

from mission_control import harness_book_purpose as purpose
from mission_control import harness_cultivation as cultivation


@pytest.fixture
def lifecycle_fixture(monkeypatch):
    candidate_id = "candidate-17-durable-journal"
    source_bytes = "\n".join("Synthetic source sentence." for _ in range(419)).encode()
    bindings = copy.deepcopy(purpose.CANDIDATE_BINDINGS)
    bindings[candidate_id].update({
        "source_sha256": hashlib.sha256(source_bytes).hexdigest(),
        "source_path": "content/books/harness/03-chapter.md",
        "writer_chapter_path": "books/harness/03-chapter.md",
    })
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
        def list_envelopes(self, *, episode_id, limit):
            assert (episode_id, limit) == (self.episode_id, 500)
            return self.envelopes

        def list_objectives(self, *, episode_id, limit):
            assert (episode_id, limit) == (self.episode_id, 500)
            return self.objectives

    store = Store()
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
        envelope_service=store, intent_service=store, envelope_id=envelope_id,
        episode_id=episode_id, objective_id=objective_id,
        submission_id="submission-12345678", correlation_id="correlation-12345678",
    )
    return kwargs, candidates, bindings[candidate_id]


def authorized(**_scope):
    return {"status": "authorized", "stage_id": "HARNESS-02B",
            "authorization_id": "approval-12345678", "allowed_effects": ["candidate_artifact"],
            "budget": {"reserved": True, "reservation_id": "reserve-12345678",
                       "ceiling_usd": 5.0, "reserved_usd": 1.0, "estimated_cost_usd": 0.25}}


def test_complete_lifecycle_reaches_only_pending_workbench_candidates(lifecycle_fixture):
    kwargs, candidates, _binding = lifecycle_fixture
    calls = {"worker": 0, "writer": 0, "workbench": 0}

    def worker(request):
        calls["worker"] += 1
        assert request["metadata"]["dispatch_authorized"] is True
        assert request["metadata"]["execution_authorization_id"] == "approval-12345678"
        assert request["metadata"]["cost_reservation_id"] == "reserve-12345678"
        assert request["metadata"]["learning_record_ref"].endswith("21-BOOK-LEARNING-RECORD.md")
        return {"request_id": "wrq_1234567890abcdef", "result": candidates}

    def writer(request):
        calls["writer"] += 1
        return {"status": "valid", "receipt_id": f"writer-receipt-{calls['writer']:02}",
                "persisted": True}

    def writer_get(receipt_id):
        return {"ok": True, "receipt": {"receipt_id": receipt_id, "assessment": {
                    "source_identity": "PASS", "exact_span": "PASS", "candidate_delta_gate": "PASS"}},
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
    assert len(result["writer_receipts"]) == len(result["workbench_proposals"]) == 3
    assert len(result["evidence"]) == 11
    assert calls == {"worker": 1, "writer": 3, "workbench": 3}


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


def test_investigation_reservation_over_five_dollars_never_dispatches(lifecycle_fixture):
    kwargs, _candidates, _binding = lifecycle_fixture
    calls = []
    over_budget = authorized()
    over_budget["budget"] = {**over_budget["budget"], "ceiling_usd": 5.01}
    with pytest.raises(PermissionError, match=r"\$5 investigation ceiling"):
        cultivation.run_cultivation_lifecycle(
            **kwargs, execution_authorizer=lambda **_: over_budget,
            worker_dispatch=lambda request: calls.append(request),
            writer_validate=lambda request: {}, writer_receipt_get=lambda ident: {},
            workbench_admit=lambda request: {},
        )
    assert calls == []


def test_worker_ambiguous_failure_is_not_retried(lifecycle_fixture):
    kwargs, _candidates, _binding = lifecycle_fixture
    calls = []

    def worker(_request):
        calls.append("called")
        raise TimeoutError("synthetic timeout")

    result = cultivation.run_cultivation_lifecycle(
        **kwargs, execution_authorizer=authorized, worker_dispatch=worker,
        writer_validate=lambda request: {}, writer_receipt_get=lambda ident: {},
        workbench_admit=lambda request: {})
    assert result["status"] == "worker_outcome_unknown"
    assert result["retry_permitted"] is False
    assert result["dispatch_attempts"] == 1
    assert calls == ["called"]


def test_writer_retention_failure_stops_before_workbench(lifecycle_fixture):
    kwargs, candidates, _binding = lifecycle_fixture
    calls = {"writer": 0, "workbench": 0}

    def writer(_request):
        calls["writer"] += 1
        if calls["writer"] == 2:
            raise OSError("synthetic receipt-store outage")
        return {"status": "valid", "receipt_id": "writer-receipt-01",
                "persisted": True}

    def writer_get(receipt_id):
        return {"ok": True, "receipt": {"receipt_id": receipt_id, "assessment": {
                    "source_identity": "PASS", "exact_span": "PASS", "candidate_delta_gate": "PASS"}},
                "freshness": {"state": "CURRENT"}}

    result = cultivation.run_cultivation_lifecycle(
        **kwargs, execution_authorizer=authorized,
        worker_dispatch=lambda _request: {"request_id": "wrq_1234567890abcdef", "result": candidates},
            writer_validate=writer, writer_receipt_get=writer_get,
        workbench_admit=lambda request: calls.__setitem__("workbench", calls["workbench"] + 1))
    assert result["status"] == "writer_retention_failed"
    assert result["retained_count"] == 1
    assert result["retry_permitted"] is False
    assert calls == {"writer": 2, "workbench": 0}


def test_workbench_failure_preserves_writer_receipts_and_does_not_retry_worker(lifecycle_fixture):
    kwargs, candidates, _binding = lifecycle_fixture
    calls = {"worker": 0, "workbench": 0}

    def worker(_request):
        calls["worker"] += 1
        return {"request_id": "wrq_1234567890abcdef", "result": candidates}

    def workbench(_request):
        calls["workbench"] += 1
        raise ConnectionError("synthetic handoff outage")

    def writer_get(receipt_id):
        return {"ok": True, "receipt": {"receipt_id": receipt_id, "assessment": {
                    "source_identity": "PASS", "exact_span": "PASS", "candidate_delta_gate": "PASS"}},
                "freshness": {"state": "CURRENT"}}

    result = cultivation.run_cultivation_lifecycle(
        **kwargs, execution_authorizer=authorized, worker_dispatch=worker,
        writer_validate=lambda request: {"status": "valid", "receipt_id": "writer-receipt-01",
                                         "persisted": True},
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
        worker_dispatch=lambda _request: {"request_id": "wrq_1234567890abcdef", "result": candidates},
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


def test_learning_is_retrieved_from_existing_programme_record(lifecycle_fixture):
    learning = cultivation.load_harness_learning_context()
    assert learning["reference"].endswith("21-BOOK-LEARNING-RECORD.md")
    assert len(learning["sha256"]) == 64
    assert "Ambiguous Worker outcomes" in learning["context"]
