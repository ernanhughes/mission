from __future__ import annotations

from copy import deepcopy
import hashlib
import json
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
    assert result["educational_subobjective"] == (
        "Improve the reader's understanding of how durable event records support safe recovery, replay, "
        "idempotency and terminal-state enforcement, while distinguishing expenditure authorization "
        "from execution history and reconstructed state."
    )
    assert result["evaluation_rubric"] == [
        "Technical accuracy: Are all original technical claims intact?",
        "Conceptual clarity: Are the responsibilities of the ledger and journal distinguishable?",
        "Educational progression: Do the concepts appear in a logical sequence?",
        "Recovery explanation: Does the reader understand how replay supports recovery?",
        "Precision: Are unsupported guarantees avoided?",
        "Readability: Is cognitive load reduced without removing substance?",
        "Integration: Does the relationship with Chapter 4 remain meaningful?",
    ]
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
    source_bytes = "\n".join(f"Synthetic line {index}" for index in range(1, 420)).encode("utf-8")
    binding = deepcopy(purpose.CANDIDATE_BINDINGS)
    binding[candidate_id]["source_sha256"] = hashlib.sha256(source_bytes).hexdigest()
    monkeypatch.setattr(purpose, "CANDIDATE_BINDINGS", binding)
    monkeypatch.setattr(harness_cultivation, "CANDIDATE_BINDINGS", binding)

    request = harness_cultivation.build_worker_request(
        candidate_id=candidate_id,
        purpose_revision="1.0.0",
        source_bytes=source_bytes,
        authorization_ref="envelope-12345678",
        episode_id="episode-12345678",
        submission_id="submission-12345678",
        correlation_id="correlation-12345678",
    )
    payload = request.model_dump(mode="json", by_alias=True)
    assert payload["schema"] == "worker.work-request.v1"
    assert payload["execution"] == {
        "backend": "model", "model": "default_deepseek_go",
        "policy": "harness.cultivation.generator"
    }
    assert payload["parameters"]["data_policy"] == "private"
    assert payload["parameters"]["max_output_tokens"] == 1200
    assert payload["parameters"]["timeout_ms"] == 90_000
    assert payload["metadata"]["finding_id"] == binding[candidate_id]["finding_id"]
    scope = purpose.candidate_scope_preflight(
        candidate_id=candidate_id, purpose_revision="1.0.0",
        candidate_effects=["candidate_artifact"],
    )
    assert payload["metadata"]["educational_objective"] == "How to recover from failures."
    assert payload["metadata"]["educational_subobjective"] == scope["educational_subobjective"]
    assert payload["metadata"]["evaluation_rubric"] == scope["evaluation_rubric"]
    assert scope["educational_subobjective"] in payload["objective"]
    assert payload["metadata"]["allowed_effects"] == ["candidate_artifact"]
    assert payload["metadata"]["dispatch_authorized"] is False
    assert payload["metadata"]["max_attempts"] == 1
    assert payload["metadata"]["fallback"] is False
    assert payload["metadata"]["start_line"] == 387
    assert payload["metadata"]["end_line"] == 400
    assert "Synthetic line 387" in payload["objective"]
    assert "Synthetic line 400" in payload["objective"]
    assert "Synthetic line 386" not in payload["objective"]
    assert "Source passage (JSON string)" in payload["objective"]

    envelope_scope = json.loads(harness_cultivation.cultivation_envelope_scope(
        candidate_id=candidate_id, purpose_revision="1.0.0"))
    assert envelope_scope["educational_subobjective"] == scope["educational_subobjective"]
    assert envelope_scope["evaluation_rubric"] == scope["evaluation_rubric"]

    with pytest.raises(ValueError, match="source bytes"):
        harness_cultivation.build_worker_request(
            candidate_id=candidate_id,
            purpose_revision="1.0.0",
            source_bytes=b"stale source",
            authorization_ref="envelope-12345678",
            episode_id="episode-12345678",
            submission_id="submission-12345678",
            correlation_id="correlation-12345678",
        )


def test_worker_candidate_response_requires_three_distinct_source_safe_alternatives():
    source = "Preserve `ledger.json` and 3 items."
    response = {
        "candidates": [
            {"text": "The harness preserves `ledger.json` and 3 items.", "rationale": "Clarifies the actor."},
            {"text": "Keep `ledger.json` while retaining all 3 items.", "rationale": "Makes the action explicit."},
            {"text": "Maintain `ledger.json` with 3 items recorded.", "rationale": "Improves the sentence flow."},
        ]
    }
    normalized = harness_cultivation.validate_worker_candidates(
        response, source_excerpt=source, submission_id="submission-12345678"
    )
    assert len(normalized) == 3
    assert all(item["status"] == "unaccepted" for item in normalized)
    assert all(len(item["sha256"]) == 64 for item in normalized)

    unsafe = deepcopy(response)
    unsafe["candidates"][1]["text"] = "Keep `ledger.json` while retaining all 4 items."
    with pytest.raises(ValueError, match="protected source content"):
        harness_cultivation.validate_worker_candidates(
            unsafe, source_excerpt=source, submission_id="submission-12345678"
        )


def test_writer_candidate_adapter_binds_one_validated_alternative_to_exact_source(monkeypatch):
    candidate_id = "candidate-17-durable-journal"
    source_bytes = "\r\n".join("Synthetic source sentence." for _ in range(419)).encode("utf-8")
    binding = deepcopy(purpose.CANDIDATE_BINDINGS)
    binding[candidate_id]["source_sha256"] = hashlib.sha256(source_bytes).hexdigest()
    monkeypatch.setattr(purpose, "CANDIDATE_BINDINGS", binding)
    monkeypatch.setattr(harness_cultivation, "CANDIDATE_BINDINGS", binding)
    source_text = source_bytes.decode("utf-8").replace("\r\n", "\n")
    source_excerpt = "".join(source_text.splitlines(keepends=True)[386:400])
    normalized = harness_cultivation.validate_worker_candidates(
        {"candidates": [
            {"text": "The journal records each synthetic event.", "rationale": "Clearer."},
            {"text": "Each synthetic event is written to the journal.", "rationale": "Direct."},
            {"text": "The system records every synthetic event in its journal.", "rationale": "Explicit."},
        ]},
        source_excerpt=source_excerpt,
        submission_id="submission-12345678",
    )
    request = harness_cultivation.build_writer_candidate_request(
        candidate_id=candidate_id,
        purpose_revision="1.0.0",
        source_bytes=source_bytes,
        authorization_ref="envelope-12345678",
        worker_request_id="wrq_1234567890abcdef",
        candidate=normalized[0],
    )
    assert request["schema_version"] == "writer.editorial-candidate-request/1"
    assert request["project_id"] == "harness"
    assert request["chapter"] == binding[candidate_id]["writer_chapter_path"]
    # The validated editable paragraph excludes its terminal line ending so
    # Writer and Workbench bind the same paragraph identity.
    assert request["original_text"] == source_excerpt.removesuffix("\n")
    assert source_text[request["start"]:request["end"]] == request["original_text"]
    assert request["replacement_text"] == normalized[0]["text"]
    assert request["origin"]["owner"] == "worker"
    assert request["origin"]["reference_id"] == "wrq_1234567890abcdef:submission-12345678:1"
    assert request["origin"]["digest"] == "sha256:" + normalized[0]["sha256"]
    assert request["finding_refs"] == (binding[candidate_id]["finding_id"],)
    assert request["assessment_refs"] == (binding[candidate_id]["report_id"],)
    assert "work-envelope:envelope-12345678" in request["evidence_refs"]

    tampered = dict(normalized[0], text="Different output")
    with pytest.raises(ValueError, match="altered"):
        harness_cultivation.build_writer_candidate_request(
            candidate_id=candidate_id,
            purpose_revision="1.0.0",
            source_bytes=source_bytes,
            authorization_ref="envelope-12345678",
            worker_request_id="wrq_1234567890abcdef",
            candidate=tampered,
        )


def test_work_envelope_verification_uses_authoritative_active_exact_scope():
    candidate_id = "candidate-17-durable-journal"
    episode_id = "episode-12345678"
    objective_id = "objective-12345678"
    objective_text = "Retain a candidate for author review without applying manuscript changes."
    authorization_ref = "human:programme-owner:HARNESS-02B approved for bounded execution"
    scope = harness_cultivation.cultivation_envelope_scope(
        candidate_id=candidate_id, purpose_revision="1.0.0"
    )
    digest = harness_cultivation.commission_digest_of(
        objective_text,
        [],
        scope,
        harness_cultivation.ENVELOPE_ACCEPTANCE,
        authorization_ref,
        [],
        harness_cultivation.ENVELOPE_ACCEPTANCE_POLICY,
    )
    row = {
        "id": "we:1234567890abcdef",
        "episode_id": episode_id,
        "status": "active",
        "objective_ref": objective_id,
        "programme_id": harness_cultivation.ENVELOPE_PROGRAMME_ID,
        "stage_id": harness_cultivation.ENVELOPE_STAGE_ID,
        "requirement_refs": [],
        "repositories": [],
        "originating_findings": [purpose.CANDIDATE_BINDINGS[candidate_id]["finding_id"]],
        "acceptance_policy_ref": harness_cultivation.ENVELOPE_ACCEPTANCE_POLICY,
        "authorization_ref": authorization_ref,
        "commission_digest": digest,
    }

    class EnvelopeStore:
        def __init__(self, envelopes):
            self.envelopes = envelopes

        def list_envelopes(self, *, episode_id, limit):
            assert episode_id == episode_id_value
            assert limit == 500
            return self.envelopes

    class IntentStore:
        def __init__(self, objectives):
            self.objectives = objectives

        def list_objectives(self, *, episode_id, limit):
            assert episode_id == episode_id_value
            assert limit == 500
            return self.objectives

    episode_id_value = episode_id
    verified = harness_cultivation.resolve_active_cultivation_envelope(
        envelope_service=EnvelopeStore([row]),
        intent_service=IntentStore([{"id": objective_id, "status": "current", "text": objective_text}]),
        envelope_id=row["id"],
        episode_id=episode_id,
        objective_id=objective_id,
        candidate_id=candidate_id,
        purpose_revision="1.0.0",
    )
    assert verified["scope_verified"] is True
    assert verified["dispatch_authorized"] is False
    assert verified["commission_digest"] == digest

    tampered = dict(row, commission_digest="0" * 32)
    with pytest.raises(ValueError, match="commission digest"):
        harness_cultivation.resolve_active_cultivation_envelope(
            envelope_service=EnvelopeStore([tampered]),
            intent_service=IntentStore([{"id": objective_id, "status": "current", "text": objective_text}]),
            envelope_id=row["id"],
            episode_id=episode_id,
            objective_id=objective_id,
            candidate_id=candidate_id,
            purpose_revision="1.0.0",
        )

    superseded = dict(row, status="superseded")
    with pytest.raises(ValueError, match="identity or declared scope"):
        harness_cultivation.resolve_active_cultivation_envelope(
            envelope_service=EnvelopeStore([superseded]),
            intent_service=IntentStore([{"id": objective_id, "status": "current", "text": objective_text}]),
            envelope_id=row["id"],
            episode_id=episode_id,
            objective_id=objective_id,
            candidate_id=candidate_id,
            purpose_revision="1.0.0",
        )

    with pytest.raises(ValueError, match="objective is missing, stale, or ambiguous"):
        harness_cultivation.resolve_active_cultivation_envelope(
            envelope_service=EnvelopeStore([row]),
            intent_service=IntentStore([{"id": objective_id, "status": "superseded", "text": objective_text}]),
            envelope_id=row["id"],
            episode_id=episode_id,
            objective_id=objective_id,
            candidate_id=candidate_id,
            purpose_revision="1.0.0",
        )
