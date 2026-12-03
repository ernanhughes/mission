import { ExternalLink, Hammer, X } from "lucide-react";
import { InlineError, LoadingBlock, Tag } from "../../components/ui";
import type {
  LivingBookQualityMap,
  LivingBookQualityMapRow,
  LivingBookSectionEvaluationPreview,
  LivingBookSectionEvaluationResult,
} from "../../types/living-book";
import { formatDateTime } from "../../lib/format";
import { qualityStatusLabel, type QualitySelection } from "./QualityMapRail";

function statusTone(status: string): string {
  if (status === "CURRENT") return "accent";
  if (status === "STALE" || status === "PARTIAL") return "warning";
  return "default";
}

function shortId(value: string | undefined | null): string {
  if (!value) return "—";
  return value.length > 24 ? `${value.slice(0, 16)}…${value.slice(-6)}` : value;
}

export function QualityMapSummary({
  map,
  loading,
  error,
  onHide,
  onBuild,
  onSelect,
}: {
  map: LivingBookQualityMap | null;
  loading: boolean;
  error: string | null;
  onHide: () => void;
  onBuild: () => void;
  onSelect: (row: LivingBookQualityMapRow, dimensionId: string) => void;
}) {
  if (loading && !map) {
    return (
      <section className="quality-map-summary" aria-label="Quality map overview">
        <LoadingBlock label="Reading section quality evidence" />
      </section>
    );
  }
  if (error && !map) {
    return (
      <section className="quality-map-summary" aria-label="Quality map overview">
        <InlineError message={error} />
        <button className="text-link" onClick={onHide}>
          Hide quality map
        </button>
      </section>
    );
  }
  if (!map) return null;
  const { coverage, overview } = map;
  return (
    <section className="quality-map-summary" aria-label="Quality map overview">
      <div className="quality-map-summary-head">
        <div>
          <span className="eyebrow">ZeroModel quality map</span>
          <strong>
            {coverage.current} of {coverage.sections_total} sections current
          </strong>
          <small>
            Fixed rubric bands · {Math.round(coverage.evaluated_fraction * 100)}% evaluated ·{" "}
            {coverage.not_evaluated} not evaluated
          </small>
        </div>
        <div className="quality-map-summary-actions">
          <button
            type="button"
            className={`quality-map-vpm is-${map.vpm.status.toLowerCase()}`}
            title={map.vpm.detail || map.vpm.display_note || "Open the ZeroModel build panel"}
            onClick={onBuild}
          >
            VPM {map.vpm.status.toLowerCase().replace(/_/g, " ")}
            <span aria-hidden="true"> · Build</span>
          </button>
          <button className="text-link" onClick={onHide}>
            Hide map
          </button>
        </div>
      </div>

      {coverage.stale ? (
        <p className="quality-map-notice is-stale">
          {coverage.stale} section{coverage.stale === 1 ? "" : "s"} have recorded evidence
          against an earlier source. They stay neutral and are not presented as current.
        </p>
      ) : null}
      {coverage.unmapped_historical ? (
        <p className="quality-map-notice">
          {coverage.unmapped_historical} older section observation
          {coverage.unmapped_historical === 1 ? "" : "s"} cannot be matched to a current
          section identity. They are listed in the quality detail, not painted on the text.
        </p>
      ) : null}
      {map.chapter.source_identity !== "VERIFIED" ? (
        <p className="quality-map-notice is-stale">
          The chapter record and displayed text do not share the same SHA-256. No cell is
          presented as current.
        </p>
      ) : null}

      <div className="quality-map-overview">
        <div>
          <span className="eyebrow">Strongest current passages</span>
          <div className="quality-map-chips">
            {overview.strongest.length ? (
              overview.strongest.map((item) => {
                const row = map.rows.find((candidate) => candidate.section_id === item.section_id);
                return (
                  <button
                    key={item.section_id}
                    className="quality-map-chip is-strong"
                    disabled={!row}
                    onClick={() => {
                      if (row) onSelect(row, item.weakest_dimension || map.rubric.dimensions[0].id);
                    }}
                    title={`Open ${item.title} in the quality detail`}
                  >
                    <span>{item.title}</span>
                    <strong>{item.overall}</strong>
                  </button>
                );
              })
            ) : (
              <span className="muted small">No current complete section yet.</span>
            )}
          </div>
        </div>
        <div>
          <span className="eyebrow">Weakest current passages</span>
          <div className="quality-map-chips">
            {overview.weakest.length ? (
              overview.weakest.map((item) => {
                const row = map.rows.find((candidate) => candidate.section_id === item.section_id);
                return (
                  <button
                    key={item.section_id}
                    className="quality-map-chip is-weak"
                    disabled={!row}
                    onClick={() => {
                      if (row) onSelect(row, item.weakest_dimension || map.rubric.dimensions[0].id);
                    }}
                    title={`Open ${item.title} in the quality detail`}
                  >
                    <span>{item.title}</span>
                    <strong>{item.overall}</strong>
                  </button>
                );
              })
            ) : (
              <span className="muted small">No current complete section yet.</span>
            )}
          </div>
        </div>
      </div>

      <details className="quality-map-equivalent">
        <summary>Readable text equivalent</summary>
        <p className="muted small">{map.rubric.band_note}</p>
        <div className="quality-map-table-wrap">
          <table className="quality-map-table">
            <thead>
              <tr>
                <th scope="col">Section</th>
                {map.rubric.dimensions.map((dimension) => (
                  <th key={dimension.id} scope="col">
                    {dimension.label}
                  </th>
                ))}
                <th scope="col">Status</th>
                <th scope="col">Overall</th>
              </tr>
            </thead>
            <tbody>
              {map.rows.map((row) => (
                <tr key={row.section_id}>
                  <th scope="row">{row.title}</th>
                  {map.rubric.dimensions.map((dimension) => (
                    <td key={dimension.id}>
                      {row.status === "CURRENT"
                        ? row.dimensions[dimension.id]?.score ?? "—"
                        : "—"}
                    </td>
                  ))}
                  <td>{qualityStatusLabel(row.status)}</td>
                  <td>{row.status === "CURRENT" ? row.overall ?? "—" : "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </details>

      {error ? <InlineError message={error} /> : null}
      <p className="muted small">
        The strip uses fixed display bands, not VPM min/max intensity. Green = strong,
        amber = moderate, red = concern, grey = missing or not current.
      </p>
    </section>
  );
}

export function QualityMapBuildPanel({
  map,
  preview,
  previewLoading,
  previewError,
  selected,
  approved,
  running,
  results,
  onToggle,
  onApproval,
  onEvaluate,
  onRebuild,
  onClose,
}: {
  map: LivingBookQualityMap;
  preview: LivingBookSectionEvaluationPreview | null;
  previewLoading: boolean;
  previewError: string | null;
  selected: string[];
  approved: boolean;
  running: boolean;
  results: LivingBookSectionEvaluationResult | null;
  onToggle: (sectionId: string) => void;
  onApproval: (value: boolean) => void;
  onEvaluate: () => void;
  onRebuild: () => void;
  onClose: () => void;
}) {
  const verified = map.vpm.status === "VERIFIED";
  const evaluator = preview?.evaluator;
  const selectedCount = selected.length;
  const canEvaluate =
    Boolean(evaluator?.available) &&
    selectedCount > 0 &&
    selectedCount <= (evaluator?.max_sections_per_request ?? 3) &&
    approved &&
    !running;
  return (
    <section className="quality-map-build" aria-label="Build ZeroModel VPM">
      <div className="quality-map-build-head">
        <div>
          <span className="eyebrow">ZeroModel build</span>
          <h3>{verified ? "VPM compiled and verified" : "Build a VPM from section evidence"}</h3>
          <p className="muted small">
            A VPM contains one row per evaluated section. It cannot be built from a
            chapter-wide score or from sections that have not been evaluated.
          </p>
        </div>
        <button className="icon-button" onClick={onClose} aria-label="Close VPM build panel">
          <X size={15} />
        </button>
      </div>

      <div className="quality-map-build-status">
        <span className={`quality-map-vpm is-${map.vpm.status.toLowerCase()}`}>
          {map.vpm.status.replace(/_/g, " ")}
        </span>
        {verified ? (
          <>
            <span>{map.vpm.rows} row(s) · {map.vpm.columns} dimensions</span>
            <span>{map.vpm.closure_checks ?? 0} closure checks</span>
            <button className="button button-secondary button-small" onClick={onRebuild}>
              <Hammer size={13} /> Rebuild and verify
            </button>
          </>
        ) : (
          <span>{map.coverage.current} current section(s) available</span>
        )}
      </div>
      {map.vpm.detail ? <p className="quality-map-notice">{map.vpm.detail}</p> : null}
      {map.vpm.display_note ? <p className="muted small">{map.vpm.display_note}</p> : null}

      {previewLoading ? <LoadingBlock label="Reading section coverage" /> : null}
      {previewError ? <InlineError message={previewError} /> : null}

      {preview ? (
        <>
          <div className="quality-map-build-evaluator">
            <div>
              <span className="eyebrow">Evaluation route</span>
              <strong>{evaluator?.route}</strong>
              <small>
                {evaluator?.available
                  ? `Up to ${evaluator.max_sections_per_request} sections per request.`
                  : evaluator?.detail}
              </small>
            </div>
            <p className="muted small">{evaluator?.cost_note}</p>
          </div>

          <div className="quality-map-build-sections">
            <div className="quality-map-build-sections-head">
              <span className="eyebrow">
                Sections ({selectedCount}/{evaluator?.max_sections_per_request ?? 3} selected)
              </span>
              <span className="muted small">
                {preview.coverage.current} current · {preview.coverage.not_evaluated} not evaluated
              </span>
            </div>
            <div className="quality-map-build-list">
              {preview.sections.map((section) => {
                const current = section.status === "CURRENT";
                const checked = selected.includes(section.section_id);
                return (
                  <label
                    key={section.section_id}
                    className={`quality-map-build-row${current ? " is-current" : ""}${
                      checked ? " is-selected" : ""
                    }`}
                  >
                    <input
                      type="checkbox"
                      checked={current || checked}
                      disabled={current || running}
                      onChange={() => onToggle(section.section_id)}
                    />
                    <span>
                      <strong>{section.title}</strong>
                      <small>
                        {section.word_count} words ·{" "}
                        {current ? "current" : qualityStatusLabel(section.status)}
                        {section.recommended && !current ? " · recommended" : ""}
                      </small>
                    </span>
                    {section.overall !== null ? <code>{section.overall}</code> : null}
                  </label>
                );
              })}
            </div>
          </div>

          <label className="quality-map-build-approval">
            <input
              type="checkbox"
              checked={approved}
              disabled={running || !evaluator?.available}
              onChange={(event) => onApproval(event.target.checked)}
            />
            <span>
              I approve {selectedCount} model call{selectedCount === 1 ? "" : "s"} on{" "}
              <code>{evaluator?.route}</code>. Each selected section is sent as a
              standalone excerpt. No manuscript file is changed.
            </span>
          </label>
          <div className="quality-map-build-actions">
            <button
              className="button button-primary button-small"
              disabled={!canEvaluate}
              onClick={onEvaluate}
            >
              <Hammer size={13} />
              {running
                ? "Evaluating…"
                : `Evaluate ${selectedCount || ""} selected section${
                    selectedCount === 1 ? "" : "s"
                  }`}
            </button>
            <span className="muted small">
              The reader never starts this automatically. Existing current sections are reused.
            </span>
          </div>
          {running ? (
            <p className="muted small">
              One bounded model call per section is running. This can take a minute or more.
            </p>
          ) : null}
        </>
      ) : null}

      {results ? (
        <div className="quality-map-build-results">
          <span className="eyebrow">Last evaluation attempt</span>
          {results.observations.map((item) => (
            <div key={item.section_id} className={`is-${item.status.toLowerCase()}`}>
              <span>{item.title}</span>
              <Tag
                tone={
                  item.status === "EVALUATED" || item.status === "REUSED_CURRENT"
                    ? "accent"
                    : "warning"
                }
              >
                {item.status.replace(/_/g, " ")}
              </Tag>
              {item.error ? <small>{item.error}</small> : null}
            </div>
          ))}
          <span className="muted small">
            {results.evaluated} evaluated · {results.reused} reused · {results.errors.length} error(s)
          </span>
        </div>
      ) : null}
    </section>
  );
}

export function QualityMapDetail({
  map,
  selection,
  onClear,
}: {
  map: LivingBookQualityMap;
  selection: QualitySelection | null;
  onClear: () => void;
}) {
  if (!selection) return null;
  const row = map.rows.find((candidate) => candidate.section_id === selection.sectionId);
  if (!row) return null;
  const selectedDimension = selection.dimensionId;
  const current = row.status === "CURRENT";
  const dimension = map.rubric.dimensions.find((item) => item.id === selectedDimension);
  const cell = selectedDimension ? row.dimensions[selectedDimension] : null;

  return (
    <section className="quality-map-detail" aria-label="Selected passage quality detail">
      <div className="quality-map-detail-head">
        <div>
          <span className="eyebrow">Selected passage</span>
          <h3>{row.title}</h3>
          <div className="inline-meta">
            <Tag tone={statusTone(row.status) as "accent" | "warning" | "default"}>
              {qualityStatusLabel(row.status)}
            </Tag>
            {row.overall !== null && current ? <span>Overall {row.overall} / 5</span> : null}
            <span>
              source {row.char_span[0]}–{row.char_span[1]}
            </span>
          </div>
        </div>
        <button className="icon-button" onClick={onClear} aria-label="Clear selected passage">
          <X size={15} />
        </button>
      </div>

      {row.reason ? <p className="quality-map-notice">{row.reason}</p> : null}

      {current && dimension && cell ? (
        <div className={`quality-map-focus is-${cell.band}`}>
          <div>
            <span className="eyebrow">{dimension.label}</span>
            <strong>
              {cell.score} / 5 <small>{cell.band_label}</small>
            </strong>
          </div>
          <p>{cell.evidence || "No evidence line was recorded for this dimension."}</p>
          <small>
            {cell.evidence_validated
              ? "Evidence line was checked against the section text."
              : "Evidence line was not independently validated against the section text."}
          </small>
        </div>
      ) : null}

      <div className="quality-map-detail-grid">
        {map.rubric.dimensions.map((item) => {
          const value = row.dimensions[item.id];
          const historical = !current && value;
          return (
            <div
              key={item.id}
              className={`quality-map-detail-dimension${item.id === selectedDimension ? " is-selected" : ""}`}
            >
              <span>{item.label}</span>
              <strong>{value ? value.score : "—"}</strong>
              <small>
                {current
                  ? value?.band_label ?? "Not evaluated"
                  : historical
                    ? `${value?.band_label ?? "recorded"} · historical`
                    : qualityStatusLabel(row.status)}
              </small>
              {value?.evidence ? <p>{value.evidence}</p> : null}
            </div>
          );
        })}
      </div>

      <div className="quality-map-provenance">
        <span className="eyebrow">Provenance</span>
        <dl>
          <div>
            <dt>Evaluation</dt>
            <dd>
              <code>{row.evaluation_id ?? "none"}</code>
            </dd>
          </div>
          <div>
            <dt>Rubric</dt>
            <dd>
              {row.rubric_id ?? "—"} v{row.rubric_version ?? "—"}
            </dd>
          </div>
          <div>
            <dt>Evaluator</dt>
            <dd>{row.model ?? "not recorded"}</dd>
          </div>
          <div>
            <dt>Observed</dt>
            <dd>{row.observed_at ? formatDateTime(row.observed_at) : "—"}</dd>
          </div>
          <div>
            <dt>Source revision</dt>
            <dd>
              <code title={map.chapter.source_revision ?? map.chapter.revision}>
                {shortId(map.chapter.source_revision ?? map.chapter.revision)}
              </code>
            </dd>
          </div>
          <div>
            <dt>Rendered text</dt>
            <dd>
              <code title={map.chapter.rendered_revision ?? map.chapter.markdown_sha256}>
                {shortId(map.chapter.rendered_revision ?? map.chapter.markdown_sha256)}
              </code>
            </dd>
          </div>
          <div>
            <dt>Section SHA-256</dt>
            <dd>
              <code title={row.section_sha256}>{shortId(row.section_sha256)}</code>
            </dd>
          </div>
        </dl>
        {map.workbench.chapter_link ? (
          <a
            className="button button-secondary button-small"
            href={map.workbench.chapter_link}
            target="_blank"
            rel="noreferrer"
          >
            <ExternalLink size={13} /> Open chapter in Workbench
          </a>
        ) : null}
        <p className="muted small">{map.workbench.note}</p>
      </div>

      <details className="quality-map-vpm-detail">
        <summary>ZeroModel VPM artifact</summary>
        <dl>
          <div>
            <dt>Status</dt>
            <dd>{map.vpm.status}</dd>
          </div>
          <div>
            <dt>Compiled report</dt>
            <dd>
              <code title={map.vpm.artifact_ref?.artifact_id}>
                {shortId(map.vpm.artifact_ref?.artifact_id)}
              </code>
            </dd>
          </div>
          <div>
            <dt>VPM artifact</dt>
            <dd>
              <code title={map.vpm.vpm_artifact_ref?.artifact_id}>
                {shortId(map.vpm.vpm_artifact_ref?.artifact_id)}
              </code>
            </dd>
          </div>
          <div>
            <dt>Closure receipt</dt>
            <dd>
              <code title={map.vpm.receipt_id}>{shortId(map.vpm.receipt_id)}</code>
            </dd>
          </div>
          <div>
            <dt>Closure checks</dt>
            <dd>{map.vpm.closure_checks ?? "—"}</dd>
          </div>
        </dl>
        {map.vpm.detail ? <p className="muted small">{map.vpm.detail}</p> : null}
        {map.vpm.display_note ? <p className="muted small">{map.vpm.display_note}</p> : null}
      </details>

      {row.limitations.length ? (
        <details className="quality-map-vpm-detail">
          <summary>Observation limitations</summary>
          {row.limitations.map((item) => (
            <p key={item} className="muted small">
              {item}
            </p>
          ))}
        </details>
      ) : null}
    </section>
  );
}
