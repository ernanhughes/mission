from __future__ import annotations

import asyncio
import hashlib
from types import SimpleNamespace
import pytest

from mission_control import editorial_ai
from mission_control.models import Setting

pytestmark = pytest.mark.long


def test_json_output_accepts_fenced_json_and_rejects_non_json():
    assert editorial_ai._json_output('```json\n{"candidates": []}\n```') == {"candidates": []}
    with pytest.raises(editorial_ai.EditorialProblem, match="structured candidate contract"):
        editorial_ai._json_output("Here is a suggestion, but no JSON.")


def test_candidate_contract_requires_three_distinct_edits_and_preserves_quotes_numbers():
    source = 'Ada recorded "27 samples" in `sample_count`.'
    valid = {"candidates": [
        {"text": 'Ada carefully recorded "27 samples" in `sample_count`.', "rationale": "Adds a measured adverb."},
        {"text": 'Ada recorded "27 samples" in `sample_count`, carefully.', "rationale": "Adds a measured adverb."},
        {"text": 'Ada recorded "27 samples" and entered the count in `sample_count`.', "rationale": "Clarifies the reference."},
    ]}
    assert len(editorial_ai._validated_candidates(valid, source, "task")) == 3
    invalid = {"candidates": [dict(valid["candidates"][0]), dict(valid["candidates"][1]),
                              {"text": "Ada recorded samples.", "rationale": "Drops protected content."}]}
    with pytest.raises(editorial_ai.EditorialProblem, match="protected technical content"):
        editorial_ai._validated_candidates(invalid, source, "task")


def test_candidate_contract_preserves_protected_tokens_in_order_and_with_multiplicity():
    source = 'Keep 4.1 and 4.1, [the paper](https://example.test/a), $x^2$, `tensor_id`, {{< ref "chapter" >}}, (Smith et al., 2024).'
    candidate = 'Keep 4.1 and 4.1, [the paper](https://example.test/a), $x^2$, `tensor_id`, {{< ref "chapter" >}}, (Smith et al., 2024), clearly.'
    variants = [candidate, candidate.replace("4.1 and 4.1", "4.1"), candidate.replace("4.1 and 4.1", "4.1 and 4.2")]
    for index, text in enumerate(variants):
        value = {"candidates": [
            {"text": text, "rationale": "Edit."},
            {"text": f"Keep the detail: {text}", "rationale": "Edit."},
            {"text": f"In summary, {text}", "rationale": "Edit."},
        ]}
        if index:
            with pytest.raises(editorial_ai.EditorialProblem, match="protected technical content"):
                editorial_ai._validated_candidates(value, source, "task")
        else:
            assert len(editorial_ai._validated_candidates(value, source, "task")) == 3


def test_project_budget_persists_reservation_and_settlement(client):
    with client.app.state.database.session() as session:
        session.add(Setting(key=editorial_ai.BUDGET_KEY, value={
            "cap_usd": 5.0, "estimated_usd": 0.0, "reserved_usd": 0.0, "calls": []
        }, updated_at="2026-12-01T00:00:00Z"))
        session.commit()
        editorial_ai._reserve(session, "task-1:generate", "generate")
        reserved = editorial_ai._budget(session)
        assert reserved["reserved_usd"] == editorial_ai.RESERVATION_USD
        editorial_ai._settle(session, "task-1:generate", {
            "request_id": "wrq_test",
            "model_execution": {"execution_id": "exec-test", "cost": {"high_usd": 0.001}},
        })
        settled = editorial_ai._budget(session)
        assert settled["reserved_usd"] == 0
        assert settled["estimated_usd"] == 0.001
        assert settled["calls"][0]["worker_request_id"] == "wrq_test"


def test_project_budget_rejects_reservation_over_cap(client):
    with client.app.state.database.session() as session:
        session.add(Setting(key=editorial_ai.BUDGET_KEY, value={
            "cap_usd": 5.0, "estimated_usd": 4.75, "reserved_usd": 0.0, "calls": []
        }, updated_at="2026-12-01T00:00:00Z"))
        session.commit()
        with pytest.raises(editorial_ai.EditorialProblem, match="budget is reserved or exhausted"):
            editorial_ai._reserve(session, "task-2:generate", "generate")


def test_worker_call_result_persists_nested_candidate_provenance(client):
    candidate_hashes = ["a" * 64, "b" * 64, "c" * 64]
    with client.app.state.database.session() as session:
        session.add(Setting(key=editorial_ai.BUDGET_KEY, value={
            "cap_usd": 5.0, "estimated_usd": 0.0, "reserved_usd": 0.0,
            "calls": [{"call_id": "task:generate", "operation": "generate",
                       "status": "settled", "worker_request_id": "wrq_nested"}],
        }, updated_at="2026-12-01T00:00:00Z"))
        session.commit()
        editorial_ai._record_call_result(session, "wrq_nested", {"candidate_sha256s": candidate_hashes})
        session.expire_all()
        assert editorial_ai._budget(session)["calls"][0]["candidate_sha256s"] == candidate_hashes


def test_source_binding_separates_raw_file_and_markdown_digests(client, monkeypatch, tmp_path):
    class Request:
        app = type("App", (), {"state": type("State", (), {"settings": object()})()})()

    raw_bytes = b"complete raw chapter file"
    raw_digest = hashlib.sha256(raw_bytes).hexdigest()
    (tmp_path / "chapter.md").write_bytes(raw_bytes)

    async def status(*_args):
        return {"state": "ready", "book": {
            "id": "alive-book-test", "manuscript_root": str(tmp_path),
            "source": {"capture_ref": "capture-1", "mode": "pinned"},
            "chapters": [{"chapter_id": "chapter.md", "path": "chapter.md"}],
        }}

    value = "A😀 sentence."

    async def chapter(*_args):
        return {"markdown": value, "sha256": raw_digest, "path": "chapter.md"}

    monkeypatch.setattr(editorial_ai.living_book, "status", status)
    monkeypatch.setattr(editorial_ai.living_book, "chapter", chapter)
    text = "😀 sentence."
    asyncio.run(editorial_ai._source(Request(), None, "book", "chapter.md", capture_ref="capture-1", source_mode="pinned",
                                     source_sha256=raw_digest, start=1, end=12,
                                     selected_text=text, selected_sha256=editorial_ai.sha256(text)))

    with pytest.raises(editorial_ai.EditorialProblem, match="capture changed"):
        asyncio.run(editorial_ai._source(Request(), None, "book", "chapter.md", capture_ref="old-capture", source_mode="pinned",
                                         source_sha256=raw_digest, start=1, end=12,
                                         selected_text=text, selected_sha256=editorial_ai.sha256(text)))

    async def stale_digest(*_args):
        return {"markdown": value, "sha256": "0" * 64, "path": "chapter.md"}

    monkeypatch.setattr(editorial_ai.living_book, "chapter", stale_digest)
    with pytest.raises(editorial_ai.EditorialProblem, match="chapter content changed"):
        asyncio.run(editorial_ai._source(Request(), None, "book", "chapter.md", capture_ref="capture-1", source_mode="pinned",
                                         source_sha256=raw_digest, start=1, end=12,
                                         selected_text=text, selected_sha256=editorial_ai.sha256(text)))


def test_proposal_admission_forwards_verified_provenance_to_workbench(monkeypatch):
    original = "Exact current paragraph."
    replacement = "A precise revised paragraph."
    selected_sha = hashlib.sha256(original.encode()).hexdigest()
    replacement_sha = hashlib.sha256(replacement.encode()).hexdigest()
    instruction = "Improve clarity while preserving meaning."
    instruction_sha = hashlib.sha256(instruction.encode()).hexdigest()
    source_sha = "a" * 64
    posted = {}

    async def current_source(*_args, **_kwargs):
        return {"text": original, "sha256": source_sha, "capture_ref": "capture-live-1", "source_mode": "live",
                "canonical_path": "C:/isolated/book/chapter.md", "project_id": "project-1", "book_id": "alive-book-1"}

    calls = {
        "generation-1": {"operation": "generate", "status": "settled", "source_sha256": source_sha,
                         "selected_sha256": selected_sha, "instruction_sha256": instruction_sha,
                         "candidate_sha256s": ["b" * 64], "observed_model": "deepseek-v4.1-flash"},
        "critique-1": {"operation": "critique", "status": "settled", "source_sha256": source_sha,
                       "selected_sha256": selected_sha, "candidate_sha256": replacement_sha,
                       "observed_model": "gpt-6-luna"},
    }

    class FakeResponse:
        is_success = True
        status_code = 200

        @staticmethod
        def json():
            return {"proposal": {"id": "rs-durable-1"}}

    class FakeClient:
        async def __aenter__(self):
            return self

        async def __aexit__(self, *_args):
            return False

        async def post(self, url, *, json, headers=None):
            posted.update(url=url, body=json, headers=headers)
            return FakeResponse()

    monkeypatch.setattr(editorial_ai, "_source", current_source)
    monkeypatch.setattr(editorial_ai, "_require_local_same_origin", lambda _request: None)
    monkeypatch.setattr(editorial_ai, "_recorded_worker_call", lambda _session, request_id, _operation: calls[request_id])
    monkeypatch.setattr(editorial_ai, "_budget", lambda _session: {"cap_usd": 5.0})
    monkeypatch.setattr(editorial_ai, "_workbench_url", lambda _settings: "http://127.0.0.1:8001")
    monkeypatch.setattr(editorial_ai.httpx, "AsyncClient", lambda **_kwargs: FakeClient())
    payload = SimpleNamespace(
        project_id="project-1", chapter_id="chapter.md", capture_ref="capture-live-1", source_mode="live",
        source_sha256=source_sha, start=0, end=len(original), selected_text=original,
        selected_sha256=selected_sha, generation_worker_request_id="generation-1",
        generation_candidate_sha256="b" * 64, critique_worker_request_id="critique-1",
        critique_candidate_sha256=replacement_sha, instruction=instruction, replacement=replacement,
        idempotency_key="proposal-key-1",
    )
    request = SimpleNamespace(app=SimpleNamespace(state=SimpleNamespace(settings=object())))

    result = asyncio.run(editorial_ai.admit_proposal(request, None, payload))

    assert result["status"] == "proposal_retained"
    assert result["workbench"]["proposal"]["id"] == "rs-durable-1"
    assert posted["url"] == "http://127.0.0.1:8001/api/review-studio/candidates"
    assert posted["headers"] == {"Origin": "http://127.0.0.1:8001", "Sec-Fetch-Site": "same-origin"}
    assert posted["body"] == {
        "chapter_path": "C:/isolated/book/chapter.md", "project_id": "project-1", "book_id": "alive-book-1",
        "source_mode": "live", "alive_capture_ref": "capture-live-1", "alive_source_sha256": source_sha,
        "original_text": original, "original_sha256": selected_sha, "replacement": replacement,
        "rationale": instruction, "instruction_sha256": instruction_sha,
        "generation_request_id": "generation-1", "generation_model": "deepseek-v4.1-flash",
        "generation_candidate_sha256": "b" * 64, "critique_request_id": "critique-1",
        "critique_model": "gpt-6-luna", "critique_candidate_sha256": replacement_sha,
        "idempotency_key": "proposal-key-1",
    }
