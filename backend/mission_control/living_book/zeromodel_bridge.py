"""Mission-owned adapter from section quality observations to ZeroModel VPMs.

ZeroModel is a local workspace checkout, not a published Mission dependency.
This module is the only place that imports it. It keeps the adapter and the
file-backed artifact store on Mission's side, exactly as ZeroModel's own
adapter-first example recommends: ZeroModel never learns what "clarity" or a
"section" means.

The bridge is deliberately read-only with respect to the manuscript. It
compiles authoritative section scores into a content-addressed VPM artifact and
verifies the full aggregate closure before returning an artifact reference.
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path
from typing import Any, Mapping, Sequence

DEFAULT_REPORT_KIND = "mission.manuscript-section-quality"
DEFAULT_SUBJECT_KIND = "section"
DEFAULT_DIMENSION_NAMESPACE = "mission.manuscript-prose-v1"
DEFAULT_COMPATIBILITY_ID = "mission-manuscript-section-quality/v1"
ADAPTER_ID = "mission.living_book.section_quality"
ADAPTER_VERSION = "1.0.0"


class ZeroModelUnavailable(RuntimeError):
    """ZeroModel's import surface is not available on this machine."""


def _load_zeromodel(repo: Path):
    """Import ZeroModel with a precise, actionable failure mode."""
    core_src = repo / "packages" / "core" / "src"
    artifacts_src = repo / "packages" / "artifacts" / "src"
    missing = [str(path) for path in (core_src, artifacts_src) if not path.is_dir()]
    if missing:
        raise ZeroModelUnavailable(
            "ZeroModel checkout is incomplete; missing package source directories: "
            + ", ".join(missing)
        )
    for path in (artifacts_src, core_src):
        text = str(path)
        if text not in sys.path:
            sys.path.insert(0, text)
    try:
        from zeromodel.artifacts import (  # noqa: PLC0415 - lazy local boundary
            AdaptedDimensionDTO,
            AdaptedReportDTO,
            AdaptedSubjectDTO,
            AdaptedValueDTO,
            ReportAdapterContractDTO,
            ReportFindingRefDTO,
            ScoreSemantics,
            SourceBindingDTO,
            build_compiled_report_closure_receipt,
            compile_report,
            load_compiled_report_aggregate,
        )
        from zeromodel.artifacts.canonicalization import (  # noqa: PLC0415
            sha256_digest,
        )
        from zeromodel.artifacts.report_dto import (  # noqa: PLC0415
            compute_adapted_report_id,
            compute_report_adapter_contract_id,
        )
        from zeromodel.artifacts.store import (  # noqa: PLC0415
            ArtifactIntegrityError,
            ArtifactManifestConflictError,
            ArtifactNotFoundError,
        )
        from zeromodel.artifacts.ref import ArtifactRef  # noqa: PLC0415
        from zeromodel.core.artifact import LayoutRecipe  # noqa: PLC0415
    except Exception as exc:  # noqa: BLE001 - boundary: report, never crash startup
        raise ZeroModelUnavailable(
            f"ZeroModel could not be imported from {repo}: {type(exc).__name__}: {exc}"
        ) from exc
    return {
        "AdaptedDimensionDTO": AdaptedDimensionDTO,
        "AdaptedReportDTO": AdaptedReportDTO,
        "AdaptedSubjectDTO": AdaptedSubjectDTO,
        "AdaptedValueDTO": AdaptedValueDTO,
        "ReportAdapterContractDTO": ReportAdapterContractDTO,
        "ReportFindingRefDTO": ReportFindingRefDTO,
        "ScoreSemantics": ScoreSemantics,
        "SourceBindingDTO": SourceBindingDTO,
        "ArtifactRef": ArtifactRef,
        "ArtifactIntegrityError": ArtifactIntegrityError,
        "ArtifactManifestConflictError": ArtifactManifestConflictError,
        "ArtifactNotFoundError": ArtifactNotFoundError,
        "LayoutRecipe": LayoutRecipe,
        "build_compiled_report_closure_receipt": build_compiled_report_closure_receipt,
        "compile_report": compile_report,
        "load_compiled_report_aggregate": load_compiled_report_aggregate,
        "sha256_digest": sha256_digest,
        "compute_adapted_report_id": compute_adapted_report_id,
        "compute_report_adapter_contract_id": compute_report_adapter_contract_id,
    }


def _slug(value: str) -> str:
    return "".join(ch if ch.isalnum() or ch in ("-", "_", ".") else "_" for ch in value)


class FileArtifactStore:
    """Small durable content-addressed store for Mission-local VPM artifacts.

    ZeroModel ships an in-memory reference store; Mission needs artifacts to
    survive a process restart so a reader can resolve the exact VPM it was
    shown. Every read recomputes the digest. A missing or altered file fails
    closed rather than returning unverified bytes.
    """

    def __init__(self, root: Path, *, api) -> None:
        self.root = Path(root)
        self._api = api
        self.root.mkdir(parents=True, exist_ok=True)

    def _paths(self, ref) -> tuple[Path, Path]:
        directory = self.root / _slug(ref.artifact_kind)
        stem = _slug(ref.artifact_id)
        return directory / f"{stem}.json", directory / f"{stem}.manifest.json"

    def put(self, artifact_kind: str, canonical_bytes: bytes, manifest=None):
        if not isinstance(canonical_bytes, (bytes, bytearray, memoryview)):
            raise TypeError("canonical_bytes must be bytes-like")
        payload = bytes(canonical_bytes)
        ref = self._api["ArtifactRef"](
            artifact_kind=artifact_kind,
            artifact_id=self._api["sha256_digest"](payload),
        )
        data_path, manifest_path = self._paths(ref)
        new_manifest = dict(manifest or {})
        if data_path.exists():
            existing = data_path.read_bytes()
            if existing != payload:
                raise self._api["ArtifactIntegrityError"](
                    f"digest collision for {artifact_kind} {ref.artifact_id}"
                )
            existing_manifest = self.resolve_manifest(ref)
            if dict(existing_manifest) != new_manifest:
                raise self._api["ArtifactManifestConflictError"](
                    f"manifest conflict for {artifact_kind} {ref.artifact_id}"
                )
            return ref
        data_path.parent.mkdir(parents=True, exist_ok=True)
        tmp = data_path.with_name(data_path.name + ".tmp")
        tmp.write_bytes(payload)
        os.replace(tmp, data_path)
        manifest_tmp = manifest_path.with_name(manifest_path.name + ".tmp")
        manifest_tmp.write_text(
            json.dumps(new_manifest, sort_keys=True, separators=(",", ":"), ensure_ascii=False),
            encoding="utf-8",
        )
        os.replace(manifest_tmp, manifest_path)
        return ref

    def has(self, ref) -> bool:
        data_path, _ = self._paths(ref)
        return data_path.is_file()

    def resolve_canonical_bytes(self, ref) -> bytes:
        data_path, _ = self._paths(ref)
        if not data_path.is_file():
            raise self._api["ArtifactNotFoundError"](
                f"unknown artifact: kind={ref.artifact_kind} id={ref.artifact_id}"
            )
        payload = data_path.read_bytes()
        actual = self._api["sha256_digest"](payload)
        if actual != ref.artifact_id:
            raise self._api["ArtifactIntegrityError"](
                f"stored bytes for {ref.artifact_id} hash to {actual}"
            )
        return payload

    def resolve_manifest(self, ref) -> Mapping[str, Any]:
        _, manifest_path = self._paths(ref)
        if not manifest_path.is_file():
            return {}
        try:
            payload = json.loads(manifest_path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            raise self._api["ArtifactIntegrityError"](
                f"manifest for {ref.artifact_id} is unreadable: {exc}"
            ) from exc
        if not isinstance(payload, dict):
            raise self._api["ArtifactIntegrityError"](
                f"manifest for {ref.artifact_id} is not an object"
            )
        return payload


def _ref_payload(ref) -> dict[str, str]:
    return {"artifact_kind": ref.artifact_kind, "artifact_id": ref.artifact_id}


def _number(value: Any) -> float:
    try:
        return float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"section quality value is not numeric: {value!r}") from exc


def compile_section_quality_report(
    *,
    repo: Path,
    artifact_dir: Path,
    report_id: str,
    chapter_id: str,
    chapter_revision: str,
    rows: Sequence[Mapping[str, Any]],
    dimensions: Sequence[Mapping[str, Any]],
    report_kind: str = DEFAULT_REPORT_KIND,
    subject_kind: str = DEFAULT_SUBJECT_KIND,
    dimension_namespace: str = DEFAULT_DIMENSION_NAMESPACE,
    compatibility_id: str = DEFAULT_COMPATIBILITY_ID,
    attribute_context: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Compile and verify one source-ordered section quality report.

    `rows` must already be current, source-matched, and complete for every
    dimension. Missing cells are never represented here: the reader keeps
    explicit NOT_EVALUATED rows and only complete evaluated rows enter a VPM.
    """
    if not rows:
        raise ValueError("compile_section_quality_report requires at least one row")
    if not dimensions:
        raise ValueError("compile_section_quality_report requires dimensions")
    api = _load_zeromodel(Path(repo))
    store = FileArtifactStore(Path(artifact_dir), api=api)

    dimension_objects = []
    dimension_ids = []
    for index, dimension in enumerate(dimensions):
        dimension_id = str(dimension["id"])
        dimension_ids.append(dimension_id)
        semantics = (
            api["ScoreSemantics"].HIGHER_IS_BETTER
            if dimension.get("higher_is_better", True)
            else api["ScoreSemantics"].HIGHER_IS_WORSE
        )
        dimension_objects.append(
            api["AdaptedDimensionDTO"](
                dimension_id=dimension_id,
                label=str(dimension.get("label") or dimension_id),
                score_semantics=semantics,
                family=str(dimension.get("family") or "manuscript-prose-v1"),
                value_min=float(dimension.get("min", 1)),
                value_max=float(dimension.get("max", 5)),
                default_importance=1.0,
                attributes=(
                    ("order", str(index)),
                    (
                        "higher_is_better",
                        "true" if dimension.get("higher_is_better", True) else "false",
                    ),
                ),
            )
        )
    dimensions_tuple = tuple(dimension_objects)

    subjects = []
    values = []
    for ordinal, row in enumerate(rows):
        subject_id = str(row["section_id"])
        char_span = [int(item) for item in row.get("char_span", [])]
        source_ref = (
            f"mission://chapters/{chapter_id}/sections/{subject_id}"
            f"#{char_span[0] if char_span else 0}-{char_span[1] if len(char_span) > 1 else 0}"
        )
        subjects.append(
            api["AdaptedSubjectDTO"](
                subject_id=subject_id,
                label=str(row.get("title") or subject_id),
                ordinal=ordinal,
                source_ref=source_ref,
                attributes=(
                    ("chapter_id", str(chapter_id)),
                    ("chapter_revision", str(chapter_revision)),
                    ("section_sha256", str(row.get("section_sha256") or "")),
                    ("evaluation_id", str(row.get("evaluation_id") or "")),
                    ("rubric_id", str(row.get("rubric_id") or "")),
                    ("rubric_version", str(row.get("rubric_version") or "")),
                    ("observed_at", str(row.get("observed_at") or "")),
                    ("model", str(row.get("model") or "")),
                ),
            )
        )
        scores = row.get("scores") or {}
        for dimension_id in dimension_ids:
            cell = scores.get(dimension_id)
            if not isinstance(cell, Mapping) or cell.get("score") is None:
                raise ValueError(
                    f"row {subject_id!r} is missing a score for {dimension_id!r}"
                )
            finding_ref = api["ReportFindingRefDTO"](
                report_id=str(row.get("evaluation_id") or report_id),
                finding_id=f"{row.get('evaluation_id') or report_id}:{dimension_id}",
                finding_kind="section_quality",
            )
            binding = api["SourceBindingDTO"](
                subject_id=subject_id,
                dimension_id=dimension_id,
                finding_ref=finding_ref,
                source_uri=source_ref,
                source_start=char_span[0] if char_span else None,
                source_end=char_span[1] if len(char_span) > 1 else None,
                attributes=(
                    ("section_sha256", str(row.get("section_sha256") or "")),
                    ("evidence", str(cell.get("evidence") or "")[:2000]),
                    (
                        "evidence_validated",
                        "true" if cell.get("evidence_validated") else "false",
                    ),
                ),
            )
            values.append(
                api["AdaptedValueDTO"](
                    subject_id=subject_id,
                    dimension_id=dimension_id,
                    raw_value=_number(cell.get("score")),
                    source_binding=binding,
                )
            )

    contract_id = api["compute_report_adapter_contract_id"](
        adapter_id=ADAPTER_ID,
        adapter_version=ADAPTER_VERSION,
        report_kind=report_kind,
        subject_kind=subject_kind,
        dimension_namespace=dimension_namespace,
        compatibility_id=compatibility_id,
    )
    contract = api["ReportAdapterContractDTO"](
        contract_id=contract_id,
        adapter_id=ADAPTER_ID,
        adapter_version=ADAPTER_VERSION,
        report_kind=report_kind,
        subject_kind=subject_kind,
        dimension_namespace=dimension_namespace,
        compatibility_id=compatibility_id,
    )
    context = {str(key): str(value) for key, value in (attribute_context or {}).items()}
    adapted_id = api["compute_adapted_report_id"](
        report_id=report_id,
        report_kind=report_kind,
        adapter_contract_id=contract_id,
        compatibility_id=compatibility_id,
        subjects=tuple(subjects),
        dimensions=dimensions_tuple,
        values=tuple(values),
        attributes=tuple(sorted(context.items())),
    )
    adapted = api["AdaptedReportDTO"](
        adapted_report_id=adapted_id,
        report_id=report_id,
        report_kind=report_kind,
        adapter_contract_id=contract_id,
        compatibility_id=compatibility_id,
        subjects=tuple(subjects),
        dimensions=dimensions_tuple,
        values=tuple(values),
        attributes=tuple(sorted(context.items())),
    )

    layout = api["LayoutRecipe"](
        {
            "version": "vpm-layout/0",
            "row_order": {"kind": "source", "tie_break": "row_id"},
            "column_order": {"kind": "explicit", "metric_ids": tuple(dimension_ids)},
            "normalization": {"kind": "per_metric_minmax", "clip": True},
        }
    )

    class _PreparedReportAdapter:
        def __init__(self, prepared_contract, prepared_report):
            self._contract = prepared_contract
            self._report = prepared_report

        def contract(self):
            return self._contract

        def adapt(self, report):
            return report

    compiled = api["compile_report"](
        adapter=_PreparedReportAdapter(contract, adapted),
        report=adapted,
        layout_recipe=layout,
        store=store,
    )
    aggregate = api["load_compiled_report_aggregate"](
        ref=compiled.artifact_ref, resolver=store
    )
    receipt = api["build_compiled_report_closure_receipt"](aggregate)
    raw_values = [
        [round(float(value), 6) for value in row]
        for row in aggregate.score_table.values.tolist()
    ]
    normalized_values = [
        [round(float(value), 6) for value in row]
        for row in aggregate.vpm_artifact.normalized_values.tolist()
    ]
    return {
        "status": "VERIFIED",
        "report_id": report_id,
        "artifact_ref": _ref_payload(compiled.artifact_ref),
        "adapted_report_ref": _ref_payload(compiled.adapted_report_ref),
        "adapter_contract_ref": _ref_payload(compiled.adapter_contract_ref),
        "score_table_ref": _ref_payload(compiled.score_table_ref),
        "layout_recipe_ref": _ref_payload(compiled.layout_recipe_ref),
        "vpm_artifact_ref": _ref_payload(compiled.vpm_artifact_ref),
        "receipt_id": receipt.receipt_id,
        "closure_checks": len(receipt.checks),
        "row_ids": [subject.subject_id for subject in compiled.subjects],
        "dimension_ids": dimension_ids,
        "rows": len(compiled.subjects),
        "columns": len(compiled.dimensions),
        "raw_values": raw_values,
        "normalized_values": normalized_values,
        "row_order": list(aggregate.vpm_artifact.row_order),
        "column_order": list(aggregate.vpm_artifact.column_order),
        "layout": "source_order",
        "normalization": "per_metric_minmax",
        "artifact_dir": str(store.root),
        "limitations": [
            "VPM intensity is per-metric min/max over the evaluated rows only; it is not an absolute editorial grade.",
            "The reader's colour bands use declared rubric thresholds over raw scores, not VPM intensity.",
            "Missing sections are not compiled into this artifact and are never represented as zero.",
        ],
    }


def artifact_bytes_digest(path: Path) -> str:
    """Small helper for tests and evidence capture; never used as authority."""
    return "sha256:" + hashlib.sha256(Path(path).read_bytes()).hexdigest()
