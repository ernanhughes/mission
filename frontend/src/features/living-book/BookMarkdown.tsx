import { useEffect, useRef, useState, type ReactNode } from "react";
import katex from "katex";
import "katex/dist/katex.min.css";

type Block =
  | { kind: "paragraph"; text: string; sourceSpan?: SourceSpan }
  | { kind: "heading"; level: number; text: string }
  | { kind: "list"; ordered: boolean; items: string[] }
  | { kind: "quote"; text: string }
  | { kind: "code"; language: string; text: string }
  | { kind: "table"; header: string[]; rows: string[][] }
  | { kind: "rule" }
  | { kind: "image"; src: string; alt: string }
  | { kind: "figure"; src: string; alt: string; caption: string };

export type SourceSpan = {
  unit: "unicode_codepoint";
  start: number;
  end: number;
  text: string;
};

type SourceContext = {
  original: string;
  normalizedToOriginal: number[];
};

function normalizeSource(original: string): { normalized: string; context: SourceContext } {
  let normalized = "";
  const normalizedToOriginal = [0];
  for (let index = 0; index < original.length;) {
    if (original[index] === "\r" && original[index + 1] === "\n") {
      normalized += "\n";
      index += 2;
      normalizedToOriginal.push(index);
      continue;
    }
    const point = original.codePointAt(index)!;
    const char = String.fromCodePoint(point);
    normalized += char;
    for (let unit = 1; unit <= char.length; unit += 1) normalizedToOriginal.push(index + unit);
    index += char.length;
  }
  return { normalized, context: { original, normalizedToOriginal } };
}

function makeSourceSpan(context: SourceContext, start: number, end: number): SourceSpan | undefined {
  const originalStart = context.normalizedToOriginal[start];
  const originalEnd = context.normalizedToOriginal[end];
  if (originalStart === undefined || originalEnd === undefined || originalEnd <= originalStart) return undefined;
  const text = context.original.slice(originalStart, originalEnd);
  if (!text.trim()) return undefined;
  return {
    unit: "unicode_codepoint",
    start: [...context.original.slice(0, originalStart)].length,
    end: [...context.original.slice(0, originalEnd)].length,
    text,
  };
}

function isSupportedProseBlock(lines: string[], start: number, end: number): boolean {
  const paragraph = lines.slice(start, end);
  const following = lines[end] ?? "";
  if (paragraph.some((line) => /^\s{4,}|^\t/.test(line))) return false;
  if (paragraph.some((line) => /^\s*(?:#{5,}\s|\|\s*|(?:\$\$|:{3,}|~{3,})|<\/?[A-Za-z!])/.test(line))) return false;
  if (paragraph.some((line) => /\{\{\s*[<%]|\{%/.test(line))) return false;
  if (paragraph.some((line) => /^\s*\[[^\]]+\]:/.test(line) || /^\s*\d+[)]\s+/.test(line))) return false;
  if (paragraph.length > 1 && /^\s*(?:={2,}|-{2,})\s*$/.test(paragraph.at(-1) || "")) return false;
  if (/^\s*(?:={2,}|-{2,})\s*$/.test(following)) return false;
  return true;
}

const BOOKFIG = /\{\{<\s*(?:bookfig|figure)\s+([\s\S]*?)\s*>\}\}/g;
const ATTRIBUTE = /([a-zA-Z_][\w-]*)\s*=\s*"([^"]*)"/g;
const IMAGE = /^!\[([^\]]*)\]\(([^)\s]+)\)\s*$/;

export function bookSlug(value: string): string {
  return slug(value);
}

function slug(value: string): string {
  return value
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "")
    .slice(0, 80);
}

function splitFrontMatter(value: string): { body: string; offset: number } {
  const match = /^\+\+\+\s*\n[\s\S]*?\n\+\+\+\s*\n?/.exec(value);
  return match ? { body: value.slice(match[0].length), offset: match[0].length } : { body: value, offset: 0 };
}

function shortcodes(value: string, baseOffset: number, context: SourceContext): Block[] {
  const blocks: Block[] = [];
  let cursor = 0;
  for (const match of value.matchAll(BOOKFIG)) {
    const before = value.slice(cursor, match.index ?? 0);
    if (before.trim()) blocks.push(...parseBlocks(before.split("\n"), baseOffset + cursor, context));
    const attrs: Record<string, string> = {};
    for (const attr of match[1].matchAll(ATTRIBUTE)) attrs[attr[1]] = attr[2];
    if (attrs.src) {
      blocks.push({
        kind: "figure",
        src: attrs.src,
        alt: attrs.alt ?? "",
        caption: attrs.caption ?? "",
      });
    }
    cursor = (match.index ?? 0) + match[0].length;
  }
  const rest = value.slice(cursor);
  if (rest.trim()) blocks.push(...parseBlocks(rest.split("\n"), baseOffset + cursor, context));
  return blocks;
}

function splitTableRow(line: string): string[] {
  return line
    .trim()
    .replace(/^\|/, "")
    .replace(/\|$/, "")
    .split("|")
    .map((cell) => cell.trim());
}

function parseBlocks(lines: string[], baseOffset = 0, context?: SourceContext): Block[] {
  const blocks: Block[] = [];
  const lineOffsets: number[] = [];
  let lineOffset = baseOffset;
  for (const line of lines) {
    lineOffsets.push(lineOffset);
    lineOffset += line.length + 1;
  }
  let index = 0;
  while (index < lines.length) {
    const line = lines[index];
    if (!line.trim()) {
      index += 1;
      continue;
    }
    const image = IMAGE.exec(line.trim());
    if (image) {
      blocks.push({ kind: "image", alt: image[1], src: image[2] });
      index += 1;
      continue;
    }
    if (line.trim().startsWith("```")) {
      const language = line.trim().replace(/^```/, "").trim().toLowerCase();
      const body: string[] = [];
      index += 1;
      while (index < lines.length && !lines[index].trim().startsWith("```")) {
        body.push(lines[index]);
        index += 1;
      }
      index += 1;
      blocks.push({ kind: "code", language, text: body.join("\n") });
      continue;
    }
    const heading = /^(#{1,4})\s+(.*)$/.exec(line);
    if (heading) {
      blocks.push({
        kind: "heading",
        level: heading[1].length,
        text: heading[2].trim(),
      });
      index += 1;
      continue;
    }
    if (/^---+$/.test(line.trim())) {
      blocks.push({ kind: "rule" });
      index += 1;
      continue;
    }
    if (line.trim().startsWith(">")) {
      const body: string[] = [];
      while (index < lines.length && lines[index].trim().startsWith(">")) {
        body.push(lines[index].replace(/^\s*>\s?/, ""));
        index += 1;
      }
      blocks.push({ kind: "quote", text: body.join(" ").trim() });
      continue;
    }
    const unordered = /^\s*[-*]\s+/.test(line);
    const ordered = /^\s*\d+\.\s+/.test(line);
    if (unordered || ordered) {
      const items: string[] = [];
      const pattern = ordered ? /^\s*\d+\.\s+/ : /^\s*[-*]\s+/;
      while (index < lines.length && pattern.test(lines[index])) {
        items.push(lines[index].replace(pattern, "").trim());
        index += 1;
      }
      blocks.push({ kind: "list", ordered, items });
      continue;
    }
    if (
      line.trim().startsWith("|") &&
      index + 1 < lines.length &&
      /^\s*\|?[\s:|-]+\|?\s*$/.test(lines[index + 1])
    ) {
      const header = splitTableRow(line);
      index += 2;
      const rows: string[][] = [];
      while (index < lines.length && lines[index].trim().startsWith("|")) {
        rows.push(splitTableRow(lines[index]));
        index += 1;
      }
      blocks.push({ kind: "table", header, rows });
      continue;
    }
    if (line.trim().startsWith("|")) {
      blocks.push({ kind: "paragraph", text: line.trim() });
      index += 1;
      continue;
    }
    const paragraph: string[] = [];
    const paragraphStartLine = index;
    while (index < lines.length && lines[index].trim()) {
      const next = lines[index];
      if (
        /^(#{1,4})\s+/.test(next) ||
        next.trim().startsWith("```") ||
        next.trim().startsWith(">") ||
        /^\s*[-*]\s+/.test(next) ||
        /^\s*\d+\.\s+/.test(next) ||
        next.trim().startsWith("|") ||
        /^---+$/.test(next.trim()) ||
        IMAGE.test(next.trim())
      ) {
        break;
      }
      paragraph.push(next.trim());
      index += 1;
    }
    if (paragraph.length) {
      const firstLine = lines[paragraphStartLine];
      const lastLineIndex = index - 1;
      const lastLine = lines[lastLineIndex];
      const leading = firstLine.length - firstLine.trimStart().length;
      const trailing = lastLine.length - lastLine.trimEnd().length;
      const start = lineOffsets[paragraphStartLine] + leading;
      const end = lineOffsets[lastLineIndex] + lastLine.length - trailing;
      const sourceSpan = context && isSupportedProseBlock(lines, paragraphStartLine, index)
        ? makeSourceSpan(context, start, end)
        : undefined;
      blocks.push({ kind: "paragraph", text: paragraph.join(" "), sourceSpan });
    }
  }
  return blocks;
}

function mathNode(value: string, key: string, display = false): ReactNode {
  try {
    return (
      <span
        key={key}
        className={display ? "book-math book-math-display" : "book-math"}
        dangerouslySetInnerHTML={{
          __html: katex.renderToString(value, {
            throwOnError: false,
            displayMode: display,
            output: "html",
          }),
        }}
      />
    );
  } catch {
    return <code key={key}>{value}</code>;
  }
}

function inline(value: string, keyPrefix: string): ReactNode[] {
  const pattern =
    /(\\\([\s\S]+?\\\)|\\\[[\s\S]+?\\\]|\*\*[^*]+\*\*|\*[^*\n]+\*|`[^`]+`|\[[^\]]+\]\((?:https?:\/\/|#)[^)\s]+\))/g;
  return value
    .split(pattern)
    .filter(Boolean)
    .map((part, index) => {
      const key = `${keyPrefix}-${index}`;
      if (part.startsWith("\\(") && part.endsWith("\\)")) {
        return mathNode(part.slice(2, -2), key);
      }
      if (part.startsWith("\\[") && part.endsWith("\\]")) {
        return mathNode(part.slice(2, -2), key, true);
      }
      if (part.startsWith("**") && part.endsWith("**") && part.length > 4) {
        return <strong key={key}>{inline(part.slice(2, -2), key)}</strong>;
      }
      if (part.startsWith("`") && part.endsWith("`") && part.length > 2) {
        return <code key={key}>{part.slice(1, -1)}</code>;
      }
      if (part.startsWith("*") && part.endsWith("*") && part.length > 2) {
        return <em key={key}>{inline(part.slice(1, -1), key)}</em>;
      }
      const link = /^\[([^\]]+)\]\(((?:https?:\/\/|#)[^)\s]+)\)$/.exec(part);
      if (link) {
        return (
          <a key={key} href={link[2]} target="_blank" rel="noreferrer">
            {link[1]}
          </a>
        );
      }
      return <span key={key}>{part}</span>;
    });
}

function assetUrl(projectId: string, src: string): string {
  const relative = src.replace(/^\.?\//, "").replace(/\\/g, "/");
  return `/api/living-book/projects/${encodeURIComponent(projectId)}/assets?path=${encodeURIComponent(relative)}`;
}

function MermaidBlock({ code }: { code: string }) {
  const ref = useRef<HTMLDivElement | null>(null);
  const [error, setError] = useState(false);
  useEffect(() => {
    let live = true;
    const id = `book-mermaid-${Math.random().toString(36).slice(2)}`;
    void import("mermaid")
      .then(async ({ default: mermaid }) => {
        mermaid.initialize({
          startOnLoad: false,
          securityLevel: "strict",
          theme: document.documentElement.dataset.theme === "light" ? "neutral" : "dark",
          fontFamily: "inherit",
        });
        const { svg } = await mermaid.render(id, code);
        if (live && ref.current) ref.current.innerHTML = svg;
      })
      .catch(() => {
        if (live) setError(true);
      });
    return () => {
      live = false;
    };
  }, [code]);
  if (error) {
    return (
      <pre className="markdown-code">
        <code>{code}</code>
      </pre>
    );
  }
  return <div className="book-mermaid" ref={ref} aria-label="Diagram" />;
}

export function BookMarkdown({
  content,
  projectId,
  sourceSha256,
  onSourceSelect,
}: {
  content: string;
  projectId: string;
  sourceSha256?: string;
  onSourceSelect?: (selection: SourceSpan) => void;
}) {
  const { normalized, context } = normalizeSource(content);
  const { body, offset } = splitFrontMatter(normalized);
  const blocks = shortcodes(body, offset, context);
  return (
    <div className="book-prose">
      {blocks.map((block, index) => {
        const key = `book-block-${index}`;
        if (block.kind === "heading") {
          const Tag = (`h${Math.min(block.level, 4)}` as "h1" | "h2" | "h3" | "h4");
          return (
            <Tag key={key} id={slug(block.text)}>
              {inline(block.text, key)}
            </Tag>
          );
        }
        if (block.kind === "paragraph") {
          const span = block.sourceSpan;
          const mapped = Boolean(onSourceSelect && span && sourceSha256 && /^[a-f0-9]{64}$/i.test(sourceSha256));
          return (
            <p
              key={key}
              className={mapped ? "book-source-paragraph" : undefined}
              data-source-mappable={mapped ? "true" : undefined}
              data-source-start={mapped ? span!.start : undefined}
              data-source-end={mapped ? span!.end : undefined}
              data-source-sha256={mapped ? sourceSha256 : undefined}
              role={mapped ? "button" : undefined}
              tabIndex={mapped ? 0 : undefined}
              aria-label={mapped ? `Select source paragraph: ${block.text.slice(0, 100)}` : undefined}
              onClick={mapped ? () => onSourceSelect!(span!) : undefined}
              onKeyDown={mapped ? (event) => {
                if (event.key === "Enter" || event.key === " ") {
                  event.preventDefault();
                  onSourceSelect!(span!);
                }
              } : undefined}
            >{inline(block.text, key)}</p>
          );
        }
        if (block.kind === "quote") {
          return <blockquote key={key}>{inline(block.text, key)}</blockquote>;
        }
        if (block.kind === "code") {
          if (block.language === "mermaid") return <MermaidBlock key={key} code={block.text} />;
          return (
            <pre key={key} className="markdown-code">
              <code>{block.text}</code>
            </pre>
          );
        }
        if (block.kind === "rule") return <hr key={key} />;
        if (block.kind === "image") {
          return (
            <figure key={key} className="book-figure">
              <img src={assetUrl(projectId, block.src)} alt={block.alt} loading="lazy" />
              {block.alt ? <figcaption>{block.alt}</figcaption> : null}
            </figure>
          );
        }
        if (block.kind === "figure") {
          return (
            <figure key={key} className="book-figure">
              <img src={assetUrl(projectId, block.src)} alt={block.alt} loading="lazy" />
              {block.caption ? <figcaption>{inline(block.caption, key)}</figcaption> : null}
            </figure>
          );
        }
        if (block.kind === "table") {
          return (
            <div className="markdown-table-wrap" key={key}>
              <table className="markdown-table">
                <thead>
                  <tr>
                    {block.header.map((cell, cellIndex) => (
                      <th key={`${key}-h-${cellIndex}`}>{inline(cell, `${key}-h-${cellIndex}`)}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {block.rows.map((row, rowIndex) => (
                    <tr key={`${key}-r-${rowIndex}`}>
                      {block.header.map((_cell, cellIndex) => (
                        <td key={`${key}-c-${rowIndex}-${cellIndex}`}>
                          {inline(row[cellIndex] || "", `${key}-c-${rowIndex}-${cellIndex}`)}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          );
        }
        const Tag = block.ordered ? "ol" : "ul";
        return (
          <Tag key={key}>
            {block.items.map((item, itemIndex) => (
              <li key={`${key}-${itemIndex}`}>{inline(item, `${key}-${itemIndex}`)}</li>
            ))}
          </Tag>
        );
      })}
    </div>
  );
}
