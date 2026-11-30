from __future__ import annotations

import hashlib
from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml
from fastapi.testclient import TestClient

from mission_control.publication import chapter_editor


def test_chapter_editor_registration_api_uses_host_configuration(client: TestClient, runtime):
    runtime.chapter_editor_chapters = "distillation:03-chapter.md,qualification:04-chapter.md"
    response = client.get("/api/publication/chapter-editor/registrations")
    assert response.status_code == 200
    assert response.json() == {"chapters": {
        "distillation": "03-chapter.md", "qualification": "04-chapter.md"}}


@pytest.mark.long
def test_handoff_binds_chapter_and_metadata_bytes_without_inference(tmp_path, monkeypatch):
    root = tmp_path / "book"
    (root / "metadata").mkdir(parents=True)
    chapter = root / "03-chapter.md"
    metadata = root / "metadata" / "03-chapter.yaml"
    chapter.write_text("# Chapter\n\nBody.\n", encoding="utf-8")
    metadata.write_text("title: Chapter\n", encoding="utf-8")
    monkeypatch.setattr(chapter_editor, "resolve_book_root", lambda *_: str(root))

    handoff = chapter_editor.build_handoff(None, None, "distillation", "03-chapter.md",
                                           "chapter.research.discover")

    doc = handoff["document_context"]
    assert handoff["selected_operation"] == "chapter.research.discover"
    assert doc["content_fingerprint"] == "sha256:" + hashlib.sha256(doc["content"].encode()).hexdigest()
    attachment = doc["attachments"][0]
    assert attachment["source_ref"].startswith("mission://distillation/")
    assert attachment["content_fingerprint"] == "sha256:" + hashlib.sha256(attachment["content"].encode()).hexdigest()


def test_handoff_rejects_unsupported_process_and_path(tmp_path, monkeypatch):
    root = tmp_path / "book"
    (root / "metadata").mkdir(parents=True)
    (root / "03-chapter.md").write_text("body", encoding="utf-8")
    (root / "metadata" / "03-chapter.yaml").write_text("title: x", encoding="utf-8")
    monkeypatch.setattr(chapter_editor, "resolve_book_root", lambda *_: str(root))
    try:
        chapter_editor.build_handoff(None, None, "distillation", "03-chapter.md", "repository.review")
    except ValueError as exc:
        assert "Unsupported Capsule operation" in str(exc)
    else:
        raise AssertionError("unsupported process was accepted")
    try:
        chapter_editor.build_handoff(None, None, "distillation", "..\\outside.md", "chapter.metadata.generate")
    except ValueError as exc:
        assert "registered NN-chapter.md" in str(exc)
    else:
        raise AssertionError("unbounded chapter path was accepted")


def test_registered_disposable_chapter_uses_its_own_metadata_without_distillation_context(tmp_path, monkeypatch):
    book = tmp_path / "book"
    content = book / "content"
    metadata_dir = book / "metadata"
    content.mkdir(parents=True)
    metadata_dir.mkdir()
    (content / "03-chapter.md").write_text("# Disposable chapter\n", encoding="utf-8")
    (metadata_dir / "03-chapter.yaml").write_text("title: Disposable chapter\n", encoding="utf-8")
    monkeypatch.setattr(chapter_editor, "resolve_book_root", lambda *_: str(content))
    settings = SimpleNamespace(book_root=tmp_path, fiction_book_root=None, repo_root=tmp_path,
                               chapter_editor_chapters="distillation:03-chapter.md,r4q-master-qualification:03-chapter.md")
    handoff = chapter_editor.build_handoff(None, settings, "r4q-master-qualification", "03-chapter.md",
                                           "chapter.metadata.generate")
    assert handoff["document_context"]["source_path"] == str(content / "03-chapter.md")
    assert [item["id"] for item in handoff["document_context"]["attachments"]] == ["chapter-metadata"]
    monkeypatch.setattr(chapter_editor, "_writer_request", lambda *_: {
        "outcome": "found",
        "chapter": {"path": str(content / "03-chapter.md"),
                    "sha256": "sha256:" + hashlib.sha256((content / "03-chapter.md").read_bytes()).hexdigest()},
        "metadata": {"path": str(metadata_dir / "03-chapter.yaml"),
                     "sha256": "sha256:" + hashlib.sha256((metadata_dir / "03-chapter.yaml").read_bytes()).hexdigest()},
    })
    identity = chapter_editor.build_source_identities(None, settings, "r4q-master-qualification", "03-chapter.md")
    assert identity["state"] == "AVAILABLE"
    assert identity["mission_context"] is None


def test_chapter_editor_rejects_unregistered_project(tmp_path, monkeypatch):
    monkeypatch.setattr(chapter_editor, "resolve_book_root", lambda *_: str(tmp_path))
    with pytest.raises(ValueError, match="not registered"):
        chapter_editor._paths(None, SimpleNamespace(chapter_editor_chapters="distillation:03-chapter.md"),
                              "r4q-master-qualification", "03-chapter.md")


def test_owner_source_identity_join_uses_writer_and_mission_authorities(tmp_path, monkeypatch):
    book = tmp_path / "book"
    (book / "metadata").mkdir(parents=True)
    chapter = book / "03-chapter.md"
    metadata = book / "metadata" / "03-chapter.yaml"
    chapter.write_bytes(b"# Chapter\n")
    metadata.write_bytes(b"chapter: {number: 3}\n")
    repo = tmp_path / "mission"
    context_path = repo / "docs/programmes/publication/CHAPTER-KNOWLEDGE-01/CK-03-CONTEXT-EVIDENCE.md"
    context_path.parent.mkdir(parents=True)
    context_path.write_bytes(b"Qualification fixture\n")
    monkeypatch.setattr(chapter_editor, "resolve_book_root", lambda *_: str(book))
    monkeypatch.setattr(chapter_editor, "_writer_request", lambda *_: {
        "outcome": "found", "authority": "Writer registered project source",
        "chapter": {"path": str(chapter), "sha256": "sha256:" + hashlib.sha256(chapter.read_bytes()).hexdigest()},
        "metadata": {"path": str(metadata), "sha256": "sha256:" + hashlib.sha256(metadata.read_bytes()).hexdigest()},
        "repository": {"state": "WORKING_TREE_CHANGED"}, "unsaved_editor_state": "UNOBSERVED"})
    settings = SimpleNamespace(book_root=book, fiction_book_root=None, repo_root=repo)
    result = chapter_editor.build_source_identities(None, settings, "distillation", "03-chapter.md")
    assert result["state"] == "AVAILABLE"
    assert result["writer"]["authority"] == "Writer registered project source"
    assert result["writer"]["repository"]["state"] == "WORKING_TREE_CHANGED"
    assert result["mission_context"]["sha256"] == "sha256:" + hashlib.sha256(context_path.read_bytes()).hexdigest()
    assert result["unsaved_editor_state"] == "UNOBSERVED"

    other = book / "03-copy.md"
    other.write_bytes(chapter.read_bytes())
    monkeypatch.setattr(chapter_editor, "_writer_request", lambda *_: {
        "outcome": "found", "chapter": {"path": str(other), "sha256": "sha256:" + hashlib.sha256(chapter.read_bytes()).hexdigest()},
        "metadata": {"path": str(metadata), "sha256": "sha256:" + hashlib.sha256(metadata.read_bytes()).hexdigest()}})
    wrong_path = chapter_editor.build_source_identities(None, settings, "distillation", "03-chapter.md")
    assert wrong_path["state"] == "UNKNOWN"
    assert wrong_path["writer_state"] == "MISMATCH"

    monkeypatch.setattr(chapter_editor, "_writer_request", lambda *_: (_ for _ in ()).throw(OSError()))
    unavailable = chapter_editor.build_source_identities(None, settings, "distillation", "03-chapter.md")
    assert unavailable["state"] == "UNKNOWN"
    assert unavailable["writer_state"] == "UNAVAILABLE"


@pytest.mark.parametrize("corruption", ["duplicate", "unresolved", "cycle", "ungrouped"])
def test_workflow_presentation_fails_closed_on_invalid_contract(tmp_path, corruption):
    repo = Path(__file__).resolve().parents[2]
    source = repo / "docs/programmes/publication/CHAPTER-KNOWLEDGE-01/workflow/technical_chapter_v1.yaml"
    definition = yaml.safe_load(source.read_text(encoding="utf-8"))
    by_id = {stage["id"]: stage for stage in definition["stages"]}
    if corruption == "duplicate":
        definition["stages"][1]["id"] = definition["stages"][0]["id"]
    elif corruption == "unresolved":
        by_id["metadata"]["prerequisites"]["execution"] = ["missing_stage"]
    elif corruption == "cycle":
        by_id["chapter_integrity"]["prerequisites"]["execution"] = ["metadata"]
        by_id["metadata"]["prerequisites"]["execution"] = ["chapter_integrity"]
    else:
        by_id["diagram_example_effectiveness"]["id"] = "unmapped_stage"
    workflow_path = tmp_path / "docs/programmes/publication/CHAPTER-KNOWLEDGE-01/workflow/technical_chapter_v1.yaml"
    workflow_path.parent.mkdir(parents=True)
    workflow_path.write_text(yaml.safe_dump(definition), encoding="utf-8")
    result = chapter_editor._workflow_contract(SimpleNamespace(repo_root=tmp_path))
    assert result["state"] == "INVALID"
    assert result["execution_enabled"] is False


def test_snapshot_projects_current_owner_observations_and_unknown_joins(tmp_path, monkeypatch):
    root = tmp_path / "book"
    (root / "metadata").mkdir(parents=True)
    chapter = root / "03-chapter.md"
    metadata = root / "metadata" / "03-chapter.yaml"
    chapter.write_text("chapter", encoding="utf-8")
    metadata.write_text("title: chapter", encoding="utf-8")
    source_sha = hashlib.sha256(chapter.read_bytes()).hexdigest()
    metadata_sha = hashlib.sha256(metadata.read_bytes()).hexdigest()
    monkeypatch.setattr(chapter_editor, "_paths", lambda *_: (root, chapter, metadata))
    def writer_request(path, **kwargs):
        if "metadata/check" in path:
            return {"ok": True, "result": {"outcome": "valid", "headline": "valid",
                    "source_document": {"sha256": metadata_sha},
                    "chapter": {"declared_title": "Chapter"},
                    "counts": {"concepts": 18, "arguments": 5, "evidence": 13, "definitions": 9, "questions": 6, "koans": 3},
                    "declaration": {"inherits": ["a", "b"], "introduces": ["c"]}}}
        return {"ok": True, "source": {"file_sha256": source_sha},
                "summary": {"issues": 42}, "issues": [{}] * 42,
                "execution": {"model_calls": "none"}}

    monkeypatch.setattr(chapter_editor, "_writer_request", writer_request)
    monkeypatch.setattr(chapter_editor, "_scan_cli", lambda command, *_: {
        "result": {"source_fingerprint": source_sha, "finding_count": 59,
                   "summary": {"total_findings": 59}}})
    snapshot = chapter_editor.build_snapshot(None, object(), "distillation", "03-chapter.md")
    assert snapshot["observations"]["metadata_validation"]["state"] == "VALIDATED"
    assert snapshot["observations"]["writing_patterns"]["count"] == 42
    assert snapshot["observations"]["complexity"]["count"] == 59
    assert snapshot["observations"]["mri"]["state"] == "UNKNOWN/BLOCKED"
    assert snapshot["observations"]["evidence_join"]["state"] == "NOT_ASSESSED"
    assert snapshot["observations"]["metadata_validation"]["declaration_counts"]["concepts"] == 18
    assert snapshot["observations"]["metadata_validation"]["inherited_concepts"] == 2
    assert snapshot["workflow"]["state"] == "DESIGN_ONLY"
    assert snapshot["workflow"]["execution_enabled"] is False
    stages = {stage["id"]: stage for group in snapshot["workflow"]["groups"] for stage in group["stages"]}
    assert set(stages) == {
        "chapter_integrity", "metadata", "mri", "patterns", "research", "research_verification",
        "strengthening", "post_strengthening_evaluation", "chapter_knowledge_graph",
        "knowledge_gap_assessment", "argument_prerequisite", "evidence_claim_verification", "cruft",
        "cognitive_complexity", "diagram_example_effectiveness", "targeted_corrections",
        "semantic_preservation", "technical_validation", "independent_final_editorial", "author_acceptance",
    }
    assert "chapter_snapshot" in stages["metadata"]["prerequisites"]["inputs"]
    assert stages["metadata"]["prerequisites"]["execution"] == []
    assert "chapter_integrity" not in stages["metadata"]["prerequisites"]["execution"]

    def missing_or_stale_writer(path, **kwargs):
        if "metadata/check" in path:
            return {"ok": True, "result": {"outcome": "valid", "source_document": {"sha256": "f" * 64}}}
        return {"ok": True, "summary": {"issues": 0}, "issues": []}

    monkeypatch.setattr(chapter_editor, "_writer_request", missing_or_stale_writer)
    monkeypatch.setattr(chapter_editor, "_scan_cli", lambda *_: {"result": {"summary": {"total_findings": 0}}})
    uncertain = chapter_editor.build_snapshot(None, object(), "distillation", "03-chapter.md")
    assert uncertain["observations"]["metadata_validation"]["state"] == "STALE"
    assert uncertain["observations"]["writing_patterns"]["state"] == "UNVERIFIED"
    assert uncertain["observations"]["cruft"]["state"] == "UNVERIFIED"


def test_writer_unavailable_is_not_reported_as_an_empty_success(tmp_path, monkeypatch):
    root = tmp_path / "book"
    (root / "metadata").mkdir(parents=True)
    chapter = root / "03-chapter.md"
    metadata = root / "metadata" / "03-chapter.yaml"
    chapter.write_text("chapter", encoding="utf-8")
    metadata.write_text("title: chapter", encoding="utf-8")
    monkeypatch.setattr(chapter_editor, "_paths", lambda *_: (root, chapter, metadata))
    def unavailable(*_args, **_kwargs):
        raise ConnectionError("injected Writer outage")
    monkeypatch.setattr(chapter_editor, "_writer_request", unavailable)
    monkeypatch.setattr(chapter_editor, "_scan_cli", unavailable)

    observations = chapter_editor.build_snapshot(None, object(), "distillation", "03-chapter.md")["observations"]
    for name in ("metadata_validation", "writing_patterns", "cruft", "complexity"):
        assert observations[name]["state"] == "UNAVAILABLE"
        assert "count" not in observations[name]


def test_missing_git_identity_remains_host_attested(tmp_path, monkeypatch):
    root = tmp_path / "book-without-git"
    (root / "metadata").mkdir(parents=True)
    chapter = root / "03-chapter.md"
    metadata = root / "metadata" / "03-chapter.yaml"
    chapter.write_bytes(b"chapter\r\n")
    metadata.write_bytes(b"title: chapter\r\n")
    monkeypatch.setattr(chapter_editor, "_paths", lambda *_: (root, chapter, metadata))
    monkeypatch.setattr(chapter_editor, "_writer_request", lambda *_args, **_kwargs: (_ for _ in ()).throw(ConnectionError("injected")))
    monkeypatch.setattr(chapter_editor, "_scan_cli", lambda *_args, **_kwargs: (_ for _ in ()).throw(FileNotFoundError("injected")))

    snapshot = chapter_editor.build_snapshot(None, object(), "distillation", "03-chapter.md")
    assert snapshot["chapter_sha256"] == hashlib.sha256(b"chapter\r\n").hexdigest()
    assert snapshot["source_revision"] == "host-attested"
    assert snapshot["source_identity"]["repository_revision"] == "host-attested"
