"""MC-ZEROMODEL-QUALITY-01: exact section maps and verified VPM evidence."""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from mission_control.living_book import section_evaluation, service
from mission_control.living_book.quality_map import (
    band_for_score,
    build_quality_map,
    chapter_revision,
    split_sections,
)
from mission_control.living_book.zeromodel_bridge import compile_section_quality_report

DIMENSIONS = ("clarity", "argument", "precision", "economy", "voice", "structure")
PROJECT = "inference"

# TestClient startup plus a real ZeroModel compile dominates the wall clock.
# These are acceptance-gate tests, not per-iteration smoke tests.
pytestmark = pytest.mark.long


def _dimensions(scores: dict[str, int]):
    return {
        name: {
            "dimension": name,
            "score": scores.get(name, 4),
            "evidence": f"{name} evidence",
            "evidence_validated": True,
        }
        for name in DIMENSIONS
    }


def _evaluation_payload(
    *,
    section,
    chapter_revision_value: str,
    chapter_id: str = "01-chapter.md",
    scores: dict[str, int] | None = None,
    section_id: str | None = None,
    section_title: str | None = None,
    char_span=None,
    section_sha: str | None = None,
    status: str = "CURRENT",
):
    values = scores or {"clarity": 4, "argument": 4, "precision": 5, "economy": 3, "voice": 4, "structure": 4}
    return {
        "project_id": PROJECT,
        "book_id": "",
        "chapter_id": chapter_id,
        "source_path": "C:/books/inference/content/books/inference/01-chapter.md",
        "chapter_revision": chapter_revision_value,
        "rubric_id": "manuscript-prose-v1",
        "rubric_version": 1,
        "prompt_version": "1",
        "requested_model": "test/model",
        "actual_model": "test/model",
        "status": status,
        "overall": round(sum(values.values()) / len(values), 2),
        "aggregation_method": "mean_equal_weights_v1",
        "dimensions": _dimensions(values),
        "findings": [],
        "uncertainty": "",
        "limitations": ["section scope only"],
        "execution": {"transport": "test", "strategy": "direct"},
        "section_id": section_id if section_id is not None else section.section_id,
        "section_title": section_title if section_title is not None else section.title,
        "char_span": list(char_span if char_span is not None else [section.start, section.end]),
        "section_sha": section_sha if section_sha is not None else section.sha256,
        "strategy": "direct",
    }


def _chapter(markdown: str, *, sha: str | None = None, chapter_id: str = "01-chapter.md"):
    return {
        "chapter_id": chapter_id,
        "title": "A fixture chapter",
        "sha256": sha if sha is not None else chapter_revision(markdown),
        "word_count": 100,
        "markdown": markdown,
    }


def _build(client: TestClient, markdown: str, *, sha: str | None = None):
    chapter = _chapter(markdown, sha=sha)
    with client.app.state.database.session() as session:
        return build_quality_map(session, client.app.state.settings, PROJECT, chapter)


def test_split_sections_preserves_exact_source_order_and_unicode_offsets():
    markdown = (
        "+++\r\n"
        'title = "Fixture"\r\n'
        "+++\r\n"
        "\r\n"
        "An opening with \u00e9 and \U0001f642.\r\n"
        "\r\n"
        "```python\r\n"
        "# not a heading\r\n"
        "```\r\n"
        "\r\n"
        "## First section\r\n"
        "\r\n"
        "Alpha.\r\n"
        "\r\n"
        "### Nested\r\n"
        "\r\n"
        "Beta.\r\n"
    )
    sections = split_sections(markdown, "01-chapter.md")
    assert [section.title for section in sections] == ["Opening", "First section", "Nested"]
    assert [section.ordinal for section in sections] == [0, 1, 2]
    normalized = markdown.replace("\r\n", "\n")
    for section in sections:
        assert normalized[section.start : section.end] == section.text
        assert hashlib.sha256(section.text.encode("utf-8")).hexdigest() == section.sha256
    assert sections[0].start == normalized.index("An opening")
    assert all("# not a heading" not in section.title for section in sections)
    assert sections[1].start == normalized.index("## First section")
    assert sections[2].start == normalized.index("### Nested")


def test_current_sections_compile_a_verified_source_ordered_vpm(client: TestClient):
    markdown = (
        "+++\ntitle = \"Fixture\"\n+++\n\n"
        "Opening prose.\n\n"
        "## One\n\nAlpha prose.\n\n"
        "## Two\n\nBeta prose.\n"
    )
    sections = split_sections(markdown, "01-chapter.md")
    revision = chapter_revision(markdown)
    created = client.post(
        "/api/quality/evaluations",
        json=_evaluation_payload(
            section=sections[1],
            chapter_revision_value=revision,
            scores={"clarity": 5, "argument": 4, "precision": 4, "economy": 2, "voice": 4, "structure": 4},
        ),
    )
    assert created.status_code == 201, created.text

    first = _build(client, markdown)
    second = _build(client, markdown)
    assert first["coverage"]["current"] == 1
    assert first["coverage"]["not_evaluated"] == 2
    assert first["rows"][1]["status"] == "CURRENT"
    assert first["rows"][0]["status"] == "NOT_EVALUATED"
    assert first["rows"][2]["status"] == "NOT_EVALUATED"
    assert first["vpm"]["status"] == "VERIFIED"
    assert first["vpm"]["closure_checks"] == 16
    assert first["vpm"]["row_ids"] == [sections[1].section_id]
    assert first["vpm"]["artifact_ref"] == second["vpm"]["artifact_ref"]
    assert first["vpm"]["receipt_id"] == second["vpm"]["receipt_id"]
    assert first["vpm"]["raw_values"] == [[5.0, 4.0, 4.0, 2.0, 4.0, 4.0]]
    assert first["vpm"]["column_order"] == [0, 1, 2, 3, 4, 5]
    assert first["rows"][1]["dimensions"]["economy"]["band"] == "weak"
    assert band_for_score(5)["id"] == "strong"


def test_source_change_marks_cells_stale_and_never_compiles_them(client: TestClient):
    markdown = "+++\ntitle = \"Fixture\"\n+++\n\n## One\n\nAlpha prose.\n\n## Two\n\nBeta prose.\n"
    sections = split_sections(markdown, "01-chapter.md")
    revision = chapter_revision(markdown)
    created = client.post(
        "/api/quality/evaluations",
        json=_evaluation_payload(section=sections[0], chapter_revision_value=revision),
    )
    assert created.status_code == 201, created.text

    changed = markdown.replace("Alpha prose.", "Alpha prose changed.")
    result = _build(client, changed)
    assert result["rows"][0]["status"] == "STALE"
    assert "source changed" in result["rows"][0]["reason"].lower()
    assert result["coverage"]["stale"] == 1
    assert result["coverage"]["current"] == 0
    assert result["vpm"]["status"] == "NOT_COMPILED"


def test_section_sha_mismatch_is_not_presented_as_current(client: TestClient):
    markdown = "+++\ntitle = \"Fixture\"\n+++\n\n## One\n\nAlpha prose.\n"
    section = split_sections(markdown, "01-chapter.md")[0]
    revision = chapter_revision(markdown)
    created = client.post(
        "/api/quality/evaluations",
        json=_evaluation_payload(
            section=section,
            chapter_revision_value=revision,
            section_sha="0" * 64,
        ),
    )
    assert created.status_code == 201, created.text

    result = _build(client, markdown)
    assert result["rows"][0]["status"] == "STALE"
    assert "section text changed" in result["rows"][0]["reason"].lower()


def test_rendered_span_must_match_the_exact_section(client: TestClient):
    markdown = "+++\ntitle = \"Fixture\"\n+++\n\n## One\n\nAlpha prose.\n"
    section = split_sections(markdown, "01-chapter.md")[0]
    revision = chapter_revision(markdown)
    created = client.post(
        "/api/quality/evaluations",
        json=_evaluation_payload(
            section=section,
            chapter_revision_value=revision,
            char_span=[section.start + 1, section.end],
        ),
    )
    assert created.status_code == 201, created.text

    result = _build(client, markdown)
    assert result["rows"][0]["status"] == "STALE"
    assert "span" in result["rows"][0]["reason"].lower()


def test_partial_and_unavailable_observations_stay_explicit(client: TestClient):
    markdown = (
        "+++\ntitle = \"Fixture\"\n+++\n\n## One\n\nAlpha prose.\n\n"
        "## Two\n\nBeta prose.\n"
    )
    sections = split_sections(markdown, "01-chapter.md")
    revision = chapter_revision(markdown)
    partial = _evaluation_payload(
        section=sections[0],
        chapter_revision_value=revision,
        status="PARTIAL",
    )
    blocked = {
        "project_id": PROJECT,
        "chapter_id": "01-chapter.md",
        "source_path": "C:/books/inference/content/books/inference/01-chapter.md",
        "chapter_revision": revision,
        "status": "BLOCKED",
        "overall": None,
        "dimensions": {},
        "execution": {"error": "route unavailable"},
        "section_id": sections[1].section_id,
        "section_title": sections[1].title,
        "char_span": [sections[1].start, sections[1].end],
        "section_sha": sections[1].sha256,
        "strategy": "direct",
    }
    first = client.post("/api/quality/evaluations", json=partial)
    second = client.post("/api/quality/evaluations", json=blocked)
    assert first.status_code == 201, first.text
    assert second.status_code == 201, second.text

    result = _build(client, markdown)
    assert result["rows"][0]["status"] == "PARTIAL"
    assert result["rows"][1]["status"] == "BLOCKED"
    assert result["coverage"]["partial"] == 1
    assert result["coverage"]["unavailable"] == 1
    assert result["vpm"]["status"] == "NOT_COMPILED"


def test_unmapped_historical_evidence_is_reported_but_not_painted(client: TestClient):
    markdown = "+++\ntitle = \"Fixture\"\n+++\n\n## One\n\nAlpha prose.\n"
    section = split_sections(markdown, "01-chapter.md")[0]
    revision = chapter_revision(markdown)
    created = client.post(
        "/api/quality/evaluations",
        json=_evaluation_payload(
            section=section,
            chapter_revision_value=revision,
            section_id="old-content-addressed-id",
        ),
    )
    assert created.status_code == 201, created.text

    result = _build(client, markdown)
    assert result["rows"][0]["status"] == "NOT_EVALUATED"
    assert result["coverage"]["unmapped_historical"] == 1
    assert result["unmapped_historical"][0]["section_id"] == "old-content-addressed-id"
    assert result["vpm"]["status"] == "NOT_COMPILED"


def test_source_revision_change_blocks_all_current_claims(client: TestClient):
    markdown = "+++\ntitle = \"Fixture\"\n+++\n\n## One\n\nAlpha prose.\n"
    section = split_sections(markdown, "01-chapter.md")[0]
    created = client.post(
        "/api/quality/evaluations",
        json=_evaluation_payload(
            section=section,
            chapter_revision_value=chapter_revision(markdown),
        ),
    )
    assert created.status_code == 201, created.text

    result = _build(client, markdown, sha="0" * 64)
    assert result["chapter"]["source_identity"] == "VERIFIED"
    assert result["chapter"]["source_revision"] == "0" * 64
    assert result["rows"][0]["status"] == "STALE"
    assert result["vpm"]["status"] == "NOT_COMPILED"


def test_invalid_source_hash_is_reported_as_unverified(client: TestClient):
    markdown = "+++\ntitle = \"Fixture\"\n+++\n\n## One\n\nAlpha prose.\n"
    section = split_sections(markdown, "01-chapter.md")[0]
    created = client.post(
        "/api/quality/evaluations",
        json=_evaluation_payload(
            section=section,
            chapter_revision_value=chapter_revision(markdown),
        ),
    )
    assert created.status_code == 201, created.text

    result = _build(client, markdown, sha="not-a-sha")
    assert result["chapter"]["source_identity"] == "UNVERIFIED"
    assert result["rows"][0]["status"] == "UNVERIFIED"
    assert result["vpm"]["status"] == "UNAVAILABLE"


def test_quality_map_does_not_call_a_model_or_write_the_manuscript(client: TestClient, monkeypatch):
    markdown = "+++\ntitle = \"Fixture\"\n+++\n\n## One\n\nAlpha prose.\n"
    section = split_sections(markdown, "01-chapter.md")[0]
    created = client.post(
        "/api/quality/evaluations",
        json=_evaluation_payload(
            section=section,
            chapter_revision_value=chapter_revision(markdown),
        ),
    )
    assert created.status_code == 201, created.text

    def forbidden(*args, **kwargs):  # pragma: no cover - only reached on a violation
        raise AssertionError("quality map attempted subprocess/model execution")

    monkeypatch.setattr("subprocess.run", forbidden)
    monkeypatch.setattr("subprocess.Popen", forbidden)
    result = _build(client, markdown)
    assert result["vpm"]["status"] == "VERIFIED"
    assert result["coverage"]["current"] == 1


def test_api_route_serves_the_map_without_starting_inference(client: TestClient, monkeypatch):
    markdown = "+++\ntitle = \"Fixture\"\n+++\n\n## One\n\nAlpha prose.\n"
    section = split_sections(markdown, "01-chapter.md")[0]
    created = client.post(
        "/api/quality/evaluations",
        json=_evaluation_payload(
            section=section,
            chapter_revision_value=chapter_revision(markdown),
        ),
    )
    assert created.status_code == 201, created.text

    async def fake_chapter(session, settings, project_id, chapter_id):
        return _chapter(markdown)

    monkeypatch.setattr(service, "chapter", fake_chapter)
    response = client.get(
        "/api/living-book/projects/inference/quality-map?chapter_id=01-chapter.md"
    )
    assert response.status_code == 200, response.text
    payload = response.json()
    assert payload["schema"] == "living-book-quality-map.v1"
    assert payload["rows"][0]["status"] == "CURRENT"
    assert payload["vpm"]["status"] == "VERIFIED"


def _preview_markdown():
    return (
        "+++\ntitle = \"Fixture\"\n+++\n\n"
        "Opening prose.\n\n"
        "## One\n\nAlpha prose.\n\n"
        "## Two\n\nBeta prose.\n"
    )


def test_evaluation_preview_lists_sections_without_calling_a_model(
    client: TestClient, monkeypatch, tmp_path
):
    markdown = _preview_markdown()

    async def fake_chapter(session, settings, project_id, chapter_id):
        return _chapter(markdown)

    monkeypatch.setattr(service, "chapter", fake_chapter)
    monkeypatch.setattr(
        client.app.state.settings, "quality_eval_python", sys.executable, raising=False
    )
    response = client.get(
        "/api/living-book/projects/inference/quality-map/evaluate/preview"
        "?chapter_id=01-chapter.md"
    )
    assert response.status_code == 200, response.text
    payload = response.json()
    assert payload["schema"] == "living-book-section-evaluation-preview.v1"
    assert payload["evaluator"]["available"] is True
    assert payload["evaluator"]["max_sections_per_request"] == 3
    assert len(payload["default_section_ids"]) == 3
    assert payload["candidate_count"] == 3
    assert all(section["status"] == "NOT_EVALUATED" for section in payload["sections"])


def test_evaluation_refuses_without_explicit_confirmation(client: TestClient, monkeypatch):
    markdown = _preview_markdown()
    sections = split_sections(markdown, "01-chapter.md")

    async def fake_chapter(session, settings, project_id, chapter_id):
        return _chapter(markdown)

    monkeypatch.setattr(service, "chapter", fake_chapter)
    response = client.post(
        "/api/living-book/projects/inference/quality-map/evaluate",
        json={
            "chapter_id": "01-chapter.md",
            "section_ids": [sections[0].section_id],
            "confirm": False,
        },
    )
    assert response.status_code == 422, response.text
    assert "confirmation" in response.text.lower()


def test_confirmed_evaluation_records_observation_and_reuses_it(
    client: TestClient, monkeypatch
):
    markdown = _preview_markdown()
    sections = split_sections(markdown, "01-chapter.md")
    calls = []

    async def fake_chapter(session, settings, project_id, chapter_id):
        return _chapter(markdown)

    def fake_excerpt(**kwargs):
        calls.append(kwargs["text"])
        return {
            "dimensions": {
                name: {"score": 4, "evidence": "fixture evidence", "evidence_validated": True}
                for name in DIMENSIONS
            },
            "execution": {
                "actual_model": "test/model",
                "input_tokens": 10,
                "output_tokens": 5,
                "cost_usd": 0.0,
            },
        }

    monkeypatch.setattr(service, "chapter", fake_chapter)
    monkeypatch.setattr(section_evaluation, "_evaluate_excerpt", fake_excerpt)
    monkeypatch.setattr(
        client.app.state.settings, "quality_eval_python", sys.executable, raising=False
    )
    body = {
        "chapter_id": "01-chapter.md",
        "section_ids": [sections[1].section_id],
        "confirm": True,
    }
    first = client.post("/api/living-book/projects/inference/quality-map/evaluate", json=body)
    assert first.status_code == 200, first.text
    assert first.json()["evaluated"] == 1
    assert first.json()["observations"][0]["status"] == "EVALUATED"

    second = client.post("/api/living-book/projects/inference/quality-map/evaluate", json=body)
    assert second.status_code == 200, second.text
    assert second.json()["reused"] == 1
    assert len(calls) == 1

    mapped = _build(client, markdown)
    assert mapped["rows"][1]["status"] == "CURRENT"
    assert mapped["vpm"]["status"] == "VERIFIED"


def test_evaluation_rejects_unknown_section(client: TestClient, monkeypatch):
    markdown = _preview_markdown()
    async def fake_chapter(session, settings, project_id, chapter_id):
        return _chapter(markdown)

    monkeypatch.setattr(service, "chapter", fake_chapter)
    monkeypatch.setattr(
        client.app.state.settings, "quality_eval_python", sys.executable, raising=False
    )
    response = client.post(
        "/api/living-book/projects/inference/quality-map/evaluate",
        json={
            "chapter_id": "01-chapter.md",
            "section_ids": ["not-a-section"],
            "confirm": True,
        },
    )
    assert response.status_code == 422, response.text
    assert "unknown section" in response.text.lower()


@pytest.mark.skipif(
    not (Path(r"C:\Projects\zeromodel") / "packages" / "core" / "src").is_dir(),
    reason="local ZeroModel checkout is unavailable",
)
def test_adapter_honours_declared_polarity_and_preserves_metric_order(tmp_path):
    markdown = "+++\ntitle = \"Fixture\"\n+++\n\n## One\n\nAlpha prose.\n"
    section = split_sections(markdown, "01-chapter.md")[0]
    base = {
        "section_id": section.section_id,
        "title": section.title,
        "char_span": [section.start, section.end],
        "section_sha256": section.sha256,
        "evaluation_id": "mqeval:test",
        "rubric_id": "manuscript-prose-v1",
        "rubric_version": 1,
        "observed_at": "2026-12-03T00:00:00+00:00",
        "model": "test/model",
        "scores": {
            name: {"score": 4, "evidence": "e", "evidence_validated": True}
            for name in DIMENSIONS
        },
    }
    positive = [
        {"id": name, "label": name.title(), "higher_is_better": True}
        for name in DIMENSIONS
    ]
    mixed = [
        {"id": name, "label": name.title(), "higher_is_better": name != "economy"}
        for name in DIMENSIONS
    ]
    first = compile_section_quality_report(
        repo=Path(r"C:\Projects\zeromodel"),
        artifact_dir=tmp_path / "positive",
        report_id="test-positive",
        chapter_id="01-chapter.md",
        chapter_revision=chapter_revision(markdown),
        rows=[base],
        dimensions=positive,
    )
    second = compile_section_quality_report(
        repo=Path(r"C:\Projects\zeromodel"),
        artifact_dir=tmp_path / "mixed",
        report_id="test-mixed",
        chapter_id="01-chapter.md",
        chapter_revision=chapter_revision(markdown),
        rows=[base],
        dimensions=mixed,
    )
    assert first["status"] == "VERIFIED"
    assert second["status"] == "VERIFIED"
    assert first["dimension_ids"] == list(DIMENSIONS)
    assert second["dimension_ids"] == list(DIMENSIONS)
    assert first["column_order"] == [0, 1, 2, 3, 4, 5]
    assert second["column_order"] == [0, 1, 2, 3, 4, 5]
    assert first["artifact_ref"] != second["artifact_ref"]
    assert first["receipt_id"] != second["receipt_id"]
