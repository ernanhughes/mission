"""Read-only section-level quality map for the Living Book reader.

The reader asks one question: "What do we actually know about this exact
passage?" This module answers with explicit evidence identity, not a painted
chapter score. A row is CURRENT only when its chapter revision, character
span, and section SHA-256 all match the text the reader is displaying.

ZeroModel receives only complete, source-matched rows. Missing or stale
sections stay in the reader as neutral rows and never enter the VPM matrix.
No model is called here; no manuscript is written.
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable
from urllib.parse import quote

from sqlalchemy import select
from sqlalchemy.orm import Session

from mission_control.living_book.zeromodel_bridge import (
    ZeroModelUnavailable,
    compile_section_quality_report,
)
from mission_control.models import Book, Project, QualityEvaluation
from mission_control.quality.service import DIMENSIONS

SCHEMA = "living-book-quality-map.v1"
RUBRIC_ID = "manuscript-prose-v1"
RUBRIC_VERSION = 1
SCALE_MIN = 1
SCALE_MAX = 5

DIMENSION_LABELS = {
    "clarity": "Clarity",
    "argument": "Argument",
    "precision": "Precision",
    "economy": "Economy",
    "voice": "Voice",
    "structure": "Structure",
}

# Declared, fixed rubric thresholds. These are deliberately not derived from
# the observed distribution of the current chapter. A good chapter must not
# turn red merely because one section is its weakest.
BANDS = (
    {"id": "strong", "label": "Strong", "min_score": 4.0, "max_score": 5.0, "tone": "strong"},
    {"id": "moderate", "label": "Moderate", "min_score": 3.0, "max_score": 3.0, "tone": "moderate"},
    {"id": "weak", "label": "Concern", "min_score": 1.0, "max_score": 2.0, "tone": "weak"},
)
BAND_BY_ID = {band["id"]: band for band in BANDS}

_FRONT_MATTER = re.compile(r"^\+\+\+\s*\n[\s\S]*?\n\+\+\+\s*\n?")
_HEADING = re.compile(r"^(#{1,4})\s+(.+?)\s*$")
_FENCE = re.compile(r"^\s*```")


@dataclass(frozen=True)
class SectionSpan:
    section_id: str
    ordinal: int
    level: int
    title: str
    start: int
    end: int
    text: str
    sha256: str
    word_count: int


def normalize_markdown(markdown: str) -> str:
    return (markdown or "").replace("\r\n", "\n").replace("\r", "\n")


def chapter_revision(markdown: str) -> str:
    """The same CRLF-normalized SHA-256 Mission's quality runner records."""
    return hashlib.sha256(normalize_markdown(markdown).encode("utf-8")).hexdigest()


def _front_matter_end(text: str) -> int:
    match = _FRONT_MATTER.match(text)
    return match.end() if match else 0


def _stable_section_id(chapter_id: str, title: str, occurrence: int, level: int) -> str:
    identity = f"{chapter_id}\0{level}\0{title.casefold()}\0{occurrence}"
    return hashlib.sha256(identity.encode("utf-8")).hexdigest()


def split_sections(markdown: str, chapter_id: str) -> list[SectionSpan]:
    """Split normalized Markdown into exact source spans, preserving order.

    Headings inside fenced code blocks are not headings. The preamble before
    the first heading becomes an explicit `Opening` section when it contains
    prose. Every span is in Unicode code points over the normalized full
    chapter, which is also what `BookMarkdown.tsx` exposes to the browser.
    """
    text = normalize_markdown(markdown)
    body_start = _front_matter_end(text)
    lines = text.splitlines(keepends=True)

    offsets: list[int] = []
    cursor = 0
    for line in lines:
        offsets.append(cursor)
        cursor += len(line)

    headings: list[tuple[int, int, str]] = []
    in_fence = False
    for index, line in enumerate(lines):
        if offsets[index] < body_start:
            continue
        if _FENCE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        match = _HEADING.match(line.rstrip("\n"))
        if not match:
            continue
        level = len(match.group(1))
        title = match.group(2).strip()
        if not title:
            continue
        headings.append((offsets[index], level, title))

    sections: list[SectionSpan] = []
    chapter_occurrences: dict[tuple[int, str], int] = {}
    if headings:
        first_start = headings[0][0]
        preamble = text[body_start:first_start]
        if preamble.strip():
            lead = len(preamble) - len(preamble.lstrip())
            start = body_start + lead
            end = first_start
            chunk = text[start:end]
            sections.append(
                SectionSpan(
                    section_id=_stable_section_id(chapter_id, "Opening", 0, 0),
                    ordinal=0,
                    level=0,
                    title="Opening",
                    start=start,
                    end=end,
                    text=chunk,
                    sha256=hashlib.sha256(chunk.encode("utf-8")).hexdigest(),
                    word_count=len(re.findall(r"\b[\w'-]+\b", chunk)),
                )
            )
    for index, (start, level, title) in enumerate(headings):
        end = headings[index + 1][0] if index + 1 < len(headings) else len(text)
        chunk = text[start:end]
        key = (level, title.casefold())
        occurrence = chapter_occurrences.get(key, 0)
        chapter_occurrences[key] = occurrence + 1
        sections.append(
            SectionSpan(
                section_id=_stable_section_id(chapter_id, title, occurrence, level),
                ordinal=len(sections),
                level=level,
                title=title,
                start=start,
                end=end,
                text=chunk,
                sha256=hashlib.sha256(chunk.encode("utf-8")).hexdigest(),
                word_count=len(re.findall(r"\b[\w'-]+\b", chunk)),
            )
        )
    if not sections:
        chunk = text[body_start:]
        if chunk.strip():
            sections.append(
                SectionSpan(
                    section_id=_stable_section_id(chapter_id, "Chapter", 0, 0),
                    ordinal=0,
                    level=0,
                    title="Chapter",
                    start=body_start,
                    end=len(text),
                    text=chunk,
                    sha256=hashlib.sha256(chunk.encode("utf-8")).hexdigest(),
                    word_count=len(re.findall(r"\b[\w'-]+\b", chunk)),
                )
            )
    return sections


def band_for_score(score: float | int | None) -> dict[str, Any] | None:
    if score is None:
        return None
    try:
        value = float(score)
    except (TypeError, ValueError):
        return None
    if value >= 4.0:
        return BAND_BY_ID["strong"]
    if value >= 3.0:
        return BAND_BY_ID["moderate"]
    if value >= 1.0:
        return BAND_BY_ID["weak"]
    return None


def _dimension_catalog() -> list[dict[str, Any]]:
    return [
        {
            "id": name,
            "label": DIMENSION_LABELS[name],
            "order": index,
            "higher_is_better": True,
            "scale": {"min": SCALE_MIN, "max": SCALE_MAX},
            "thresholds": {"strong_min": 4.0, "moderate_min": 3.0},
        }
        for index, name in enumerate(DIMENSIONS)
    ]


def _score_cell(entry: Any) -> dict[str, Any] | None:
    if not isinstance(entry, dict):
        return None
    raw = entry.get("score")
    if isinstance(raw, bool) or not isinstance(raw, (int, float)):
        return None
    if not (SCALE_MIN <= float(raw) <= SCALE_MAX):
        return None
    band = band_for_score(raw)
    return {
        "score": float(raw),
        "band": band["id"] if band else None,
        "band_label": band["label"] if band else None,
        "evidence": str(entry.get("evidence") or ""),
        "evidence_validated": bool(entry.get("evidence_validated")),
    }


def _overall(record: QualityEvaluation, cells: dict[str, Any]) -> float | None:
    if record.overall is not None:
        return float(record.overall)
    values = [cell["score"] for cell in cells.values() if cell is not None]
    if len(values) != len(DIMENSIONS):
        return None
    return round(sum(values) / len(values), 2)


def _reason(record: QualityEvaluation, source_ok: bool) -> str:
    execution = record.execution if isinstance(record.execution, dict) else {}
    if execution.get("error"):
        return str(execution["error"])[:500]
    if not source_ok:
        return "The recorded source identity does not match the chapter text displayed."
    return ""


def _state_for_record(
    record: QualityEvaluation,
    *,
    section: SectionSpan,
    source_revision: str,
    identity_ok: bool,
    cells: dict[str, Any],
) -> tuple[str, str]:
    if not identity_ok:
        return "UNVERIFIED", "The chapter's own recorded SHA-256 is not a valid source identity."
    if record.chapter_revision != source_revision:
        return (
            "STALE",
            "The chapter source changed after this section was evaluated; the old score is not current.",
        )
    if record.section_sha != section.sha256:
        return "STALE", "The section text changed after it was evaluated."
    if list(record.char_span or []) != [section.start, section.end]:
        return "STALE", "The recorded rendered-source span no longer matches this section."
    if record.status == "PARTIAL":
        return "PARTIAL", "The evaluation records partial coverage and is not a current grade."
    if record.status != "CURRENT":
        return str(record.status or "UNAVAILABLE").upper(), _reason(record, identity_ok)
    if any(cells.get(name) is None for name in DIMENSIONS):
        return "PARTIAL", "The evaluation does not contain all six rubric dimensions."
    return "CURRENT", ""


def _row_payload(
    record: QualityEvaluation | None,
    *,
    section: SectionSpan,
    source_revision: str,
    identity_ok: bool,
) -> dict[str, Any]:
    if record is None:
        return {
            "section_id": section.section_id,
            "ordinal": section.ordinal,
            "level": section.level,
            "title": section.title,
            "char_span": [section.start, section.end],
            "section_sha256": section.sha256,
            "word_count": section.word_count,
            "status": "NOT_EVALUATED",
            "reason": "No section-scoped evaluation is recorded for this exact source.",
            "evaluation_id": None,
            "observed_at": None,
            "model": None,
            "rubric_id": None,
            "rubric_version": None,
            "dimensions": {name: None for name in DIMENSIONS},
            "overall": None,
            "findings": [],
            "limitations": [],
        }
    cells = {
        name: _score_cell((record.dimensions or {}).get(name))
        for name in DIMENSIONS
    }
    status, reason = _state_for_record(
        record,
        section=section,
        source_revision=source_revision,
        identity_ok=identity_ok,
        cells=cells,
    )
    execution = record.execution if isinstance(record.execution, dict) else {}
    return {
        "section_id": section.section_id,
        "ordinal": section.ordinal,
        "level": section.level,
        "title": section.title,
        "char_span": [section.start, section.end],
        "section_sha256": section.sha256,
        "word_count": section.word_count,
        "status": status,
        "reason": reason,
        "evaluation_id": record.id,
        "observed_at": record.created_at,
        "model": record.actual_model or record.requested_model,
        "rubric_id": record.rubric_id,
        "rubric_version": record.rubric_version,
        "dimensions": cells,
        "overall": _overall(record, cells),
        "findings": list(record.findings or [])[:10],
        "limitations": list(record.limitations or [])[:8],
        "execution": {
            "transport": execution.get("transport", ""),
            "strategy": record.strategy,
            "input_tokens": execution.get("input_tokens"),
            "output_tokens": execution.get("output_tokens"),
            "cost_usd": execution.get("cost_usd"),
            "token_usage": execution.get("token_usage", ""),
        },
        "source_path": record.source_path or "",
        "section_title_recorded": record.section_title or "",
    }


def _select_record(
    records: Iterable[QualityEvaluation], section: SectionSpan, revision: str
) -> QualityEvaluation | None:
    ordered = sorted(records, key=lambda item: str(item.created_at or ""))

    def matches(record: QualityEvaluation) -> bool:
        return (
            record.chapter_revision == revision
            and record.section_sha == section.sha256
            and list(record.char_span or []) == [section.start, section.end]
        )

    def complete(record: QualityEvaluation) -> bool:
        return all(
            _score_cell((record.dimensions or {}).get(name)) is not None
            for name in DIMENSIONS
        )

    for record in reversed(ordered):
        if matches(record) and record.status == "CURRENT" and complete(record):
            return record
    for record in reversed(ordered):
        if matches(record) and record.status in ("CURRENT", "PARTIAL"):
            return record
    return ordered[-1] if ordered else None


def _overview(rows: list[dict[str, Any]]) -> dict[str, Any]:
    current = [
        row
        for row in rows
        if row["status"] == "CURRENT" and row["overall"] is not None
    ]
    current.sort(key=lambda row: float(row["overall"]))
    dimension_values: dict[str, list[float]] = {name: [] for name in DIMENSIONS}
    for row in current:
        for name in DIMENSIONS:
            cell = row["dimensions"].get(name)
            if cell:
                dimension_values[name].append(cell["score"])
    means = {
        name: round(sum(values) / len(values), 2)
        for name, values in dimension_values.items()
        if values
    }

    def summary(row: dict[str, Any]) -> dict[str, Any]:
        scored = {
            name: cell["score"]
            for name, cell in row["dimensions"].items()
            if cell is not None
        }
        weakest = min(scored, key=scored.get) if scored else None
        return {
            "section_id": row["section_id"],
            "title": row["title"],
            "overall": row["overall"],
            "weakest_dimension": weakest,
            "weakest_score": scored.get(weakest) if weakest else None,
        }

    if len(current) <= 3:
        strongest_rows = current[-1:]
        weakest_rows = current[:1]
    else:
        strongest_rows = current[-3:]
        strongest_ids = {row["section_id"] for row in strongest_rows}
        weakest_rows = [
            row for row in current[:3] if row["section_id"] not in strongest_ids
        ] or current[:1]
    return {
        "strongest": [summary(row) for row in reversed(strongest_rows)],
        "weakest": [summary(row) for row in weakest_rows],
        "dimension_means": means,
        "note": (
            "Overview uses only CURRENT section rows. Missing sections are not "
            "included and do not lower a mean."
        ),
    }


def _workbench_link(settings, chapter_id: str) -> str:
    base = (getattr(settings, "workbench_url", "") or "").rstrip("/")
    if not base:
        return ""
    return (
        f"{base}/#chapter={quote(Path(chapter_id).name)}"
        "&menu=edt&drawer=editing"
    )


def build_quality_map(
    session: Session,
    settings,
    project_id: str,
    chapter: dict[str, Any],
) -> dict[str, Any]:
    """Build the complete read-only map for one ALIVE chapter payload."""
    chapter_id = str(chapter.get("chapter_id") or "")
    markdown = str(chapter.get("markdown") or "")
    if not chapter_id or not markdown:
        raise ValueError("chapter payload must include chapter_id and markdown")
    rendered_revision = chapter_revision(markdown)
    recorded_sha = str(chapter.get("sha256") or "").lower()
    identity_ok = bool(re.fullmatch(r"[0-9a-f]{64}", recorded_sha))
    # The chapter record's SHA-256 identifies the source file ALIVE read; the
    # rendered markdown is what the reader actually sees. Section SHA-256 and
    # rendered spans close the gap without pretending the two hashes are equal.
    source_revision = recorded_sha if identity_ok else rendered_revision
    sections = split_sections(markdown, chapter_id)
    section_ids = {section.section_id for section in sections}

    records = list(
        session.scalars(
            select(QualityEvaluation)
            .where(
                QualityEvaluation.project_id == project_id,
                QualityEvaluation.chapter_id == chapter_id,
                QualityEvaluation.section_id.is_not(None),
            )
            .order_by(QualityEvaluation.created_at)
        ).all()
    )
    by_section: dict[str, list[QualityEvaluation]] = {}
    for record in records:
        by_section.setdefault(str(record.section_id), []).append(record)

    rows: list[dict[str, Any]] = []
    for section in sections:
        record = _select_record(
            by_section.get(section.section_id, []), section, source_revision
        )
        rows.append(
            _row_payload(
                record,
                section=section,
                source_revision=source_revision,
                identity_ok=identity_ok,
            )
        )

    unmapped = []
    for record in records:
        if str(record.section_id) in section_ids:
            continue
        unmapped.append(
            {
                "evaluation_id": record.id,
                "section_id": record.section_id,
                "section_title": record.section_title,
                "observed_at": record.created_at,
                "status": record.status,
                "overall": record.overall,
                "reason": (
                    "Historical section identity is not present in the current chapter; "
                    "it is not painted on any current passage."
                ),
            }
        )
    unmapped.sort(key=lambda item: str(item.get("observed_at") or ""), reverse=True)

    counts = {
        "sections_total": len(rows),
        "current": sum(1 for row in rows if row["status"] == "CURRENT"),
        "stale": sum(1 for row in rows if row["status"] == "STALE"),
        "partial": sum(1 for row in rows if row["status"] == "PARTIAL"),
        "not_evaluated": sum(1 for row in rows if row["status"] == "NOT_EVALUATED"),
        "unverified": sum(1 for row in rows if row["status"] == "UNVERIFIED"),
        "unavailable": sum(
            1
            for row in rows
            if row["status"] not in ("CURRENT", "STALE", "PARTIAL", "NOT_EVALUATED", "UNVERIFIED")
        ),
        "unmapped_historical": len(unmapped),
    }
    counts["evaluated_fraction"] = (
        round(counts["current"] / counts["sections_total"], 4)
        if counts["sections_total"]
        else 0.0
    )

    current_rows = [
        row
        for row in rows
        if row["status"] == "CURRENT"
        and all(row["dimensions"].get(name) is not None for name in DIMENSIONS)
    ]
    vpm: dict[str, Any]
    if not identity_ok:
        vpm = {
            "status": "UNAVAILABLE",
            "detail": "The chapter record does not carry a valid source SHA-256.",
        }
    elif not current_rows:
        vpm = {
            "status": "NOT_COMPILED",
            "detail": "No current, complete, source-matched section evaluation is available.",
        }
    else:
        try:
            vpm = compile_section_quality_report(
                repo=Path(settings.zeromodel_repo),
                artifact_dir=Path(settings.zeromodel_artifact_dir)
                / project_id
                / chapter_id,
                report_id=(
                    f"mission-section-quality:{project_id}:{chapter_id}:"
                    f"{source_revision[:16]}:{rendered_revision[:8]}"
                ),
                chapter_id=chapter_id,
                chapter_revision=source_revision,
                rows=[
                    {
                        **row,
                        "scores": row["dimensions"],
                        "section_sha256": row["section_sha256"],
                    }
                    for row in current_rows
                ],
                dimensions=_dimension_catalog(),
                attribute_context={
                    "schema": SCHEMA,
                    "project_id": project_id,
                    "chapter_id": chapter_id,
                    "chapter_revision": source_revision,
                    "rendered_markdown_sha256": rendered_revision,
                    "rubric_id": RUBRIC_ID,
                    "rubric_version": RUBRIC_VERSION,
                    "source_record_sha256": recorded_sha,
                },
            )
            vpm["display_note"] = (
                "This is the authentic ZeroModel VPM. The reader's colours use fixed "
                "rubric thresholds on raw scores, not this artifact's min/max intensity."
            )
        except ZeroModelUnavailable as exc:
            vpm = {"status": "UNAVAILABLE", "detail": str(exc)}
        except Exception as exc:  # noqa: BLE001 - visual evidence never breaks reading
            vpm = {
                "status": "ERROR",
                "detail": f"{type(exc).__name__}: {str(exc)[:500]}",
            }

    book = session.scalar(select(Book).where(Book.project_id == project_id))
    project = session.get(Project, project_id)
    book_title = (
        book.title
        if book is not None
        else (chapter.get("title") or (project.name if project is not None else project_id))
    )
    return {
        "schema": SCHEMA,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "project_id": project_id,
        "book": {
            "title": book_title,
            "manuscript_root": (
                str((book.manuscript_paths or [""])[0]) if book is not None else ""
            ),
        },
        "chapter": {
            "chapter_id": chapter_id,
            "title": chapter.get("title"),
            "revision": source_revision,
            "source_revision": source_revision,
            "rendered_revision": rendered_revision,
            "recorded_sha256": recorded_sha,
            "source_identity": "VERIFIED" if identity_ok else "UNVERIFIED",
            "markdown_sha256": rendered_revision,
            "word_count": chapter.get("word_count"),
        },
        "rubric": {
            "id": RUBRIC_ID,
            "version": RUBRIC_VERSION,
            "scale": {"min": SCALE_MIN, "max": SCALE_MAX},
            "aggregation": "mean_equal_weights_v1",
            "dimensions": _dimension_catalog(),
            "bands": list(BANDS),
            "band_note": (
                "Fixed display bands: 4-5 strong, 3 moderate, 1-2 concern. "
                "They are not recalculated per chapter and are not VPM intensity."
            ),
        },
        "coverage": counts,
        "rows": rows,
        "overview": _overview(rows),
        "unmapped_historical": unmapped,
        "vpm": vpm,
        "workbench": {
            "url": getattr(settings, "workbench_url", ""),
            "chapter_link": _workbench_link(settings, chapter_id),
            "note": (
                "Workbench opens its own selected manuscript revision. Verify the "
                "chapter SHA-256 there before treating a passage as the same source."
            ),
        },
        "limitations": [
            "Section scores are single-run model judgments; a quoted evidence line is not independent verification.",
            "A cell is CURRENT only when chapter revision, section span, and section SHA all match the displayed text.",
            "Missing sections are NOT_EVALUATED, not zero and not red. Stale sections are never presented as current.",
            "The reader builds this map without a model call; opening or scrolling the chapter cannot start inference.",
            "VPM intensity is per-metric min/max over evaluated rows only; the strip uses fixed rubric thresholds.",
            "Section rows are not chapter-level scores repeated beside every paragraph.",
            "Pinned editions are evaluated against the pinned text; Workbench may open a different live revision.",
        ],
    }
