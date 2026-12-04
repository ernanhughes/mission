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
function bindingIdentity(value: Binding): string {
  return JSON.stringify([
    value.project_id, value.chapter_id, value.capture_ref, value.source_mode,
    value.source_sha256, value.start, value.end, value.selected_text, value.selected_sha256,
  ]);
}
type Candidate = { candidate_id: string; text: string; rationale: string; status: string; sha256?: string };
type Generated = {
  task_id: string;
  worker_request_id?: string;
  worker?: { requested?: { model?: string; route?: string }; observed?: { model?: string }; cost?: { high_usd?: number; status?: string }; latency_ms?: number };
  candidates: Candidate[];
  budget?: { cap_usd?: number; estimated_usd?: number; reserved_usd?: number };
};
type Critique = { task_id?: string; worker_request_id?: string; candidate_sha256?: string; critique: { issues?: string[]; clarity?: number; technical_accuracy?: number; meaning_preserved?: boolean; reader_comprehension?: number; authorial_voice?: number; formatting?: number; protected_content_preserved?: boolean; genuinely_preferable?: boolean; recommendation?: string }; budget?: Generated["budget"]; critic?: { observed?: { model?: string }; cost?: { high_usd?: number; status?: string } } };
export type ProposalEvidence = {
  binding: Binding;
  instruction: string;
  replacement: string;
  generation_worker_request_id: string;
  generation_candidate_sha256: string;
  critique_worker_request_id: string;
  critique_candidate_sha256: string;
};
type RetainedProposal = {
  conversationId: string;
  proposalId: string;
  bindingIdentity: string;
  replacement: string;
  replacementSha256: string;
  status: "pending" | "accepted" | "undone";
  commit?: string;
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
  retainProposal: (evidence: ProposalEvidence) => Promise<{ conversationId: string; proposalId: string }>;
  onSourceChanged?: () => void;
}) {
  const { binding } = props;
  const activeBindingIdentity = bindingIdentity(binding);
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
  const [retainedProposal, setRetainedProposal] = useState<RetainedProposal | null>(
    () => readSessionValue<RetainedProposal>(props.sessionKey, "retainedProposal") ?? null,
  );
  const [writerValidation, setWriterValidation] = useState<{ receipt_id: string; candidate_delta_gate: string } | null>(null);
  const [approvalConfirmation, setApprovalConfirmation] = useState(false);
  const [approvalRecorded, setApprovalRecorded] = useState(false);
  const [applicationBusy, setApplicationBusy] = useState(false);
  const mounted = useRef(false);
  const currentRevision = useRef(props.manualRevision);
  currentRevision.current = props.manualRevision;
  const currentBinding = useRef(activeBindingIdentity);
  currentBinding.current = activeBindingIdentity;
  const currentProposal = useRef(retainedProposal);
  currentProposal.current = retainedProposal;
  const proposalMatchesBinding = Boolean(retainedProposal && retainedProposal.bindingIdentity === activeBindingIdentity);
  useEffect(() => {
    mounted.current = true;
    return () => { mounted.current = false; };
  }, []);
  useEffect(() => {
    if (!retainedProposal || retainedProposal.bindingIdentity !== activeBindingIdentity) return;
    const proposalAtRequest = retainedProposal;
    let active = true;
    api.get<{ status?: RetainedProposal["status"]; writer_validation?: { receipt_id?: string; candidate_delta_gate?: string } | null; approval_recorded?: boolean }>(
      `/api/editorial-ai/proposals/${encodeURIComponent(retainedProposal.conversationId)}/${encodeURIComponent(retainedProposal.proposalId)}`,
    ).then((result) => {
      if (!active || currentBinding.current !== proposalAtRequest.bindingIdentity ||
          currentProposal.current?.proposalId !== proposalAtRequest.proposalId) return;
      if (result.status === "pending" || result.status === "accepted" || result.status === "undone") {
        setRetainedProposal((current) => current ? { ...current, status: result.status! } : current);
      }
      if (result.writer_validation?.receipt_id) setWriterValidation({
        receipt_id: result.writer_validation.receipt_id,
        candidate_delta_gate: result.writer_validation.candidate_delta_gate || "UNKNOWN",
      });
      setApprovalRecorded(Boolean(result.approval_recorded));
    }).catch((reason) => { if (active) setError(errorMessage(reason)); });
    return () => { active = false; };
  }, [retainedProposal?.conversationId, retainedProposal?.proposalId, retainedProposal?.bindingIdentity, activeBindingIdentity]);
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
    const requestBinding = bindingIdentity(binding);
    if (!candidate.trim()) return;
    setBusy(true); setError(null); setCritique(null);
    try {
      const result = await api.post<Critique>("/api/editorial-ai/critique", { ...binding, idempotency_key: crypto.randomUUID(), candidate });
      if (mounted.current && currentRevision.current === candidate && currentBinding.current === requestBinding) {
        setCritique(result);
      } else if (mounted.current) {
        setCritique(null);
      }
    } catch (reason) { if (mounted.current) setError(errorMessage(reason)); }
    finally { if (mounted.current) setBusy(false); }
  }

  async function retainProposal() {
    const ancestor = generated?.candidates[selectedCandidate];
    if (!ancestor?.sha256 || !generated?.worker_request_id || !critique?.worker_request_id || !critique.candidate_sha256) return;
    setBusy(true); setError(null); setRetainedProposal(null); setWriterValidation(null); setApprovalConfirmation(false); setApprovalRecorded(false);
    const bindingKey = activeBindingIdentity;
    const revision = props.manualRevision;
    try {
      const retained = await props.retainProposal({
        binding, instruction: props.instruction, replacement: props.manualRevision,
        generation_worker_request_id: generated.worker_request_id,
        generation_candidate_sha256: ancestor.sha256,
        critique_worker_request_id: critique.worker_request_id,
        critique_candidate_sha256: critique.candidate_sha256,
      });
      if (mounted.current && currentBinding.current === bindingKey && currentRevision.current === revision) {
        const proposal = { ...retained, bindingIdentity: bindingKey, replacement: revision,
          replacementSha256: critique.candidate_sha256, status: "pending" as const };
        setRetainedProposal(proposal);
        props.saveEditorialSession({ operation, generated, selectedCandidate, critique, retainedProposal: proposal });
      }
    } catch (reason) { if (mounted.current) setError(errorMessage(reason)); }
    finally { if (mounted.current) setBusy(false); }
  }

  async function validateRetainedProposal() {
    if (!retainedProposal || !proposalMatchesBinding || applicationBusy) return;
    const proposalAtRequest = retainedProposal;
    setApplicationBusy(true); setError(null); setWriterValidation(null); setApprovalConfirmation(false); setApprovalRecorded(false);
    try {
      const result = await api.post<{ writer_validation?: { receipt_id?: string; candidate_delta_gate?: string } }>(
        `/api/editorial-ai/proposals/${encodeURIComponent(proposalAtRequest.conversationId)}/${encodeURIComponent(proposalAtRequest.proposalId)}/writer-validation`, {});
      if (!mounted.current || currentBinding.current !== proposalAtRequest.bindingIdentity ||
          currentProposal.current?.proposalId !== proposalAtRequest.proposalId) return;
      if (!result.writer_validation?.receipt_id) throw new Error("Writer did not return a bound validation receipt.");
      setWriterValidation({ receipt_id: result.writer_validation.receipt_id,
        candidate_delta_gate: result.writer_validation.candidate_delta_gate || "UNKNOWN" });
    } catch (reason) { setError(errorMessage(reason)); }
    finally { setApplicationBusy(false); }
  }

  async function approveRetainedProposal() {
    if (!retainedProposal || !proposalMatchesBinding || !writerValidation || applicationBusy || !approvalConfirmation) return;
    const proposalAtRequest = retainedProposal;
    setApplicationBusy(true); setError(null);
    try {
      await api.post(`/api/editorial-ai/proposals/${encodeURIComponent(retainedProposal.conversationId)}/${encodeURIComponent(retainedProposal.proposalId)}/approval`, {
        confirmation: "APPROVE THIS EXACT PROPOSAL", source_sha256: binding.source_sha256.toLowerCase(),
        original_sha256: binding.selected_sha256.toLowerCase(), replacement_sha256: retainedProposal.replacementSha256.toLowerCase(),
      });
      if (!mounted.current || currentBinding.current !== proposalAtRequest.bindingIdentity ||
          currentProposal.current?.proposalId !== proposalAtRequest.proposalId) return;
      setRetainedProposal({ ...proposalAtRequest, status: "pending" });
      setApprovalConfirmation(false);
      setApprovalRecorded(true);
    } catch (reason) { setError(errorMessage(reason)); }
    finally { setApplicationBusy(false); }
  }

  async function applyRetainedProposal() {
    if (!retainedProposal || !proposalMatchesBinding || applicationBusy || props.manualRevision !== retainedProposal.replacement) return;
    const proposalAtRequest = retainedProposal;
    setApplicationBusy(true); setError(null);
    try {
      const result = await api.post<{ status?: string; commit?: string }>(
        `/api/editorial-ai/proposals/${encodeURIComponent(retainedProposal.conversationId)}/${encodeURIComponent(retainedProposal.proposalId)}/apply`, {});
      if (!mounted.current || currentBinding.current !== proposalAtRequest.bindingIdentity ||
          currentProposal.current?.proposalId !== proposalAtRequest.proposalId) return;
      setRetainedProposal({ ...proposalAtRequest, status: "accepted", commit: result.commit });
      props.saveEditorialSession({ operation, generated, selectedCandidate, critique,
        retainedProposal: { ...proposalAtRequest, status: "accepted", commit: result.commit } });
      props.onSourceChanged?.();
    } catch (reason) { setError(errorMessage(reason)); }
    finally { setApplicationBusy(false); }
  }

  async function undoRetainedProposal() {
    if (!retainedProposal || retainedProposal.status !== "accepted" || applicationBusy) return;
    setApplicationBusy(true); setError(null);
    try {
      await api.post(`/api/editorial-ai/proposals/${encodeURIComponent(retainedProposal.conversationId)}/${encodeURIComponent(retainedProposal.proposalId)}/undo`, {});
      const undone = { ...retainedProposal, status: "undone" as const };
      setRetainedProposal(undone);
      props.saveEditorialSession({ operation, generated, selectedCandidate, critique, retainedProposal: undone });
      props.onSourceChanged?.();
    } catch (reason) { setError(errorMessage(reason)); }
    finally { setApplicationBusy(false); }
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
        <p>Meaning preserved: {String(critique.critique.meaning_preserved ?? "not assessed")} · Protected content preserved: {String(critique.critique.protected_content_preserved ?? "not assessed")} · Genuinely preferable: {String(critique.critique.genuinely_preferable ?? "not assessed")}</p>
        <p className="muted small">Rubric (1-5): clarity {critique.critique.clarity ?? "—"} · technical accuracy {critique.critique.technical_accuracy ?? "—"} · reader comprehension {critique.critique.reader_comprehension ?? "—"} · authorial voice {critique.critique.authorial_voice ?? "—"} · formatting {critique.critique.formatting ?? "—"}</p>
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
          disabled={busy || applicationBusy || binding.source_mode !== "live" || !generated?.worker_request_id || !critique?.worker_request_id || !critique.candidate_sha256 || !generated.candidates[selectedCandidate]?.sha256}>
          Retain durable Workbench proposal
        </button>
        {retainedProposal ? <div className="review-application-controls" aria-label="Governed proposal application">
          <small role="status">Proposal {retainedProposal.proposalId} · {retainedProposal.status}{retainedProposal.commit ? ` · commit ${retainedProposal.commit.slice(0, 8)}` : ""}</small>
          {retainedProposal.status === "pending" && !proposalMatchesBinding ? <small role="alert">This proposal is bound to another source selection. Re-select its exact source before validation or approval.</small> : null}
          {retainedProposal.status === "pending" && proposalMatchesBinding ? <>
            <button className="button button-secondary button-small" disabled={applicationBusy} onClick={() => void validateRetainedProposal()}>
              {applicationBusy && !writerValidation ? "Checking with Writer…" : "Validate proposal with Writer"}
            </button>
            {writerValidation ? <small role="status">Writer receipt {writerValidation.receipt_id} · candidate delta {writerValidation.candidate_delta_gate}. Semantic value remains an editorial judgment.</small> : null}
            {writerValidation?.candidate_delta_gate === "PASS" ? <>
              {!approvalRecorded ? <button className="button button-secondary button-small" disabled={applicationBusy} onClick={() => setApprovalConfirmation(true)}>Approve exact replacement</button> : null}
              {approvalConfirmation && !approvalRecorded ? <div role="group" aria-label="Confirm exact proposal approval">
                <p>I approve this exact replacement for {binding.project_id} / {binding.chapter_id}, paragraph {binding.start}–{binding.end}. Applying it is a separate action.</p>
                <label><input type="checkbox" checked={approvalConfirmation} onChange={(event) => setApprovalConfirmation(event.target.checked)} /> Approve only the wording and source shown above</label>
                <button className="button button-primary button-small" disabled={applicationBusy || !approvalConfirmation} onClick={() => void approveRetainedProposal()}>Confirm approval</button>
              </div> : null}
              {approvalRecorded ? <button className="button button-primary button-small" disabled={applicationBusy || props.manualRevision !== retainedProposal.replacement} onClick={() => void applyRetainedProposal()}>Apply approved replacement</button> : null}
            </> : null}
          </> : null}
          {retainedProposal.status === "accepted" ? <button className="button button-secondary button-small" disabled={applicationBusy} onClick={() => void undoRetainedProposal()}>Undo applied replacement</button> : null}
          {retainedProposal.status === "undone" ? <small role="status">The original paragraph has been restored.</small> : null}
          {props.manualRevision !== retainedProposal.replacement && retainedProposal.status === "pending" ? <small role="alert">The working text changed after this proposal was retained. Retain a new proposal before approval or apply.</small> : null}
        </div> : null}
        {binding.source_mode !== "live" ? <small className="muted">Historical captures are read only; switch to the current source before retaining an applicable proposal.</small> : null}
      </div>
      <small className="muted">{props.savedSession ? "Saved in this browser session only; it is not durable server storage." : "Unsaved browser session. Save before navigating away if you want to keep this draft."}</small>
      <div className="review-candidate-compare"><div><strong>Original</strong><pre>{binding.selected_text}</pre></div><div><strong>Working revision</strong><pre>{props.manualRevision}</pre></div></div>
    </div>
  );
}
