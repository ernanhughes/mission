import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { BookMarkdown, type SourceSpan } from "../features/living-book/BookMarkdown";

const sha = "c".repeat(64);

describe("BookMarkdown source paragraph selection", () => {
  it("maps repeated rendered paragraphs to distinct exact Unicode source spans across CRLF", () => {
    const markdown = "+++\r\ntitle = \"Unicode\"\r\n+++\r\n\r\n## Repeated\r\n\r\nEcho café 🧪 **exact**.\r\n\r\nEcho café 🧪 **exact**.";
    const selected = vi.fn<(span: SourceSpan) => void>();
    render(<BookMarkdown content={markdown} projectId="distillation" sourceSha256={sha} onSourceSelect={selected} />);

    const paragraphs = screen.getAllByRole("button", { name: /Select source paragraph: Echo café/ });
    expect(paragraphs).toHaveLength(2);
    expect(paragraphs[0].getAttribute("data-source-sha256")).toBe(sha);
    const starts = paragraphs.map((element) => Number(element.getAttribute("data-source-start")));
    expect(starts[0]).not.toBe(starts[1]);

    fireEvent.click(paragraphs[1]);
    const span = selected.mock.calls[0][0];
    const codepoints = [...markdown];
    expect(span.unit).toBe("unicode_codepoint");
    expect(codepoints.slice(span.start, span.end).join("")).toBe(span.text);
    expect(span.text).toBe("Echo café 🧪 **exact**.");
  });

  it("keeps block constructs without paragraph spans unmappable and supports keyboard selection", () => {
    const markdown = "A supported paragraph.\n\n- A list item\n\n```ts\nconst x = 1;\n```";
    const selected = vi.fn<(span: SourceSpan) => void>();
    render(<BookMarkdown content={markdown} projectId="distillation" sourceSha256={sha} onSourceSelect={selected} />);

    const paragraph = screen.getByRole("button", { name: /Select source paragraph: A supported paragraph/ });
    fireEvent.keyDown(paragraph, { key: "Enter" });
    expect(selected).toHaveBeenCalledWith(expect.objectContaining({ text: "A supported paragraph.", unit: "unicode_codepoint" }));
    expect(screen.queryByRole("button", { name: /Select source paragraph: A list item/ })).toBeNull();
    expect(screen.getByText("A list item").closest("ul")?.getAttribute("data-source-mappable")).toBeNull();
  });

  it("leaves indented code, setext headings, higher headings, raw HTML and malformed tables unmappable", () => {
    const markdown = [
      "Supported prose.", "", "    indented code", "", "Setext heading", "===", "",
      "##### Unsupported heading", "", "<div>raw HTML</div>", "", "{{< note >}}", "", "| malformed table",
    ].join("\n");
    const selected = vi.fn<(span: SourceSpan) => void>();
    render(<BookMarkdown content={markdown} projectId="distillation" sourceSha256={sha} onSourceSelect={selected} />);

    const choices = screen.getAllByRole("button", { name: /Select source paragraph/ });
    expect(choices.map((choice) => choice.textContent)).toEqual(["Supported prose."]);
    expect(screen.getByText("| malformed table").getAttribute("data-source-mappable")).toBeNull();
  });

  it("does not expose a selectable source span without a valid source digest", () => {
    render(<BookMarkdown content="An exact paragraph." projectId="distillation" sourceSha256="unknown" onSourceSelect={vi.fn()} />);
    expect(screen.queryByRole("button", { name: /Select source paragraph/ })).toBeNull();
    expect(screen.getByText("An exact paragraph.").getAttribute("data-source-mappable")).toBeNull();
  });
});
