"""Explicitly authorised section-excerpt evaluation for the quality-map pilot.

This is not a reader code path and it is never invoked by the application. It
reuses Mission's existing quality observation store and the existing
`ai.scoring.manuscript_cli` model entry point. Each section is evaluated as a
standalone excerpt; the limitation is recorded with the observation.

The script refuses to run without `--confirm` and writes only an append-only
QualityEvaluation observation, never a manuscript file.

Example:

    python scripts/zeromodel_quality_map/evaluate_sections.py \
      --project distillation --chapter-id 01-chapter.md \
      --chapter-file "C:\\...\\01-chapter.md" \
      --section "Opening" --section "Six ways distillation can fail" \
      --section "What comes next" --confirm
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import httpx

MISSION_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(MISSION_ROOT / "backend"))

from mission_control.config import RuntimeSettings  # noqa: E402
from mission_control.living_book.quality_map import (  # noqa: E402
    chapter_revision,
    split_sections,
)
from mission_control.models import Book  # noqa: E402
from mission_control.persistence.db import Database  # noqa: E402
from mission_control.quality.service import record_evaluation  # noqa: E402
from mission_control.schemas import (  # noqa: E402
    QualityDimensionRead,
    QualityEvaluationCreate,
)

DIMENSIONS = ("clarity", "argument", "precision", "economy", "voice", "structure")
ROUTE = "opencode-go/deepseek-v4.1-flash"


def _select_sections(sections, wanted: list[str]):
    selected = []
    for needle in wanted:
        matches = [
            section
            for section in sections
            if needle.casefold() in section.title.casefold()
            or needle == str(section.ordinal)
        ]
        if len(matches) != 1:
            raise SystemExit(
                f"section selector {needle!r} matched {len(matches)} sections: "
                + ", ".join(f"{item.ordinal}:{item.title}" for item in sections)
            )
        selected.append(matches[0])
    return selected


def _evaluate_excerpt(*, python: str, text: str, chapter_id: str, route: str) -> dict:
    with tempfile.TemporaryDirectory(prefix="mc-quality-section-") as directory:
        path = Path(directory) / "section.md"
        path.write_text(text, encoding="utf-8")
        command = [
            python,
            "-m",
            "ai.scoring.manuscript_cli",
            "--chapter",
            str(path),
            "--chapter-id",
            chapter_id,
            "--route",
            route,
        ]
        completed = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=900,
            cwd=str(MISSION_ROOT),
        )
    if completed.returncode not in (0, 2, 3):
        raise SystemExit(
            f"section evaluator exited {completed.returncode}: "
            f"{(completed.stderr or completed.stdout or '')[:1000]}"
        )
    lines = (completed.stdout or "").strip().splitlines()
    if not lines:
        raise SystemExit(f"section evaluator returned no output: {completed.stderr[:1000]}")
    try:
        payload = json.loads(lines[-1])
    except ValueError as exc:
        raise SystemExit(f"section evaluator output was not JSON: {exc}") from exc
    if payload.get("status") in ("BLOCKED", "ERROR") or not payload.get("dimensions"):
        raise SystemExit(
            "section evaluator did not produce a scored observation: "
            + json.dumps(payload, ensure_ascii=False)[:1500]
        )
    return payload


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True)
    parser.add_argument("--chapter-id", required=True)
    parser.add_argument("--chapter-file", required=True)
    parser.add_argument("--mission-url", default="http://127.0.0.1:8790")
    parser.add_argument(
        "--rendered-markdown-file",
        default="",
        help="Optional rendered Markdown file; otherwise fetch the ALIVE-rendered chapter.",
    )
    parser.add_argument(
        "--section",
        action="append",
        required=True,
        help="Exact title or ordinal; repeat for each authorised section.",
    )
    parser.add_argument("--route", default=ROUTE)
    parser.add_argument("--confirm", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    if not args.confirm and not args.dry_run:
        raise SystemExit(
            "Refusing to call a model without --confirm. This script records a paid "
            "evaluation observation; it is never called by the reader."
        )

    chapter_file = Path(args.chapter_file)
    source_file_markdown = chapter_file.read_text(encoding="utf-8")
    source_revision = chapter_revision(source_file_markdown)
    if args.rendered_markdown_file:
        markdown = Path(args.rendered_markdown_file).read_text(encoding="utf-8")
        rendered_revision = chapter_revision(markdown)
    else:
        response = httpx.get(
            f"{args.mission_url.rstrip('/')}/api/living-book/projects/"
            f"{args.project}/chapters/{args.chapter_id}",
            timeout=30,
        )
        response.raise_for_status()
        chapter_payload = response.json()
        markdown = chapter_payload["markdown"]
        source_revision = chapter_payload.get("sha256") or source_revision
        rendered_revision = chapter_revision(markdown)
    sections = split_sections(markdown, args.chapter_id)
    selected = _select_sections(sections, args.section)
    if args.dry_run:
        print(
            json.dumps(
                {
                    "source_revision": source_revision,
                    "rendered_revision": rendered_revision,
                    "sections": [
                        {
                            "ordinal": item.ordinal,
                            "title": item.title,
                            "char_span": [item.start, item.end],
                            "section_sha256": item.sha256,
                            "words": item.word_count,
                        }
                        for item in selected
                    ],
                },
                indent=2,
            )
        )
        return 0

    python = (os.environ.get("MISSION_CONTROL_QUALITY_EVAL_PYTHON") or "").strip()
    if not python:
        raise SystemExit(
            "MISSION_CONTROL_QUALITY_EVAL_PYTHON must name a Python with the `ai` package."
        )
    settings = RuntimeSettings()
    database = Database(settings, target="operational:confirmed")
    written = []
    with database.session() as session:
        book = session.query(Book).filter(Book.project_id == args.project).first()
        book_id = book.id if book is not None else ""
        for section in selected:
            print(f"evaluating {section.ordinal}: {section.title} ({section.word_count} words)")
            result = _evaluate_excerpt(
                python=python,
                text=section.text,
                chapter_id=f"{args.chapter_id}#{section.section_id[:12]}",
                route=args.route,
            )
            raw_dimensions = result.get("dimensions") or {}
            dimensions = {}
            for name in DIMENSIONS:
                entry = raw_dimensions.get(name)
                if not isinstance(entry, dict) or not isinstance(entry.get("score"), (int, float)):
                    raise SystemExit(f"evaluator omitted dimension {name!r}")
                score = int(entry["score"])
                if not 1 <= score <= 5:
                    raise SystemExit(f"evaluator returned out-of-range {name}={score}")
                dimensions[name] = QualityDimensionRead(
                    dimension=name,
                    score=score,
                    evidence=str(entry.get("evidence") or ""),
                    evidence_validated=bool(entry.get("evidence_validated")),
                )
            overall = round(
                sum(entry.score for entry in dimensions.values()) / len(dimensions), 2
            )
            source_execution = result.get("execution") or {}
            execution = {
                "requested_model": args.route,
                "requested_source": (
                    "authorised bounded section-excerpt run via "
                    "ai.scoring.manuscript_cli (owner confirmed)"
                ),
                "actual_model": result.get("actual_model")
                or source_execution.get("actual_model")
                or args.route,
                "status": "succeeded",
                "transport": "ai.scoring.manuscript_cli",
                "section_evaluator": "excerpt-v1",
                "source_mode": "pinned-or-file",
                "chapter_file": str(chapter_file),
                "source_revision": source_revision,
                "rendered_markdown_sha256": rendered_revision,
                "run_id": source_execution.get("request_id", ""),
                "prompt_version": "1",
                "input_tokens": source_execution.get("input_tokens"),
                "output_tokens": source_execution.get("output_tokens"),
                "cost_usd": source_execution.get("cost_usd"),
                "token_usage": source_execution.get("token_usage") or "provider_reported",
            }
            payload = QualityEvaluationCreate(
                project_id=args.project,
                book_id=book_id,
                chapter_id=args.chapter_id,
                source_path=str(chapter_file),
                chapter_revision=source_revision,
                rubric_id="manuscript-prose-v1",
                rubric_version=1,
                prompt_version="1",
                requested_model=args.route,
                actual_model=execution["actual_model"],
                status="CURRENT",
                overall=overall,
                aggregation_method="mean_equal_weights_v1",
                dimensions=dimensions,
                findings=list(result.get("findings") or []),
                uncertainty=(
                    "Section-scope model judgment. The excerpt was scored as a standalone "
                    "section, not as a whole chapter; chapter context was not supplied beyond "
                    "the section heading and text."
                ),
                limitations=[
                    "section scope only",
                    "single-run model judgment; repeatability not established",
                    "section excerpt evaluated without the rest of the chapter in context",
                    "not an independent human or second-model review",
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
            written.append(
                {
                    "evaluation_id": record.id,
                    "section_id": section.section_id,
                    "title": section.title,
                    "overall": overall,
                    "char_span": [section.start, section.end],
                }
            )
            print(
                f"recorded {record.id} {section.title!r} overall={overall} "
                f"model={execution['actual_model']}"
            )
    print(
        json.dumps(
            {
                "source_revision": source_revision,
                "rendered_revision": rendered_revision,
                "observations": written,
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
