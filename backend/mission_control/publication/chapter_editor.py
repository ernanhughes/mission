"""Read-only chapter identity and Writer observations for CK-03."""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

import yaml
from sqlalchemy.orm import Session

from mission_control.quality.service import resolve_book_root

_CHAPTER = re.compile(r"^\d{2}-chapter\.md$")
_PROJECT = re.compile(r"^[a-z0-9][a-z0-9._-]{0,79}$")
_OPERATIONS = {"chapter.metadata.generate", "chapter.research.discover"}
_WRITER = Path(r"C:\Projects\writer\venv\Scripts\writer.exe")
_WORKFLOW_GROUPS = {
    "Understand": {"chapter_integrity", "metadata", "mri", "patterns", "chapter_knowledge_graph", "argument_prerequisite"},
    "Investigate": {"research", "research_verification", "knowledge_gap_assessment", "evidence_claim_verification"},
    "Improve": {"strengthening", "cruft", "cognitive_complexity", "diagram_example_effectiveness", "targeted_corrections"},
    "Validate": {"post_strengthening_evaluation", "semantic_preservation", "technical_validation", "independent_final_editorial", "author_acceptance"},
}


def configured_chapters(settings: Any) -> dict[str, str]:
    """Explicit Chapter Editor pilot registrations from the running host."""
    raw = getattr(settings, "chapter_editor_chapters", "distillation:03-chapter.md")
    result: dict[str, str] = {}
    for entry in str(raw).split(","):
        entry = entry.strip()
        if not entry:
            continue
        project, separator, chapter = entry.partition(":")
        if not separator or not _PROJECT.fullmatch(project) or not _CHAPTER.fullmatch(chapter):
            raise ValueError("Invalid Chapter Editor project/chapter registration")
        if project in result:
            raise ValueError("Duplicate Chapter Editor project registration")
        result[project] = chapter
    return result


def _paths(session: Session, settings: Any, project_id: str, chapter_id: str) -> tuple[Path, Path, Path]:
    if not _CHAPTER.fullmatch(chapter_id):
        raise ValueError("Chapter must use the registered NN-chapter.md identifier")
    if configured_chapters(settings).get(project_id) != chapter_id:
        raise ValueError("Chapter Editor is not registered for this project and chapter")
    content = Path(resolve_book_root(session, project_id)).resolve()
    configured_roots = [Path(root).resolve() for root in (
        getattr(settings, "book_root", None), getattr(settings, "fiction_book_root", None)
    ) if root]
    if configured_roots and not any(content.is_relative_to(root) for root in configured_roots):
        raise ValueError("Resolved manuscript is outside Mission's configured book roots")
    chapter = (content / chapter_id).resolve()
    if chapter.parent != content or not chapter.is_file():
        raise ValueError(f"Chapter {chapter_id!r} is not present in the resolved book")
    book_root = content
    for parent in (content, *content.parents):
        if (parent / ".git").exists():
            book_root = parent
            break
    if book_root == content and content.name == "content" and (content.parent / "metadata").is_dir():
        book_root = content.parent
    metadata = (book_root / "metadata" / f"{chapter.stem}.yaml").resolve()
    if metadata.parent != (book_root / "metadata").resolve() or not metadata.is_file():
        raise ValueError(f"Metadata for {chapter_id!r} is not present in the resolved book")
    return book_root, chapter, metadata


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _writer_request(path: str, *, method: str = "GET", body: dict | None = None) -> dict:
    base = os.environ.get("MISSION_CONTROL_WRITER_WEB_URL", "http://127.0.0.1:8010").rstrip("/")
    host = urllib.parse.urlsplit(base)
    if (host.scheme != "http" or host.hostname not in {"127.0.0.1", "localhost", "::1"}
            or host.username is not None or host.password is not None
            or host.path not in {"", "/"} or host.query or host.fragment):
        raise ValueError("Writer observation bridge must use a loopback HTTP origin")
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(base + path, data=data, method=method,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=25) as response:
        result = json.loads(response.read())
    if not isinstance(result, dict) or result.get("ok") is False:
        raise ValueError("Writer returned an unavailable observation")
    return result


def _scan_cli(command: str, project_id: str, chapter_id: str, book_root: Path) -> dict:
    args = [_WRITER.as_posix(), command, "review", project_id, Path(chapter_id).stem,
            "--book-root", str(book_root), "--json"]
    if not _WRITER.is_file():
        raise FileNotFoundError("Configured Writer CLI is unavailable")
    result = subprocess.run(args, cwd=str(book_root), capture_output=True, text=True,
                            encoding="utf-8", errors="replace", timeout=35,
                            shell=False, check=False,
                            env={**{key: value for key, value in os.environ.items()
                                    if key.upper() in {"SYSTEMROOT", "WINDIR", "PATH", "TEMP", "TMP", "USERPROFILE", "LOCALAPPDATA", "APPDATA"}},
                                 "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"})
    if result.returncode:
        raise RuntimeError((result.stderr or result.stdout)[-2000:])
    payload = json.loads(result.stdout)
    if not isinstance(payload, dict):
        raise ValueError("Writer CLI returned a non-object observation")
    return payload


def _observation(state: str, **values: Any) -> dict:
    return {"state": state, **values}


def _workflow_contract(settings: Any) -> dict:
    """Read the trusted, design-only workflow as presentation data; never execute it."""
    repo_root = Path(getattr(settings, "repo_root", Path(__file__).resolve().parents[3])).resolve()
    path = repo_root / "docs" / "programmes" / "publication" / "CHAPTER-KNOWLEDGE-01" / "workflow" / "technical_chapter_v1.yaml"
    if not path.is_relative_to(repo_root) or not path.is_file():
        return {"state": "UNAVAILABLE", "reason": "The registered workflow definition was not found.", "groups": []}
    try:
        definition = yaml.safe_load(path.read_text(encoding="utf-8"))
        stages = definition["stages"]
        ids = [stage["id"] for stage in stages]
        known = set(ids)
        if len(ids) != len(known):
            raise ValueError("workflow stage IDs are not unique")
        for stage in stages:
            prerequisites = stage.get("prerequisites", {})
            refs = [ref for key in ("execution", "validation", "review", "author_acceptance")
                    for ref in prerequisites.get(key, [])]
            if any(ref not in known for ref in refs):
                raise ValueError("workflow contains an unresolved stage prerequisite")
        dependencies = {stage["id"]: [ref for key in ("execution", "validation", "review", "author_acceptance")
                                      for ref in stage.get("prerequisites", {}).get(key, [])]
                        for stage in stages}
        visiting: set[str] = set()
        visited: set[str] = set()
        def visit(stage_id: str) -> None:
            if stage_id in visiting:
                raise ValueError("workflow prerequisite graph contains a cycle")
            if stage_id in visited:
                return
            visiting.add(stage_id)
            for dependency in dependencies[stage_id]:
                visit(dependency)
            visiting.remove(stage_id)
            visited.add(stage_id)
        for stage_id in ids:
            visit(stage_id)
        groups = [{"name": name, "stages": [
            {"id": stage["id"], "title": stage["title"],
             "qualification": stage.get("qualification", "unknown"),
             "disabled_reason": stage.get("disabled_reason"),
             "prerequisites": stage.get("prerequisites", {}),
             "operations": [{"id": op["id"], "owner": op.get("owner"),
                             "reference": op.get("reference"),
                             "resolution": op.get("resolution"),
                             "mission_actionable": False}
                            for op in stage.get("operations", [])]}
            for stage in stages if stage["id"] in member_ids]}
            for name, member_ids in _WORKFLOW_GROUPS.items()]
        if {stage["id"] for group in groups for stage in group["stages"]} != known:
            raise ValueError("workflow stage is not assigned to a presentation group")
        return {"id": definition.get("id"), "version": definition.get("version"),
                "state": "DESIGN_ONLY", "execution_enabled": False,
                "reason": "Workflow stages are presented from the trusted design contract. Mission does not execute this YAML.",
                "groups": groups}
    except (KeyError, TypeError, ValueError, yaml.YAMLError) as exc:
        return {"state": "INVALID", "execution_enabled": False,
                "reason": f"Workflow contract is unavailable: {str(exc)[:200]}", "groups": []}


def build_snapshot(session: Session, settings: Any, project_id: str, chapter_id: str) -> dict:
    book_root, chapter, metadata = _paths(session, settings, project_id, chapter_id)
    chapter_bytes, metadata_bytes = chapter.read_bytes(), metadata.read_bytes()
    chapter_sha, metadata_sha = _sha(chapter_bytes), _sha(metadata_bytes)
    # Writer's cruft/complexity CLIs read UTF-8 text with universal newline
    # translation, then fingerprint the decoded text. Keep that identity
    # distinct from the raw-byte digest used for the chapter file identity.
    chapter_cli_text = chapter_bytes.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n")
    chapter_cli_sha = _sha(chapter_cli_text.encode("utf-8"))
    metadata_text = metadata_bytes.decode("utf-8-sig")
    metadata_writer_sha = _sha(metadata_text.replace("\r\n", "\n").replace("\r", "\n").encode("utf-8"))
    chapter_revision = "host-attested"  # content SHA verified; upstream revision is not resolved here

    try:
        query = urllib.parse.urlencode({"project_id": project_id, "chapter": chapter.name})
        metadata_result = _writer_request("/api/metadata/check?" + query)
        details = metadata_result.get("result", {})
        writer_metadata_sha = details.get("source_document", {}).get("sha256")
        metadata_freshness = (
            "UNVERIFIED" if not writer_metadata_sha else
            "STALE" if writer_metadata_sha != metadata_writer_sha else
            "VALIDATED" if details.get("outcome") == "valid" else "VALIDATION_FAILED"
        )
        metadata_observation = _observation(metadata_freshness,
            outcome=details.get("outcome", "unknown"), headline=details.get("headline"),
            source_sha256=details.get("source_document", {}).get("sha256"),
            chapter_title=(details.get("chapter", {}).get("front_matter_title")
                           or details.get("chapter", {}).get("declared_title")),
            declared_title=details.get("chapter", {}).get("declared_title"),
            declaration_counts={key: value for key, value in details.get("counts", {}).items()
                                if key in {"concepts", "arguments", "evidence", "definitions", "questions", "koans"}},
            inherited_concepts=len(details.get("declaration", {}).get("inherits", [])),
            introduced_concepts=len(details.get("declaration", {}).get("introduces", [])),
            authority="Writer", source_sha256_verified=(details.get("source_document", {}).get("sha256") == metadata_writer_sha))
    except Exception as exc:
        metadata_observation = _observation("UNAVAILABLE", authority="Writer", reason=str(exc)[:400])

    try:
        patterns = _writer_request("/api/artifacts/observe", method="POST",
                                   body={"project_id": project_id, "chapter": chapter.name})
        items = patterns.get("issues", patterns.get("findings", patterns.get("matches", [])))
        if not isinstance(items, list):
            items = []
        observed_sha = patterns.get("source", {}).get("file_sha256")
        pattern_freshness = ("UNVERIFIED" if not observed_sha else
                             "OBSERVED" if observed_sha == chapter_sha else "STALE")
        pattern_observation = _observation(pattern_freshness,
            count=patterns.get("summary", {}).get("issues", len(items)), findings=items[:100],
            source_sha256=observed_sha, authority="Writer",
            execution=patterns.get("execution", {}),
            note=("Pattern matches for review; not confirmed defects." if pattern_freshness == "OBSERVED"
                  else "Writer did not provide a comparable source digest." if pattern_freshness == "UNVERIFIED"
                  else "Writer observation source digest differs from the current file."))
    except Exception as exc:
        pattern_observation = _observation("UNAVAILABLE", authority="Writer", reason=str(exc)[:400])

    reports = {}
    for key, command in (("cruft", "cruft"), ("complexity", "complex")):
        try:
            payload = _scan_cli(command, project_id, chapter.name, book_root)
            result = payload.get("result", payload)
            source_digest = result.get("source_fingerprint") if isinstance(result, dict) else None
            report_freshness = ("UNVERIFIED" if not source_digest else
                                "OBSERVED" if source_digest == chapter_cli_sha else "STALE")
            summary = result.get("summary", {}) if isinstance(result, dict) else {}
            reports[key] = _observation(report_freshness,
                count=summary.get("total_findings", result.get("finding_count")),
                source_sha256=source_digest, report=result,
                note=("Observation only; not a confirmed editorial defect." if report_freshness == "OBSERVED"
                      else "Writer did not provide a comparable source digest." if report_freshness == "UNVERIFIED"
                      else "Writer report source digest differs from the current file."),
                authority="Writer")
        except Exception as exc:
            reports[key] = _observation("UNAVAILABLE", authority="Writer", reason=str(exc)[:400])

    return {
        "project_id": project_id, "book_title": "Distillation From First Principles" if project_id == "distillation" else project_id,
        "chapter_id": chapter.name, "chapter_title": metadata_observation.get("chapter_title") or chapter.stem,
        "chapter_path": str(chapter), "chapter_sha256": chapter_sha, "metadata_path": str(metadata),
        "metadata_sha256": metadata_sha, "source_revision": chapter_revision,
        "source_identity": {"chapter": "verified-content-sha256", "repository_revision": "host-attested"},
        "observations": {"metadata_validation": metadata_observation, "writing_patterns": pattern_observation,
                         **reports,
                         "mri": _observation("UNKNOWN/BLOCKED", reason="No-model MRI provenance has not been qualified."),
                         "evidence_join": _observation("NOT_ASSESSED", reason="Joined Evidence projection is unqualified."),
                         "knowledge_state": _observation("NOT_ASSESSED", reason="Knowledge-state join is unqualified.")},
        "capsule": {"metadata_process": "chapter.metadata.generate", "research_process": "chapter.research.discover",
                    "state": "available for human-directed prompt preparation", "dispatch": "not dispatched"},
        "workflow": _workflow_contract(settings),
        "workbench": {"state": "partial declaration graph; joins unqualified",
                      "url": getattr(settings, "workbench_url", "http://127.0.0.1:7420").rstrip("/") + "/#workspace=design"},
        "limitations": ["No composite quality score.", "A prepared prompt is not a completed operation.",
                        "No model inference, external submission, or manuscript mutation is performed by this view."],
    }


def build_source_identities(session: Session, settings: Any, project_id: str, chapter_id: str) -> dict:
    """Join Writer-owned current chapter/declaration identity with Mission-owned context identity."""
    import urllib.parse

    book_root, chapter, metadata = _paths(session, settings, project_id, chapter_id)
    chapter_sha = "sha256:" + _sha(chapter.read_bytes())
    metadata_sha = "sha256:" + _sha(metadata.read_bytes())
    query = urllib.parse.urlencode({"project_id": project_id, "chapter": chapter.name})
    def selected_path(path: str | None) -> Path | None:
        if not path:
            return None
        candidate = Path(path)
        if not candidate.is_absolute():
            candidate = book_root / candidate
        try:
            return candidate.resolve(strict=True)
        except OSError:
            return None

    try:
        writer = _writer_request(f"/api/metadata/source-identities?{query}")
        if writer.get("outcome") != "found":
            writer_state = "UNKNOWN"
            writer_reason = writer.get("detail") or writer.get("outcome") or "Writer identity unavailable"
        elif (writer.get("chapter", {}).get("sha256") != chapter_sha
              or writer.get("metadata", {}).get("sha256") != metadata_sha
              or selected_path(writer.get("chapter", {}).get("path")) != chapter.resolve()
              or selected_path(writer.get("metadata", {}).get("path")) != metadata.resolve()):
            writer_state = "MISMATCH"
            writer_reason = "Writer registered source paths do not match Mission's selected chapter/metadata files."
        else:
            writer_state, writer_reason = "AVAILABLE", None
    except Exception as exc:
        writer, writer_state = None, "UNAVAILABLE"
        writer_reason = f"Writer source identity service unavailable ({type(exc).__name__})."

    mission_root = Path(getattr(settings, "repo_root", Path(__file__).resolve().parents[3])).resolve()
    context_path = (mission_root / "docs" / "programmes" / "publication"
                    / "CHAPTER-KNOWLEDGE-01" / "CK-03-CONTEXT-EVIDENCE.md").resolve()
    context_identity = None
    if project_id == "distillation" and context_path.is_relative_to(mission_root) and context_path.is_file():
        context_identity = {"source_ref": "mission://mission/docs/programmes/publication/CHAPTER-KNOWLEDGE-01/CK-03-CONTEXT-EVIDENCE.md",
                            "sha256": "sha256:" + _sha(context_path.read_bytes()),
                            "authority": "Mission repository working tree"}
    context_required = project_id == "distillation"
    return {"state": "AVAILABLE" if writer_state == "AVAILABLE" and (context_identity or not context_required) else "UNKNOWN",
            "writer_state": writer_state, "writer_reason": writer_reason,
            "writer": writer,
            "mission_context": context_identity,
            "mission_selected_source": {"chapter_sha256": chapter_sha, "metadata_sha256": metadata_sha},
            "unsaved_editor_state": "UNOBSERVED",
            "repository_state": (writer or {}).get("repository", {"state": "UNKNOWN"})}


def build_handoff(session: Session, settings: Any, project_id: str, chapter_id: str, operation: str) -> dict:
    if operation not in _OPERATIONS:
        raise ValueError("Unsupported Capsule operation")
    _, chapter, metadata = _paths(session, settings, project_id, chapter_id)
    chapter_bytes, metadata_bytes = chapter.read_bytes(), metadata.read_bytes()
    chapter_sha, metadata_sha = _sha(chapter_bytes), _sha(metadata_bytes)
    content = chapter_bytes.decode("utf-8-sig")
    metadata_text = metadata_bytes.decode("utf-8-sig")
    mission_root = Path(getattr(settings, "repo_root", Path(__file__).resolve().parents[3])).resolve()
    qualification_path = (mission_root / "docs" / "programmes" / "publication"
                          / "CHAPTER-KNOWLEDGE-01" / "CK-03-CONTEXT-EVIDENCE.md").resolve()
    qualification_bytes = b""
    qualification_text = ""
    if project_id == "distillation":
        if not qualification_path.is_relative_to(mission_root) or not qualification_path.is_file():
            raise ValueError("CK-03 qualification context is unavailable inside the Mission repository")
        qualification_bytes = qualification_path.read_bytes()
        qualification_text = qualification_bytes.decode("utf-8-sig")
    document_id = f"{project_id}-{chapter.stem}"
    chapter_fingerprint = "sha256:" + _sha(content.encode("utf-8"))
    metadata_fingerprint = "sha256:" + _sha(metadata_text.encode("utf-8"))
    doc = {"schema_version": "stephanie.document-context.v1", "document_id": document_id,
           "document_title": f"{project_id} · {chapter.stem}", "document_type": "technical_book",
           "scope": "chapter", "classification": "internal", "document_state": "saved",
           "document_revision": chapter_fingerprint, "content_fingerprint": chapter_fingerprint,
           "chapter_id": chapter.stem, "content": content,
           "source_path": str(chapter), "source_sha256": chapter_sha,
           "source_refs": [f"mission://{project_id}/{chapter.name}"],
           "attachments": [{"id": "chapter-metadata", "title": metadata.name,
               "source_ref": f"mission://{project_id}/metadata/{metadata.name}",
               "source_revision": metadata_fingerprint, "content": metadata_text,
               "content_fingerprint": metadata_fingerprint, "source_sha256": metadata_sha,
               "classification": "internal"}]}
    if project_id == "distillation":
        doc["attachments"].append({"id": "ck03-qualification", "title": "CK-03 contextual evidence and acceptance limits",
                "source_ref": "mission://mission/docs/programmes/publication/CHAPTER-KNOWLEDGE-01/CK-03-CONTEXT-EVIDENCE.md",
                "source_revision": "sha256:" + _sha(qualification_text.encode("utf-8")),
                "content": qualification_text,
                "content_fingerprint": "sha256:" + _sha(qualification_text.encode("utf-8")),
                "source_sha256": _sha(qualification_bytes), "classification": "internal"})
    if (len(content) > 1_000_000 or len(metadata_text) > 200_000
            or len(qualification_text) > 200_000):
        raise ValueError("Chapter or metadata exceeds the bounded Capsule attachment size")
    if len(json.dumps(doc, ensure_ascii=False)) > 1_200_000:
        raise ValueError("Chapter and metadata exceed the bounded Stephanie handoff size")
    return {"schema_version": "stephanie.context.v1", "event_type": "stephanie.open",
            "event_id": f"mission-{chapter_sha[:24]}", "correlation_id": f"ck03-{chapter_sha[:24]}",
            "application": "mission", "context_type": "book.technical", "subject": document_id,
            "revision": None, "view": "chapter-editor", "document_id": document_id,
            "document_revision": chapter_fingerprint, "chapter_id": chapter.stem, "scope": "chapter",
            "document_type": "technical_book", "content_fingerprint": chapter_fingerprint,
            "document_context": doc, "document_state": "saved", "requested_mode": "generate_prompt",
            "selected_operation": operation}
