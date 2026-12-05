"""Prospective Work Outcome provisioning uses existing records and gates."""

from __future__ import annotations

import json
import types

from fastapi import FastAPI
from fastapi.testclient import TestClient

from mission_control import models as orm
from mission_control.api import work_episodes
from mission_control.harness_book_purpose import CANDIDATE_BINDINGS
from mission_control.harness_cultivation import cultivation_envelope_scope
from mission_control.persistence.db import Database
from mission_control.persistence.migrations import apply_migrations
from mission_control.work_observation.episodes import EpisodeService
from mission_control.work_observation.proposals import ProposalService
from mission_control.work_observation.prospective import ProspectiveWorkService


def _payload() -> dict:
    binding = CANDIDATE_BINDINGS["candidate-17-durable-journal"]
    return {
        "schema_version": "mission.work-prospective.v1",
        "idempotency_key": "HARNESS-EVOLUTION-01:HARNESS-02B",
        "project_key": "harness",
        "title": "HARNESS-02B — Chapter 17 durable-journal investigation",
        "objective": {"text": binding["educational_objective"],
                      "authority": "explicit_user"},
        "authorization_refs": [
            {"kind": "owner_authorization", "ref": "doc53@sha256:" + "5" * 64},
            {"kind": "owner_authorization", "ref": "doc49@sha256:" + "4" * 64},
        ],
        "finding": {
            "external_id": binding["finding_id"],
            "code": "READABILITY.LONG_SENTENCE",
            "summary": "The chapter's sentence-length tail warrants human review.",
            "chapter_id": binding["chapter_id"],
            "report_id": binding["report_id"],
            "report_sha256": binding["report_sha256"],
            "report_fingerprint": binding["report_fingerprint"],
            "source_sha256": binding["source_sha256"],
            "start_line": binding["start_line"],
            "end_line": binding["end_line"],
        },
        "proposal": {
            "scope": json.loads(cultivation_envelope_scope(
                candidate_id="candidate-17-durable-journal",
                purpose_revision="1.0.0",
            )),
            "exclusions": "No canonical manuscript modification; no retry or fallback.",
            "acceptance_criteria": "The approved seven-criterion evaluation rubric is preserved.",
            "required_verification": "Verify source, report, finding, routes, limits and retained outcomes.",
            "suggested_route": "Worker: default_deepseek_go then default_luna_go",
            "cost_constraints": "Six calls maximum; $3 reservations; $5 investigation ceiling.",
        },
    }


def _app(runtime):
    database = Database(runtime)
    apply_migrations(database)
    with database.session() as session:
        session.add(orm.Project(id="harness", name="Harness", kind="book"))
    app = FastAPI()
    app.include_router(work_episodes.router)
    app.state.prospective_work_service = ProspectiveWorkService(database)
    app.state.proposal_service = ProposalService(database)
    return app, database


def test_prospective_provision_is_idempotent_source_bound_and_not_approved(runtime) -> None:
    app, database = _app(runtime)
    response = TestClient(app).post("/api/work-episodes/prospective", json=_payload())
    assert response.status_code == 200, response.text
    prepared = response.json()
    assert prepared["status"] == "created"
    assert prepared["proposal_status"] == "ready_for_review"
    assert prepared["human_approval_required"] is True
    assert prepared["owner_approval_recorded"] is False
    assert prepared["work_envelope_created"] is False
    assert prepared["reservations_created"] is False
    assert prepared["model_calls"] == 0

    with database.session() as session:
        episode = session.get(orm.WoEpisode, prepared["episode_id"])
        objective = session.get(orm.WoObjective, prepared["objective_id"])
        finding = session.get(orm.WoFinding, prepared["finding_id"])
        proposal = session.get(orm.WoProposal, prepared["proposal_id"])
        events = session.query(orm.WoProposalEvent).filter_by(
            proposal_id=prepared["proposal_id"]
        ).all()
        assert episode.kind == "prospective"
        assert episode.first_seen_ms == episode.last_seen_ms == 0
        assert episode.source_digest == prepared["source_digest"]
        assert objective.authority == "explicit_user"
        assert objective.text == CANDIDATE_BINDINGS[
            "candidate-17-durable-journal"]["educational_objective"]
        assert finding.kind == "imported_editorial_evidence"
        assert finding.status == "suspected"
        assert CANDIDATE_BINDINGS["candidate-17-durable-journal"][
            "finding_id"] in finding.evidence_refs[0] or any(
            CANDIDATE_BINDINGS["candidate-17-durable-journal"]["finding_id"] in item
            for item in finding.evidence_refs
        )
        assert proposal.project_key == "harness"
        assert proposal.action_category == "REQUEST_USER_DECISION"
        assert proposal.status == "ready_for_review"
        assert not any(event.to_status == "approved" for event in events)
        assert any(event.actor == "system" and event.to_status == "ready_for_review"
                   for event in events)

    duplicate = TestClient(app).post("/api/work-episodes/prospective", json=_payload())
    assert duplicate.status_code == 200, duplicate.text
    assert duplicate.json()["status"] == "duplicate"
    assert duplicate.json()["episode_id"] == prepared["episode_id"]
    assert duplicate.json()["proposal_id"] == prepared["proposal_id"]

    changed = _payload()
    changed["proposal"]["cost_constraints"] = "Changed scope must conflict."
    conflict = TestClient(app).post("/api/work-episodes/prospective", json=changed)
    assert conflict.status_code == 409

    lifecycle = app.state.proposal_service
    refused = lifecycle.transition(
        prepared["proposal_id"], "approved", actor="system",
        reason="must not authorize", confirm=True,
    )
    assert refused["status"] == "rejected"
    database.dispose()


def test_reconstruction_preserves_prospective_work(runtime, tmp_path) -> None:
    app, database = _app(runtime)
    prepared = ProspectiveWorkService(database).provision(_payload())
    assert prepared["status"] == "created"
    service = EpisodeService(database, tmp_path / "unused-opencode.db")
    service._persist("run-synthetic", "harness",
                     types.SimpleNamespace(episodes=[], associations=[]), [])
    with database.session() as session:
        episode = session.get(orm.WoEpisode, prepared["episode_id"])
        assert episode.kind == "prospective"
        assert episode.status == "candidate"
        assocs = session.query(orm.WoEpisodeAssociation).filter_by(
            episode_id=prepared["episode_id"]
        ).all()
        assert assocs
        assert all(item.valid == 1 for item in assocs)
    database.dispose()
