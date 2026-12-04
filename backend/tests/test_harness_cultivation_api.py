from __future__ import annotations

import copy
import hashlib

from fastapi import FastAPI
from fastapi.testclient import TestClient

from mission_control import harness_book_purpose as purpose
from mission_control import harness_cultivation as cultivation
from mission_control.api import harness
from mission_control.work_observation.envelopes import EnvelopeService


def test_execute_api_invokes_existing_coordinator_with_server_owned_synthetic_ports(
        monkeypatch, tmp_path):
    candidate_id = "candidate-17-durable-journal"
    source_bytes = b"synthetic passage\n" * 500
    bindings = copy.deepcopy(purpose.CANDIDATE_BINDINGS)
    bindings[candidate_id].update({
        "source_sha256": hashlib.sha256(source_bytes).hexdigest(),
        "source_path": "content/books/harness/17-chapter.md",
    })
    root = tmp_path / "registered"
    path = root / bindings[candidate_id]["source_path"]
    path.parent.mkdir(parents=True)
    path.write_bytes(source_bytes)
    monkeypatch.setattr(purpose, "CANDIDATE_BINDINGS", bindings)
    monkeypatch.setattr(cultivation, "CANDIDATE_BINDINGS", bindings)
    monkeypatch.setattr(harness, "CANDIDATE_BINDINGS", bindings)

    episode_id = "episode-12345678"
    objective_id = "objective-12345678"
    envelope_id = "envelope-12345678"
    authorization_ref = "human:owner:synthetic-test"
    scope = cultivation.cultivation_envelope_scope(
        candidate_id=candidate_id, purpose_revision="1.0.0")
    objective_text = "Synthetic coordinator integration test."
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

    class Rows:
        def all(self):
            return []

    class Session:
        def get(self, model, key):
            assert model is not None and key == "harness"
            return type("Project", (), {"id": "harness", "kind": "book"})()

        def scalar(self, _query):
            return type("Book", (), {"project_id": "harness",
                                      "manuscript_paths": [str(root)]})()

        def execute(self, _query):
            return Rows()

    class Authority:
        def list_envelopes(self, **_kwargs):
            return [envelope]

        def list_objectives(self, **_kwargs):
            return [{"id": objective_id, "status": "current", "text": objective_text}]

    authority = Authority()
    observed = {"authorizations": 0, "dispatches": 0}

    def runtime(**kwargs):
        def authorization(**_scope):
            observed["authorizations"] += 1
            return {"status": "missing"}

        return cultivation.run_cultivation_lifecycle(
            **kwargs,
            execution_authorizer=authorization,
            worker_dispatch=lambda _body: observed.__setitem__("dispatches", 1),
            writer_validate=lambda _body: {},
            writer_receipt_get=lambda _ident: {},
            workbench_admit=lambda _body: {},
        )

    app = FastAPI()
    app.include_router(harness.router)
    app.state.harness_cultivation_runtime = runtime
    app.state.envelope_service = authority
    app.state.intent_service = authority
    app.dependency_overrides[harness.get_session] = lambda: Session()

    response = TestClient(app).post("/api/harness/cultivation/execute", json={
        "candidate_id": candidate_id,
        "purpose_revision": "1.0.0",
        "envelope_id": envelope_id,
        "episode_id": episode_id,
        "objective_id": objective_id,
        "submission_id": "submission-12345678",
        "correlation_id": "correlation-12345678",
    })

    assert response.status_code == 409
    assert response.json()["detail"]["code"] == "CULTIVATION_PREFLIGHT_REJECTED"
    assert observed == {"authorizations": 1, "dispatches": 0}, response.text


def test_six_call_plan_requires_exactly_three_dollars_before_owner_record_lookup():
    operations = []
    for kind, route, policy, estimated in (
            ("route_probe", "default_deepseek_go", "harness.cultivation.generator", 0.0001536),
            ("route_probe", "default_luna_go", "harness.cultivation.evaluator", 0.00072),
            ("generation", "default_deepseek_go", "harness.cultivation.generator", 0.0009),
            ("evaluation", "default_luna_go", "harness.cultivation.evaluator", 0.00072),
            ("evaluation", "default_luna_go", "harness.cultivation.evaluator", 0.00072),
            ("evaluation", "default_luna_go", "harness.cultivation.evaluator", 0.00072)):
        index = len(operations)
        operations.append({
            "operation_kind": kind,
            "submission_id": f"submission-{index:02}-12345678",
            "correlation_id": f"correlation-{index:02}-12345678",
            "route": route, "policy": policy,
            "estimated_cost_usd": estimated, "reserved_usd": 0.50,
        })

    class Query:
        def filter_by(self, **_kwargs): return self
        def with_for_update(self): return self
        def first(self): return None

    class Session:
        def __enter__(self): return self
        def __exit__(self, *_args): return None
        def query(self, _model): return Query()

    class Database:
        def session(self): return Session()

    service = EnvelopeService(Database())
    result = service.provision_harness_cultivation_reservations(
        proposal_id="proposal-12345678", envelope_id="envelope-12345678",
        operations=operations, expires_at="2999-01-01T00:00:00+00:00")
    assert result["status"] == "rejected"
    assert result["error"] == "current approved HARNESS proposal and active 02B envelope are required"

    operations[0]["reserved_usd"] = 0.49
    result = service.provision_harness_cultivation_reservations(
        proposal_id="proposal-12345678", envelope_id="envelope-12345678",
        operations=operations, expires_at="2999-01-01T00:00:00+00:00")
    assert result["status"] == "rejected"
    assert "exactly $0.50" in result["error"]
