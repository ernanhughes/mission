"""WORK-OUTCOME-01 W8: work envelope registration + linkage tests.

Deterministic; no model calls, no execution. Unknown refs rejected;
duplicate digests collapse; supersession preserves history.
"""

import json

import pytest

pytestmark = pytest.mark.long


def _dbs(tmp_path, runtime):
    from mission_control.persistence.db import Database
    from mission_control.persistence.migrations import apply_migrations

    database = Database(runtime)
    apply_migrations(database)
    return database


def _seed(tmp_path, runtime):
    from mission_control import models as orm

    database = _dbs(tmp_path, runtime)
    with database.session() as session:
        session.add(orm.WoEpisode(id="ep:w", project_key="p", title="W",
                                  kind="task", status="established"))
        session.add(orm.WoObjective(id="ob1", episode_id="ep:w",
                                    text="Do W", authority="explicit_user",
                                    status="current", version=1))
        session.add(orm.WoRequirement(
            id="rqw", episode_id="ep:w", objective_id="ob1",
            text="The gate stays closed during W", authority="explicit_user",
            mandatory=True, kind="functional", state="accepted",
            version=1, extractor="human-reviewed"))
        session.add(orm.GitRepository(id="gr1", repo_uid="git-1",
                                      path="C:/repo-one"))
    return database


def _svc(database):
    from mission_control.work_observation.envelopes import EnvelopeService

    return EnvelopeService(database)


def test_harness_execution_authorizer_fails_closed_without_active_approved_envelope(
        tmp_path, runtime):
    database = _seed(tmp_path, runtime)
    grant = _svc(database).authorize_harness_cultivation_operation(
        envelope_id="envelope-12345678",
        submission_id="submission-12345678",
        correlation_id="correlation-12345678",
        route="default_deepseek_go",
        policy="harness.cultivation.generator",
        candidate_id="candidate-17-durable-journal",
        purpose_revision="1.0.0",
        finding_id="edfinding:946d2a3c2a26dc70",
        source_sha256="a" * 64,
        writer_report_id="edit-20261204T005824203220Z-2fddb251c810",
        writer_report_fingerprint="b" * 64,
        commission_digest="c" * 32,
        allowed_effects=["candidate_artifact"],
        data_policy="private",
        data_disclosure_scope="selected_frozen_passage_only",
        max_invocations=1, max_input_tokens=1200, max_output_tokens=1200,
        timeout_ms=90000, fallback=False,
        result_retention={"opt_in": True,
                          "policy": "harness-02a-r1-private-result/1",
                          "max_result_bytes": 2 * 1024 * 1024,
                          "ttl_seconds": 86400},
    )
    assert grant["status"] == "rejected"
    assert grant["reason"] == "active Work Envelope is missing"
    database.dispose()


def test_register_validates_refs_and_binds_authorization(tmp_path, runtime) -> None:
    database = _seed(tmp_path, runtime)
    svc = _svc(database)
    assert svc.register_envelope(
        episode_id="ep:nope", objective_id="ob1",
        actor="w8-human",
        authorization_note="pilot")["status"] == "unknown_episode"
    assert svc.register_envelope(
        episode_id="ep:w", objective_id="obX",
        actor="w8-human",
        authorization_note="pilot")["status"] == "rejected"
    assert svc.register_envelope(
        episode_id="ep:w", objective_id="ob1",
        requirement_ids=["rq-nope"], actor="w8-human",
        authorization_note="pilot")["status"] == "rejected"
    assert svc.register_envelope(
        episode_id="ep:w", objective_id="ob1")["status"] == "rejected"
    assert svc.register_envelope(
        episode_id="ep:w", objective_id="ob1", actor="system",
        authorization_note="pilot")["status"] == "rejected"
    out = svc.register_envelope(
        episode_id="ep:w", objective_id="ob1", requirement_ids=["rqw"],
        repositories=["git-1"], scope="check the gate",
        acceptance_criteria="gate observed closed",
        originating_findings=[], actor="w8-human",
        authorization_note="W8E pilot charter")
    assert out["status"] == "completed"
    assert len(out["commission_digest"]) == 32
    assert out["requirement_versions"] == [{"id": "rqw", "v": 1}]
    dup = svc.register_envelope(
        episode_id="ep:w", objective_id="ob1", requirement_ids=["rqw"],
        repositories=["git-1"], scope="check the gate",
        acceptance_criteria="gate observed closed",
        actor="w8-human", authorization_note="W8E pilot charter")
    assert dup["status"] == "duplicate"
    database.dispose()


def test_reregister_supersedes_and_links_execution(tmp_path, runtime) -> None:
    database = _seed(tmp_path, runtime)
    svc = _svc(database)
    assert svc.register_envelope(
        episode_id="ep:w", objective_id="ob1", requirement_ids=["rqw"],
        scope="v1 scope", acceptance_criteria="gate closed",
        actor="w8-human", authorization_note="pilot")["status"] == "completed"
    second = svc.register_envelope(
        episode_id="ep:w", objective_id="ob1", requirement_ids=["rqw"],
        scope="v2 scope", acceptance_criteria="gate closed",
        actor="w8-human", authorization_note="pilot")
    assert second["version"] == 2
    rows = svc.list_envelopes(episode_id="ep:w")
    assert sorted(r["status"] for r in rows) == ["active", "superseded"]
    assert svc.link_execution(envelope_id="we:nope")["status"] == \
        "unknown_envelope"
    assert svc.link_execution(
        envelope_id=second["envelope_id"],
        route="worker")["status"] == "rejected"
    # fabricated refs are rejected (W8 review F1): no backing rows here
    assert svc.link_execution(
        envelope_id=second["envelope_id"], route="manual",
        external_ref="pilot run", session_id="ses1",
        commit_sha="abc123",
        status="reported_complete")["status"] == "rejected"
    size = svc.envelope_size_bytes(second["envelope_id"])
    assert size["status"] == "completed"
    assert size["bytes"] < 4096
    assert size["carries_conversation"] is False
    database.dispose()


def test_link_execution_resolves_real_refs(tmp_path, runtime) -> None:
    from mission_control import models as orm

    database = _dbs(tmp_path, runtime)
    svc = _svc(database)
    with database.session() as session:
        session.add(orm.WoEpisode(id="ep:l", project_key="p", title="L",
                                  kind="task", status="established"))
        session.add(orm.WoObjective(id="ob", episode_id="ep:l", text="Do L",
                                    authority="explicit_user",
                                    status="current", version=1))
        session.add(orm.WoRequirement(
            id="rql", episode_id="ep:l", objective_id="ob",
            text="Keep the gate closed", authority="explicit_user",
            mandatory=True, kind="functional", state="accepted",
            version=1, extractor="human-reviewed"))
        session.add(orm.WoEpisodeAssociation(
            id="as1", episode_id="ep:l", assoc_type="commit",
            target_ref="git-9:abc1234567890def1234567890abcdef12",
            method="explicit", confidence="explicit", reason="r",
            signals=[], recon_version=1, valid=1))
        session.add(orm.GitRepository(id="gr9", repo_uid="git-9",
                                      path="C:/nonexistent-repo-xyz"))
    # unknown repo rejected (F3)
    assert svc.register_envelope(
        episode_id="ep:l", objective_id="ob", requirement_ids=["rql"],
        repositories=["git-unknown"], actor="w8-human",
        authorization_note="pilot")["status"] == "rejected"
    env = svc.register_envelope(
        episode_id="ep:l", objective_id="ob", requirement_ids=["rql"],
        repositories=["git-9"], actor="w8-human",
        authorization_note="pilot")
    assert env["status"] == "completed"
    eid = env["envelope_id"]
    assert svc.link_execution(
        envelope_id=eid, test_receipt_ref="nope")["status"] == "rejected"
    assert svc.link_execution(
        envelope_id=eid, review_ref="nope")["status"] == "rejected"
    assert svc.link_execution(
        envelope_id=eid, status="whatever")["status"] == "rejected"
    assert svc.link_execution(
        envelope_id=eid, proposal_id="wp:nope")["status"] == "rejected"
    # linked-episode commit resolves without touching git
    out = svc.link_execution(
        envelope_id=eid, proposal_id="",
        commit_sha="abc1234567890def1234567890abcdef12",
        status="reported_complete")
    assert out["status"] == "completed"
    with database.session() as session:
        link = session.get(orm.WoExecutionLink, out["execution_id"])
        assert link.envelope_id == eid
        assert link.status == "reported_complete"
    database.dispose()


def test_json_string_columns_normalize_to_lists() -> None:
    from mission_control.work_observation.envelopes import _jl

    assert _jl(["a"]) == ["a"]
    assert _jl('["git-1", "git-2"]') == ["git-1", "git-2"]
    assert _jl("not json") == []
    assert _jl(None) == []
    assert _jl('{"a": 1}') == []


def test_link_execution_accepts_present_receipt_and_review(tmp_path, runtime) -> None:
    from mission_control import models as orm

    database = _dbs(tmp_path, runtime)
    svc = _svc(database)
    with database.session() as session:
        session.add(orm.WoEpisode(id="ep:l", project_key="p", title="L",
                                  kind="task", status="established"))
        session.add(orm.WoObjective(id="ob", episode_id="ep:l", text="Do L",
                                    authority="explicit_user",
                                    status="current", version=1))
        session.add(orm.WoRequirement(
            id="rql", episode_id="ep:l", objective_id="ob",
            text="Keep the gate closed", authority="explicit_user",
            mandatory=True, kind="functional", state="accepted",
            version=1, extractor="human-reviewed"))
        session.add(orm.GitRepository(id="gr9", repo_uid="git-9",
                                      path="C:/nonexistent-repo-xyz"))
        session.add(orm.AitestReceipt(execution_id="exe-test-1",
                                      project_id="p", snapshot_id="s",
                                      status="FULL_PASS"))
        session.add(orm.GitReview(id="grv1", repo_id="gr9", commit_sha="abc123"))
    env = svc.register_envelope(
        episode_id="ep:l", objective_id="ob", requirement_ids=["rql"],
        repositories=["git-9"], actor="w8-human",
        authorization_note="pilot")
    assert env["status"] == "completed"
    eid = env["envelope_id"]
    out = svc.link_execution(
        envelope_id=eid, test_receipt_ref="exe-test-1", review_ref="grv1",
        status="reported_complete")
    assert out["status"] == "completed"
    with database.session() as session:
        link = session.get(orm.WoExecutionLink, out["execution_id"])
        assert link.envelope_id == eid
        assert link.test_receipt_ref == "exe-test-1"
    database.dispose()


def test_envelope_api_roundtrip(tmp_path, runtime, client) -> None:
    out = client.post("/api/work-envelopes", json={})
    assert out.status_code == 422
    assert client.get("/api/work-envelopes").json() == {"envelopes": []}
    assert client.get("/api/work-envelopes/we:nope/size").status_code == 404


def test_harness_dispatch_claim_is_durable_and_submission_bound(tmp_path, runtime):
    from mission_control import models as orm
    from mission_control.harness_book_purpose import CANDIDATE_BINDINGS
    from mission_control.harness_cultivation import (
        ENVELOPE_ACCEPTANCE, ENVELOPE_ACCEPTANCE_POLICY, ENVELOPE_PROGRAMME_ID,
        ENVELOPE_STAGE_ID, cultivation_envelope_scope,
    )
    from mission_control.work_observation.envelopes import commission_digest_of
    from mission_control.work_observation.proposals import scope_hash_of

    database = _seed(tmp_path, runtime)
    service = _svc(database)
    candidate_id = "candidate-17-durable-journal"
    binding = CANDIDATE_BINDINGS[candidate_id]
    scope = cultivation_envelope_scope(candidate_id=candidate_id, purpose_revision="1.0.0")
    proposal_id = "proposal-12345678"
    envelope_id = "envelope-12345678"
    imported_finding_id = "wf:imported:synthetic-probe-recovery"
    action = "REQUEST_USER_DECISION"
    exclusions = "No model inference or manuscript modification without separate approval."
    acceptance = ENVELOPE_ACCEPTANCE
    with database.session() as session:
        proposal = orm.WoProposal(
            id=proposal_id, episode_id="ep:w", project_key="harness",
            action_category=action, objective="bounded cultivation", scope=scope,
            exclusions=exclusions, acceptance_criteria=acceptance,
            status="approved", version=1)
        proposal.scope_hash = scope_hash_of(action, scope, exclusions, acceptance, 1)
        session.add(proposal)
        session.add(orm.WoProposalEvent(
            id="event-approval-123", proposal_id=proposal_id,
            from_status="ready_for_review", to_status="approved",
            actor="owner", reason="synthetic test approval"))
        imported_refs = [
            f"writer-finding:{binding['finding_id']}",
            f"writer-report:{binding['report_id']}@sha256:{binding['report_sha256']}",
            (f"source:{binding['chapter_id']}@sha256:{binding['source_sha256']}"
             f"#L{binding['start_line']}-L{binding['end_line']}"),
            f"writer-report-fingerprint:{binding['report_fingerprint']}",
        ]
        session.add(orm.WoFinding(
            id=imported_finding_id, episode_id="ep:w",
            kind="imported_editorial_evidence", severity="moderate",
            status="suspected", title="Synthetic Writer finding",
            rationale="Source-bound fixture evidence", evidence_refs=imported_refs,
            next_action="Use exact imported evidence.", closure_evidence=""))
        session.add(orm.WoProposalFinding(
            proposal_id=proposal_id, finding_id=imported_finding_id))
        expected_auth_ref = f"proposal:{proposal_id}@v1:{proposal.scope_hash}"
        session.add(orm.WoWorkEnvelope(
            id=envelope_id, episode_id="ep:w", programme_id=ENVELOPE_PROGRAMME_ID,
            stage_id=ENVELOPE_STAGE_ID, objective_ref="ob1", requirement_refs=[],
            repositories=[], commission_digest=commission_digest_of(
                "Do W", [], scope, ENVELOPE_ACCEPTANCE, expected_auth_ref, [],
                ENVELOPE_ACCEPTANCE_POLICY),
            authorization_ref=expected_auth_ref,
            acceptance_policy_ref=ENVELOPE_ACCEPTANCE_POLICY,
                originating_findings=[imported_finding_id], status="active"))
    with database.session() as session:
        expected_digest = session.get(orm.WoWorkEnvelope, envelope_id).commission_digest
        from mission_control.work_observation.envelopes import _harness_imported_finding_id
        stored_proposal = session.get(orm.WoProposal, proposal_id)
        stored_envelope = session.get(orm.WoWorkEnvelope, envelope_id)
        assert _harness_imported_finding_id(session, stored_proposal, json.loads(scope)) == imported_finding_id
        assert stored_envelope.originating_findings == [imported_finding_id]
        session.add(orm.Setting(key="harness.cultivation.budget.v1:" + proposal_id, value={
            "schema_version": "harness.cultivation-budget.v1",
            "investigation_id": proposal_id, "ceiling_usd": 5.0,
            "settled_allowance_usd": 0.0, "provider_billing_status": "unknown",
            "actual_billed_cost_usd": None,
            "reservations": {"reserve-12345678": {
                    "operation_kind": "route_probe",
                "submission_id": "submission-12345678",
                "authorization_id": proposal_id,
                "route": "default_deepseek_go",
                "policy": "harness.cultivation.generator",
                "estimated_cost_usd": 0.25, "reserved_usd": 1.0,
                "expires_at": "2999-01-01T00:00:00+00:00",
                "revoked": False, "state": "reserved"},
                "reserve-87654321": {
                    "operation_kind": "route_probe",
                    "submission_id": "submission-87654321",
                    "authorization_id": proposal_id,
                "route": "default_luna_go",
                "policy": "harness.cultivation.evaluator",
                    "estimated_cost_usd": 0.25, "reserved_usd": 1.0,
                    "expires_at": "2999-01-01T00:00:00+00:00",
                    "revoked": False, "state": "reserved"}},
        }))

    request = dict(
        envelope_id=envelope_id, proposal_id=proposal_id, expected_scope=scope,
        expected_commission_digest=expected_digest, submission_id="submission-12345678",
        correlation_id="correlation-12345678", authorization_id=proposal_id,
        reservation_id="reserve-12345678",
        expected_model_route="default_deepseek_go",
        expected_policy="harness.cultivation.generator", estimated_cost_usd=0.25,
        reserved_usd=1.0)
    first = service.claim_harness_cultivation_dispatch(**request)
    duplicate = service.claim_harness_cultivation_dispatch(**request)
    changed = service.claim_harness_cultivation_dispatch(
        **{**request, "correlation_id": "correlation-changed"})
    changed_route_retry = service.claim_harness_cultivation_dispatch(
        **{**request, "expected_model_route": "default_luna_go",
           "expected_policy": "harness.cultivation.evaluator"})
    mismatched_route_policy = service.claim_harness_cultivation_dispatch(
        **{**request, "expected_policy": "harness.cultivation.evaluator"})
    assert first["status"] == "claimed", first
    assert duplicate["status"] == "duplicate"
    assert duplicate["execution_id"] == first["execution_id"]
    assert changed["status"] == "rejected"
    assert changed_route_retry["status"] == "rejected"
    assert mismatched_route_policy["status"] == "rejected"
    output_digest = "b" * 64
    cost_evidence_digest = "c" * 64
    output_record = service.record_harness_worker_output(
        execution_id=first["execution_id"], worker_request_id="wrq_11111111111111111111111111111111",
        output_digest=output_digest, cost_evidence_digest=cost_evidence_digest)
    assert output_record["status"] == "recorded"
    settlement = dict(
        proposal_id=proposal_id, reservation_id="reserve-12345678",
        submission_id="submission-12345678", allowance_equivalent_cost_usd=0.25,
        cost_basis="worker_allowance_equivalent_estimate",
        execution_id=first["execution_id"], worker_request_id="wrq_11111111111111111111111111111111",
        output_digest=output_digest, cost_evidence_digest=cost_evidence_digest)
    tampered_cost = service.settle_harness_cultivation_reservation(
        **{**settlement, "cost_evidence_digest": "d" * 64})
    assert tampered_cost["status"] == "rejected"
    settled = service.settle_harness_cultivation_reservation(**settlement)
    settled_duplicate = service.settle_harness_cultivation_reservation(**settlement)
    assert settled["status"] == "settled"
    assert settled_duplicate["status"] == "duplicate"
    with database.session() as session:
        links = session.query(orm.WoExecutionLink).filter_by(route="harness-cultivation").all()
        budget = session.get(orm.Setting, "harness.cultivation.budget.v1:" + proposal_id).value
    assert len(links) == 1
    assert links[0].model == "default_deepseek_go"
    assert budget["reservations"]["reserve-12345678"]["state"] == "settled"
    assert budget["settled_allowance_usd"] == 0.25
    assert budget["actual_billed_cost_usd"] is None

    uncertain_request = {**request, "submission_id": "submission-87654321",
                         "correlation_id": "correlation-87654321",
                         "reservation_id": "reserve-87654321",
                         "expected_model_route": "default_luna_go",
                         "expected_policy": "harness.cultivation.evaluator"}
    mismatched_route = service.claim_harness_cultivation_dispatch(
        **{**uncertain_request, "expected_model_route": "default_deepseek_go",
           "expected_policy": "harness.cultivation.generator"})
    assert mismatched_route["status"] == "rejected"
    uncertain_claim = service.claim_harness_cultivation_dispatch(**uncertain_request)
    marked = service.mark_harness_worker_outcome_unresolved(
        execution_id=uncertain_claim["execution_id"], stage="worker_response")
    marked_duplicate = service.mark_harness_worker_outcome_unresolved(
        execution_id=uncertain_claim["execution_id"], stage="worker_response")
    duplicate_claim = service.claim_harness_cultivation_dispatch(**uncertain_request)
    assert uncertain_claim["status"] == "claimed"
    assert marked["status"] == "marked_unresolved"
    assert marked_duplicate["status"] == "duplicate"
    assert duplicate_claim["status"] == "duplicate"
    assert duplicate_claim["execution_status"] == "outcome_unresolved"
    recovered_request_id = "wrq_" + "1" * 32
    recovered_digest = "e" * 64
    recovered_cost_digest = "f" * 64
    recovered_output = service.record_harness_worker_output(
        execution_id=uncertain_claim["execution_id"],
        worker_request_id=recovered_request_id,
        output_digest=recovered_digest,
        cost_evidence_digest=recovered_cost_digest,
    )
    assert recovered_output["status"] == "recorded"
    recovered_settlement = service.settle_harness_cultivation_reservation(
        proposal_id=proposal_id, reservation_id="reserve-87654321",
        submission_id="submission-87654321", allowance_equivalent_cost_usd=0.25,
        cost_basis="worker_allowance_equivalent_estimate",
        execution_id=uncertain_claim["execution_id"],
        worker_request_id=recovered_request_id, output_digest=recovered_digest,
        cost_evidence_digest=recovered_cost_digest)
    assert recovered_settlement["status"] == "settled"
    reconciliation = dict(
        execution_id=uncertain_claim["execution_id"], proposal_id=proposal_id,
        envelope_id=envelope_id, reservation_id="reserve-87654321",
        submission_id="submission-87654321", worker_request_id=recovered_request_id,
        worker_execution_id="1669f978-5677-49d0-9eeb-b9c7752b1de6",
        usage_call_id="clc_5a5c0b0e9346", route="default_luna_go",
        output_sha256=recovered_digest, cost_evidence_sha256=recovered_cost_digest,
        worker_result_sha256="1" * 64, usage_record_sha256="2" * 64,
        authorization_ref="57-HARNESS-02B-CONTRACT-CORRECTION-RECOVERY-AUTHORIZATION.md")
    reconciliation_event = service.record_harness_worker_reconciliation_event(**reconciliation)
    duplicate_reconciliation_event = service.record_harness_worker_reconciliation_event(**reconciliation)
    conflicting_reconciliation_event = service.record_harness_worker_reconciliation_event(
        **{**reconciliation, "worker_result_sha256": "3" * 64})
    assert reconciliation_event["status"] == "recorded", reconciliation_event
    assert duplicate_reconciliation_event["status"] == "duplicate"
    assert conflicting_reconciliation_event["status"] == "conflict"
    assert reconciliation_event["event"]["redispatched"] is False
    assert reconciliation_event["event"]["route_qualification"] == "not_established"
    with database.session() as session:
        unresolved = session.get(orm.WoExecutionLink, uncertain_claim["execution_id"])
        budget = session.get(orm.Setting, "harness.cultivation.budget.v1:" + proposal_id).value
        reconciliation_record = session.get(
            orm.Setting,
            "harness.cultivation.worker-reconciliation.v1:" + uncertain_claim["execution_id"])
        assert unresolved.finished_at
        assert "/outcome-unresolved/worker_response" in unresolved.external_ref
        assert unresolved.status == "settled"
        assert unresolved.model == "default_luna_go"
        assert unresolved.external_ref.endswith(
            f"/worker/{recovered_request_id}/{recovered_digest}/cost/{recovered_cost_digest}")
        assert reconciliation_record.value["events"] == [reconciliation_event["event"]]
        assert budget["reservations"]["reserve-87654321"]["state"] == "settled"
    database.dispose()


def test_harness_r1_reservation_plan_requires_owner_approval_and_is_bounded(tmp_path, runtime):
    from mission_control import models as orm
    from mission_control.harness_book_purpose import CANDIDATE_BINDINGS
    from mission_control.harness_cultivation import (
        ENVELOPE_ACCEPTANCE, ENVELOPE_ACCEPTANCE_POLICY, ENVELOPE_PROGRAMME_ID,
        ENVELOPE_STAGE_ID, cultivation_envelope_scope,
    )
    from mission_control.work_observation.envelopes import (
        EnvelopeService, commission_digest_of,
    )
    from mission_control.work_observation.proposals import scope_hash_of

    database = _seed(tmp_path, runtime)
    service = EnvelopeService(database)
    candidate_id = "candidate-17-durable-journal"
    binding = CANDIDATE_BINDINGS[candidate_id]
    scope = cultivation_envelope_scope(candidate_id=candidate_id, purpose_revision="1.0.0")
    proposal_id, envelope_id = "proposal-provision-123456", "envelope-provision-123456"
    action = "REQUEST_USER_DECISION"
    exclusions = "No live inference or manuscript modification in R1."
    imported_finding_id = "wf:imported:synthetic-provision-123456"
    with database.session() as session:
        proposal = orm.WoProposal(
            id=proposal_id, episode_id="ep:w", project_key="harness",
            action_category=action, objective="bounded R1 plan", scope=scope,
            exclusions=exclusions, acceptance_criteria=ENVELOPE_ACCEPTANCE,
            status="queued", version=1)
        proposal.scope_hash = scope_hash_of(action, scope, exclusions,
                                            ENVELOPE_ACCEPTANCE, 1)
        session.add(proposal)
        session.add(orm.WoProposalEvent(
            id="event-provision-owner", proposal_id=proposal_id,
            from_status="ready_for_review", to_status="approved",
            actor="owner", reason="isolated synthetic qualification"))
        session.add(orm.WoProposalEvent(
            id="event-provision-handoff", proposal_id=proposal_id,
            from_status="approved", to_status="queued",
            actor="owner", reason="manual handoff recorded"))
        imported_refs = [
            f"writer-finding:{binding['finding_id']}",
            f"writer-report:{binding['report_id']}@sha256:{binding['report_sha256']}",
            (f"source:{binding['chapter_id']}@sha256:{binding['source_sha256']}"
             f"#L{binding['start_line']}-L{binding['end_line']}"),
            f"writer-report-fingerprint:{binding['report_fingerprint']}",
        ]
        session.add(orm.WoFinding(
            id=imported_finding_id, episode_id="ep:w",
            kind="imported_editorial_evidence", severity="moderate",
            status="suspected", title="Imported Writer finding",
            rationale="Source-bound synthetic finding",
            evidence_refs=imported_refs,
            next_action="Use the exact imported evidence.",
            closure_evidence=""))
        session.add(orm.WoProposalFinding(
            proposal_id=proposal_id, finding_id=imported_finding_id))
        auth_ref = f"proposal:{proposal_id}@v1:{proposal.scope_hash}"
        session.add(orm.WoWorkEnvelope(
            id=envelope_id, episode_id="ep:w", programme_id=ENVELOPE_PROGRAMME_ID,
            stage_id=ENVELOPE_STAGE_ID, objective_ref="ob1", requirement_refs=[],
            repositories=[], commission_digest=commission_digest_of(
                "Do W", [], scope, ENVELOPE_ACCEPTANCE, auth_ref, [],
                ENVELOPE_ACCEPTANCE_POLICY), authorization_ref=auth_ref,
            acceptance_policy_ref=ENVELOPE_ACCEPTANCE_POLICY,
            originating_findings=[imported_finding_id], status="active"))

    binding_result = service.get_harness_cultivation_envelope_binding(
        envelope_id=envelope_id, candidate_id=candidate_id,
        purpose_revision="1.0.0")
    assert binding_result == {
        "proposal_id": proposal_id,
        "acceptance_criteria": ENVELOPE_ACCEPTANCE,
        "originating_finding_id": imported_finding_id,
    }

    operational = service.get_harness_cultivation_operational_state()
    assert operational["owner_approval_recorded"] is True
    assert operational["active_work_envelope_recorded"] is True
    assert operational["six_operation_reservation_plan_recorded"] is False

    operations = [{
        "submission_id": f"submission-plan-{index}",
        "correlation_id": f"correlation-plan-{index}",
        "route": "default_deepseek_go" if index == 1 else "default_luna_go",
        "policy": "harness.cultivation.generator" if index == 1 else "harness.cultivation.evaluator",
        "estimated_cost_usd": 0.0009 if index == 1 else 0.00072,
        "reserved_usd": 0.5,
    } for index in range(1, 5)]
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    from mission_control.api.harness import router as harness_router

    app = FastAPI()
    app.include_router(harness_router)
    app.state.envelope_service = service
    with TestClient(app, client=("127.0.0.1", 51001)) as api_client:
        response = api_client.post("/api/harness/cultivation/reservations", json={
            "proposal_id": proposal_id, "envelope_id": envelope_id,
            "operations": operations, "expires_at": "2999-01-01T00:00:00+00:00",
        })
        assert response.status_code == 200, response.text
        provisioned = response.json()
        malformed = api_client.post("/api/harness/cultivation/reservations", json={
            "proposal_id": proposal_id, "envelope_id": envelope_id,
            "operations": operations, "expires_at": "2999-01-01T00:00:00+00:00",
            "owner_approved": True,
        })
        assert malformed.status_code == 422
    assert provisioned["status"] == "provisioned"
    assert provisioned["ceiling_usd"] == 5.0
    assert provisioned["reserved_total_usd"] == 2.0
    assert len(provisioned["reservations"]) == 4
    assert len({item["submission_id"] for item in provisioned["reservations"].values()}) == 4
    with TestClient(app, client=("127.0.0.1", 51001)) as api_client:
        duplicate_response = api_client.post("/api/harness/cultivation/reservations", json={
            "proposal_id": proposal_id, "envelope_id": envelope_id,
            "operations": operations, "expires_at": "2999-01-01T00:00:00+00:00",
        })
        assert duplicate_response.status_code == 200, duplicate_response.text
        duplicate = duplicate_response.json()
    assert duplicate["status"] == "duplicate"
    with TestClient(app, client=("127.0.0.1", 51001)) as api_client:
        rejected = api_client.post("/api/harness/cultivation/reservations", json={
            "proposal_id": "proposal-no-owner-123456", "envelope_id": envelope_id,
            "operations": operations, "expires_at": "2999-01-01T00:00:00+00:00",
        })
        assert rejected.status_code == 422
    too_many = [{**item, "reserved_usd": 1.26} for item in operations]
    assert service.provision_harness_cultivation_reservations(
        proposal_id="proposal-other-123456", envelope_id=envelope_id,
        operations=too_many, expires_at="2999-01-01T00:00:00+00:00")["status"] == "rejected"

    first_reservation_id = next(iter(provisioned["reservations"]))
    revoked = service.revoke_harness_cultivation_reservation(
        proposal_id=proposal_id, reservation_id=first_reservation_id,
        actor="owner", reason="synthetic gate revocation")
    assert revoked["status"] == "revoked"
    assert service.revoke_harness_cultivation_reservation(
        proposal_id=proposal_id, reservation_id=first_reservation_id,
        actor="owner", reason="duplicate revoke")["status"] == "rejected"
    assert service.provision_harness_cultivation_reservations(
        proposal_id=proposal_id, envelope_id=envelope_id, operations=operations,
        expires_at="2000-01-01T00:00:00+00:00")["status"] == "rejected"
    outcome = {
        "schema_version": "harness.cultivation-outcome.v1",
        "project_id": "harness", "objective_id": "ob1",
        "execution_id": "wx:synthetic:12345678", "purpose_revision": "1.0.0",
        "candidates": [{"candidate_id": candidate_id, "candidate_sha256": "a" * 64}],
        "writer_receipts": ["writer-receipt-123456"],
        "independent_assessments": [], "workbench_proposals": [],
        "resource_evidence": {"investigation_ceiling_usd": 5.0},
        "recovery_evidence": {"generation_result": "recovered"},
        "outcome_classification": "synthetic_pending_author_review",
        "author_decision": "pending", "canonical_source_mutation": False,
    }
    saved = service.record_harness_cultivation_outcome(
        project_id="harness", objective_id="ob1",
        execution_id=outcome["execution_id"], outcome=outcome)
    assert saved["status"] == "recorded"
    assert service.record_harness_cultivation_outcome(
        project_id="harness", objective_id="ob1",
        execution_id=outcome["execution_id"], outcome=outcome)["status"] == "duplicate"
    retrieved = service.get_harness_cultivation_outcomes(
        project_id="harness", objective_id="ob1")
    assert retrieved["status"] == "available" and len(retrieved["records"]) == 1
    assert service.get_harness_cultivation_outcomes(
        project_id="harness", objective_id="different-objective")["records"] == []
    database.dispose()
