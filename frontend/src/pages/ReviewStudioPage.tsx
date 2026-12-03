import { useEffect, useMemo, useState } from "react";
import { ArrowLeft, BookOpen, FileSearch, RefreshCw } from "lucide-react";
import { Link, useSearchParams } from "react-router-dom";
import { api, errorMessage } from "../api/client";
import { useApi } from "../api/useApi";
import {
  EmptyState,
  InlineError,
  LoadingBlock,
  PageHeader,
  Section,
  SimpleStatusBadge,
  Tag,
} from "../components/ui";
import { BookMarkdown, type SourceSpan } from "../features/living-book/BookMarkdown";
import { buildEditorialExport } from "../features/review-studio/editorialExport";
import { EditorialWorkbench, type ProposalEvidence } from "../features/review-studio/EditorialWorkbench";
import type { LivingBookChapterContent, LivingBookStatus } from "../types/living-book";
import type { WriterBook, WriterChapter, WriterFinding, WriterWorkspace } from "../types/api";

type ArtifactRef = {
  projectId: string;
  projectTitle: string;
  book: WriterBook;
  chapter: WriterChapter;
  sourceChapterPath: string;
  writerEvidence: boolean;
};

type AliveArtifactWorkspace = { available: boolean; artifacts: Array<{ project_id: string; project_title: string; chapter: { chapter_id: string; title: string; path: string; word_count?: number; sha256?: string } }> };

function normalizedPath(value: string): string {
  return value.replaceAll("\\", "/").replace(/^\.\//, "").replace(/\/+$/, "").toLowerCase();
}

function sourceChapterPath(chapter: WriterChapter): string {
  return normalizedPath(chapter.relative_path || chapter.source_path || chapter.chapter_id);
}

function chapterLabel(path: string): string {
  return path.split("/").filter(Boolean).at(-1) || path;
}

async function stableIdempotencyKey(value: unknown): Promise<string> {
  const digest = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(JSON.stringify(value)));
  return Array.from(new Uint8Array(digest), (byte) => byte.toString(16).padStart(2, "0")).join("");
}

function flattenArtifacts(value: unknown): { items: ArtifactRef[]; malformed: boolean } {
  if (!Array.isArray(value)) return { items: [], malformed: true };
  const items: ArtifactRef[] = [];
  let malformed = false;
  for (const candidate of value) {
    if (!candidate || typeof candidate !== "object" || typeof candidate.project_id !== "string" ||
        typeof candidate.title !== "string" || !Array.isArray(candidate.chapters)) {
      malformed = true;
      continue;
    }
    const book = candidate as WriterBook;
    for (const chapterValue of candidate.chapters) {
      if (!chapterValue || typeof chapterValue !== "object" ||
          typeof chapterValue.chapter_id !== "string" || typeof chapterValue.relative_path !== "string") {
        malformed = true;
        continue;
      }
      const chapter = chapterValue as WriterChapter;
      items.push({ projectId: book.project_id, projectTitle: book.title, book, chapter, sourceChapterPath: sourceChapterPath(chapter), writerEvidence: true });
    }
  }
  return { items, malformed };
}

function findingCount(chapter: WriterChapter): number {
  return chapter.findings?.length ?? chapter.finding_count ?? 0;
}

export function ReviewStudioPage() {
  const writer = useApi<WriterWorkspace>("/api/writer/books");
  const aliveArtifacts = useApi<AliveArtifactWorkspace>("/api/living-book/artifacts");
  const [params, setParams] = useSearchParams();
  const proposalConversationId = params.get("proposal_conversation_id") || "";
  const proposalId = params.get("proposal_id") || "";
  const [linkedProposal, setLinkedProposal] = useState<Record<string, any> | null>(null);
  const [linkedProposalError, setLinkedProposalError] = useState<string | null>(null);
  const [linkedProposalLoading, setLinkedProposalLoading] = useState(false);
  useEffect(() => {
    if (!proposalConversationId || !proposalId) { setLinkedProposal(null); setLinkedProposalError(null); return; }
    let active = true;
    setLinkedProposalLoading(true);
    setLinkedProposalError(null);
    api.get<Record<string, any>>(`/api/editorial-ai/proposals/${encodeURIComponent(proposalConversationId)}/${encodeURIComponent(proposalId)}`)
      .then((value) => { if (active) setLinkedProposal(value); })
      .catch((error) => { if (active) setLinkedProposalError(errorMessage(error)); })
      .finally(() => { if (active) setLinkedProposalLoading(false); });
    return () => { active = false; };
  }, [proposalConversationId, proposalId]);
  const writerArtifactResult = useMemo(() => flattenArtifacts(writer.data?.books), [writer.data?.books]);
  const artifactResult = useMemo(() => {
    const items = [...writerArtifactResult.items];
    for (const record of aliveArtifacts.data?.artifacts ?? []) {
      const path = normalizedPath(record.chapter.path);
      if (items.some((item) => item.projectId === record.project_id && item.sourceChapterPath === path)) continue;
      const chapter = { chapter_id: record.chapter.chapter_id, title: record.chapter.title, relative_path: record.chapter.path,
        source_path: record.chapter.path, source_fingerprint: "", order: items.length, word_count: record.chapter.word_count ?? 0,
        paragraph_count: 0, sentence_count: 0, status: "NOT_RUN", current: true, status_band: "not_run", highest_risk: null,
        dimensions: [], finding_codes: [], finding_count: 0, findings: [] } as WriterChapter;
      const book = { project_id: record.project_id, title: record.project_title, report_id: null, source_revision: null } as WriterBook;
      items.push({ projectId: record.project_id, projectTitle: record.project_title, book, chapter, sourceChapterPath: path, writerEvidence: false });
    }
    return { items, malformed: writerArtifactResult.malformed };
  }, [writerArtifactResult, aliveArtifacts.data?.artifacts]);
  const artifacts = artifactResult.items;
  const malformedWorkspace = Boolean(writer.data) &&
    (typeof writer.data?.available !== "boolean" || !Array.isArray(writer.data?.books));
  const wantedProject = params.get("project") ?? "";
  const wantedChapter = params.get("chapter") ?? "";
  const wantedPath = wantedChapter ? normalizedPath(wantedChapter) : "";
  const legacyMatches = artifacts.filter((item) => item.projectId === wantedProject && chapterLabel(item.sourceChapterPath) === wantedChapter);
  const requestedArtifact = artifacts.find((item) => item.projectId === wantedProject &&
    (item.chapter.chapter_id === wantedChapter || item.sourceChapterPath === wantedPath || legacyMatches.length === 1 && item === legacyMatches[0]))
    ?? null;
  const selected = requestedArtifact ?? (aliveArtifacts.loading && wantedProject ? null : (
    artifacts.find((item) => item.projectId === wantedProject && findingCount(item.chapter) > 0)
      ?? artifacts.find((item) => findingCount(item.chapter) > 0)
      ?? artifacts[0]
      ?? null
  ));

  useEffect(() => {
    if (!selected) return;
    if (selected.projectId === wantedProject && selected.sourceChapterPath === wantedPath) return;
    setParams({ project: selected.projectId, chapter: selected.sourceChapterPath }, { replace: true });
  }, [selected?.projectId, selected?.sourceChapterPath, wantedProject, wantedPath, setParams]);

  const status = useApi<LivingBookStatus>(
    selected ? `/api/living-book/projects/${encodeURIComponent(selected.projectId)}` : null,
  );
  const chapterInventory = Array.isArray(status.data?.book?.chapters) ? status.data.book.chapters : null;
  const sourceMatches = chapterInventory?.filter(
    (chapter) => typeof chapter.path === "string" && normalizedPath(chapter.path) === selected?.sourceChapterPath,
  ) ?? [];
  const availableChapter = sourceMatches.length === 1 ? sourceMatches[0] : null;
  const availableChapterId = availableChapter?.chapter_id || "";
  const aliveSource = status.data?.book?.source ?? {};
  const aliveSourceMode = typeof aliveSource.mode === "string" ? aliveSource.mode : "unknown";
  const aliveCaptureRef = typeof aliveSource.capture_ref === "string" ? aliveSource.capture_ref : "Not supplied";
  const aliveCapturedAt = typeof aliveSource.captured_at === "string" ? aliveSource.captured_at : "";
  const [content, setContent] = useState<LivingBookChapterContent | null>(null);
  const [contentError, setContentError] = useState<string | null>(null);
  const [loadingContent, setLoadingContent] = useState(false);
  const [selection, setSelection] = useState<SourceSpan | null>(null);
  const [selectedTextSha256, setSelectedTextSha256] = useState<string | null>(null);
  const [instruction, setInstruction] = useState("");
  const [manualRevision, setManualRevision] = useState("");
  const [savedSession, setSavedSession] = useState(false);
  const [sourceAction, setSourceAction] = useState(false);
  const [sourceActionError, setSourceActionError] = useState<string | null>(null);

  useEffect(() => {
    setContent(null);
    setContentError(null);
    setSelection(null);
    setInstruction("");
    setManualRevision("");
    setSavedSession(false);
    if (!selected || !availableChapterId || status.data?.state !== "ready") return;
    let active = true;
    setLoadingContent(true);
    api.get<LivingBookChapterContent>(
      `/api/living-book/projects/${encodeURIComponent(selected.projectId)}/chapters/${encodeURIComponent(availableChapterId)}`,
    ).then(async (value) => {
      const record = value as unknown as Record<string, unknown>;
      if (!record || typeof record !== "object" || record.chapter_id !== availableChapterId ||
          typeof record.markdown !== "string" || typeof record.sha256 !== "string" || !/^[a-f0-9]{64}$/i.test(record.sha256) ||
          typeof record.markdown_sha256 !== "string" || !/^[a-f0-9]{64}$/i.test(record.markdown_sha256) ||
          typeof record.word_count !== "number") {
        throw new Error("ALIVE returned malformed chapter content. The response needs a matching chapter ID, Markdown, SHA-256, and word count.");
      }
      const digest = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(record.markdown));
      const computedSha256 = [...new Uint8Array(digest)].map((byte) => byte.toString(16).padStart(2, "0")).join("");
      if (computedSha256 !== record.markdown_sha256.toLowerCase()) throw new Error("Mission returned a Markdown-body digest that does not match its content.");
      if (active) setContent(value);
    }).catch((error) => {
      if (active) setContentError(errorMessage(error));
    }).finally(() => {
      if (active) setLoadingContent(false);
    });
    return () => { active = false; };
  }, [selected?.projectId, selected?.sourceChapterPath, availableChapterId, status.data?.state, aliveCaptureRef, aliveSourceMode]);

  const findings = selected?.chapter.findings ?? [];
  const sourceRevision = aliveCaptureRef !== "Not supplied" ? aliveCaptureRef : content?.sha256 || "Unknown ALIVE revision";
  const association = !content
    ? "unresolved"
    : selected?.chapter.source_fingerprint && selected.chapter.source_fingerprint === content.sha256
      ? "matched"
      : "stale";
  const sessionKey = selection && content
    ? `mission-review:${selected?.projectId}:${availableChapterId}:${aliveCaptureRef}:${aliveSourceMode}:${content.sha256}:${selection.start}:${selection.end}`
    : null;

  useEffect(() => {
    let active = true;
    setSelectedTextSha256(null);
    if (selection && globalThis.crypto?.subtle) {
      void globalThis.crypto.subtle.digest("SHA-256", new TextEncoder().encode(selection.text))
        .then((digest) => {
          if (active) setSelectedTextSha256([...new Uint8Array(digest)].map((byte) => byte.toString(16).padStart(2, "0")).join(""));
        })
        .catch(() => { if (active) setSelectedTextSha256("unavailable"); });
    } else if (selection) {
      setSelectedTextSha256("unavailable");
    }
    return () => { active = false; };
  }, [selection?.text]);

  useEffect(() => {
    if (!sessionKey || !selection) return;
    try {
      const saved = sessionStorage.getItem(sessionKey);
      if (saved) {
        const parsed = JSON.parse(saved) as { instruction?: unknown; revision?: unknown };
        setInstruction(typeof parsed.instruction === "string" ? parsed.instruction : "");
        setManualRevision(typeof parsed.revision === "string" ? parsed.revision : selection.text);
        setSavedSession(true);
      } else {
        setInstruction("");
        setManualRevision(selection.text);
        setSavedSession(false);
      }
    } catch {
      setInstruction("");
      setManualRevision(selection.text);
      setSavedSession(false);
    }
  }, [sessionKey, selection?.text]);

  function saveEditorialSession(editorialState: Record<string, unknown> = {}) {
    if (!sessionKey) return;
    try {
      sessionStorage.setItem(sessionKey, JSON.stringify({ instruction, revision: manualRevision, selectedTextSha256, ...editorialState }));
      setSavedSession(true);
    } catch {
      setSavedSession(false);
      window.alert("This browser could not save the session. Copy or export the revision before leaving this passage.");
    }
  }

  function exportExactText(provenance: Record<string, string | number | boolean | null> = {}) {
    if (!selection || !manualRevision.trim()) return;
    const body = buildEditorialExport(selection.text, manualRevision, provenance);
    const url = URL.createObjectURL(new Blob([body], { type: "text/markdown;charset=utf-8" }));
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = `${chapterLabel(selected?.sourceChapterPath || "passage")}-editorial-suggestion.md`;
    anchor.click();
    window.setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  function chooseArtifact(item: ArtifactRef) {
    setParams({ project: item.projectId, chapter: item.sourceChapterPath });
  }

  async function switchSourceMode(mode: "live" | "pinned") {
    if (!selected || sourceAction) return;
    setSourceAction(true);
    setSourceActionError(null);
    try {
      await api.post(`/api/living-book/projects/${encodeURIComponent(selected.projectId)}/source-mode`, {
        mode,
        ...(mode === "pinned" && aliveCaptureRef !== "Not supplied" ? { capture_ref: aliveCaptureRef } : {}),
      });
      status.reload();
    } catch (error) {
      setSourceActionError(errorMessage(error));
    } finally {
      setSourceAction(false);
    }
  }

  async function refreshCurrentSource() {
    if (!selected || sourceAction) return;
    setSourceAction(true);
    setSourceActionError(null);
    try {
      await api.post(`/api/living-book/projects/${encodeURIComponent(selected.projectId)}/refresh`);
      status.reload();
    } catch (error) {
      setSourceActionError(errorMessage(error));
    } finally {
      setSourceAction(false);
    }
  }

  async function retainProposal(evidence: ProposalEvidence): Promise<{ conversationId: string; proposalId: string }> {
    const idempotencyKey = await stableIdempotencyKey([
      evidence.binding.project_id, evidence.binding.chapter_id, evidence.binding.source_sha256,
      evidence.binding.start, evidence.binding.end, evidence.binding.selected_sha256,
      evidence.generation_worker_request_id, evidence.generation_candidate_sha256,
      evidence.critique_worker_request_id, evidence.critique_candidate_sha256, evidence.replacement,
    ]);
    const result = await api.post<{ workbench?: { conversation_id?: string; proposal?: { id?: string } } }>("/api/editorial-ai/proposals", {
      ...evidence.binding,
      instruction: evidence.instruction,
      replacement: evidence.replacement,
      generation_worker_request_id: evidence.generation_worker_request_id,
      generation_candidate_sha256: evidence.generation_candidate_sha256,
      critique_worker_request_id: evidence.critique_worker_request_id,
      critique_candidate_sha256: evidence.critique_candidate_sha256,
      idempotency_key: idempotencyKey,
    });
    const proposalId = result.workbench?.proposal?.id;
    const conversationId = result.workbench?.conversation_id;
    if (!proposalId || !conversationId) throw new Error("Workbench did not return a durable proposal and conversation identity.");
    return { conversationId, proposalId };
  }

  return (
    <div className="page review-studio-page">
      <PageHeader
        eyebrow="Mission Control / Review Studio"
        title="Review Studio"
        description="Open a real Writer chapter in the existing ALIVE renderer, refine a selected passage, and export a suggestion. The source remains read only."
        actions={<Link className="button button-secondary" to="/inbox"><ArrowLeft size={15} /> Inbox</Link>}
      />

      {proposalConversationId && proposalId ? <section className="review-linked-proposal" aria-label="Authoritative pending Workbench proposal">
        <h2>Workbench proposal {proposalId}</h2>
        {linkedProposalLoading ? <LoadingBlock label="Reading the authoritative Workbench proposal…" /> : null}
        {linkedProposalError ? <InlineError message={linkedProposalError} /> : null}
        {linkedProposal?.proposal ? (() => {
          const proposal = linkedProposal.proposal as Record<string, any>;
          const provenance = (proposal.provenance || {}) as Record<string, any>;
          const source = (provenance.source || {}) as Record<string, any>;
          const generation = (provenance.generation || {}) as Record<string, any>;
          const critique = (provenance.critique || {}) as Record<string, any>;
          return <div>
            <Tag>{String(linkedProposal.status || proposal.status || "unknown")}</Tag>
            <p>This panel reads the proposal directly from Workbench. It does not record approval or apply the change.</p>
            <p><strong>Project / chapter:</strong> {String(provenance.project_id || "unknown")} / {chapterLabel(String(proposal.path || ""))}</p>
            <p><strong>Source:</strong> capture {String(source.alive_capture_ref || "unknown")} · SHA-256 {String(source.alive_source_sha256 || "unknown")}</p>
            <p><strong>Worker:</strong> generation {String(generation.worker_request_id || "unknown")} ({String(generation.model || "unknown")}); critique {String(critique.worker_request_id || "unknown")} ({String(critique.model || "unknown")})</p>
            <div className="review-candidate-compare"><div><strong>Original</strong><pre>{String(proposal.original || "")}</pre></div><div><strong>Pending replacement</strong><pre>{String(proposal.replacement || "")}</pre></div></div>
          </div>;
        })() : null}
      </section> : null}

      {writer.loading ? <LoadingBlock label="Loading Writer artifacts…" /> : null}
      {writer.error ? <InlineError message={errorMessage(writer.error)} /> : null}
      {!writer.loading && !writer.error && !writer.data?.available && !artifacts.length ? (
        <EmptyState title="Writer artifacts unavailable" description={writer.data?.detail || "Refresh the existing Writer integration, then return here."} icon={<FileSearch size={20} />} />
      ) : null}
      {!writer.loading && !artifacts.length && !aliveArtifacts.loading ? (
        <EmptyState title={artifactResult.malformed ? "Writer returned incomplete artifact data" : "No chapter artifacts available"} description={artifactResult.malformed ? "Some Writer records are malformed and were skipped. Refresh the existing integration before relying on this review list." : "Writer has not supplied chapter records for this workspace. No sample artifacts are shown."} icon={<BookOpen size={20} />} />
      ) : null}
      {artifacts.length > 0 && artifactResult.malformed ? <InlineError message="Some malformed Writer records were skipped; this artifact list may be incomplete." /> : null}
      {malformedWorkspace ? <EmptyState title="Writer response could not be used" description="The existing Writer integration returned an invalid workspace shape. No sample artifacts are shown." icon={<FileSearch size={20} />} /> : null}

      {artifacts.length ? (
        <div className="review-studio-grid">
          <aside className="review-studio-rail" aria-label="Artifacts">
            <Section title="Artifacts" description={`${artifacts.length} registered chapter records`}>
              <div className="review-artifact-list">
                {artifacts.map((item) => {
                  const active = selected?.projectId === item.projectId && selected.chapter.chapter_id === item.chapter.chapter_id;
                  return (
                    <button key={`${item.projectId}:${item.chapter.chapter_id}`} className={`review-artifact-item${active ? " is-active" : ""}`} onClick={() => chooseArtifact(item)}>
                      <span className="review-artifact-item-top"><strong>{item.projectTitle}</strong><Tag>{findingCount(item.chapter)} findings</Tag></span>
                      <span>{item.chapter.title || chapterLabel(item.sourceChapterPath)}</span>
                      <small>{item.sourceChapterPath} · {item.chapter.status}</small>
                    </button>
                  );
                })}
              </div>
            </Section>
          </aside>

          {selected ? (
            <main className="review-studio-main">
              <section className="review-artifact-header">
                <div>
                  <span className="eyebrow">{selected.projectTitle} · {chapterLabel(selected.sourceChapterPath)}</span>
                  <h2>{content?.title || selected.chapter.title || chapterLabel(selected.sourceChapterPath)}</h2>
                </div>
                <div className="review-header-actions">
                  <Link className="button button-secondary button-small" to={`/projects/${encodeURIComponent(selected.projectId)}/read`}><BookOpen size={14} /> Living book</Link>
                  {selected.writerEvidence ? <Link className="button button-secondary button-small" to={`/writer?project=${encodeURIComponent(selected.projectId)}&chapter=${encodeURIComponent(selected.chapter.chapter_id)}`}><FileSearch size={14} /> Writer</Link> : null}
                </div>
              </section>

              <section className="review-source-strip" aria-label="Source identity">
                <div><small>Writer report</small><code>{selected.book.report_id || "No report ID"}</code></div>
                <div><small>Writer source revision</small><code>{selected.book.source_revision || "No Git revision"}</code></div>
                <div><small>Writer fingerprint</small><code>{selected.chapter.source_fingerprint || "Not supplied"}</code></div>
                <div><small>ALIVE source mode</small><code>{aliveSourceMode}{aliveSource.status ? ` · ${String(aliveSource.status)}` : ""}</code></div>
                <div><small>ALIVE capture</small><code>{aliveCaptureRef}{aliveCapturedAt ? ` · ${aliveCapturedAt}` : ""}</code></div>
                <div><small>ALIVE source SHA-256</small><code>{content?.sha256 || "Not available"}</code></div>
                <div><small>Finding association</small><SimpleStatusBadge state={association === "matched" ? "CURRENT" : association === "stale" ? "STALE" : "UNRESOLVED"} label={association === "matched" ? aliveSourceMode === "pinned" ? "Matched to pinned ALIVE capture" : "Matched" : association === "stale" ? "Unmatched revisions" : "Unresolved"} /></div>
              </section>

              <div className="review-header-actions" aria-label="Source controls">
                <button className="button button-secondary button-small" disabled={sourceAction || status.loading} onClick={() => void refreshCurrentSource()}><RefreshCw size={14} /> Refresh source</button>
                {aliveSourceMode === "live" ? <button className="button button-secondary button-small" disabled={sourceAction || status.loading || aliveCaptureRef === "Not supplied"} onClick={() => void switchSourceMode("pinned")}>Review this capture</button> : <button className="button button-primary button-small" disabled={sourceAction || status.loading} onClick={() => void switchSourceMode("live")}>Use current manuscript</button>}
                {sourceActionError ? <InlineError message={sourceActionError} /> : null}
              </div>

              <div className="review-readonly-notice">Review Studio retains proposals in Workbench. Writer validates the exact change, then a separate explicit approval enables Workbench's journalled apply and undo actions.</div>

              <div className="review-studio-columns">
                <section className="review-artifact-viewer" aria-label="Artifact viewer">
                  <div className="review-panel-heading"><div><span className="eyebrow">Artifact viewer</span><strong>{selected.chapter.title || chapterLabel(selected.sourceChapterPath)}</strong></div><Tag>{content ? `${content.word_count.toLocaleString()} words` : "Read only"}</Tag></div>
                  {status.loading ? <LoadingBlock label="Checking ALIVE source…" /> : null}
                  {status.error ? <EmptyState title="Source status unavailable" description={errorMessage(status.error)} icon={<BookOpen size={18} />} /> : null}
                  {status.data && status.data.state !== "ready" ? <EmptyState title="Book source unavailable" description={status.data.detail || `ALIVE source status: ${status.data.state}`} icon={<BookOpen size={18} />} /> : null}
                  {status.data?.state === "ready" && !chapterInventory ? <EmptyState title="ALIVE returned incomplete book data" description="The source response did not include a valid book and chapter inventory." icon={<BookOpen size={18} />} /> : null}
                  {status.data?.state === "ready" && chapterInventory && sourceMatches.length > 1 ? <EmptyState title="Chapter identity is ambiguous" description="More than one ALIVE chapter matched the Writer artifact identifier. The source was not opened." icon={<BookOpen size={18} />} /> : null}
                  {status.data?.state === "ready" && chapterInventory && sourceMatches.length === 0 ? <EmptyState title="Chapter is not in this source" description="The Writer chapter identifier did not exactly match a chapter exposed by the approved ALIVE book." icon={<BookOpen size={18} />} /> : null}
                  {loadingContent ? <LoadingBlock label="Reading chapter from ALIVE…" /> : null}
                  {contentError ? <EmptyState title="Could not read the chapter" description={contentError} icon={<BookOpen size={18} />} /> : null}
                  {content ? (
                    <div className="review-book-scroll">
                      <BookMarkdown
                        content={content.markdown}
                        projectId={selected.projectId}
                        sourceSha256={content.sha256}
                        onSourceSelect={setSelection}
                      />
                    </div>
                  ) : null}
                  {selection ? (
                    <div className="review-selection" aria-live="polite">
                      <small>Selected passage · ALIVE Markdown body representation</small>
                      <p>Source: {content?.path || selected.sourceChapterPath}</p>
                      <p>Body-relative span: Unicode code points {selection.start}–{selection.end} · {selection.end - selection.start} code points</p>
                      <p>Complete raw source file SHA-256: {content?.sha256}</p>
                      <p>Selected text SHA-256: {selectedTextSha256 || "Calculating…"}</p>
                      <p>ALIVE capture: {aliveCaptureRef} · {sourceRevision}</p>
                      <pre>{selection.text}</pre>
                      <EditorialWorkbench
                        key={sessionKey || "unbound-selection"}
                        binding={{ project_id: selected.projectId, chapter_id: availableChapterId,
                          capture_ref: aliveCaptureRef, source_mode: aliveSourceMode, source_sha256: content?.sha256 || "",
                          start: selection.start, end: selection.end, selected_text: selection.text,
                          selected_sha256: selectedTextSha256 || "" }}
                        instruction={instruction} setInstruction={(value) => { setInstruction(value); setSavedSession(false); }}
                        manualRevision={manualRevision} setManualRevision={(value) => { setManualRevision(value); setSavedSession(false); }}
                        savedSession={savedSession} saveEditorialSession={saveEditorialSession} exportExactText={exportExactText}
                        sessionKey={sessionKey} retainProposal={retainProposal} onSourceChanged={() => { status.reload(); refreshCurrentSource(); }}
                      />
                    </div>
                  ) : null}
                </section>

                <aside className="review-evidence-panel" aria-label="Findings and evidence">
                  <div className="review-panel-heading"><div><span className="eyebrow">Review</span><strong>Findings &amp; evidence</strong></div><Tag>{findings.length}</Tag></div>
                  <p className="muted small">Writer report {selected.book.report_id || "without a report ID"} · chapter association {association}.</p>
                  {association === "stale" ? <div className="review-warning">Writer's chapter fingerprint does not match the currently read ALIVE source. Findings are shown as report evidence only and are not anchored to this revision.</div> : null}
                  {association === "unresolved" ? <div className="review-warning">The live source revision could not be established. Writer findings are not presented as matching this artifact.</div> : null}
                  {association === "matched" && aliveSourceMode === "pinned" ? <div className="review-warning">Writer findings match this immutable ALIVE capture. This does not establish a match to the current book files; the capture reference and Writer source revision identify the historical versions shown here.</div> : null}
                  {findings.length ? findings.map((finding) => <FindingCard key={`${finding.finding_id || finding.code}:${finding.locator?.line_start ?? ""}`} finding={finding} matched={association === "matched"} />) : <EmptyState title={selected.writerEvidence ? "No findings in this report" : "No Writer report"} description={selected.writerEvidence ? "This chapter has no findings recorded in the selected Writer report." : "No Writer assessment has been run for this registered ALIVE chapter; no findings are asserted."} icon={<FileSearch size={18} />} />}
                </aside>
              </div>
            </main>
          ) : null}
        </div>
      ) : null}
    </div>
  );
}

function FindingCard({ finding, matched }: { finding: WriterFinding; matched: boolean }) {
  return (
    <article className="review-finding-card">
      <div className="review-finding-heading"><strong>{finding.code}</strong><Tag tone={finding.severity === "high" ? "warn" : "default"}>{finding.severity}</Tag></div>
      <p className="muted small">{finding.dimension}{finding.subdimension ? ` · ${finding.subdimension}` : ""}</p>
      <p>{finding.reason}</p>
      {finding.measured && Object.keys(finding.measured).length ? <div className="review-finding-measured"><strong>Measured evidence</strong><pre>{JSON.stringify(finding.measured, null, 2)}</pre></div> : null}
      {finding.locator ? <div className="review-finding-locator"><span>{finding.locator.section_title || finding.locator.chapter_id}</span><small>{finding.locator.line_start ? `Line ${finding.locator.line_start}` : "No line locator"} · {matched ? "revision matched" : "not revision-linked"}</small>{finding.locator.excerpt ? <blockquote>{finding.locator.excerpt}</blockquote> : null}</div> : null}
      {finding.recommendation ? <p><strong>Recommendation:</strong> {finding.recommendation}</p> : null}
      {finding.limitations?.length ? <ul>{finding.limitations.map((limitation) => <li key={limitation}>{limitation}</li>)}</ul> : null}
    </article>
  );
}
