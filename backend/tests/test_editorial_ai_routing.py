from __future__ import annotations

import asyncio
import hashlib
from types import SimpleNamespace

from mission_control import editorial_ai
from mission_control.api import editorial_ai as editorial_ai_api


def test_review_studio_state_reads_workbench_proposal_resource(monkeypatch):
    requested = {}

    class Response:
        is_success = True

        @staticmethod
        def json():
            return {"status": "pending"}

    class Client:
        async def __aenter__(self):
            return self

        async def __aexit__(self, *_args):
            return False

        async def get(self, url):
            requested["url"] = url
            return Response()

    monkeypatch.setattr(editorial_ai, "_workbench_url", lambda _settings: "http://127.0.0.1:7426/")
    monkeypatch.setattr(editorial_ai.httpx, "AsyncClient", lambda **_kwargs: Client())
    request = SimpleNamespace(app=SimpleNamespace(state=SimpleNamespace(settings=object())))

    result = asyncio.run(editorial_ai.review_studio_workbench_action(
        request, "conversation id", "proposal/id", "state",
    ))

    assert result == {"status": "pending"}
    assert requested["url"] == (
        "http://127.0.0.1:7426/api/conversations/conversation%20id/"
        "review-studio/proposals/proposal%2Fid"
    )


def test_internal_proposal_admission_uses_loopback_service_route_without_browser_headers(monkeypatch):
    requested = {}

    class Response:
        is_success = True
        @staticmethod
        def json():
            return {"conversation_id": "wb-conv-1", "proposal": {"id": "rs-1", "status": "pending"}}

    class Client:
        async def __aenter__(self): return self
        async def __aexit__(self, *_args): return False
        async def post(self, url, json, headers):
            requested.update(url=url, body=json, headers=headers)
            return Response()

    source_text = "Original paragraph"
    replacement = "Revised paragraph"
    selected_sha = hashlib.sha256(source_text.encode()).hexdigest()
    replacement_sha = hashlib.sha256(replacement.encode()).hexdigest()
    source = {"canonical_path": r"C:\book\01.md", "path": "01.md", "sha256": "a" * 64,
              "capture_ref": "capture-1", "source_mode": "live", "text": source_text,
              "project_id": "book-a", "book_id": "book-1"}
    generation = {"source_sha256": "a" * 64, "selected_sha256": selected_sha,
                  "instruction_sha256": hashlib.sha256(b"Edit clearly").hexdigest(),
                  "candidate_sha256s": [replacement_sha], "observed_model": "deepseek-v4.1-flash"}
    critique = {"source_sha256": "a" * 64, "selected_sha256": selected_sha,
                "candidate_sha256": replacement_sha, "observed_model": "gpt-6-luna"}
    async def current_source(*_args, **_kwargs): return source
    monkeypatch.setattr(editorial_ai, "_source", current_source)
    monkeypatch.setattr(editorial_ai, "_recorded_worker_call", lambda _session, _id, operation:
                        generation if operation == "generate" else critique)
    monkeypatch.setattr(editorial_ai, "_budget", lambda _session: {"cap_usd": 5.0})
    monkeypatch.setattr(editorial_ai, "_workbench_url", lambda _settings: "http://127.0.0.1:8767")
    monkeypatch.setattr(editorial_ai.httpx, "AsyncClient", lambda **_kwargs: Client())
    request = SimpleNamespace(app=SimpleNamespace(state=SimpleNamespace(settings=object())))
    payload = SimpleNamespace(project_id="book-a", chapter_id="01.md", capture_ref="capture-1",
        source_mode="live", source_sha256="a" * 64, start=0, end=len(source_text),
        selected_text=source_text, selected_sha256=selected_sha, instruction="Edit clearly",
        replacement=replacement, critique_candidate_sha256=replacement_sha,
        generation_worker_request_id="wrq_generation", generation_candidate_sha256=replacement_sha,
        critique_worker_request_id="wrq_critique", idempotency_key="proposal-key-01")
    result = asyncio.run(editorial_ai.admit_proposal(request, object(), payload, internal_service=True))
    assert result["workbench"]["proposal"]["status"] == "pending"
    assert requested["url"] == "http://127.0.0.1:8767/api/review-studio/service-candidates"
    assert requested["headers"] == {"X-Review-Studio-Service-Caller": "mission-control"}
    assert "Origin" not in requested["headers"]
    assert requested["body"]["admission_mode"] == "mission_control_service"


def test_successful_mutation_refreshes_alive_and_reads_chapter_back(monkeypatch):
    calls = []

    async def workbench_state(_request, conversation_id, proposal_id, action):
        calls.append((conversation_id, proposal_id, action))
        return {"proposal": {
            "path": r"C:\isolated\book\06-chapter.md",
            "provenance": {
                "project_id": "isolated-book",
                "source": {"workbench_raw_sha256": "b" * 64},
                "review_studio": {
                    "writer_validation": {"candidate_document_fingerprint": "sha256:" + "a" * 64},
                },
            },
        }}

    async def refresh(_session, _settings, project_id):
        calls.append(("refresh", project_id))
        return {"refresh": {"current_capture_ref": "capture-after"}, "book": {}}

    async def chapter(_session, _settings, project_id, chapter_id):
        calls.append(("chapter", project_id, chapter_id))
        return {"sha256": "a" * 64}

    monkeypatch.setattr(editorial_ai, "review_studio_workbench_action", workbench_state)
    monkeypatch.setattr(editorial_ai_api.living_book_service, "refresh", refresh)
    monkeypatch.setattr(editorial_ai_api.living_book_service, "chapter", chapter)
    request = SimpleNamespace(app=SimpleNamespace(state=SimpleNamespace(settings=object())))

    result = asyncio.run(editorial_ai_api._refresh_after_mutation(
        "conversation-1", "proposal-1", request, object(), action="apply",
    ))

    assert result == {
        "status": "reconciled", "project_id": "isolated-book",
        "chapter_id": "06-chapter.md", "capture_ref": "capture-after",
        "expected_sha256": "a" * 64, "chapter_sha256": "a" * 64,
    }
    assert calls == [
        ("conversation-1", "proposal-1", "state"),
        ("refresh", "isolated-book"),
        ("chapter", "isolated-book", "06-chapter.md"),
    ]
