import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { BookMarkdown } from "../features/living-book/BookMarkdown";
import {
  QualityMapBuildPanel,
  QualityMapDetail,
  QualityMapSummary,
} from "../features/living-book/QualityMapPanels";
import type { LivingBookQualityMap, LivingBookQualityMapRow } from "../types/living-book";

const DIMENSIONS = ["clarity", "argument", "precision", "economy", "voice", "structure"] as const;

function row(
  overrides: Partial<LivingBookQualityMapRow> & Pick<LivingBookQualityMapRow, "section_id" | "title" | "char_span">,
): LivingBookQualityMapRow {
  const dimensions = Object.fromEntries(
    DIMENSIONS.map((name, index) => [
      name,
      {
        score: 4 - (index % 2),
        band: index % 2 === 0 ? "strong" : "moderate",
        band_label: index % 2 === 0 ? "Strong" : "Moderate",
        evidence: `${name} evidence`,
        evidence_validated: true,
      },
    ]),
  );
  return {
    ordinal: 0,
    level: 2,
    section_sha256: "a".repeat(64),
    word_count: 10,
    status: "CURRENT",
    reason: "",
    evaluation_id: "mqeval:1",
    observed_at: "2026-12-03T10:00:00+00:00",
    model: "opencode-go/deepseek-v4.1-flash",
    rubric_id: "manuscript-prose-v1",
    rubric_version: 1,
    dimensions,
    overall: 3.67,
    findings: [],
    limitations: ["single-run model judgment"],
    ...overrides,
  };
}

function map(rows: LivingBookQualityMapRow[]): LivingBookQualityMap {
  return {
    schema: "living-book-quality-map.v1",
    generated_at: "2026-12-03T10:00:00+00:00",
    project_id: "distillation",
    book: { title: "Distillation" },
    chapter: {
      chapter_id: "01-chapter.md",
      title: "What Is Knowledge Distillation?",
      revision: "b".repeat(64),
      recorded_sha256: "b".repeat(64),
      source_identity: "VERIFIED",
      markdown_sha256: "c".repeat(64),
      word_count: 20,
    },
    rubric: {
      id: "manuscript-prose-v1",
      version: 1,
      scale: { min: 1, max: 5 },
      aggregation: "mean_equal_weights_v1",
      dimensions: DIMENSIONS.map((id, order) => ({
        id,
        label: id[0].toUpperCase() + id.slice(1),
        order,
        higher_is_better: true,
        scale: { min: 1, max: 5 },
        thresholds: { strong_min: 4, moderate_min: 3 },
      })),
      bands: [
        { id: "strong", label: "Strong", min_score: 4, max_score: 5, tone: "strong" },
        { id: "moderate", label: "Moderate", min_score: 3, max_score: 3, tone: "moderate" },
        { id: "weak", label: "Concern", min_score: 1, max_score: 2, tone: "weak" },
      ],
      band_note: "Fixed bands.",
    },
    coverage: {
      sections_total: 3,
      current: rows.filter((item) => item.status === "CURRENT").length,
      stale: rows.filter((item) => item.status === "STALE").length,
      partial: 0,
      not_evaluated: rows.filter((item) => item.status === "NOT_EVALUATED").length,
      unverified: 0,
      unavailable: 0,
      unmapped_historical: 0,
      evaluated_fraction: 0.33,
    },
    rows,
    overview: {
      strongest: rows
        .filter((item) => item.status === "CURRENT")
        .map((item) => ({
          section_id: item.section_id,
          title: item.title,
          overall: item.overall ?? 0,
          weakest_dimension: "economy",
          weakest_score: 3,
        })),
      weakest: [],
      dimension_means: {},
      note: "Current rows only.",
    },
    unmapped_historical: [],
    vpm: {
      status: "VERIFIED",
      artifact_ref: { artifact_kind: "compiled", artifact_id: "sha256:" + "d".repeat(64) },
      vpm_artifact_ref: { artifact_kind: "vpm", artifact_id: "sha256:" + "e".repeat(64) },
      receipt_id: "sha256:" + "f".repeat(64),
      closure_checks: 16,
      display_note: "Authentic VPM.",
    },
    workbench: {
      url: "http://127.0.0.1:7420",
      chapter_link: "http://127.0.0.1:7420/#chapter=01-chapter.md&menu=edt&drawer=editing",
      note: "Verify the revision.",
    },
    limitations: ["single-run judgment"],
  };
}

describe("quality map reader", () => {
  it("groups prose by exact section spans and exposes keyboard-activatable dimension cells", async () => {
    const markdown = "+++\ntitle = \"x\"\n+++\n\n## One\n\nAlpha paragraph.\n\n## Two\n\nBeta paragraph.\n";
    const oneStart = markdown.indexOf("## One");
    const twoStart = markdown.indexOf("## Two");
    const rows = [
      row({ section_id: "one", title: "One", char_span: [oneStart, twoStart] }),
      row({
        section_id: "two",
        title: "Two",
        char_span: [twoStart, markdown.length],
        status: "NOT_EVALUATED",
        evaluation_id: null,
        overall: null,
        dimensions: Object.fromEntries(DIMENSIONS.map((name) => [name, null])),
      }),
    ];
    const onSelect = vi.fn();
    const user = userEvent.setup();
    render(
      <BookMarkdown
        content={markdown}
        projectId="distillation"
        qualityMap={map(rows)}
        onQualitySelect={onSelect}
      />,
    );

    const cell = screen.getByRole("button", {
      name: /Clarity: 4 of 5 for One \(Current\)/i,
    });
    expect(cell).toBeInTheDocument();
    cell.focus();
    await user.keyboard("{Enter}");
    expect(onSelect).toHaveBeenCalledWith(expect.objectContaining({ section_id: "one" }), "clarity");
    expect(
      screen.getByLabelText("Clarity: Not evaluated for Two"),
    ).toBeInTheDocument();
    expect(screen.getByText("Beta paragraph.")).toBeInTheDocument();
  });

  it("offers an explicit evaluation gate when a VPM has no current rows", async () => {
    const rows = [
      row({
        section_id: "one",
        title: "One",
        char_span: [0, 10],
        status: "NOT_EVALUATED",
        evaluation_id: null,
        overall: null,
        dimensions: Object.fromEntries(DIMENSIONS.map((name) => [name, null])),
      }),
      row({
        section_id: "two",
        title: "Two",
        char_span: [10, 20],
        status: "NOT_EVALUATED",
        evaluation_id: null,
        overall: null,
        dimensions: Object.fromEntries(DIMENSIONS.map((name) => [name, null])),
      }),
    ];
    const qualityMap = {
      ...map(rows),
      coverage: { ...map(rows).coverage, current: 0, not_evaluated: 2 },
      vpm: { status: "NOT_COMPILED", detail: "No current section evidence." },
    };
    const preview = {
      schema: "living-book-section-evaluation-preview.v1",
      project_id: "distillation",
      chapter_id: "01-chapter.md",
      source_revision: "b".repeat(64),
      rendered_revision: "c".repeat(64),
      evaluator: {
        available: true,
        python_configured: true,
        route: "opencode-go/deepseek-v4.1-flash",
        max_sections_per_request: 3,
        detail: "Section evaluation is ready.",
        cost_note: "Provider cost may be reported as zero.",
      },
      coverage: qualityMap.coverage,
      sections: rows.map((item) => ({
        section_id: item.section_id,
        title: item.title,
        word_count: 10,
        status: "NOT_EVALUATED",
        overall: null,
        evaluation_id: null,
        reason: "",
        recommended: true,
      })),
      default_section_ids: ["one", "two"],
      candidate_count: 2,
      limitations: [],
    };
    const onEvaluate = vi.fn();
    const { rerender } = render(
      <QualityMapBuildPanel
        map={qualityMap}
        preview={preview}
        previewLoading={false}
        previewError={null}
        selected={["one"]}
        approved={false}
        running={false}
        results={null}
        onToggle={vi.fn()}
        onApproval={vi.fn()}
        onEvaluate={onEvaluate}
        onRebuild={vi.fn()}
        onClose={vi.fn()}
      />,
    );
    expect(screen.getByRole("heading", { name: "Build a VPM from section evidence" })).toBeInTheDocument();
    expect(screen.getByText(/I approve 1 model call/i)).toBeInTheDocument();
    const evaluate = screen.getByRole("button", { name: /Evaluate 1 selected section/i });
    expect(evaluate).toBeDisabled();

    rerender(
      <QualityMapBuildPanel
        map={qualityMap}
        preview={preview}
        previewLoading={false}
        previewError={null}
        selected={["one"]}
        approved
        running={false}
        results={null}
        onToggle={vi.fn()}
        onApproval={vi.fn()}
        onEvaluate={onEvaluate}
        onRebuild={vi.fn()}
        onClose={vi.fn()}
      />,
    );
    await userEvent.setup().click(screen.getByRole("button", { name: /Evaluate 1 selected section/i }));
    expect(onEvaluate).toHaveBeenCalled();
  });

  it("renders a readable text equivalent and a selected-passage provenance detail", () => {
    const rows = [
      row({ section_id: "one", title: "One", char_span: [0, 10] }),
      row({
        section_id: "two",
        title: "Two",
        char_span: [10, 20],
        status: "STALE",
        reason: "The chapter changed after this section was evaluated.",
      }),
    ];
    const qualityMap = map(rows);
    const { rerender } = render(
      <QualityMapSummary
        map={qualityMap}
        loading={false}
        error={null}
        onHide={vi.fn()}
        onBuild={vi.fn()}
        onSelect={vi.fn()}
      />,
    );
    expect(screen.getByText(/1 of 3 sections current/i)).toBeInTheDocument();
    expect(screen.queryByText(/older section observation/i)).not.toBeInTheDocument();
    expect(screen.getByText("Readable text equivalent")).toBeInTheDocument();
    expect(screen.getAllByText("One").length).toBeGreaterThan(0);

    rerender(
      <QualityMapDetail
        map={qualityMap}
        selection={{ sectionId: "two", dimensionId: "clarity" }}
        onClear={vi.fn()}
      />,
    );
    expect(screen.getByRole("heading", { name: "Two" })).toBeInTheDocument();
    expect(screen.getAllByText("Stale").length).toBeGreaterThan(0);
    expect(screen.getByText(/chapter changed after this section/i)).toBeInTheDocument();
    expect(screen.getByRole("link", { name: /Open chapter in Workbench/i })).toHaveAttribute(
      "href",
      qualityMap.workbench.chapter_link,
    );
    expect(screen.getByText(/Closure receipt/i)).toBeInTheDocument();
  });
});
