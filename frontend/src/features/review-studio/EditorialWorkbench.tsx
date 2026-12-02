import { useEffect, useRef, useState } from "react";
import { Download, WandSparkles } from "lucide-react";
import { api, errorMessage } from "../../api/client";
import { useApi } from "../../api/useApi";
import { InlineError, Tag } from "../../components/ui";

type Binding = {
  project_id: string;
  chapter_id: string;
  capture_ref: string;
  source_mode: string;
  source_sha256: string;
  start: number;
  end: number;
  selected_text: string;
  selected_sha256: string;
};
type Candidate = { candidate_id: string; text: string; rationale: string; status: string; sha256?: string };
type Generated = {
  task_id: string;
  worker_request_id?: string;
  worker?: { requested?: { model?: string; route?: string }; observed?: { model?: string }; cost?: { high_usd?: number; status?: string }; latency_ms?: number };
  candidates: Candidate[];
  budget?: { cap_usd?: number; estimated_usd?: number; reserved_usd?: number };
};
type Critique = { task_id?: string; worker_request_id?: string; candidate_sha256?: string; critique: { issues?: string[]; meaning_preserved?: boolean; protected_content_preserved?: boolean; recommendation?: string }; budget?: Generated["budget"]; critic?: { observed?: { model?: string }; cost?: { high_usd?: number; status?: string } } };
export type ProposalEvidence = {
  binding: Binding;
  instruction: string;
  replacement: string;
  generation_worker_request_id: string;
  generation_candidate_sha256: string;
  critique_worker_request_id: string;
  critique_candidate_sha256: string;
};

export function EditorialWorkbench(props: {
  binding: Binding;
  instruction: string;
  setInstruction: (value: string) => void;
  manualRevision: string;
  setManualRevision: (value: string) => void;
  savedSession: boolean;
  sessionKey: string | null;
  saveEditorialSession: (state: Record<string, unknown>) => void;
  exportExactText: (provenance: Record<string, string | number | boolean | null>) => void;
  retainProposal: (evidence: ProposalEvidence) => Promise<string>;
}) {
  const { binding } = props;
  const [operation, setOperation] = useState(() => readSessionValue<string>(props.sessionKey, "operation") || "alternatives");
  function readSessionValue<T>(key: string | null, field: string): T | undefined {
    if (!key) return undefined;
    try {
      const saved = sessionStorage.getItem(key);
      if (!saved) return undefined;
      const parsed = JSON.parse(saved) as Record<string, unknown>;
      return parsed[field] as T | undefined;
    } catch {
      return undefined;
    }
  }
  const [generated, setGenerated] = useState<Generated | null>(() => readSessionValue<Generated>(props.sessionKey, "generated") ?? null);
  const [selectedCandidate, setSelectedCandidate] = useState(() => readSessionValue<number>(props.sessionKey, "selectedCandidate") ?? 0);
  const [critique, setCritique] = useState<Critique | null>(() => readSessionValue<Critique>(props.sessionKey, "critique") ?? null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [retainedProposalId, setRetainedProposalId] = useState<string | null>(null);
  const mounted = useRef(false);
  useEffect(() => {
    mounted.current = true;
    return () => { mounted.current = false; };
  }, []);
  const capabilities = useApi<{ available: boolean; budget?: { cap_usd?: number; estimated_usd?: number; reserved_usd?: number }; warnings?: string[]; notice?: string }>("/api/editorial-ai/capabilities");
  const ready = Boolean(capabilities.data?.available && binding.capture_ref && /^[a-f\d]{64}$/i.test(binding.source_sha256) && /^[a-f\d]{64}$/i.test(binding.selected_sha256));
  const budget = critique?.budget || generated?.budget || capabilities.data?.budget;

  async function generate() {
    setBusy(true); setError(null); setGenerated(null); setCritique(null);
    try {
      const result = await api.post<Generated>("/api/editorial-ai/generate", { ...binding, idempotency_key: crypto.randomUUID(), operation, instruction: props.instruction });
      if (!mounted.current) return;
      setGenerated(result); setSelectedCandidate(0);
      if (result.candidates[0]) props.setManualRevision(result.candidates[0].text);
    } catch (reason) { if (mounted.current) setError(errorMessage(reason)); }
    finally { if (mounted.current) setBusy(false); }
  }

  async function runCritique() {
    const candidate = props.manualRevision;
    if (!candidate.trim()) return;
    setBusy(true); setError(null); setCritique(null);
    try {
      const result = await api.post<Critique>("/api/editorial-ai/critique", { ...binding, idempotency_key: crypto.randomUUID(), candidate });
      if (mounted.current) setCritique(result);
    } catch (reason) { if (mounted.current) setError(errorMessage(reason)); }
    finally { if (mounted.current) setBusy(false); }
  }

  async function retainProposal() {
    const ancestor = generated?.candidates[selectedCandidate];
    if (!ancestor?.sha256 || !generated?.worker_request_id || !critique?.worker_request_id || !critique.candidate_sha256) return;
    setBusy(true); setError(null); setRetainedProposalId(null);
    try {
      const proposalId = await props.retainProposal({
        binding, instruction: props.instruction, replacement: props.manualRevision,
        generation_worker_request_id: generated.worker_request_id,
        generation_candidate_sha256: ancestor.sha256,
        critique_worker_request_id: critique.worker_request_id,
        critique_candidate_sha256: critique.candidate_sha256,
      });
      if (mounted.current) setRetainedProposalId(proposalId);
    } catch (reason) { if (mounted.current) setError(errorMessage(reason)); }
    finally { if (mounted.current) setBusy(false); }
  }

  function chooseCandidate(index: number) {
    setSelectedCandidate(index); setCritique(null);
    if (generated?.candidates[index]) props.setManualRevision(generated.candidates[index].text);
  }

  return (
    <div className="review-editorial-workbench" aria-label="Editorial workbench">
      <div className="review-panel-heading"><div><span className="eyebrow">Editorial workbench</span><strong>Passage candidates</strong></div><Tag>{ready ? "Worker routes configured" : "Checking Worker"}</Tag></div>
      {!capabilities.loading && !capabilities.data?.available ? <div className="review-warning"><strong>Worker routes unavailable.</strong> No model request has been sent.</div> : null}
      <p className="muted small">Investigation budget: ${Number(budget?.estimated_usd || 0).toFixed(4)} estimated + ${Number(budget?.reserved_usd || 0).toFixed(2)} reserved of ${Number(budget?.cap_usd || 5).toFixed(2)}. {capabilities.data?.notice}</p>
      {capabilities.data?.warnings?.length ? <p className="muted small">Worker preflight: {capabilities.data.warnings.join(" ")}</p> : null}
      {error ? <InlineError message={error} /> : null}
      <label className="field-label" htmlFor="review-operation">Editorial operation</label>
      <select id="review-operation" value={operation} disabled={busy} onChange={(event) => { setOperation(event.target.value); setGenerated(null); setCritique(null); }}>
        <option value="simplify">Simplify</option><option value="shorten">Shorten</option><option value="expand">Expand</option>
        <option value="readability">Improve readability</option><option value="precision">Improve precision</option>
        <option value="narrative">Improve narrative flow</option><option value="alternatives">Generate alternatives</option>
        <option value="custom">Custom instruction</option>
      </select>
      <label className="field-label" htmlFor="review-instruction">Editorial instruction</label>
      <textarea id="review-instruction" value={props.instruction} disabled={busy} onChange={(event) => props.setInstruction(event.target.value)} placeholder="Describe the intended editorial change…" rows={3} />
      <div className="review-editorial-actions">
        <button className="button button-secondary button-small" disabled={!ready || busy} onClick={() => void generate()}><WandSparkles size={14} /> {busy ? "Working…" : "Generate alternatives"}</button>
        <button className="button button-secondary button-small" disabled={!ready || busy || !(generated?.candidates.length || props.manualRevision.trim())} onClick={() => void runCritique()}>Run independent critique</button>
      </div>
      {generated ? <section className="review-generated-candidates" aria-label="Generated alternatives">
        <p className="muted small">Requested {generated.worker?.requested?.model || "Worker route"} · observed {generated.worker?.observed?.model || "model identity unavailable"} · allowance estimate up to ${Number(generated.worker?.cost?.high_usd || 0).toFixed(6)} · {generated.worker?.latency_ms ?? "?"} ms · Worker request {generated.worker_request_id || "unavailable"} · output remains unaccepted</p>
        {generated.candidates.map((candidate, index) => <button key={candidate.candidate_id} className={`review-candidate-option${index === selectedCandidate ? " is-selected" : ""}`} aria-pressed={index === selectedCandidate} onClick={() => chooseCandidate(index)}>
          <strong>Alternative {index + 1}</strong><pre>{candidate.text}</pre><small>{candidate.rationale}</small>
        </button>)}
      </section> : null}
      {critique && critique.candidate_sha256 ? <section className="review-critique-result" aria-label="Independent critique"><div className="review-panel-heading"><strong>Independent critique</strong><Tag>{critique.critique.recommendation || "reviewed"}</Tag></div>
        <p>Meaning preserved: {String(critique.critique.meaning_preserved ?? "not assessed")} · Protected content preserved: {String(critique.critique.protected_content_preserved ?? "not assessed")}</p>
        {critique.critique.issues?.length ? <ul>{critique.critique.issues.map((issue, index) => <li key={`${index}:${issue}`}>{issue}</li>)}</ul> : <p>No issues reported.</p>}
        <small>Reviewer: {critique.critic?.observed?.model || "model identity unavailable"} · allowance estimate up to ${Number(critique.critic?.cost?.high_usd || 0).toFixed(6)} · Worker request {critique.worker_request_id || "unavailable"}. This is advice, not acceptance.</small>
      </section> : null}
      <label className="field-label" htmlFor="review-revision">Working revision</label>
      <textarea id="review-revision" value={props.manualRevision} disabled={busy} onChange={(event) => { setCritique(null); props.setManualRevision(event.target.value); }} rows={7} />
      <div className="review-editorial-actions">
        <button className="button button-secondary button-small" onClick={() => props.saveEditorialSession({ operation, generated, selectedCandidate, critique })}>Save browser session</button>
        <button className="button button-secondary button-small" onClick={() => props.exportExactText({
          project_id: binding.project_id, chapter_id: binding.chapter_id, alive_capture_ref: binding.capture_ref,
          source_mode: binding.source_mode, source_file_sha256: binding.source_sha256, selected_span_start_codepoint: binding.start,
          selected_span_end_codepoint: binding.end, selected_text_sha256: binding.selected_sha256,
          candidate_task_id: generated?.task_id || null, requested_model: generated?.worker?.requested?.model || null,
          observed_model: generated?.worker?.observed?.model || null, editorial_operation: operation,
          critique_recommendation: critique?.candidate_sha256 === undefined ? null : critique.critique.recommendation || null,
          critique_worker_request_id: critique?.candidate_sha256 === undefined ? null : critique.worker_request_id || null,
          critique_candidate_sha256: critique?.candidate_sha256 || null,
        })} disabled={!props.manualRevision.trim()}><Download size={14} /> Export exact-text suggestion</button>
      </div>
      <div className="review-editorial-actions">
        <button className="button button-primary button-small" onClick={() => void retainProposal()}
          disabled={busy || binding.source_mode !== "live" || !generated?.worker_request_id || !critique?.worker_request_id || !critique.candidate_sha256 || !generated.candidates[selectedCandidate]?.sha256}>
          Retain durable Workbench proposal
        </button>
        {retainedProposalId ? <small role="status">Retained in Workbench as {retainedProposalId}. Apply remains gated pending AR-04B.</small> : null}
        {binding.source_mode !== "live" ? <small className="muted">Historical captures are read only; switch to the current source before retaining an applicable proposal.</small> : null}
      </div>
      <small className="muted">{props.savedSession ? "Saved in this browser session only; it is not durable server storage." : "Unsaved browser session. Save before navigating away if you want to keep this draft."}</small>
      <div className="review-candidate-compare"><div><strong>Original</strong><pre>{binding.selected_text}</pre></div><div><strong>Working revision</strong><pre>{props.manualRevision}</pre></div></div>
    </div>
  );
}
