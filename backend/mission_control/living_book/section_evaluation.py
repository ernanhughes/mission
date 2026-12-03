"""Explicit, bounded section evaluation for the quality-map build action.

The reader never calls this module. The UI opens a preview, the owner selects
sections and confirms a route, and only then does the API run the existing
`ai.scoring.manuscript_cli` entry point per section excerpt. Each observation is
recorded append-only through the existing quality store; no manuscript is
written.
"""

from __future__ import annotations

import json
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Iterable

from sqlalchemy.orm import Session

from mission_control.core.errors import ValidationProblem
from mission_control.living_book.quality_map import (
    DIMENSIONS,
    build_quality_map,
    chapter_revision,
    split_sections,
)
from mission_control.models import Book
from mission_control.persistence.db import Database
from mission_control.quality.service import record_evaluation
from mission_control.schemas import QualityDimensionRead, QualityEvaluationCreate

DEFAULT_ROUTE = "opencode-go/deepseek-v4.1-flash"
MAX_SECTIONS_PER_REQUEST = 3
SECTION_EVALUATOR_VERSION = "excerpt-v1"


class SectionEvaluationError(RuntimeError):
    pass


def evaluator_status(settings) -> dict[str, Any]:
    python = str(getattr(settings, "quality_eval_python", "") or "").strip()
    available = bool(python and Path(python).is_file())
    return {
        "available": available,
        "python_configured": bool(python),
        "route": DEFAULT_ROUTE,
        "max_sections_per_request": MAX_SECTIONS_PER_REQUEST,
        "detail": (
            "Section evaluation is ready."
            if available
            else "MISSION_CONTROL_QUALITY_EVAL_PYTHON is not configured to an existing Python."
        ),
        "cost_note": (
            "The model route is explicit. The provider may report zero cost; "
            "this is an allowance-equivalent observation, not a provider invoice."
        ),
    }


def _current_revision(chapter: dict[str, Any]) -> tuple[str, str, bool]:
    rendered = chapter_revision(str(chapter.get("markdown") or ""))
    recorded = str(chapter.get("sha256") or "").lower()
    valid = len(recorded) == 64 and all(char in "0123456789abcdef" for char in recorded)
    return (recorded if valid else rendered), rendered, valid


def preview(
    database: Database,
    settings,
    project_id: str,
    chapter: dict[str, Any],
) -> dict[str, Any]:
    """Return the sections that can be evaluated without calling a model."""
    chapter_id = str(chapter.get("chapter_id") or "")
    with database.session() as session:
        quality_map = build_quality_map(session, settings, project_id, chapter)
    rows = quality_map["rows"]
    candidates = [row for row in rows if row["status"] != "CURRENT"]
    default_ids = [row["section_id"] for row in candidates[:MAX_SECTIONS_PER_REQUEST]]
    return {
        "schema": "living-book-section-evaluation-preview.v1",
        "project_id": project_id,
        "chapter_id": chapter_id,
        "source_revision": quality_map["chapter"]["source_revision"],
        "rendered_revision": quality_map["chapter"]["rendered_revision"],
        "evaluator": evaluator_status(settings),
        "coverage": quality_map["coverage"],
        "sections": [
            {
                "section_id": row["section_id"],
                "title": row["title"],
                "word_count": row["word_count"],
                "status": row["status"],
                "overall": row["overall"],
                "evaluation_id": row["evaluation_id"],
                "reason": row["reason"],
                "recommended": row["section_id"] in default_ids,
            }
            for row in rows
        ],
        "default_section_ids": default_ids,
        "candidate_count": len(candidates),
        "limitations": [
            "A section is scored as a standalone excerpt; the whole chapter is not sent.",
            "One model run per section; repeatability is not established.",
            "The reader never starts this action by itself.",
        ],
    }


def _evaluate_excerpt(
    *,
    python: str,
    text: str,
    chapter_id: str,
    route: str,
) -> dict[str, Any]:
    """Run the existing manuscript CLI on exactly one rendered section."""
    with tempfile.TemporaryDirectory(prefix="mc-quality-section-") as directory:
        path = Path(directory) / "section.md"
        path.write_text(text, encoding="utf-8")
        completed = subprocess.run(
            [
                python,
                "-m",
                "ai.scoring.manuscript_cli",
                "--chapter",
                str(path),
                "--chapter-id",
                chapter_id,
                "--route",
                route,
            ],
            capture_output=True,
            text=True,
            timeout=900,
        )
    if completed.returncode not in (0, 2, 3):
        raise SectionEvaluationError(
            f"section evaluator exited {completed.returncode}: "
            f"{(completed.stderr or completed.stdout or '')[:800]}"
        )
    lines = (completed.stdout or "").strip().splitlines()
    if not lines:
        raise SectionEvaluationError(
            f"section evaluator returned no output: {(completed.stderr or '')[:800]}"
        )
    try:
        payload = json.loads(lines[-1])
    except ValueError as exc:
        raise SectionEvaluationError(f"section evaluator output was not JSON: {exc}") from exc
    if payload.get("status") in ("BLOCKED", "ERROR") or not payload.get("dimensions"):
        raise SectionEvaluationError(
            "section evaluator did not produce a scored observation: "
            + json.dumps(payload, ensure_ascii=False)[:1200]
        )
    return payload


def _dimensions_from_payload(payload: dict[str, Any]) -> dict[str, QualityDimensionRead]:
    raw = payload.get("dimensions") or {}
    dimensions: dict[str, QualityDimensionRead] = {}
    for name in DIMENSIONS:
        entry = raw.get(name)
        if not isinstance(entry, dict) or not isinstance(entry.get("score"), (int, float)):
            raise SectionEvaluationError(f"evaluator omitted dimension {name!r}")
        score = int(entry["score"])
        if not 1 <= score <= 5:
            raise SectionEvaluationError(f"evaluator returned out-of-range {name}={score}")
        dimensions[name] = QualityDimensionRead(
            dimension=name,
            score=score,
            evidence=str(entry.get("evidence") or ""),
            evidence_validated=bool(entry.get("evidence_validated")),
        )
    return dimensions


def _record_blocked(
    session: Session,
    *,
    project_id: str,
    book_id: str,
    chapter: dict[str, Any],
    section,
    source_revision: str,
    route: str,
    error: str,
) -> str:
    payload = QualityEvaluationCreate(
        project_id=project_id,
        book_id=book_id,
        chapter_id=str(chapter.get("chapter_id") or ""),
        source_path=str(chapter.get("path") or ""),
        chapter_revision=source_revision,
        status="BLOCKED",
        overall=None,
        dimensions={},
        findings=[],
        uncertainty="",
        limitations=["section scope only", "model execution did not complete"],
        execution={
            "requested_model": route,
            "actual_model": "",
            "status": "blocked",
            "transport": "ai.scoring.manuscript_cli",
            "section_evaluator": SECTION_EVALUATOR_VERSION,
            "error": error[:1500],
        },
        section_id=section.section_id,
        section_title=section.title,
        char_span=[section.start, section.end],
        section_sha=section.sha256,
        strategy="direct",
    )
    record = record_evaluation(session, payload)
    session.commit()
    return record.id


def evaluate(
    database: Database,
    settings,
    project_id: str,
    chapter: dict[str, Any],
    *,
    section_ids: Iterable[str],
    route: str = DEFAULT_ROUTE,
    confirm: bool = False,
) -> dict[str, Any]:
    """Evaluate the selected sections after explicit confirmation.

    At most three sections per request keeps the HTTP request bounded. Existing
    current, complete observations are reused rather than re-billed.
    """
    if not confirm:
        raise ValidationProblem("explicit confirmation is required before section evaluation")
    if route != DEFAULT_ROUTE:
        raise ValidationProblem(
            f"route {route!r} is not enabled for section evaluation; use {DEFAULT_ROUTE!r}"
        )
    status = evaluator_status(settings)
    if not status["available"]:
        raise ValidationProblem(status["detail"])
    selected = list(dict.fromkeys(str(item) for item in section_ids))
    if not selected:
        raise ValidationProblem("select at least one section")
    if len(selected) > MAX_SECTIONS_PER_REQUEST:
        raise ValidationProblem(
            f"at most {MAX_SECTIONS_PER_REQUEST} sections can be evaluated per request"
        )

    chapter_id = str(chapter.get("chapter_id") or "")
    source_revision, rendered_revision, identity_ok = _current_revision(chapter)
    if not identity_ok:
        raise ValidationProblem("the chapter does not carry a valid source SHA-256")
    sections = {section.section_id: section for section in split_sections(chapter["markdown"], chapter_id)}
    unknown = [section_id for section_id in selected if section_id not in sections]
    if unknown:
        raise ValidationProblem(f"unknown section id(s): {', '.join(unknown)}")

    with database.session() as session:
        existing_map = build_quality_map(session, settings, project_id, chapter)
        rows = {row["section_id"]: row for row in existing_map["rows"]}
        book = session.query(Book).filter(Book.project_id == project_id).first()
        book_id = book.id if book is not None else ""
        observations: list[dict[str, Any]] = []
        for section_id in selected:
            section = sections[section_id]
            row = rows.get(section_id)
            if row is not None and row["status"] == "CURRENT":
                observations.append(
                    {
                        "section_id": section_id,
                        "title": section.title,
                        "status": "REUSED_CURRENT",
                        "evaluation_id": row.get("evaluation_id"),
                        "overall": row.get("overall"),
                    }
                )
                continue
            try:
                result = _evaluate_excerpt(
                    python=str(settings.quality_eval_python),
                    text=section.text,
                    chapter_id=f"{chapter_id}#{section_id[:12]}",
                    route=route,
                )
                dimensions = _dimensions_from_payload(result)
                overall = round(
                    sum(entry.score for entry in dimensions.values()) / len(dimensions), 2
                )
                source_execution = result.get("execution") or {}
                execution = {
                    "requested_model": route,
                    "actual_model": result.get("actual_model")
                    or source_execution.get("actual_model")
                    or route,
                    "status": "succeeded",
                    "transport": "ai.scoring.manuscript_cli",
                    "section_evaluator": SECTION_EVALUATOR_VERSION,
                    "source_revision": source_revision,
                    "rendered_markdown_sha256": rendered_revision,
                    "prompt_version": "1",
                    "input_tokens": source_execution.get("input_tokens"),
                    "output_tokens": source_execution.get("output_tokens"),
                    "cost_usd": source_execution.get("cost_usd"),
                    "token_usage": source_execution.get("token_usage") or "provider_reported",
                }
                payload = QualityEvaluationCreate(
                    project_id=project_id,
                    book_id=book_id,
                    chapter_id=chapter_id,
                    source_path=str(chapter.get("path") or ""),
                    chapter_revision=source_revision,
                    rubric_id="manuscript-prose-v1",
                    rubric_version=1,
                    prompt_version="1",
                    requested_model=route,
                    actual_model=execution["actual_model"],
                    status="CURRENT",
                    overall=overall,
                    aggregation_method="mean_equal_weights_v1",
                    dimensions=dimensions,
                    findings=list(result.get("findings") or []),
                    uncertainty=(
                        "Section-scope model judgment. The excerpt was scored as a standalone "
                        "section, not as a whole chapter."
                    ),
                    limitations=[
                        "section scope only",
                        "single-run model judgment; repeatability not established",
                        "section excerpt evaluated without the rest of the chapter in context",
                    ],
                    execution=execution,
                    section_id=section.section_id,
                    section_title=section.title,
                    char_span=[section.start, section.end],
                    section_sha=section.sha256,
                    strategy="direct",
                )
                record = record_evaluation(session, payload)
                session.commit()
                observations.append(
                    {
                        "section_id": section_id,
                        "title": section.title,
                        "status": "EVALUATED",
                        "evaluation_id": record.id,
                        "overall": overall,
                    }
                )
            except Exception as exc:  # noqa: BLE001 - record the failure, stop the batch
                error = f"{type(exc).__name__}: {str(exc)[:1200]}"
                try:
                    blocked_id = _record_blocked(
                        session,
                        project_id=project_id,
                        book_id=book_id,
                        chapter=chapter,
                        section=section,
                        source_revision=source_revision,
                        route=route,
                        error=error,
                    )
                except Exception:  # noqa: BLE001 - never hide the original error
                    blocked_id = ""
                observations.append(
                    {
                        "section_id": section_id,
                        "title": section.title,
                        "status": "ERROR",
                        "evaluation_id": blocked_id,
                        "error": error,
                    }
                )
                break
    return {
        "schema": "living-book-section-evaluation-result.v1",
        "project_id": project_id,
        "chapter_id": chapter_id,
        "source_revision": source_revision,
        "rendered_revision": rendered_revision,
        "route": route,
        "observations": observations,
        "reused": sum(1 for item in observations if item["status"] == "REUSED_CURRENT"),
        "evaluated": sum(1 for item in observations if item["status"] == "EVALUATED"),
        "errors": [item for item in observations if item["status"] == "ERROR"],
        "limitations": [
            "Section scores are single-run model judgments, not independent review.",
            "Only the selected sections were evaluated; the rest remain NOT_EVALUATED.",
            "No manuscript file was changed.",
        ],
    }
