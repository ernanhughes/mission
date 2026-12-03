import type {
  LivingBookQualityMapDimension,
  LivingBookQualityMapRow,
} from "../../types/living-book";

export type QualitySelection = {
  sectionId: string;
  dimensionId: string | null;
};

const STATUS_LABELS: Record<string, string> = {
  CURRENT: "Current",
  STALE: "Stale",
  PARTIAL: "Partial",
  NOT_EVALUATED: "Not evaluated",
  UNVERIFIED: "Unverified",
  BLOCKED: "Blocked",
  ERROR: "Error",
  NOT_RUN: "Not run",
  UNAVAILABLE: "Unavailable",
};

export function qualityStatusLabel(status: string): string {
  return STATUS_LABELS[status] ?? status.replace(/_/g, " ").toLowerCase();
}

function cellLabel(
  row: LivingBookQualityMapRow,
  dimension: LivingBookQualityMapDimension,
  score: number | null,
): string {
  const status = qualityStatusLabel(row.status);
  if (score === null) {
    return `${dimension.label}: ${status} for ${row.title}`;
  }
  return `${dimension.label}: ${score} of 5 for ${row.title} (${status})`;
}

export function QualityMapRail({
  row,
  dimensions,
  selection,
  onSelect,
}: {
  row: LivingBookQualityMapRow;
  dimensions: LivingBookQualityMapDimension[];
  selection: QualitySelection | null;
  onSelect?: (row: LivingBookQualityMapRow, dimensionId: string) => void;
}) {
  const current = row.status === "CURRENT";
  return (
    <div className="book-quality-rail" data-quality-status={row.status}>
      <div
        className="book-quality-fingerprint"
        role="group"
        aria-label={`Quality map for ${row.title}. Status: ${qualityStatusLabel(row.status)}.`}
      >
        {dimensions.map((dimension) => {
          const cell = row.dimensions[dimension.id];
          const selected =
            selection?.sectionId === row.section_id &&
            selection?.dimensionId === dimension.id;
          const band = cell?.band ?? "missing";
          const label = cellLabel(row, dimension, cell?.score ?? null);
          const className = [
            "book-quality-cell",
            `is-${band}`,
            current ? "is-current" : "is-not-current",
            row.status === "STALE" ? "is-stale" : "",
            selected ? "is-selected" : "",
          ]
            .filter(Boolean)
            .join(" ");
          const tip = `${dimension.label} ${cell?.score ?? "—"}/5 · ${qualityStatusLabel(
            row.status,
          )}`;
          if (!onSelect || !cell) {
            return (
              <span
                key={dimension.id}
                className={className}
                title={label}
                aria-label={label}
                data-tip={tip}
                role="img"
              />
            );
          }
          return (
            <button
              key={dimension.id}
              type="button"
              className={className}
              title={label}
              aria-label={label}
              data-tip={tip}
              aria-pressed={selected}
              onClick={(event) => {
                event.stopPropagation();
                onSelect(row, dimension.id);
              }}
            />
          );
        })}
      </div>
      <span className="book-quality-state" aria-hidden="true">
        {row.status === "CURRENT"
          ? "cur"
          : row.status === "STALE"
            ? "stale"
            : row.status === "NOT_EVALUATED"
              ? "—"
              : qualityStatusLabel(row.status).slice(0, 5)}
      </span>
    </div>
  );
}
