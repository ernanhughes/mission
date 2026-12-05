"""Writer Editing API evidence binding for the Mission coordinator."""

import httpx

from mission_control.harness_book_purpose import CANDIDATE_BINDINGS
from mission_control.harness_runtime import _writer_report_matches


def _response(binding, *, report_id=None, source_sha256=None, stale=False):
    return httpx.Response(200, json={
        "ok": True,
        "state": "stale" if stale else "current",
        "stale": stale,
        "report": {
            "report_id": report_id or binding["report_id"],
            "canonical_fingerprint": binding["report_fingerprint"],
            "chapter_count": 30,
            "partial": False,
            "errors": [],
        },
        "chapter_detail": {
            "chapter_id": binding["chapter_id"],
            "source_fingerprint": source_sha256 or binding["source_sha256"],
        },
        "findings": [{
            "finding_id": binding["finding_id"],
            "locator": {"line_start": binding["start_line"],
                        "line_end": binding["end_line"]},
        }],
    })


def test_writer_editing_api_binds_exact_report_source_and_finding():
    binding = CANDIDATE_BINDINGS["candidate-17-durable-journal"]
    assert _writer_report_matches(_response(binding), binding)
    assert not _writer_report_matches(
        _response(binding, report_id="different-report-id"), binding)
    assert not _writer_report_matches(
        _response(binding, source_sha256="0" * 64), binding)
    assert not _writer_report_matches(_response(binding, stale=True), binding)
