from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from mission_control.living_book import service
from mission_control.living_book.client import LivingBookError, LivingBookUnavailable
from mission_control.models import QualityEvaluation, now_iso


def _book_tree(tmp_path: Path) -> Path:
    root = tmp_path / "distillation"
    chapters = root / "content" / "books" / "distillation"
    chapters.mkdir(parents=True)
    (chapters / "01-chapter.md").write_text(
        "# First chapter\n\nA teacher signal.\n", encoding="utf-8"
    )
    (chapters / "02-chapter.md").write_text("# Second chapter\n\nA student.\n", encoding="utf-8")
    (root / "planning").mkdir()
    (root / "planning" / "01-evidence.md").write_text(
        "# Evidence\n\nNot a verdict.\n", encoding="utf-8"
    )
    (root / "public" / "images").mkdir(parents=True)
    (root / "public" / "images" / "cover.svg").write_text(
        "<svg xmlns='http://www.w3.org/2000/svg'></svg>", encoding="utf-8"
    )
    return root


def _project(client: TestClient, root: Path) -> str:
    response = client.post(
        "/api/projects",
        json={
            "id": "living-test",
            "name": "Living Test",
            "kind": "book",
            "repository_path": str(root),
            "book_title": "Living Test Book",
        },
    )
    assert response.status_code == 201, response.text
    updated = client.patch(
        "/api/books/book-living-test",
        json={
            "manuscript_paths": [str(root / "content" / "books" / "distillation")],
        },
    )
    assert updated.status_code == 200, updated.text
    return "living-test"


def _add_evaluation(client: TestClient) -> None:
    database = client.app.state.database
    with database.session() as session:
        session.add(
            QualityEvaluation(
                id="mqeval:living-test",
                project_id="living-test",
                book_id="",
                chapter_id="01-chapter.md",
                source_path="01-chapter.md",
                chapter_revision="a" * 64,
                rubric_id="manuscript-prose-v1",
                rubric_version=1,
                prompt_version="1",
                requested_model="model",
                actual_model="model",
                status="CURRENT",
                overall=3.0,
                aggregation_method="mean_equal_weights_v1",
                dimensions={
                    "clarity": {
                        "dimension": "clarity",
                        "score": 3,
                        "evidence": "A teacher signal.",
                        "evidence_validated": False,
                    },
                    "argument": {
                        "dimension": "argument",
                        "score": 3,
                        "evidence": "A student.",
                        "evidence_validated": False,
                    },
                    "precision": {
                        "dimension": "precision",
                        "score": 3,
                        "evidence": "",
                        "evidence_validated": False,
                    },
                    "economy": {
                        "dimension": "economy",
                        "score": 3,
                        "evidence": "",
                        "evidence_validated": False,
                    },
                    "voice": {
                        "dimension": "voice",
                        "score": 3,
                        "evidence": "",
                        "evidence_validated": False,
                    },
                    "structure": {
                        "dimension": "structure",
                        "score": 3,
                        "evidence": "",
                        "evidence_validated": False,
                    },
                },
                findings=[],
                uncertainty="Single-run model judgment.",
                limitations=["Single-run model judgment."],
                execution={},
                char_span=[],
                strategy="direct",
                created_at=now_iso(),
            )
        )
        session.commit()


class FakeAlive:
    base_url = "http://127.0.0.1:8000"

    def __init__(self, root: Path):
        self.root = str(root)
        self.calls: list[tuple[str, object]] = []
        self.registered = False

    async def health(self):
        return {"status": "ok"}

    async def list_books(self, manuscript_root: str):
        if not self.registered:
            return {"books": []}
        return {
            "books": [
                {
                    "id": "book-1",
                    "title": "Living Test Book",
                    "manuscript_root": self.root,
                }
            ]
        }

    async def book(self, book_id: str):
        return {
            "id": book_id,
            "title": "Living Test Book",
            "ready": True,
            "error": None,
            "source": {"binding_ref": "binding-1", "status": "current", "current": True,
                       "capture_ref": "capture-1", "mode": "pinned"},
            "chapters": [
                {"chapter_id": "01-chapter.md", "title": "First chapter", "status": "current"},
                {"chapter_id": "02-chapter.md", "title": "Second chapter", "status": "current"},
            ],
            "reading": None,
            "annotations": [],
            "notes": [],
            "conversations": [],
            "model": {"name": "model", "transport": "pi", "ready": True},
        }

    async def preview_source(self, path: str):
        self.calls.append(("preview", path))
        return {"root": path, "inventory": {"summary": {"files": 4, "bytes": 100}}}

    async def register_source(self, label: str, path: str, confirm_root: str):
        self.calls.append(("register", path))
        return {"capture": {"id": "capture-1", "content_sha256": "a" * 64}}

    async def approve_source(self, capture_id: str, **kwargs):
        self.calls.append(("approve", capture_id))
        return {"id": "approval-1", "capture_id": capture_id}

    async def register_book(self, body):
        self.calls.append(("book", body))
        self.registered = True
        return {"id": "book-1", "title": body["title"]}

    async def chapter(self, book_id: str, chapter_id: str):
        return {
            "chapter_id": chapter_id,
            "title": "First chapter",
            "markdown": "# First chapter\n\nA teacher signal.\n",
            "sha256": "a" * 64,
        }

    async def reading(self, book_id: str, body):
        return body

    async def annotations(self, book_id: str):
        return {"annotations": []}

    async def add_annotation(self, book_id: str, body):
        return {"id": "annotation-1", **body}

    async def remove_annotation(self, book_id: str, annotation_id: str):
        return {"id": annotation_id, "removed": True}

    async def ask(self, book_id: str, body):
        self.calls.append(("ask", body))
        return {"id": "conversation-1", "answer": "Grounded answer.", "status": "completed"}

    async def build_note(self, book_id: str, chapter_id: str, body):
        self.calls.append(("note", body))
        return {"id": "note-1", "chapter_id": chapter_id, "markdown": "## Note"}

    async def note(self, book_id: str, chapter_id: str):
        return {"id": "note-1", "chapter_id": chapter_id, "markdown": "## Note"}

    async def conversation(self, book_id: str, conversation_id: str):
        return {"id": conversation_id, "messages": []}

    async def refresh(self, book_id: str):
        self.calls.append(("refresh", book_id))
        return {"refresh": {"changed": False}}

    async def set_source_mode(self, binding_id: str, mode: str, capture_ref: str | None = None):
        self.calls.append(("source_mode", (binding_id, mode, capture_ref)))
        return {"binding": {"mode": mode, "capture_ref": capture_ref}}

    async def revoke_session(self, book_id: str, consent_ref: str):
        return {"state": "revoked"}


def test_status_is_truthful_when_alive_is_unavailable(client: TestClient, tmp_path, monkeypatch):
    root = _book_tree(tmp_path)
    _project(client, root)
    _add_evaluation(client)

    class Down(FakeAlive):
        async def health(self):
            return {"status": "unavailable", "detail": "ALIVE is not running."}

    monkeypatch.setattr(service, "_client", lambda session, settings: Down(root))
    response = client.get("/api/living-book/projects/living-test")
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["available"] is False
    assert body["state"] == "unavailable"
    assert body["quality"]["coverage"]["prose"]["current"] == 1
    assert body["quality"]["summary"]["overall_min"] == 3.0


def test_source_mode_live_switch_uses_registered_binding_and_refreshes(client: TestClient, tmp_path, monkeypatch):
    root = _book_tree(tmp_path)
    _project(client, root)
    alive = FakeAlive(root / "content" / "books" / "distillation")
    alive.registered = True
    monkeypatch.setattr(service, "_client", lambda session, settings: alive)

    response = client.post("/api/living-book/projects/living-test/source-mode", json={"mode": "live"})

    assert response.status_code == 200, response.text
    assert ("source_mode", ("binding-1", "live", None)) in alive.calls
    assert ("refresh", "book-1") in alive.calls


def test_connect_requires_explicit_approval_and_uses_candidate_roots(
    client: TestClient, tmp_path, monkeypatch
):
    root = _book_tree(tmp_path)
    _project(client, root)
    fake = FakeAlive(root / "content" / "books" / "distillation")
    monkeypatch.setattr(service, "_client", lambda session, settings: fake)

    state = client.get("/api/living-book/projects/living-test").json()
    assert state["state"] == "not_connected"
    assert {item["kind"] for item in state["candidates"]} == {"manuscript", "repository"}

    denied = client.post(
        "/api/living-book/projects/living-test/connect",
        json={"root": str(root), "approve": False},
    )
    assert denied.status_code == 403
    assert fake.calls == []

    preview = client.post(
        "/api/living-book/projects/living-test/connect/preview",
        json={"root": str(root)},
    )
    assert preview.status_code == 200, preview.text
    assert preview.json()["preview"]["root"] == str(root)

    connected = client.post(
        "/api/living-book/projects/living-test/connect",
        json={"root": str(root), "approve": True},
    )
    assert connected.status_code == 200, connected.text
    assert connected.json()["book"]["id"] == "book-1"
    assert ("approve", "capture-1") in fake.calls


def test_chapter_and_ask_preserve_quality_context(client: TestClient, tmp_path, monkeypatch):
    root = _book_tree(tmp_path)
    _project(client, root)
    _add_evaluation(client)
    fake = FakeAlive(root / "content" / "books" / "distillation")
    fake.registered = True
    monkeypatch.setattr(service, "_client", lambda session, settings: fake)

    status = client.get("/api/living-book/projects/living-test").json()
    assert status["state"] == "ready"
    assert status["quality"]["coverage"]["prose"]["current"] == 1

    chapter = client.get("/api/living-book/projects/living-test/chapters/01-chapter.md")
    assert chapter.status_code == 200, chapter.text
    assert "A teacher signal" in chapter.json()["markdown"]

    asked = client.post(
        "/api/living-book/projects/living-test/ask",
        json={
            "message": "Why did this score 3.0?",
            "chapter_id": "01-chapter.md",
            "scope": "chapter",
            "idempotency_key": "mission-ask-1",
        },
    )
    assert asked.status_code == 200, asked.text
    body = fake.calls[-1][1]
    assert body["quality_context"]["schema"] == "book-quality-context.v1"
    assert body["quality_context"]["measures"][0]["value"]["overall"] == 3.0
    assert body["quality_context"]["coverage"]["publication"]["status"] == "NOT_RUN"
    assert asked.json()["answer"] == "Grounded answer."


def test_quality_context_never_invents_a_composite(client: TestClient, tmp_path):
    root = _book_tree(tmp_path)
    _project(client, root)
    _add_evaluation(client)
    response = client.get(
        "/api/living-book/projects/living-test/quality",
        params={"chapter_id": "01-chapter.md"},
    )
    assert response.status_code == 200, response.text
    body = response.json()
    assert "composite" not in response.text.lower()
    assert body["summary"]["overall_min"] == 3.0
    assert body["coverage"]["technical"]["status"] == "NOT_RUN"
    assert body["coverage"]["publication"]["status"] == "NOT_RUN"
    assert body["measures"][0]["limitations"]
    assert body["limitations"][0].startswith("Prose scores are single-run")


def test_missing_living_note_is_null_not_unavailable(client: TestClient, tmp_path, monkeypatch):
    root = _book_tree(tmp_path)
    _project(client, root)
    fake = FakeAlive(root / "content" / "books" / "distillation")
    fake.registered = True

    async def no_note(book_id: str, chapter_id: str):
        return None

    fake.note = no_note
    monkeypatch.setattr(service, "_client", lambda session, settings: fake)
    response = client.get("/api/living-book/projects/living-test/notes/01-chapter.md")
    assert response.status_code == 200, response.text
    assert response.json() is None


def test_assets_are_bounded_to_book_images(client: TestClient, tmp_path):
    root = _book_tree(tmp_path)
    _project(client, root)

    served = client.get(
        "/api/living-book/projects/living-test/assets",
        params={"path": "images/cover.svg"},
    )
    assert served.status_code == 200, served.text
    assert served.headers["content-type"].startswith("image/svg")

    traversal = client.get(
        "/api/living-book/projects/living-test/assets",
        params={"path": "../secret.svg"},
    )
    assert traversal.status_code == 422

    non_image = client.get(
        "/api/living-book/projects/living-test/assets",
        params={"path": "content/books/distillation/01-chapter.md"},
    )
    assert non_image.status_code == 422


def _project_with_id(client: TestClient, root: Path, project_id: str, title: str) -> str:
    response = client.post(
        "/api/projects",
        json={
            "id": project_id,
            "name": title,
            "kind": "book",
            "repository_path": str(root),
            "book_title": f"{title} Book",
        },
    )
    assert response.status_code == 201, response.text
    updated = client.patch(
        f"/api/books/book-{project_id}",
        json={"manuscript_paths": [str(root / "content" / "books" / "distillation")]},
    )
    assert updated.status_code == 200, updated.text
    return project_id


def test_connect_distinguishes_alive_internal_error(client: TestClient, tmp_path, monkeypatch):
    root = _book_tree(tmp_path)
    _project(client, root)

    class Broken(FakeAlive):
        async def approve_source(self, capture_id: str, **kwargs):
            raise LivingBookError(
                "Operation failed; check integration configuration",
                500,
                "corr-test-1",
            )

    monkeypatch.setattr(service, "_client", lambda session, settings: Broken(root))
    response = client.post(
        "/api/living-book/projects/living-test/connect",
        json={"root": str(root), "approve": True},
    )
    assert response.status_code == 502, response.text
    message = response.json()["error"]["message"]
    assert "ALIVE failed internally" in message
    assert "corr-test-1" in message
    assert "proc-" in message


def test_connect_when_alive_offline_reports_unavailable(
    client: TestClient, tmp_path, monkeypatch
):
    root = _book_tree(tmp_path)
    _project(client, root)

    class Down(FakeAlive):
        async def preview_source(self, path: str):
            raise LivingBookUnavailable("ALIVE is not reachable at http://127.0.0.1:8000.")

    monkeypatch.setattr(service, "_client", lambda session, settings: Down(root))
    response = client.post(
        "/api/living-book/projects/living-test/connect",
        json={"root": str(root), "approve": True},
    )
    assert response.status_code == 503, response.text


def test_connect_rejects_unknown_root(client: TestClient, tmp_path, monkeypatch):
    root = _book_tree(tmp_path)
    _project(client, root)
    fake = FakeAlive(root / "content" / "books" / "distillation")
    monkeypatch.setattr(service, "_client", lambda session, settings: fake)
    response = client.post(
        "/api/living-book/projects/living-test/connect",
        json={"root": str(tmp_path / "elsewhere"), "approve": True},
    )
    assert response.status_code == 422, response.text
    assert fake.calls == []


def test_windows_path_normalization_matches_separators_and_case():
    assert service._norm("C:\\books\\math") == service._norm("c:/books/math")
    assert service._norm(None) == ""
    assert service._norm("C:\\books\\math\\") == service._norm("C:/books/math")


def test_duplicate_connect_registers_distinct_captures(client: TestClient, tmp_path, monkeypatch):
    root = _book_tree(tmp_path)
    _project(client, root)

    class Counting(FakeAlive):
        def __init__(self, root: Path):
            super().__init__(root)
            self.count = 0

        async def register_source(self, label: str, path: str, confirm_root: str):
            self.count += 1
            self.calls.append(("register", path))
            return {"capture": {"id": f"capture-{self.count}", "content_sha256": "a" * 64}}

    fake = Counting(root / "content" / "books" / "distillation")
    monkeypatch.setattr(service, "_client", lambda session, settings: fake)
    first = client.post(
        "/api/living-book/projects/living-test/connect",
        json={"root": str(root), "approve": True},
    )
    second = client.post(
        "/api/living-book/projects/living-test/connect",
        json={"root": str(root), "approve": True},
    )
    assert first.status_code == 200, first.text
    assert second.status_code == 200, second.text
    assert first.json()["capture"]["id"] != second.json()["capture"]["id"]


def test_register_book_failure_surfaces_without_silent_success(
    client: TestClient, tmp_path, monkeypatch
):
    root = _book_tree(tmp_path)
    _project(client, root)

    class NoSession(FakeAlive):
        async def register_book(self, body):
            raise LivingBookError("ALIVE could not create a reading session.", 400)

    monkeypatch.setattr(service, "_client", lambda session, settings: NoSession(root))
    response = client.post(
        "/api/living-book/projects/living-test/connect",
        json={"root": str(root), "approve": True},
    )
    assert response.status_code == 400, response.text
    assert "reading session" in response.json()["error"]["message"]


def test_connect_sends_bounded_ttl_and_scoped_request(client: TestClient, tmp_path, monkeypatch):
    from mission_control.living_book import service as living_service

    root = _book_tree(tmp_path)
    _project(client, root)
    seen: dict = {}

    class Recording(FakeAlive):
        async def approve_source(self, capture_id: str, **kwargs):
            seen.update(kwargs)
            return await super().approve_source(capture_id, **kwargs)

    monkeypatch.setattr(service, "_client", lambda session, settings: Recording(root))
    response = client.post(
        "/api/living-book/projects/living-test/connect",
        json={"root": str(root), "approve": True},
    )
    assert response.status_code == 200, response.text
    assert seen["ttl_seconds"] == living_service.PROJECT_REVIEW_TTL == 30 * 24 * 3600
    assert str(seen["request_id"]).startswith("mission-living-book-living-test-")


def test_connect_transfers_paths_not_manuscript_content(
    client: TestClient, tmp_path, monkeypatch
):
    root = _book_tree(tmp_path)
    _project(client, root)
    fake = FakeAlive(root / "content" / "books" / "distillation")
    monkeypatch.setattr(service, "_client", lambda session, settings: fake)
    response = client.post(
        "/api/living-book/projects/living-test/connect",
        json={"root": str(root), "approve": True},
    )
    assert response.status_code == 200, response.text
    kinds = [call[0] for call in fake.calls]
    assert kinds == ["preview", "register", "approve", "book"]
    for _kind, *args in fake.calls:
        for arg in args:
            if isinstance(arg, dict):
                assert "markdown" not in arg
                assert "content" not in arg or isinstance(arg["content"], str) and len(arg["content"]) < 500
            else:
                assert len(str(arg)) < 500


def test_memory_project_connects_independently(client: TestClient, tmp_path, monkeypatch):
    root = _book_tree(tmp_path)
    _project(client, root)
    _project_with_id(client, root, "living-memory", "Living Memory")
    fake = FakeAlive(root / "content" / "books" / "distillation")
    monkeypatch.setattr(service, "_client", lambda session, settings: fake)
    first = client.post(
        "/api/living-book/projects/living-test/connect",
        json={"root": str(root), "approve": True},
    )
    second = client.post(
        "/api/living-book/projects/living-memory/connect",
        json={"root": str(root), "approve": True},
    )
    assert first.status_code == 200, first.text
    assert second.status_code == 200, second.text


def test_revoke_session_passthrough(client: TestClient, tmp_path, monkeypatch):
    root = _book_tree(tmp_path)
    _project(client, root)
    fake = FakeAlive(root / "content" / "books" / "distillation")
    fake.registered = True
    monkeypatch.setattr(service, "_client", lambda session, settings: fake)
    response = client.post("/api/living-book/projects/living-test/sessions/consent-1/revoke")
    assert response.status_code == 200, response.text
    assert response.json()["state"] == "revoked"


def test_review_artifacts_lists_registered_alive_chapters_without_writer_findings(
    client: TestClient, tmp_path, monkeypatch
):
    root = _book_tree(tmp_path)
    _project(client, root)
    alive = FakeAlive(root / "content" / "books" / "distillation")
    alive.registered = True
    monkeypatch.setattr(service, "_client", lambda session, settings: alive)

    response = client.get("/api/living-book/artifacts")

    assert response.status_code == 200, response.text
    body = response.json()
    assert body["available"] is True
    assert [item["chapter"]["chapter_id"] for item in body["artifacts"]] == [
        "01-chapter.md", "02-chapter.md"
    ]
    assert all("findings" not in item["chapter"] for item in body["artifacts"])
