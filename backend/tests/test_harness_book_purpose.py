from __future__ import annotations

from copy import deepcopy
import hashlib
from pathlib import Path
from types import SimpleNamespace

import pytest

from mission_control import harness_book_purpose as purpose
from mission_control import harness_cultivation
from mission_control.api import harness as harness_api
from mission_control.api.harness import _resolve_registered_project_id


def test_confirmed_purpose_has_version_and_owner_provenance():
    contract = purpose.confirmed_harness_book_purpose()
    assert contract["revision"] == "1.0.0"
    assert contract["authority"] == "programme_owner_confirmation"
    assert contract["source"].endswith("27-HARNESS-BOOK-PURPOSE.md")
    assert len(contract["educational_objectives"]) == 10


def test_candidate_alignment_requires_exact_objective_and_candidate_only_effect():
    contract = purpose.confirmed_harness_book_purpose()
    objective = contract["educational_objectives"][3]
    accepted = purpose.objective_alignment(
        purpose_revision=contract["revision"],
        educational_objective=objective,
        candidate_effects=["candidate_artifact"],
    )
    assert accepted["allowed"] is True
    assert accepted["canonical_source_mutation"] is False

    rejected = purpose.objective_alignment(
        purpose_revision=contract["revision"],
        educational_objective="Shorten every long sentence regardless of learning value.",
        candidate_effects=["candidate_artifact"],
    )
    assert rejected == {"allowed": False, "reason": "objective_not_in_confirmed_purpose"}


def test_stale_intent_and_expanded_effects_fail_closed(monkeypatch):
    contract = purpose.confirmed_harness_book_purpose()
    objective = contract["educational_objectives"][0]
    assert purpose.objective_alignment(
        purpose_revision="0.9.0",
        educational_objective=objective,
        candidate_effects=["candidate_artifact"],
    )["reason"] == "purpose_revision_stale"

    unconfirmed = deepcopy(purpose.PURPOSE_CONTRACT)
    unconfirmed["status"] = "proposed"
    monkeypatch.setattr(purpose, "PURPOSE_CONTRACT", unconfirmed)
    assert purpose.objective_alignment(
        purpose_revision="1.0.0",
        educational_objective=objective,
        candidate_effects=["candidate_artifact"],
    )["reason"] == "purpose_not_confirmed"

    monkeypatch.setattr(purpose, "PURPOSE_CONTRACT", contract)
    assert purpose.objective_alignment(
        purpose_revision="1.0.0",
        educational_objective=objective,
        candidate_effects=["candidate_artifact", "canonical_write"],
    )["reason"] == "candidate_effect_scope_invalid"


def test_project_identity_uses_exact_ids_and_rejects_basename_collisions():
    registered = ["harness", "other/harness", "worker"]
    assert _resolve_registered_project_id("harness", registered) == ("harness", False)
    assert _resolve_registered_project_id("worker", registered) == ("worker", False)
    assert _resolve_registered_project_id("C:/books/harness", registered) == (None, True)


def test_candidate_preflight_binds_finding_objective_and_derived_rubric():
    result = purpose.candidate_scope_preflight(
        candidate_id="candidate-17-durable-journal",
        purpose_revision="1.0.0",
        candidate_effects=["candidate_artifact"],
    )
    assert result["allowed"] is True
    assert result["finding_id"] == "edfinding:946d2a3c2a26dc70"
    assert result["educational_objective"] == "How to recover from failures."
    assert result["evaluation_rubric"][0] == "Educational objective: How to recover from failures."
    assert result["dispatch_authorized"] is False
    assert result["canonical_source_mutation"] is False

    assert purpose.candidate_scope_preflight(
        candidate_id="freeform-shortening",
        purpose_revision="1.0.0",
        candidate_effects=["candidate_artifact"],
    )["reason"] == "candidate_not_bound_to_confirmed_objective"


def test_registered_candidate_source_requires_exact_bytes_inside_registered_root(tmp_path, monkeypatch):
    candidate_id = "candidate-17-durable-journal"
    relative = Path(purpose.CANDIDATE_BINDINGS[candidate_id]["source_path"])
    root = tmp_path / "registered"
    source = root / relative
    source.parent.mkdir(parents=True)
    source.write_text("frozen chapter bytes", encoding="utf-8")
    binding = deepcopy(purpose.CANDIDATE_BINDINGS)
    binding[candidate_id]["source_sha256"] = hashlib.sha256(b"frozen chapter bytes").hexdigest()
    monkeypatch.setattr(purpose, "CANDIDATE_BINDINGS", binding)

    verified = purpose.verify_registered_candidate_source(candidate_id, [str(root), str(root)])
    assert verified["verified"] is True
    assert verified["source_sha256"] == binding[candidate_id]["source_sha256"]

    source.write_text("changed chapter bytes", encoding="utf-8")
    stale = purpose.verify_registered_candidate_source(candidate_id, [str(root)])
    assert stale["verified"] is False
    assert stale["reason"] == "candidate_source_stale"


def test_registered_candidate_source_rejects_missing_ambiguous_and_unknown_bindings(tmp_path, monkeypatch):
    candidate_id = "candidate-17-durable-journal"
    assert purpose.verify_registered_candidate_source(candidate_id, [str(tmp_path)]) == {
        "verified": False, "reason": "registered_source_unavailable"
    }
    assert purpose.verify_registered_candidate_source("not-a-shortlist-item", [str(tmp_path)]) == {
        "verified": False, "reason": "candidate_not_registered"
    }

    binding = deepcopy(purpose.CANDIDATE_BINDINGS)
    relative = Path(binding[candidate_id]["source_path"])
    root_a, root_b = tmp_path / "a", tmp_path / "b"
    for root in (root_a, root_b):
        target = root / relative
        target.parent.mkdir(parents=True)
        target.write_text("same bytes", encoding="utf-8")
    digest = hashlib.sha256(b"same bytes").hexdigest()
    binding[candidate_id]["source_sha256"] = digest
    monkeypatch.setattr(purpose, "CANDIDATE_BINDINGS", binding)
    assert purpose.verify_registered_candidate_source(candidate_id, [str(root_a), str(root_b)])["reason"] == "registered_source_ambiguous"


def test_cultivation_preflight_verifies_registered_source_and_never_dispatches(tmp_path, monkeypatch):
    candidate_id = "candidate-17-durable-journal"
    binding = deepcopy(purpose.CANDIDATE_BINDINGS)
    root = tmp_path / "registered"
    relative = Path(binding[candidate_id]["source_path"])
    source_path = root / relative
    source_path.parent.mkdir(parents=True)
    source_path.write_text("frozen chapter bytes", encoding="utf-8")
    binding[candidate_id]["source_sha256"] = hashlib.sha256(b"frozen chapter bytes").hexdigest()
    monkeypatch.setattr(purpose, "CANDIDATE_BINDINGS", binding)
    monkeypatch.setattr(harness_api, "CANDIDATE_BINDINGS", binding)

    class Session:
        def get(self, _model, _key):
            return SimpleNamespace(kind="book")

        def scalar(self, _statement):
            return SimpleNamespace(manuscript_paths=[str(root)])

        def execute(self, _statement):
            return SimpleNamespace(all=lambda: [])

    response = harness_api.cultivation_preflight(
        harness_api.CultivationPreflightRequest(candidate_id=candidate_id, purpose_revision="1.0.0"),
        Session(),
    )
    assert response["dispatch_authorized"] is False
    assert response["dispatch_started"] is False
    assert response["blocker"] == "HARNESS_02B_REQUIRED"
    assert response["source"]["source_sha256"] == binding[candidate_id]["source_sha256"]
    assert "text" not in response["source"]

    source_path.write_text("modified chapter", encoding="utf-8")
    with pytest.raises(harness_api.HTTPException) as exc:
        harness_api.cultivation_preflight(
            harness_api.CultivationPreflightRequest(candidate_id=candidate_id, purpose_revision="1.0.0"),
            Session(),
        )
    assert exc.value.detail["code"] == "CULTIVATION_SOURCE_REJECTED"
    assert exc.value.detail["reason"] == "candidate_source_stale"


def test_typed_worker_request_binds_source_scope_and_private_limits(monkeypatch):
    candidate_id = "candidate-17-durable-journal"
    source_bytes = b"A deterministic synthetic chapter passage for request assembly."
    binding = deepcopy(purpose.CANDIDATE_BINDINGS)
    binding[candidate_id]["source_sha256"] = hashlib.sha256(source_bytes).hexdigest()
    monkeypatch.setattr(purpose, "CANDIDATE_BINDINGS", binding)
    monkeypatch.setattr(harness_cultivation, "CANDIDATE_BINDINGS", binding)

    request = harness_cultivation.build_worker_request(
        candidate_id=candidate_id,
        purpose_revision="1.0.0",
        source_bytes=source_bytes,
        start=0,
        end=len(source_bytes.decode("utf-8")),
        authorization_ref="envelope-12345678",
        episode_id="episode-12345678",
        submission_id="submission-12345678",
        correlation_id="correlation-12345678",
    )
    payload = request.model_dump(mode="json", by_alias=True)
    assert payload["schema"] == "worker.work-request.v1"
    assert payload["execution"] == {
        "backend": "model", "model": "default_deepseek_go", "policy": "default"
    }
    assert payload["parameters"]["data_policy"] == "private"
    assert payload["parameters"]["max_output_tokens"] == 600
    assert payload["parameters"]["timeout_ms"] == 90_000
    assert payload["metadata"]["finding_id"] == binding[candidate_id]["finding_id"]
    assert payload["metadata"]["allowed_effects"] == ["candidate_artifact"]
    assert payload["metadata"]["dispatch_authorized"] is False
    assert payload["metadata"]["max_attempts"] == 1
    assert payload["metadata"]["fallback"] is False
    assert "Source passage (JSON string)" in payload["objective"]

    with pytest.raises(ValueError, match="source bytes"):
        harness_cultivation.build_worker_request(
            candidate_id=candidate_id,
            purpose_revision="1.0.0",
            source_bytes=b"stale source",
            start=0,
            end=5,
            authorization_ref="envelope-12345678",
            episode_id="episode-12345678",
            submission_id="submission-12345678",
            correlation_id="correlation-12345678",
        )
