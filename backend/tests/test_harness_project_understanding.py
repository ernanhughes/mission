from __future__ import annotations

import pytest

from mission_control import models as orm

pytestmark = pytest.mark.long


def test_project_understanding_labels_intent_and_enforces_candidate_only(client):
    database = client.app.state.database
    with database.session() as session:
        for project_id in ("mission", "worker", "harness"):
            session.merge(orm.Project(
                id=project_id, name=project_id.title(), kind="book" if project_id == "harness" else "application",
                description=f"Observed description for {project_id}",
            ))
        session.merge(orm.Book(
            id="book-harness", project_id="harness", title="Harness Engineering From First Principles",
            status="draft", manuscript_paths=["C:/books/harness/content/books/harness"],
        ))
        session.merge(orm.SoftwareCharter(
            id="harness-charter-draft", project_id="harness", revision=1, status="draft",
            purpose="Draft purpose must not be treated as owner-approved intent.",
        ))
        session.commit()

    response = client.get("/api/harness/project-understanding")
    assert response.status_code == 200, response.text
    payload = response.json()
    assert payload["schema_version"] == "mission.harness-project-understanding.v1"
    profiles = {row["project_id"]: row for row in payload["profiles"]}
    assert set(profiles) == {"mission", "worker", "harness"}
    assert profiles["harness"]["intent"]["status"] == "confirmed"
    assert profiles["harness"]["intent"]["revision"] == "1.0.0"
    assert profiles["harness"]["intent"]["authority"] == "programme_owner_confirmation"
    assert profiles["harness"]["intent"]["purpose"].startswith("Teach the principles, architecture")
    assert profiles["harness"]["unconfirmed_metadata"]["authority"] == "descriptive_metadata_not_owner_intent"
    assert profiles["harness"]["decision"]["allowed_effects"] == ["candidate_artifact"]
    assert profiles["harness"]["decision"]["canonical_source_mutation"] is False
    assert payload["cultivation_gate"] == {
        "project_id": "harness", "status": "preflight_only", "permitted_effect": "candidate_artifact",
        "canonical_source_mutation": False, "live_execution": "requires_har02b_authorization",
        "intent_authoritative": True,
        "purpose_revision": "1.0.0",
    }


def test_project_understanding_uses_confirmed_software_charter_only_for_applications(client):
    database = client.app.state.database
    with database.session() as session:
        session.merge(orm.Project(id="worker", name="Worker", kind="application", description="Worker app"))
        session.merge(orm.Project(id="harness", name="Harness", kind="book", description="Book project"))
        session.merge(orm.Book(id="book-harness", project_id="harness", title="Harness", status="draft"))
        session.merge(orm.SoftwareCharter(
            id="worker-charter-confirmed", project_id="worker", revision=2, status="confirmed",
            purpose="Teach harness engineering through practical implementations.",
            constraints=["Keep canonical manuscript author-controlled."],
        ))
        session.commit()

    payload = client.get("/api/harness/project-understanding").json()
    profiles = {row["project_id"]: row for row in payload["profiles"]}
    assert profiles["worker"]["intent"]["status"] == "confirmed"
    assert profiles["worker"]["intent"]["purpose"] == "Teach harness engineering through practical implementations."
    assert profiles["harness"]["intent"]["status"] == "confirmed"
    assert profiles["harness"]["intent"]["authority"] == "programme_owner_confirmation"
    assert profiles["harness"]["intent"]["revision"] == "1.0.0"
    harness_profile = profiles["harness"]
    assert harness_profile["decision"]["allowed_effects"] == ["candidate_artifact"]
    assert harness_profile["decision"]["canonical_source_mutation"] is False
