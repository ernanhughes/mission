// @vitest-long: the complete publishing page suite exceeds the 2s routine-loop budget.
import { screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { render } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { BookPublishingPage } from "../pages/BookPublishingPage";
import { PublishingWorkbenchPage } from "../pages/PublishingWorkbenchPage";
import { apiError, json, mockFetch, renderRoute } from "./helpers";
import { ToastProvider } from "../components/Toast";
import { StephaniePanelProvider } from "../features/stephanie/StephaniePanel";

const summary = {
  project_id: "math",
  project_name: "Math",
  book_id: "book-math",
  book_title: "Adversarial Mathematics",
  manuscript_root: "C:\\books\\math\\content\\books\\math",
  chapter_count: 39,
  lifecycle: "research",
  lifecycle_note: "Writer lifecycle is knowledge state, not publication approval.",
  publication_gate: "Unknown",
  policy_version: null,
  identity: { identity_state: "resolved" },
  source_fingerprint: { ok: true },
  git_revision: {},
  fingerprint_match: true,
  observed_at: "2026-11-22T00:00:00Z",
  evidence: [
    {
      book_id: "book-math",
      evidence_type: "manuscript_discovery",
      source_system: "writer",
      source_reference: "C:\\books\\math\\content\\books\\math",
      source_revision: "",
      observed_at: "2026-11-22T00:00:00Z",
      executed_at: "",
      result: "passed",
      freshness: "current",
      diagnostics: "39 chapter files.",
      available_actions: ["Refresh book"],
      detail: { chapter_count: 39 },
    },
    {
      book_id: "book-math",
      evidence_type: "builder_artifacts",
      source_system: "bookbuilder",
      source_reference: "dist",
      source_revision: "",
      observed_at: "2026-11-22T00:00:00Z",
      executed_at: "",
      result: "unknown",
      freshness: "stale",
      diagnostics: "Artifacts predate the newest chapter edit.",
      available_actions: ["Rebuild with Bookbuilder to refresh artifacts."],
      detail: {},
    },
  ],
  gates: [
    {
      gate_id: "manuscript_identity",
      label: "The release candidate binds to an exact manuscript snapshot.",
      gate_group: "identity",
      status: "passed",
      stale: false,
      evidence: [
        { evidence_type: "manuscript_discovery", result: "passed", freshness: "current", source_system: "writer", source_reference: "x" },
      ],
    },
  ],
  blockers: { failed: [], stale: ["builder_artifacts"], missing: ["proof_claims"], identity_conflicts: [] },
  refresh_note: "Refresh rereads stored evidence only.",
};

const overview = {
  books: [
    {
      project_id: "math",
      project_name: "Math",
      book_id: "book-math",
      book_title: "Adversarial Mathematics",
      lifecycle: "research",
      publication_gate: "Unknown",
      chapter_count: 39,
      fingerprint_match: true,
      identity_state: "resolved",
      failed: [],
      stale: ["builder_artifacts"],
      missing: ["proof_claims"],
      identity_conflicts: [],
      error: null,
    },
  ],
  count: 1,
  needs_attention: 1,
  observed_at: "2026-11-22T00:00:00Z",
  refresh_note: "Refresh rereads stored evidence only.",
};

function mockPublishing(extra?: (call: { path: string; method: string; body: unknown }) => Response | undefined) {
  return mockFetch((call) => {
    if (extra) {
      const response = extra(call);
      if (response) return response;
    }
    if (call.path === "/api/publication/publishing/overview") return json(overview);
    if (call.path === "/api/publication/publishing" && call.method === "GET") return json(summary);
    if (call.path === "/api/publication/publishing/refresh" && call.method === "POST") return json(summary);
    if (call.path === "/api/publication/publishing/chapters" && call.method === "GET")
      return json({ project_id: "math", chapters: [], count: 0, assessment: null, approvals: [], manuscript_fingerprint: null, observed_at: "" });
    if (call.path === "/api/publication/publishing/candidates" && call.method === "GET")
      return json({ project_id: "math", candidates: [], count: 0, observed_at: "" });
    if (call.path === "/api/publication/assessments" && call.method === "GET") return json([]);
    if (call.path === "/api/publication/followups") {
      if (call.method === "GET") return json([]);
      return json(
        {
          id: "pfl-1", project_id: "math", book_id: "book-math", evidence_type: "builder_artifacts",
          source_reference: "dist", fingerprint: "abc", observed_at: "2026-11-22T00:00:00Z",
          target_type: "task", target_id: "task-1", title: "T", rationale: "R",
          status: "open", reviewer: "", created_at: "", updated_at: "",
        },
        201,
      );
    }
    if (call.path === "/api/books/identity-conflicts") return json({ candidates: [], conflicts: [], unavailable: [], unregistered_writer: [] });
    return apiError(404, `Unhandled ${call.path}`);
  });
}

describe("PublishingWorkbenchPage", () => {
  it("lists all books with gate and blocker rollups", async () => {
    mockPublishing();
    renderRoute(
      <ToastProvider>
        <PublishingWorkbenchPage />
      </ToastProvider>,
      "/publishing",
    );
    expect(await screen.findByRole("heading", { name: "Publishing workbench" })).toBeInTheDocument();
    expect(await screen.findByText("Adversarial Mathematics")).toBeInTheDocument();
    expect(
      await screen.findByText((_, element) => element?.textContent === "Needs attention · 2"),
    ).toBeInTheDocument();
  });

  it("shows the identity inbox empty state when nothing conflicts", async () => {
    mockPublishing();
    renderRoute(
      <ToastProvider>
        <PublishingWorkbenchPage />
      </ToastProvider>,
      "/publishing",
    );
    expect(await screen.findByText(/No identity conflicts/)).toBeInTheDocument();
  });
});

describe("BookPublishingPage", () => {
  function renderBookPage(path = "/projects/math/publishing") {
    return render(
      <ToastProvider>
        <StephaniePanelProvider>
          <MemoryRouter initialEntries={[path]}>
            <Routes>
              <Route path="/projects/:projectId/publishing" element={<BookPublishingPage />} />
            </Routes>
          </MemoryRouter>
        </StephaniePanelProvider>
      </ToastProvider>,
    );
  }
  it("renders gates joined to evidence and the refresh action", async () => {
    const calls = mockPublishing();
    const user = userEvent.setup();
    renderBookPage();
    await user.click(screen.getByRole("tab", { name: "Evidence" }));
    expect(await screen.findByText("The release candidate binds to an exact manuscript snapshot.")).toBeInTheDocument();
    const gate = (await screen.findByText("manuscript_identity", { exact: false })).closest(".panel") as HTMLElement;
    expect(within(gate).getByText("passed")).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: /Refresh evidence/ }));
    await screen.findByText("Evidence re-read (no validation, build or publish ran)");
    expect(calls.some((call) => call.method === "POST" && call.path === "/api/publication/publishing/refresh")).toBe(true);
  });

  it("promotes a blocker to a follow-up without touching other books", async () => {
    const calls = mockPublishing();
    const user = userEvent.setup();
    renderBookPage();
    await user.click(screen.getByRole("tab", { name: "Publish" }));
    const [track] = await screen.findAllByRole("button", { name: "Track" });
    await user.click(track);
    await user.click(screen.getByRole("button", { name: "Open" }));
    await screen.findByText("Follow-up opened");
    const posted = calls.find((call) => call.method === "POST" && call.path === "/api/publication/followups");
    expect(posted).toBeTruthy();
    expect((posted!.body as Record<string, unknown>).evidence_type).toBe("builder_artifacts");
  });

  it("organizes publishing into tabs with chapters and candidates", async () => {
    mockPublishing();
    const user = userEvent.setup();
    renderBookPage();
    for (const tab of ["Overview", "Chapters", "Evidence", "Editorial", "Candidates", "Review", "Publish"]) {
      expect(screen.getByRole("tab", { name: tab })).toBeInTheDocument();
    }
    await user.click(screen.getByRole("tab", { name: "Chapters" }));
    expect(await screen.findByText(/unassessed-or-unknown/)).toBeInTheDocument();
    await user.click(screen.getByRole("tab", { name: "Candidates" }));
    expect(await screen.findByText("No retained candidates")).toBeInTheDocument();
  });

  it("shows source-bound Chapter Knowledge observations and opens the selected Stephanie process", async () => {
    const calls = mockPublishing((call) => {
      if (call.path === "/api/publication/chapter-editor/distillation/03-chapter.md/source-identities" && call.method === "GET") return json({
        state: "AVAILABLE", writer_state: "AVAILABLE", unsaved_editor_state: "UNOBSERVED",
        repository_state: { state: "WORKING_TREE_CHANGED", head_commit: "abc123" },
        writer: { chapter: { sha256: "sha256:" + "c".repeat(64) }, metadata: { sha256: "sha256:" + "d".repeat(64) } },
        mission_context: { source_ref: "mission://context", sha256: "sha256:" + "e".repeat(64) },
      });
      if (call.path === "/api/publication/chapter-editor/distillation/03-chapter.md" && call.method === "GET") return json({
        project_id: "math", book_title: "Math", chapter_id: "03-chapter.md", chapter_title: "A chapter",
        chapter_path: "C:/books/math/03-chapter.md", chapter_sha256: "a".repeat(64), metadata_path: "metadata/03-chapter.yaml",
        metadata_sha256: "b".repeat(64), source_revision: "host-attested",
        observations: { metadata_validation: { state: "VALIDATED", outcome: "valid", declaration_counts: { concepts: 18, definitions: 9, questions: 6, koans: 3, arguments: 5, evidence: 13 }, inherited_concepts: 7, introduced_concepts: 9 },
          writing_patterns: { state: "OBSERVED", count: 42 }, cruft: { state: "OBSERVED", count: 0 },
          complexity: { state: "OBSERVED", count: 59 }, mri: { state: "UNKNOWN/BLOCKED" },
          evidence_join: { state: "NOT_ASSESSED" }, knowledge_state: { state: "NOT_ASSESSED" } },
        capsule: { metadata_process: "chapter.metadata.generate", research_process: "chapter.research.discover", state: "available", dispatch: "not dispatched" },
        workbench: { state: "partial declaration graph", url: "http://127.0.0.1:7420" },
        workflow: { id: "technical_chapter_editor", version: "1.1", state: "DESIGN_ONLY", execution_enabled: false,
          reason: "Mission does not execute this YAML.", groups: [{ name: "Understand", stages: [{ id: "metadata", title: "Chapter metadata", qualification: "qualified", operations: [{ id: "metadata_validate", owner: "Writer", reference: "writer-cli:metadata-validate", resolution: "registered", mission_actionable: false }] }] }] }, limitations: ["No inference."] });
      if (call.path.startsWith("/api/publication/chapter-editor/distillation/03-chapter.md/handoff")) return json({
        schema_version: "stephanie.context.v1", event_type: "stephanie.open", event_id: "event-1", correlation_id: "corr-1",
        application: "mission", context_type: "book.technical", subject: "math-03", revision: null, view: "chapter-editor",
        document_id: "math-03", document_revision: "sha256:" + "a".repeat(64), chapter_id: "03-chapter", scope: "chapter",
        document_type: "technical_book", content_fingerprint: "sha256:" + "a".repeat(64), document_state: "saved",
        requested_mode: "generate_prompt", selected_operation: "chapter.research.discover", document_context: { schema_version: "stephanie.document-context.v1", content: "chapter" } });
      return undefined;
    });
    const user = userEvent.setup();
    renderBookPage("/projects/distillation/publishing?tab=chapter-editor");
    expect(await screen.findByText("42 signals or matches")).toBeInTheDocument();
    expect(await screen.findByText("Authoritative source identity")).toBeInTheDocument();
    expect(await screen.findByText("AVAILABLE")).toBeInTheDocument();
    expect(screen.getByText(/Unsaved editor state: UNOBSERVED/)).toBeInTheDocument();
    expect(screen.getByText("UNKNOWN/BLOCKED")).toBeInTheDocument();
    expect(screen.getByText("18 authored concept declarations")).toBeInTheDocument();
    expect(screen.getByText(/Configured workflow · DESIGN_ONLY/)).toBeInTheDocument();
    expect(screen.getByText(/not executable from workflow config/)).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Prepare research discovery prompt" }));
    expect(await screen.findByLabelText("Stephanie contextual assistant")).toBeInTheDocument();
    expect(calls.some((call) => call.path.endsWith("/handoff") && call.query.get("operation") === "chapter.research.discover")).toBe(true);
  });

  it("opens the same Chapter 03 in Workbench's normal writing view", async () => {
    const calls = mockPublishing((call) => {
      if (call.path === "/api/publication/chapter-editor/distillation/03-chapter.md/source-identities") return json({ state: "AVAILABLE", writer_state: "AVAILABLE", unsaved_editor_state: "UNOBSERVED", repository_state: {}, writer: {}, mission_context: {} });
      if (call.path === "/api/publication/chapter-editor/distillation/03-chapter.md") return json({
        project_id: "distillation", book_title: "Distillation", chapter_id: "03-chapter.md", chapter_title: "A chapter",
        chapter_path: "C:/books/distillation/03-chapter.md", chapter_sha256: "a".repeat(64), metadata_path: "metadata/03-chapter.yaml", metadata_sha256: "b".repeat(64), source_revision: "host-attested",
        observations: { metadata_validation: { state: "UNAVAILABLE" }, writing_patterns: { state: "UNAVAILABLE" }, cruft: { state: "UNAVAILABLE" }, complexity: { state: "UNAVAILABLE" }, mri: { state: "UNKNOWN/BLOCKED" }, evidence_join: { state: "NOT_ASSESSED" }, knowledge_state: { state: "NOT_ASSESSED" } },
        capsule: { metadata_process: "", research_process: "", state: "available", dispatch: "not dispatched" }, workbench: { state: "available", url: "http://127.0.0.1:7420" }, limitations: [],
      });
      if (call.path === "/api/applications/workbench/ensure-open" && call.method === "POST") return json({ url: "http://127.0.0.1:7420/", application_id: "workbench", state: "running", ownership: "external", process_id: null, detail: null });
      return undefined;
    });
    const user = userEvent.setup();
    renderBookPage("/projects/distillation/publishing?tab=chapter-editor");
    await user.click(await screen.findByRole("button", { name: "Open Chapter 03 in Workbench" }));
    await screen.findByText("Workbench opened at Chapter 03");
    expect(calls.some((call) => call.path === "/api/applications/workbench/ensure-open" && call.method === "POST")).toBe(true);
  });

  it("renders Writer unavailability without presenting an empty successful count", async () => {
    mockPublishing((call) => {
      if (call.path === "/api/publication/chapter-editor/distillation/03-chapter.md" && call.method === "GET") return json({
        project_id: "distillation", book_title: "Distillation", chapter_id: "03-chapter.md", chapter_title: "A chapter",
        chapter_path: "C:/books/distillation/03-chapter.md", chapter_sha256: "a".repeat(64),
        metadata_path: "metadata/03-chapter.yaml", metadata_sha256: "b".repeat(64), source_revision: "host-attested",
        observations: { metadata_validation: { state: "UNAVAILABLE", authority: "Writer", reason: "injected Writer outage" },
          writing_patterns: { state: "UNAVAILABLE", authority: "Writer", reason: "injected Writer outage" },
          cruft: { state: "UNAVAILABLE", authority: "Writer", reason: "injected Writer outage" },
          complexity: { state: "UNAVAILABLE", authority: "Writer", reason: "injected Writer outage" },
          mri: { state: "UNKNOWN/BLOCKED" }, evidence_join: { state: "NOT_ASSESSED" }, knowledge_state: { state: "NOT_ASSESSED" } },
        capsule: { metadata_process: "chapter.metadata.generate", research_process: "chapter.research.discover", state: "available", dispatch: "not dispatched" },
        workbench: { state: "partial declaration graph", url: "http://127.0.0.1:7420" }, limitations: [],
      });
      return undefined;
    });
    renderBookPage("/projects/distillation/publishing?tab=chapter-editor");
    const card = (await screen.findByText("Writer metadata validation")).closest(".panel") as HTMLElement;
    expect(within(card).getByText("UNAVAILABLE")).toBeInTheDocument();
    expect(within(card).getByText("injected Writer outage")).toBeInTheDocument();
    expect(within(card).queryByText(/signals or matches/)).not.toBeInTheDocument();
  });

  it("requires a human reviewer before recording approval", async () => {
    mockPublishing((call) => {
      if (call.path === "/api/publication/assessments" && call.method === "GET") {
        return json([{ id: "asmt-1", assessment_status: "NOT_YET_ASSESSED", freshness: "CURRENT", manuscript_fingerprint: "a".repeat(64) }]);
      }
      return undefined;
    });
    const user = userEvent.setup();
    renderBookPage();
    await user.click(screen.getByRole("tab", { name: "Review" }));
    expect(await screen.findByText(/Approval is a mandatory gate/)).toBeInTheDocument();
    const record = screen.getByRole("button", { name: "Record approval" });
    expect(record).toBeDisabled();
    await user.type(screen.getByLabelText("Approval reviewer"), "Author");
    expect(record).toBeEnabled();
  });

  it("requests chapter improvement only after explicit human authorization", async () => {
    const calls = mockPublishing((call) => {
      if (call.path === "/api/publication/publishing/chapters" && call.method === "GET") {
        return json({ project_id: "math", chapters: [{ chapter_id: "01-chapter", title: "Chapter 1", filename: "01-chapter.md", bytes: 100, fingerprint: "a".repeat(64), state: "unassessed", issues: [], followups: [] }], count: 1, chapter_named_in_assessment: [], assessment: null, approvals: [], manuscript_fingerprint: "b".repeat(64), observed_at: "" });
      }
      if (call.path === "/api/publication/improvements" && call.method === "POST") {
        return json({ status: "prepared", packet: { chapter: { chapter_id: "01-chapter" } }, dispatched: false, note: "Prepared (no dispatch)." }, 201);
      }
      return undefined;
    });
    const user = userEvent.setup();
    renderBookPage();
    await user.click(screen.getByRole("tab", { name: "Chapters" }));
    expect(await screen.findByText(/01-chapter/)).toBeInTheDocument();
    expect(calls.some((call) => call.method === "POST")).toBe(false);
    await user.click(screen.getByRole("button", { name: "Improve chapter" }));
    expect(screen.getByLabelText("Editorial strategy")).toBeInTheDocument();
    const submit = screen.getByRole("button", { name: "Prepare request" });
    expect(submit).toBeDisabled();
    await user.type(screen.getByLabelText("Improvement actor"), "Author");
    await user.type(screen.getByLabelText("Improvement authorization note"), "Authorized probe");
    expect(submit).toBeEnabled();
    await user.click(submit);
    await screen.findByText(/Prepared \(no dispatch\)/);
    const posted = calls.filter((call) => call.method === "POST" && call.path === "/api/publication/improvements");
    expect(posted).toHaveLength(1);
    expect((posted[0].body as Record<string, unknown>).mode).toBe("inspect");
  });
});
