// @vitest-long: integrated source, routing, and manual editorial interaction coverage exceeds two seconds.
import { screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { Route, Routes, useLocation } from "react-router-dom";
import { ReviewStudioPage } from "../pages/ReviewStudioPage";
import { buildEditorialExport } from "../features/review-studio/editorialExport";
import { App } from "../app/App";
import { ThemeProvider } from "../components/Theme";
import { apiError, json, mockFetch, renderRoute } from "./helpers";
import type { WriterWorkspace } from "../types/api";

const sourceMarkdown = "# Knowledge Distillation\n\nThe teacher transfers useful knowledge to the student.\n\nThe student uses fewer computational resources.";
const sourceHash = "a193f9a6b6e1b58ec03aa2d449de4a2cfb388411b3540b45dca75262ff2e2bae";

function writerWorkspace(fingerprint = sourceHash): WriterWorkspace {
  return {
    available: true,
    detail: "Writer evidence available",
    error: null,
    last_checked_at: "2026-12-01T10:00:00Z",
    generated_at: "2026-12-01T10:00:00Z",
    totals: {},
    review_queue: [],
    decision_queue: [],
    decision_totals: {} as WriterWorkspace["decision_totals"],
    workbench: { url: "", book: null, ready: false, note: "" },
    limitations: [],
    books: [{
      project_id: "distillation",
      title: "Distillation From First Principles",
      status: "CURRENT",
      profile: "nonfiction",
      project_root: "C:\\books\\distillation",
      content_dir: "content/books/distillation",
      repository_path: "C:\\books\\distillation",
      chapters_available: 1,
      source_revision: "f46bc8aae958c7892d5db3c70bead10e3f5ceb6c",
      source_dirty: false,
      report_id: "writer-report-17",
      scope: null,
      last_checked: "2026-12-01T10:00:00Z",
      canonical_fingerprint: fingerprint,
      editing: {},
      pipeline: {},
      readability: null,
      highest_risk: null,
      errors: [],
      limitations: [],
      findings_preview: [],
      chapters: [{
        chapter_id: "chapter:distillation:06-chapter",
        title: "Knowledge Distillation",
        source_path: "C:\\books\\distillation\\content\\books\\distillation\\06-chapter.md",
        relative_path: "content/books/distillation/06-chapter.md",
        source_fingerprint: fingerprint,
        order: 6,
        word_count: 20,
        paragraph_count: 2,
        sentence_count: 2,
        status: "review_required",
        current: true,
        status_band: "review",
        highest_risk: null,
        dimensions: [],
        finding_codes: ["READABILITY.CLARITY"],
        finding_count: 1,
        findings: [{
          finding_id: "finding-1",
          code: "READABILITY.CLARITY",
          severity: "medium",
          dimension: "readability",
          subdimension: "clarity",
          book_id: "distillation",
          chapter_id: "chapter:distillation:06-chapter",
          source_path: "C:\\books\\distillation\\content\\books\\distillation\\06-chapter.md",
          locator: {
            chapter_id: "chapter:distillation:06-chapter",
            source_path: "C:\\books\\distillation\\content\\books\\distillation\\06-chapter.md",
            relative_path: "content/books/distillation/06-chapter.md",
            line_start: 3,
            line_end: 3,
            paragraph_index: 1,
            section_title: "Knowledge Distillation",
            excerpt: "The student learns from a teacher.",
          },
          measured: { short_percent: 67.5 },
          reason: "The relationship could use a concrete explanation.",
          recommendation: "Explain what transfers.",
          limitations: ["Editorial signal; author judgment required."],
        }],
      }],
    }],
  };
}

function routes() {
  return (
    <>
      <Routes>
        <Route path="/review-studio" element={<ReviewStudioPage />} />
      </Routes>
      <Location />
    </>
  );
}

function Location() {
  const location = useLocation();
  return <output aria-label="Current location">{location.pathname}{location.search}</output>;
}

function sourceStatus(state = "ready", sourceChapter = true, mode = "pinned") {
  return {
    project_id: "distillation",
    project_name: "Distillation",
    book_title: "Distillation From First Principles",
    manuscript_root: "C:\\books\\distillation\\content\\books\\distillation",
    available: state === "ready",
    state,
    detail: state === "ready" ? "" : "ALIVE source is unavailable.",
    quality: {} as any,
    candidates: [],
    book: sourceChapter ? {
      source: { mode, status: "current", capture_ref: "alive-capture-22", captured_at: "2026-11-19T21:25:39.402190+00:00" },
      chapters: [
        { chapter_id: "06-chapter.md", path: "content/books/distillation/06-chapter.md" },
        { chapter_id: "nested/06-chapter.md", path: "content/books/distillation/appendix/06-chapter.md" },
      ],
    } as any : { chapters: [] } as any,
  } as any;
}

function chapterContent(hash = sourceHash) {
  return {
    chapter_id: "06-chapter.md",
    path: "content/books/distillation/06-chapter.md",
    title: "Knowledge Distillation",
    order: 6,
    sha256: hash,
    markdown_sha256: sourceHash,
    word_count: 12,
    markdown: sourceMarkdown,
    front_matter: {},
    sections: [],
    figures: [],
    status: "current",
  };
}

describe("ReviewStudioPage", () => {
  beforeEach(() => {
    vi.stubGlobal("crypto", {
      randomUUID: () => "test-request-id",
      subtle: { digest: async () => Uint8Array.from(sourceHash.match(/.{2}/g)!.map((byte) => Number.parseInt(byte, 16))).buffer },
    });
  });
  it("formats the exact text suggestion contract without changing source text", () => {
    expect(buildEditorialExport("Exact source paragraph.", "Revised paragraph.")).toBe(
      "**Current Text:**\n```\nExact source paragraph.\n```\n\n**Recommended Change:**\n```\nRevised paragraph.\n```\n",
    );
    expect(buildEditorialExport("Text with ``` inside.", "Replacement." )).toContain("````\nText with ``` inside.\n````");
    const withProvenance = buildEditorialExport("The exact source sentence.", "A reviewed replacement sentence.", {
      alive_capture_ref: "capture-1", selected_span_start_codepoint: 12, selected_text_sha256: "a".repeat(64),
    });
    expect(withProvenance).toContain("<!-- AR-03-R1 source provenance:");
    expect(withProvenance).toContain('"alive_capture_ref":"capture-1"');
    expect(withProvenance).toContain("The exact source sentence.");
  });
  it("is reachable from the real Mission Control route and Workspace navigation", async () => {
    mockFetch(({ path }) => {
      if (path === "/api/health") return json({ status: "ok" });
      if (path === "/api/writer/books") return json({ available: false, detail: "Writer not refreshed", books: [] });
      return json({}, 404);
    });
    renderRoute(<ThemeProvider><App /></ThemeProvider>, "/review-studio");
    expect(await screen.findByRole("heading", { name: "Review Studio" })).toBeTruthy();
    expect(screen.getByRole("link", { name: "Review Studio" }).getAttribute("href")).toBe("/review-studio");
    const user = userEvent.setup();
    await user.keyboard("{Control>}k{/Control}");
    await user.type(screen.getByRole("textbox", { name: "Search or run a command" }), "Review Studio");
    await user.click(await screen.findByRole("button", { name: /Review Studio.*Open real artifacts/ }));
    expect(screen.queryByRole("dialog", { name: "Command palette" })).toBeNull();
    expect(screen.getByRole("heading", { name: "Review Studio" })).toBeTruthy();
  });

  it("opens a real Writer chapter through the ALIVE reader and links evidence only when hashes match", async () => {
    const calls = mockFetch(({ path }) => {
      if (path === "/api/writer/books") return json(writerWorkspace());
      if (path === "/api/living-book/projects/distillation") return json(sourceStatus());
      if (path.endsWith("/chapters/06-chapter.md")) return json(chapterContent());
      return json({ error: { message: `Unexpected ${path}` } }, 404);
    });
    renderRoute(routes(), "/review-studio");

    expect(await screen.findByText("The teacher transfers useful knowledge to the student.")).toBeTruthy();
    expect(screen.getByText("Matched to pinned ALIVE capture")).toBeTruthy();
    expect(screen.getByText(/immutable ALIVE capture/)).toBeTruthy();
    expect(screen.getByText(/alive-capture-22/)).toBeTruthy();
    expect(screen.getByText("The relationship could use a concrete explanation.")).toBeTruthy();
    expect(screen.getByText("readability · clarity")).toBeTruthy();
    expect(screen.getByText(/short_percent.*67.5/s)).toBeTruthy();
    expect(screen.getByText("writer-report-17")).toBeTruthy();
    expect(screen.getByText("f46bc8aae958c7892d5db3c70bead10e3f5ceb6c")).toBeTruthy();
    expect(screen.getByText(/Writer validates the exact change, then a separate explicit approval enables Workbench's journalled apply and undo actions/)).toBeTruthy();
    await userEvent.setup().click(screen.getByRole("button", { name: /Select source paragraph: The teacher transfers useful knowledge/ }));
    expect(await screen.findByText("Selected passage · ALIVE Markdown body representation")).toBeTruthy();
    expect(screen.getByText(/Body-relative span: Unicode code points/)).toBeTruthy();
    expect(screen.getByText(/Complete raw source file SHA-256/)).toBeTruthy();
    expect(screen.getAllByText("The teacher transfers useful knowledge to the student.").length).toBeGreaterThanOrEqual(2);
    expect(screen.getByRole("button", { name: /Generate alternatives/ }).hasAttribute("disabled")).toBe(true);
    expect(screen.getByLabelText("Current location").textContent).toContain("chapter=content%2Fbooks%2Fdistillation%2F06-chapter.md");
    expect(calls.every((call) => call.method === "GET")).toBe(true);
  });

  it("requires an explicit action to switch the registered ALIVE source to current mode", async () => {
    let mode = "pinned";
    const calls = mockFetch(({ path, method, body }) => {
      if (path === "/api/writer/books") return json(writerWorkspace());
      if (path === "/api/living-book/projects/distillation" && method === "GET") return json(sourceStatus("ready", true, mode));
      if (path.endsWith("/chapters/06-chapter.md")) return json(chapterContent());
      if (path.endsWith("/source-mode") && method === "POST") {
        mode = (body as { mode: string }).mode;
        return json({ binding: { mode }, refresh: {} });
      }
      if (path.endsWith("/refresh") && method === "POST") return json({});
      return apiError(404, `Unexpected ${method} ${path}`);
    });
    const user = userEvent.setup();
    renderRoute(routes(), "/review-studio?project=distillation&chapter=06-chapter.md");

    expect(await screen.findByText("Matched to pinned ALIVE capture")).toBeTruthy();
    await user.click(screen.getByRole("button", { name: "Use current manuscript" }));
    await waitFor(() => expect(mode).toBe("live"));
    expect(await screen.findByRole("button", { name: "Review this capture" })).toBeTruthy();
    expect(calls.find((call) => call.path.endsWith("/source-mode"))?.body).toMatchObject({ mode: "live" });
    expect(calls.some((call) => call.path.endsWith("/chapters/06-chapter.md"))).toBe(true);
  });

  it("keeps manual passage work in the browser and exposes exact-text export without applying", async () => {
    mockFetch(({ path }) => {
      if (path === "/api/writer/books") return json(writerWorkspace());
      if (path === "/api/living-book/projects/distillation") return json(sourceStatus());
      if (path.endsWith("/chapters/06-chapter.md")) return json(chapterContent());
      return json({}, 404);
    });
    const createObjectURL = vi.spyOn(URL, "createObjectURL").mockReturnValue("blob:review-studio-test");
    const anchorClick = vi.spyOn(HTMLAnchorElement.prototype, "click").mockImplementation(() => undefined);
    const user = userEvent.setup();
    renderRoute(routes(), "/review-studio?project=distillation&chapter=06-chapter.md");
    await user.click(await screen.findByRole("button", { name: /Select source paragraph: The teacher transfers useful knowledge/ }));
    const editor = await screen.findByLabelText("Working revision");
    await user.clear(editor);
    await user.type(editor, "A teacher shares useful knowledge with a student.");
    await user.click(screen.getByRole("button", { name: "Save browser session" }));
    expect(screen.getByText(/Saved in this browser session only/)).toBeTruthy();
    expect(screen.getAllByText("A teacher shares useful knowledge with a student.").length).toBeGreaterThanOrEqual(1);
    expect(screen.getByRole("button", { name: /Export exact-text suggestion/ }).hasAttribute("disabled")).toBe(false);
    await user.click(screen.getByRole("button", { name: /Export exact-text suggestion/ }));
    const [downloadBlob] = createObjectURL.mock.calls.at(-1) ?? [];
    expect(downloadBlob).toBeInstanceOf(Blob);
    expect(await (downloadBlob as Blob).text()).toContain("The teacher transfers useful knowledge to the student.");
    expect(await (downloadBlob as Blob).text()).toContain("A teacher shares useful knowledge with a student.");
    expect(anchorClick).toHaveBeenCalled();
    const downloadAnchor = anchorClick.mock.contexts.at(-1) as HTMLAnchorElement;
    expect(downloadAnchor.download).toMatch(/-editorial-suggestion\.md$/);
    expect(downloadAnchor.href).toBe("blob:review-studio-test");
    createObjectURL.mockRestore();
    anchorClick.mockRestore();
    expect(screen.getByText(/Worker routes unavailable/)).toBeTruthy();
  });

  it("reports browser-session storage failure instead of claiming the draft was saved", async () => {
    mockFetch(({ path }) => {
      if (path === "/api/writer/books") return json(writerWorkspace());
      if (path === "/api/living-book/projects/distillation") return json(sourceStatus());
      if (path.endsWith("/chapters/06-chapter.md")) return json(chapterContent());
      return json({}, 404);
    });
    const user = userEvent.setup();
    const alert = vi.spyOn(window, "alert").mockImplementation(() => undefined);
    vi.spyOn(Storage.prototype, "setItem").mockImplementation(() => { throw new DOMException("Quota exceeded", "QuotaExceededError"); });
    renderRoute(routes(), "/review-studio?project=distillation&chapter=06-chapter.md");
    await user.click(await screen.findByRole("button", { name: /Select source paragraph: The teacher transfers useful knowledge/ }));
    await user.click(screen.getByRole("button", { name: "Save browser session" }));
    expect(alert).toHaveBeenCalledWith(expect.stringContaining("could not save"));
    expect(screen.getByText(/Unsaved browser session/)).toBeTruthy();
    vi.restoreAllMocks();
  });

  it("keeps findings explicitly unanchored when the Writer fingerprint is stale", async () => {
    mockFetch(({ path }) => {
      if (path === "/api/writer/books") return json(writerWorkspace("b".repeat(64)));
      if (path === "/api/living-book/projects/distillation") return json(sourceStatus());
      if (path.endsWith("/chapters/06-chapter.md")) return json(chapterContent());
      return json({}, 404);
    });
    renderRoute(routes(), "/review-studio?project=distillation&chapter=06-chapter.md");

    expect(await screen.findByText("Unmatched revisions")).toBeTruthy();
    expect(screen.getByText(/not anchored to this revision/)).toBeTruthy();
    expect(screen.getByText(/not revision-linked/)).toBeTruthy();
  });

  it("shows source unavailability without replacing it with sample content", async () => {
    mockFetch(({ path }) => {
      if (path === "/api/writer/books") return json(writerWorkspace());
      if (path === "/api/living-book/projects/distillation") return json(sourceStatus("unavailable"));
      return json({}, 404);
    });
    renderRoute(routes(), "/review-studio?project=distillation&chapter=06-chapter.md");

    expect(await screen.findByText("Book source unavailable")).toBeTruthy();
    expect(screen.getByText("ALIVE source is unavailable.")).toBeTruthy();
    expect(screen.queryByText("The teacher transfers useful knowledge to the student.")).toBeNull();
    expect(screen.getByText(/chapter association unresolved/)).toBeTruthy();
  });

  it("surfaces malformed Writer and ALIVE responses explicitly", async () => {
    mockFetch(({ path }) => {
      if (path === "/api/writer/books") return json({ available: true, books: [{ project_id: "broken" }] });
      return json({});
    });
    renderRoute(routes(), "/review-studio");
    expect(await screen.findByText("Writer returned incomplete artifact data")).toBeTruthy();

    mockFetch(({ path }) => {
      if (path === "/api/writer/books") return json(writerWorkspace());
      if (path === "/api/living-book/projects/distillation") return json({ ...sourceStatus(), book: null });
      return json({}, 404);
    });
    renderRoute(routes(), "/review-studio?project=distillation&chapter=06-chapter.md");
    expect(await screen.findByText("ALIVE returned incomplete book data")).toBeTruthy();
  });

  it("rejects malformed chapter content instead of passing it to the renderer", async () => {
    mockFetch(({ path }) => {
      if (path === "/api/writer/books") return json(writerWorkspace());
      if (path === "/api/living-book/projects/distillation") return json(sourceStatus());
      if (path.endsWith("/chapters/06-chapter.md")) return json({ ...chapterContent(), markdown: null });
      return json({}, 404);
    });
    renderRoute(routes(), "/review-studio?project=distillation&chapter=06-chapter.md");
    expect(await screen.findByText("Could not read the chapter")).toBeTruthy();
    expect(screen.getByText(/ALIVE returned malformed chapter content/)).toBeTruthy();
    expect(screen.queryByText("The teacher transfers useful knowledge to the student.")).toBeNull();
  });

  it("preserves deep links when selecting another artifact", async () => {
    const user = userEvent.setup();
    const workspace = writerWorkspace();
    workspace.books[0].chapters.push({ ...workspace.books[0].chapters[0], chapter_id: "chapter:distillation:07-chapter", relative_path: "content/books/distillation/07-chapter.md", source_path: "C:\\books\\distillation\\content\\books\\distillation\\07-chapter.md" });
    mockFetch(({ path }) => {
      if (path === "/api/writer/books") return json(workspace);
      if (path === "/api/living-book/projects/distillation") return json(sourceStatus());
      if (path.endsWith("/chapters/06-chapter.md")) return json(chapterContent());
      if (path.endsWith("/chapters/07-chapter.md")) return json(chapterContent());
      return json({}, 404);
    });
    renderRoute(routes(), "/review-studio?project=distillation&chapter=06-chapter.md");

    await user.click(await screen.findByRole("button", { name: /07-chapter.md/ }));
    await waitFor(() => expect(screen.getByLabelText("Current location").textContent).toContain("chapter=content%2Fbooks%2Fdistillation%2F07-chapter.md"));
  });

  it("shows a registered ALIVE chapter when Writer has no report", async () => {
    mockFetch(({ path }) => {
      if (path === "/api/writer/books") return json({ available: false, detail: "Writer has not assessed this book", books: [] });
      if (path === "/api/living-book/artifacts") return json({ available: true, artifacts: [{
        project_id: "distillation", project_title: "Distillation From First Principles",
        chapter: { chapter_id: "06-chapter.md", title: "Knowledge Distillation", path: "content/books/distillation/06-chapter.md", word_count: 12, sha256: sourceHash },
      }] });
      if (path === "/api/living-book/projects/distillation") return json(sourceStatus("ready", true, "live"));
      if (path.endsWith("/chapters/06-chapter.md")) return json(chapterContent());
      return json({}, 404);
    });
    renderRoute(routes(), "/review-studio?project=distillation&chapter=content%2Fbooks%2Fdistillation%2F06-chapter.md");
    expect(await screen.findByText("The teacher transfers useful knowledge to the student.")).toBeTruthy();
    expect(await screen.findByText("No Writer report")).toBeTruthy();
    expect(screen.getByText(/no findings are asserted/i)).toBeTruthy();
  });
});
