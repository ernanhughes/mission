"""Align recorded section evidence to the rendered Markdown the reader sees.

The first pilot observations were recorded against the full source file, whose
front matter shifts character offsets by 524 code points. The evaluated section
bytes are identical, so this script does not call a model. It records a new
append-only observation with the same dimensions/evidence, the rendered spans,
and the originating observation id. The old record remains historical.

Run only after explicit owner review of the pilot:

    python scripts/zeromodel_quality_map/normalize_section_spans.py \
      --project distillation --chapter-id 01-chapter.md --confirm
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import httpx

MISSION_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(MISSION_ROOT / "backend"))

from mission_control.config import RuntimeSettings  # noqa: E402
from mission_control.living_book.quality_map import split_sections  # noqa: E402
from mission_control.models import Book, QualityEvaluation  # noqa: E402
from mission_control.persistence.db import Database  # noqa: E402
from mission_control.quality.service import record_evaluation  # noqa: E402
from mission_control.schemas import (  # noqa: E402
    QualityDimensionRead,
    QualityEvaluationCreate,
)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True)
    parser.add_argument("--chapter-id", required=True)
    parser.add_argument("--mission-url", default="http://127.0.0.1:8790")
    parser.add_argument("--confirm", action="store_true")
    args = parser.parse_args(argv)
    if not args.confirm:
        raise SystemExit("Refusing to write observations without --confirm.")

    response = httpx.get(
        f"{args.mission_url.rstrip('/')}/api/living-book/projects/"
        f"{args.project}/chapters/{args.chapter_id}",
        timeout=30,
    )
    response.raise_for_status()
    chapter = response.json()
    markdown = chapter["markdown"]
    source_revision = chapter["sha256"]
    sections = split_sections(markdown, args.chapter_id)
    by_id = {section.section_id: section for section in sections}

    settings = RuntimeSettings()
    database = Database(settings, target="operational:confirmed")
    written = []
    with database.session() as session:
        book = session.query(Book).filter(Book.project_id == args.project).first()
        book_id = book.id if book is not None else ""
        records = (
            session.query(QualityEvaluation)
            .filter(
                QualityEvaluation.project_id == args.project,
                QualityEvaluation.chapter_id == args.chapter_id,
                QualityEvaluation.section_id.is_not(None),
                QualityEvaluation.chapter_revision == source_revision,
            )
            .order_by(QualityEvaluation.created_at)
            .all()
        )
        latest: dict[str, QualityEvaluation] = {}
        for record in records:
            latest[str(record.section_id)] = record
        for section_id, record in latest.items():
            section = by_id.get(section_id)
            if section is None:
                continue
            if record.section_sha != section.sha256:
                print(
                    f"skip {record.section_title!r}: section SHA differs "
                    f"({record.section_sha} vs {section.sha256})"
                )
                continue
            if list(record.char_span or []) == [section.start, section.end]:
                print(f"already aligned {record.section_title!r}")
                continue
            dimensions = {
                name: QualityDimensionRead(
                    dimension=name,
                    score=int(entry["score"]),
                    evidence=str(entry.get("evidence") or ""),
                    evidence_validated=bool(entry.get("evidence_validated")),
                )
                for name, entry in (record.dimensions or {}).items()
            }
            execution = dict(record.execution or {})
            execution.update(
                {
                    "coordinate_normalization": (
                        "rendered-markdown span alignment; same model output, no new inference"
                    ),
                    "reused_from_evaluation_id": record.id,
                    "source_revision": source_revision,
                }
            )
            payload = QualityEvaluationCreate(
                project_id=args.project,
                book_id=book_id,
                chapter_id=args.chapter_id,
                source_path=record.source_path or "",
                chapter_revision=source_revision,
                rubric_id=record.rubric_id,
                rubric_version=record.rubric_version,
                prompt_version=record.prompt_version,
                requested_model=record.requested_model,
                actual_model=record.actual_model,
                status="CURRENT",
                overall=record.overall,
                aggregation_method=record.aggregation_method,
                dimensions=dimensions,
                findings=list(record.findings or []),
                uncertainty=record.uncertainty or "",
                limitations=list(record.limitations or []),
                execution=execution,
                previous_evaluation_id=record.id,
                section_id=section.section_id,
                section_title=section.title,
                char_span=[section.start, section.end],
                section_sha=section.sha256,
                strategy=record.strategy or "direct",
            )
            replacement = record_evaluation(session, payload)
            session.commit()
            written.append(
                {
                    "evaluation_id": replacement.id,
                    "previous_evaluation_id": record.id,
                    "title": section.title,
                    "char_span": [section.start, section.end],
                    "section_sha": section.sha256,
                }
            )
            print(f"aligned {section.title!r} -> {replacement.id}")
    print({"written": written})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
