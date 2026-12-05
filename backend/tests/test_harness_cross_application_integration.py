"""Synthetic end-to-end HARNESS R1 integration across Mission, Worker, Writer and Workbench.

This is deliberately long: it mounts the real owner routes and isolated stores,
including an actual Worker HTTP server loaded with a synthetic result. It never
calls a model provider or touches a registered corpus.
"""
from __future__ import annotations

import copy
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import pytest
import httpx
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from mission_control import harness_book_purpose as purpose
from mission_control import harness_cultivation as cultivation
from mission_control.harness_worker_results import retained_result_getter

pytestmark = [pytest.mark.long]


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def init_synthetic_repository(root: Path, chapter: Path) -> None:
    commands = [
        ["init", "-q"],
        ["config", "user.email", "harness-fixture@example.invalid"],
        ["config", "user.name", "Harness fixture"],
        ["add", str(chapter.relative_to(root))],
        ["commit", "-qm", "isolated synthetic baseline"],
    ]
    for args in commands:
        subprocess.run(["git", "-C", str(root), *args], check=True,
                       capture_output=True, text=True, timeout=5)


class SyntheticWorkerHTTP:
    """Real Worker HTTP/retention with an in-process deterministic provider."""

    def __init__(self, tmp_path: Path, generation_output: dict):
        self.worker_root = Path(r"C:\Projects\worker")
        self.script = self.worker_root / "tests" / "fixtures" / "harness-retention-http-server.ts"
        self.retention_dir = tmp_path / "worker-retained-results"
        self.fixture_path = tmp_path / "worker-retention-fixture.json"
        self.ready_path = tmp_path / "worker-retention-ready.json"
        self.key = "synthetic-test-key-long-enough-123456"
        self.fixture_path.write_text(json.dumps({"generation_output": generation_output}), encoding="utf-8")
        self.process = None
        self.base_url = None
        self.recovered_records = []
        self.start()

    def start(self):
        if self.process is not None and self.process.poll() is None:
            return
        self.ready_path.unlink(missing_ok=True)
        env = os.environ.copy()
        env["WORKER_HARNESS_RESULT_RETENTION_DIR"] = str(self.retention_dir)
        env["WORKER_HARNESS_RESULT_RETENTION_KEY"] = self.key
        self.process = subprocess.Popen(
            ["bun", str(self.script), str(self.fixture_path), str(self.ready_path)],
            cwd=str(self.worker_root), env=env, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, text=True,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        deadline = time.monotonic() + 8
        while time.monotonic() < deadline and self.process.poll() is None and not self.ready_path.exists():
            time.sleep(0.025)
        if not self.ready_path.exists():
            stdout, stderr = self.process.communicate(timeout=3)
            raise RuntimeError(f"isolated Worker HTTP server failed to start: {stdout}\n{stderr}")
        ready = json.loads(self.ready_path.read_text(encoding="utf-8"))
        self.base_url = f"http://{ready['host']}:{ready['port']}"

    def dispatch_and_lose_response(self, payload):
        self.start()
        response = httpx.post(f"{self.base_url}/v1/work", json=payload,
                              timeout=10, trust_env=False)
        if response.status_code != 200:
            raise RuntimeError(f"Worker rejected synthetic request: {response.status_code} {response.text}")
        result = response.json()
        route = payload["execution"]["model"]
        policy = payload["execution"]["policy"]
        identity_errors = cultivation.worker_model_identity_errors(
            result, request_id=payload["request_id"], route=route, policy=policy)
        assert identity_errors == [], identity_errors
        stop_fixture_process(self.process)
        raise TimeoutError("synthetic response lost after actual Worker retained the result")

    def result_get(self, *, request_id, operation_id, authorization_id, reservation_id):
        self.start()
        getter = retained_result_getter(base_url=self.base_url, key=self.key)
        record = getter(request_id=request_id, operation_id=operation_id,
                        authorization_id=authorization_id, reservation_id=reservation_id)
        self.recovered_records.append(record)
        return record

    def stop(self):
        if self.process is not None:
            stop_fixture_process(self.process)


def start_worker_retention_server(tmp_path: Path, generation_output: dict):
    """Compatibility wrapper for focused HTTP recovery checks."""
    fixture = SyntheticWorkerHTTP(tmp_path, generation_output)
    return fixture.process, fixture.result_get


def stop_fixture_process(process: subprocess.Popen) -> None:
    if process.poll() is None:
        process.terminate()
    try:
        process.communicate(timeout=3)
    except subprocess.TimeoutExpired:
        process.kill()
        process.communicate(timeout=3)


def synthetic_worker_candidate(fixture, source_bytes: bytes):
    output = {"candidates": [
        {"text": fixture["candidate_text"],
         "rationale": "Synthetic clarity improvement."},
        {"text": "Every event stays in a clear record within the archive.",
         "rationale": "Synthetic emphasis on the archive."},
        {"text": "The archive records each event in a quiet and clear way.",
         "rationale": "Synthetic alternative with direct phrasing."},
    ]}
    return cultivation.validate_worker_candidates(
        output,
        source_excerpt=cultivation._cultivation_excerpt(
            fixture["candidate_id"], source_bytes),
        submission_id="submission-12345678",
    )[0]


class _DeterministicValidation:
    """Synthetic deterministic validation result; no editorial model is called."""

    def get_validation_version(self, *, profile="preflight"):
        return "synthetic-validation-v1"

    def validate_text_to_report(self, *, text, source_name, profile, persist_report=False):
        return SimpleNamespace(
            id="synthetic-report", source_hash=sha(text), profile=profile,
            validation_version="synthetic-validation-v1", status="pass",
            decision="allow", gate="pass", coverage=1.0, findings=[],
        )


class _WriterValidationDomain:
    def __init__(self, service):
        self.service = service

    def validate_editorial_candidate(self, request, *, path, canonical_chapter_id):
        return self.service.validate(request, path=path,
                                     canonical_chapter_id=canonical_chapter_id)

    def get_editorial_candidate_receipt(self, receipt_id):
        return self.service.receipt_store.get(receipt_id)


@pytest.fixture
def integrated_apps(tmp_path, monkeypatch):
    # All three owners resolve the same isolated source file, but each retains
    # its actual binding, route, persistence and chapter parsing behavior.
    candidate_id = "candidate-17-durable-journal"
    registered_root = tmp_path / "registered-book"
    content = registered_root / "content"
    chapter = content / "books" / "harness" / "03-chapter.md"
    chapter.parent.mkdir(parents=True)
    paragraph = ("A quiet record keeps each event clear — café, naïve, and 🧭.\u2028"
                 "The Unicode separator remains paragraph content.\n"
                 "The second line stays in this paragraph.")

    bindings = copy.deepcopy(purpose.CANDIDATE_BINDINGS)
    bindings[candidate_id].update({
        "source_path": "content/books/harness/03-chapter.md",
        "writer_chapter_path": "books/harness/03-chapter.md",
        "start_line": 1,
        "end_line": 2,
    })
    monkeypatch.setattr(purpose, "CANDIDATE_BINDINGS", bindings)
    monkeypatch.setattr(cultivation, "CANDIDATE_BINDINGS", bindings)

    # Writer reads its project registry from an isolated temporary YAML file.
    registry = tmp_path / "writer-projects.yaml"
    registry.write_text(
        "projects:\n"
        "  harness:\n"
        "    id: harness\n"
        "    name: Isolated harness fixture\n"
        f"    project_root: {registered_root.as_posix()}\n"
        "    content_dir: content\n"
        f"    status_dir: {(tmp_path / 'writer-status').as_posix()}\n"
        "    profile: technical\n",
        encoding="utf-8",
    )
    monkeypatch.setenv("WRITER_PROJECTS_FILE", str(registry))

    # Writer's immutable receipt store uses an isolated SQLite database. Only
    # the explicit receipt table is created; production database/migrations are
    # not involved.
    from writer_runtime.domains.validation.candidate_receipt_store import (
        EditorialCandidateReceiptStore,
    )
    from writer_runtime.domains.validation.editorial_candidate import (
        EditorialCandidateValidationService,
        EditorialCandidateValidationRequest,
    )
    from writer_runtime.domains.validation.orm import (
        EditorialCandidateValidationORM,
    )
    from writer_web.routes.editorial_candidates import router as writer_router

    writer_engine = create_engine(f"sqlite:///{(tmp_path / 'writer.sqlite').as_posix()}")
    EditorialCandidateValidationORM.__table__.create(writer_engine)
    WriterSession = sessionmaker(bind=writer_engine, expire_on_commit=False)
    writer_domain = EditorialCandidateValidationService(
        validation=_DeterministicValidation(),
        receipt_store=EditorialCandidateReceiptStore(WriterSession),
    )
    writer_app = FastAPI()
    writer_app.state.runtime = SimpleNamespace(validation=_WriterValidationDomain(writer_domain))
    writer_app.include_router(writer_router)

    from workbench.app import create_app as create_workbench_app
    from workbench.config import Settings
    wb_home = tmp_path / "workbench-home"
    wb_settings = Settings(
        home=wb_home, book_root=registered_root,
        pi_command=None,
        chat_prompt=Path(r"C:\Projects\workbench\prompts\chat-system.md"),
        score_prompt=Path(r"C:\Projects\workbench\prompts\score-system.md"),
        writer_url=None, project_id="harness", run_store="files",
        database_url=None, eventbus_endpoint=None,
        books_root=tmp_path, book_explicit=True, books_explicit=True,
    )

    return {
        "candidate_id": candidate_id, "registered_root": registered_root,
        "chapter": chapter, "paragraph": paragraph,
        "candidate_text": "The archive keeps every event in a clear, quiet record.",
        "writer_app": writer_app, "writer_engine": writer_engine,
        "WriterSession": WriterSession, "WriterRequest": EditorialCandidateValidationRequest,
        "workbench_app": create_workbench_app, "workbench_settings": wb_settings,
        "home": wb_home, "tmp_path": tmp_path,
    }


@pytest.mark.parametrize("newline", [b"\n", b"\r\n"], ids=["lf", "crlf"])
def test_synthetic_candidate_reaches_durable_pending_proposal_without_source_write(
    integrated_apps, newline,
):
    fixture = integrated_apps
    source_bytes = (fixture["paragraph"] + "\n\nTrailing text remains.\n").replace(
        "\n", newline.decode("ascii")
    ).encode("utf-8")
    fixture["chapter"].write_bytes(source_bytes)
    init_synthetic_repository(fixture["registered_root"], fixture["chapter"])
    binding = purpose.CANDIDATE_BINDINGS[fixture["candidate_id"]]
    # The frozen source digest intentionally denotes raw registered bytes.
    binding["source_sha256"] = hashlib.sha256(source_bytes).hexdigest()
    candidate = synthetic_worker_candidate(fixture, source_bytes)

    writer_request = cultivation.build_writer_candidate_request(
        candidate_id=fixture["candidate_id"], purpose_revision="1.0.0",
        source_bytes=source_bytes, authorization_ref="envelope-12345678",
        worker_request_id="worker-request-12345678", candidate=candidate,
    )
    body = fixture["WriterRequest"].model_validate(writer_request).model_dump(mode="json")
    before = fixture["chapter"].read_bytes()
    with TestClient(fixture["writer_app"]) as writer_client:
        created = writer_client.post("/api/editorial-candidate-validations", json=body)
        assert created.status_code == 200, created.text
        receipt = created.json()["receipt"]
        assert receipt["candidate"]["span"]["start"] == writer_request["start"]
        assert receipt["candidate"]["span"]["end"] == writer_request["end"]
        fetched = writer_client.get(
            f"/api/editorial-candidate-validations/{receipt['receipt_id']}",
            params={"project_id": "harness", "chapter": writer_request["chapter"]},
        )
        assert fetched.status_code == 200, fetched.text
        assert fetched.json()["freshness"]["state"] == "CURRENT"
        matches = cultivation._writer_receipt_matches_request(
            fetched.json()["receipt"], writer_request,
            worker_request_id="worker-request-12345678", source_bytes=source_bytes,
        )
        assert matches
    assert fixture["chapter"].read_bytes() == before

    workbench_body = cultivation.build_workbench_candidate_request(
        candidate_id=fixture["candidate_id"], source_bytes=source_bytes,
        registered_root=fixture["registered_root"], envelope_id="envelope-12345678",
        writer_receipt_id=receipt["receipt_id"],
        worker_request_id="worker-request-12345678", candidate=candidate,
        idempotency_key="integration-12345678",
    )
    app = fixture["workbench_app"](fixture["workbench_settings"])
    with TestClient(app, client=("127.0.0.1", 50000)) as workbench_client:
        opened = workbench_client.post(
            "/api/conversations", json={"chapter": str(fixture["chapter"])})
        assert opened.status_code == 200, opened.text
        admitted = workbench_client.post(
            "/api/review-studio/service-candidates", json=workbench_body,
            headers={"X-Review-Studio-Service-Caller": "mission-control"},
        )
        assert admitted.status_code == 200, admitted.text
        proposal = admitted.json()["proposal"]
        assert proposal["status"] == "pending"
        assert proposal["origin"] == "mission-review-studio-worker@1"
        expected_original = fixture["paragraph"].replace("\n", newline.decode("ascii"))
        assert proposal["original"] == expected_original
        assert proposal["replacement"] == candidate["text"]
        assert proposal["provenance"]["source"]["repository_revision"]
        assert fixture["chapter"].read_bytes() == before
        conversation_id = admitted.json()["conversation_id"]
        proposal_id = proposal["id"]

    restarted_app = fixture["workbench_app"](fixture["workbench_settings"])
    with TestClient(restarted_app, client=("127.0.0.1", 50000)) as recovered_client:
        recovered = recovered_client.get(f"/api/conversations/{conversation_id}")
        assert recovered.status_code == 200, recovered.text
        assert any(p["id"] == proposal_id and p["status"] == "pending"
                   for p in recovered.json()["proposals"])
    assert fixture["chapter"].read_bytes() == before


def test_recovered_synthetic_worker_result_completes_actual_writer_workbench_flow(integrated_apps, request, runtime):
    fixture = integrated_apps
    source_bytes = (fixture["paragraph"] + "\n\nTrailing text remains.\n").encode("utf-8")
    fixture["chapter"].write_bytes(source_bytes)
    init_synthetic_repository(fixture["registered_root"], fixture["chapter"])
    binding = purpose.CANDIDATE_BINDINGS[fixture["candidate_id"]]
    binding["source_sha256"] = hashlib.sha256(source_bytes).hexdigest()

    episode_id = "episode-integration-12345678"
    objective_id = "r1-worker-result-recovery-qualification"
    envelope_id = "envelope-integration-12345678"
    imported_finding_id = "wf:imported:synthetic-integration-worker-recovery"
    scope = cultivation.cultivation_envelope_scope(
        candidate_id=fixture["candidate_id"], purpose_revision="1.0.0")
    objective_text = "Retain candidates for author review without applying manuscript changes."
    authorization_ref = "human:owner:synthetic-integration-approval"
    digest = cultivation.commission_digest_of(
        objective_text, [], scope, cultivation.ENVELOPE_ACCEPTANCE,
        authorization_ref, [], cultivation.ENVELOPE_ACCEPTANCE_POLICY)
    envelope = {
        "id": envelope_id, "episode_id": episode_id, "status": "active",
        "objective_ref": objective_id,
        "programme_id": cultivation.ENVELOPE_PROGRAMME_ID,
        "stage_id": cultivation.ENVELOPE_STAGE_ID,
        "requirement_refs": [], "repositories": [],
        "originating_findings": [binding["finding_id"]],
        "acceptance_policy_ref": cultivation.ENVELOPE_ACCEPTANCE_POLICY,
        "authorization_ref": authorization_ref, "commission_digest": digest,
    }

    from mission_control import models as orm
    from mission_control.persistence.db import Database
    from mission_control.persistence.migrations import apply_migrations
    from mission_control.work_observation.extract import ExtractionService
    from mission_control.work_observation.envelopes import EnvelopeService, commission_digest_of
    from mission_control.work_observation.proposals import scope_hash_of

    database = Database(runtime)
    apply_migrations(database)
    store = EnvelopeService(database)
    intents = ExtractionService(database, fixture["tmp_path"] / "no-opencode-source.sqlite")
    proposal_id = "proposal-integration-12345678"
    scope_hash = scope_hash_of("REQUEST_USER_DECISION", scope,
                               "No live inference or manuscript mutation in R1.",
                               cultivation.ENVELOPE_ACCEPTANCE, 1)
    authorization_ref = f"proposal:{proposal_id}@v1:{scope_hash}"
    with database.session() as session:
        proposal = orm.WoProposal(
            id=proposal_id, episode_id=episode_id, project_key="harness",
            action_category="REQUEST_USER_DECISION", objective=objective_text,
            scope=scope, exclusions="No live inference or manuscript mutation in R1.",
            acceptance_criteria=cultivation.ENVELOPE_ACCEPTANCE,
            status="approved", version=1, scope_hash=scope_hash)
        session.add(proposal)
        session.add(orm.WoProposalEvent(
            id="event-integration-owner", proposal_id=proposal_id,
            from_status="ready_for_review", to_status="approved",
            actor="owner", reason="isolated synthetic fixture only"))
        imported_refs = [
            f"writer-finding:{binding['finding_id']}",
            f"writer-report:{binding['report_id']}@sha256:{binding['report_sha256']}",
            (f"source:{binding['chapter_id']}@sha256:{binding['source_sha256']}"
             f"#L{binding['start_line']}-L{binding['end_line']}"),
            f"writer-report-fingerprint:{binding['report_fingerprint']}",
        ]
        session.add(orm.WoFinding(
            id=imported_finding_id, episode_id=episode_id,
            kind="imported_editorial_evidence", severity="moderate",
            status="suspected", title="Synthetic Writer finding",
            rationale="Source-bound fixture evidence", evidence_refs=imported_refs,
            next_action="Use exact imported evidence.", closure_evidence=""))
        session.add(orm.WoProposalFinding(
            proposal_id=proposal_id, finding_id=imported_finding_id))
        session.add(orm.WoEpisode(
            id=episode_id, project_key="harness", title="Synthetic R1 fixture",
            kind="task", status="established"))
        session.add(orm.WoObjective(
            id=objective_id, episode_id=episode_id, text=objective_text,
            authority="explicit_user", status="current", version=1))
        session.add(orm.WoWorkEnvelope(
            id=envelope_id, episode_id=episode_id,
            programme_id=cultivation.ENVELOPE_PROGRAMME_ID,
            stage_id=cultivation.ENVELOPE_STAGE_ID, objective_ref=objective_id,
            requirement_refs=[], repositories=[],
                originating_findings=[imported_finding_id],
            acceptance_policy_ref=cultivation.ENVELOPE_ACCEPTANCE_POLICY,
            authorization_ref=authorization_ref,
            commission_digest=cultivation.commission_digest_of(
                objective_text, [], scope, cultivation.ENVELOPE_ACCEPTANCE,
                authorization_ref, [], cultivation.ENVELOPE_ACCEPTANCE_POLICY),
            status="active"))
    operations = [{
        "submission_id": ("submission-integration-12345678" if index == 1
                          else f"submission-integration-12345678:evaluation:{index - 1}"),
        "correlation_id": ("correlation-integration-12345678" if index == 1
                           else f"correlation-integration-12345678:evaluation:{index - 1}"),
        "route": "default_deepseek_go" if index == 1 else "default_luna_go",
        "policy": cultivation.GENERATOR_POLICY if index == 1 else cultivation.EVALUATOR_POLICY,
        "estimated_cost_usd": 0.0009 if index == 1 else 0.00072,
        "reserved_usd": 0.5,
    } for index in range(1, 5)]
    provisioned = store.provision_harness_cultivation_reservations(
        proposal_id=proposal_id, envelope_id=envelope_id, operations=operations,
        expires_at="2999-01-01T00:00:00+00:00")
    assert provisioned["status"] == "provisioned"
    source_excerpt = cultivation._cultivation_excerpt(fixture["candidate_id"], source_bytes)
    worker_output = {"candidates": [
        {"text": fixture["candidate_text"], "rationale": "Synthetic clarity improvement."},
        {"text": "Every event stays in a clear record within the archive.",
         "rationale": "Synthetic emphasis on the archive."},
        {"text": "The archive records each event in a quiet and clear way.",
         "rationale": "Synthetic alternative with direct phrasing."},
    ]}
    observed_result = {}
    dispatch_calls = []

    def authorize(**request):
        reservation_id, reservation = next(
            (ident, value) for ident, value in provisioned["reservations"].items()
            if value["submission_id"] == request["submission_id"])
        grant = {key: value for key, value in request.items()}
        grant.update({"status": "authorized", "stage_id": "HARNESS-02B",
                      "authorization_id": proposal_id,
                      "proposal_id": proposal_id, "revoked": False,
                      "expires_at": "2999-01-01T00:00:00+00:00",
                      "budget": {"reserved": True, "reservation_id": reservation_id,
                                 "authorization_id": proposal_id,
                                 "investigation_id": proposal_id,
                                 "submission_id": request["submission_id"], "revoked": False,
                                 "ceiling_usd": 5.0, "reserved_usd": reservation["reserved_usd"],
                                 "cumulative_committed_usd": 2.0,
                                 "estimated_cost_usd": reservation["estimated_cost_usd"]}})
        return grant

    worker = SyntheticWorkerHTTP(fixture["tmp_path"], worker_output)
    request.addfinalizer(worker.stop)

    def lost_worker_response(payload):
        dispatch_calls.append(payload["request_id"])
        return worker.dispatch_and_lose_response(payload)

    writer_client = TestClient(fixture["writer_app"])
    wb_app = fixture["workbench_app"](fixture["workbench_settings"])
    wb_client = TestClient(wb_app, client=("127.0.0.1", 50000))
    opened = wb_client.post("/api/conversations", json={"chapter": str(fixture["chapter"])})
    assert opened.status_code == 200, opened.text
    before = fixture["chapter"].read_bytes()

    def writer_validate(request):
        body = fixture["WriterRequest"].model_validate(request).model_dump(mode="json")
        response = writer_client.post("/api/editorial-candidate-validations", json=body)
        assert response.status_code == 200, response.text
        receipt_id = response.json()["receipt"]["receipt_id"]
        return {"status": "valid", "receipt_id": receipt_id, "persisted": True}

    def writer_receipt_get(receipt_id):
        response = writer_client.get(
            f"/api/editorial-candidate-validations/{receipt_id}",
            params={"project_id": "harness", "chapter": "books/harness/03-chapter.md"})
        if response.status_code != 200:
            return {"ok": False}
        return {"ok": True, "receipt": response.json()["receipt"],
                "freshness": response.json()["freshness"]}

    def workbench_admit(body):
        response = wb_client.post(
            "/api/review-studio/service-candidates", json=body,
            headers={"X-Review-Studio-Service-Caller": "mission-control"})
        assert response.status_code == 200, response.text
        return response.json()

    kwargs = {
        "candidate_id": fixture["candidate_id"], "purpose_revision": "1.0.0",
        "source_bytes": source_bytes, "registered_root": fixture["registered_root"],
        "envelope_service": store, "intent_service": intents,
        "envelope_id": envelope_id, "episode_id": episode_id,
        "objective_id": objective_id, "submission_id": "submission-integration-12345678",
        "correlation_id": "correlation-integration-12345678",
    }
    first = cultivation.run_cultivation_lifecycle(
        **kwargs, execution_authorizer=authorize, worker_dispatch=lost_worker_response,
        writer_validate=lambda request: {}, writer_receipt_get=lambda ident: {},
        workbench_admit=lambda request: {},
    )
    assert first["status"] == "worker_outcome_unknown"
    with database.session() as session:
        assert session.query(orm.WoExecutionLink).filter_by(
            status="outcome_unresolved").count() == 1

    recovered = cultivation.run_cultivation_lifecycle(
        **kwargs, execution_authorizer=authorize,
        worker_dispatch=lambda request: pytest.fail("recovery must not redispatch Worker"),
        worker_result_get=worker.result_get, evaluator_authorizer=authorize,
        evaluator_dispatch=lost_worker_response, writer_validate=writer_validate,
        writer_receipt_get=writer_receipt_get, workbench_admit=workbench_admit,
    )
    assert recovered["status"] == "complete_pending_author_review"
    assert recovered["worker_result_recovered"] is True
    assert recovered["dispatch_attempts"] == 0
    assert len(recovered["writer_receipts"]) == len(recovered["workbench_proposals"]) == 3
    assert len(dispatch_calls) == 4
    assert len(set(dispatch_calls)) == 4
    assert len(recovered["evaluations"]) == 3
    assert all(item["state"] == "completed" and item["recovered"]
               for item in recovered["evaluations"]), (recovered["evaluations"], worker.recovered_records)
    with database.session() as session:
        links = session.query(orm.WoExecutionLink).filter_by(route="harness-cultivation").all()
        budget = session.get(orm.Setting, "harness.cultivation.budget.v1:" + proposal_id).value
    assert len(links) == 4 and all(link.status == "settled" for link in links)
    assert sum(link.model == "default_deepseek_go" for link in links) == 1
    assert sum(link.model == "default_luna_go" for link in links) == 3
    assert len([item for item in budget["reservations"].values()
                if item["state"] == "settled"]) == 4
    assert budget["settled_allowance_usd"] < 0.01
    assert recovered["outcome_persistence"]["status"] == "recorded"
    outcome_rows = store.get_harness_cultivation_outcomes(
        project_id="harness", objective_id=objective_id)
    assert outcome_rows["status"] == "available" and len(outcome_rows["records"]) == 1
    assert outcome_rows["records"][0]["outcome"]["author_decision"] == "pending"
    assert store.get_harness_cultivation_outcomes(
        project_id="harness", objective_id="unrelated-objective")["records"] == []
    conversation = wb_client.get(f"/api/conversations/{opened.json()['id']}").json()
    assert len([proposal for proposal in conversation["proposals"]
                if proposal["status"] == "pending"]) == 3
    pending = [proposal for proposal in conversation["proposals"] if proposal["status"] == "pending"]
    assert all(proposal["provenance"]["independent_evaluation"]["state"] == "completed"
               for proposal in pending)
    assert all(proposal["provenance"]["independent_evaluation"]["assessment"]["candidate_sha256"]
               == proposal["provenance"]["generation"]["candidate_sha256"]
               for proposal in pending)
    assert fixture["chapter"].read_bytes() == before
    assert cultivation.load_harness_learning_context(
        project_id="harness", objective_id=objective_id)["context"]
    wb_client.close()
    writer_client.close()
    database.dispose()


def test_ambiguous_duplicate_paragraph_is_rejected_without_source_change(integrated_apps):
    fixture = integrated_apps
    paragraph = fixture["paragraph"]
    raw = (paragraph + "\n\n" + paragraph + "\n").encode("utf-8")
    fixture["chapter"].write_bytes(raw)
    init_synthetic_repository(fixture["registered_root"], fixture["chapter"])
    binding = purpose.CANDIDATE_BINDINGS[fixture["candidate_id"]]
    binding.update({"source_sha256": hashlib.sha256(raw).hexdigest(),
                    "start_line": 1, "end_line": 2})
    candidate = synthetic_worker_candidate(fixture, raw)
    writer_request = cultivation.build_writer_candidate_request(
        candidate_id=fixture["candidate_id"], purpose_revision="1.0.0",
        source_bytes=raw, authorization_ref="envelope-12345678",
        worker_request_id="worker-request-12345678", candidate=candidate,
    )
    body = fixture["WriterRequest"].model_validate(writer_request).model_dump(mode="json")
    with TestClient(fixture["writer_app"]) as writer_client:
        created = writer_client.post("/api/editorial-candidate-validations", json=body)
        assert created.status_code == 200, created.text
        receipt_id = created.json()["receipt"]["receipt_id"]
    workbench_body = cultivation.build_workbench_candidate_request(
        candidate_id=fixture["candidate_id"], source_bytes=raw,
        registered_root=fixture["registered_root"], envelope_id="envelope-12345678",
        writer_receipt_id=receipt_id, worker_request_id="worker-request-12345678",
        candidate=candidate, idempotency_key="ambiguous-12345678",
    )
    before = fixture["chapter"].read_bytes()
    app = fixture["workbench_app"](fixture["workbench_settings"])
    with TestClient(app, client=("127.0.0.1", 50000)) as workbench_client:
        opened = workbench_client.post(
            "/api/conversations", json={"chapter": str(fixture["chapter"])}
        )
        assert opened.status_code == 200, opened.text
        admitted = workbench_client.post(
            "/api/review-studio/service-candidates", json=workbench_body,
            headers={"X-Review-Studio-Service-Caller": "mission-control"},
        )
        assert admitted.status_code == 400
        assert "occurs more than once" in admitted.json()["error"]
    assert fixture["chapter"].read_bytes() == before
