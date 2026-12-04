// @vitest-long: exercises asynchronous Worker-backed editorial controls and provenance display.
import { act, fireEvent, screen, waitFor } from "@testing-library/react";
import { useState } from "react";
import { describe, expect, it, vi } from "vitest";
import { EditorialWorkbench } from "../features/review-studio/EditorialWorkbench";
import { apiError, json, mockFetch, renderRoute } from "./helpers";

const binding = {
  project_id: "distillation", chapter_id: "02-chapter.md", capture_ref: "capture-1", source_mode: "live",
  source_sha256: "a".repeat(64), start: 5, end: 25, selected_text: "A selected source paragraph.", selected_sha256: "b".repeat(64),
};

describe("EditorialWorkbench", () => {
  it("generates source-bound alternatives, selects a candidate, and runs an independent critique", async () => {
    const setInstruction = vi.fn();
    const saveEditorialSession = vi.fn();
    const calls = mockFetch(({ path, method }) => {
      if (path === "/api/editorial-ai/capabilities") return json({ available: true, budget: { cap_usd: 5, estimated_usd: 0.002, reserved_usd: 0 }, notice: "Allowance estimates" });
      if (path === "/api/editorial-ai/generate" && method === "POST") return json({
        task_id: "task-1", worker_request_id: "wrq-1", worker: { requested: { model: "opencode-go/deepseek-v4.1-flash" }, observed: { model: "deepseek-v4.1-flash" }, cost: { high_usd: 0.001 }, latency_ms: 20 },
        candidates: [
          { candidate_id: "c1", text: "A restrained first revision.", rationale: "Keeps the meaning.", sha256: "1".repeat(64) },
          { candidate_id: "c2", text: "A second distinct revision.", rationale: "Changes the rhythm.", sha256: "2".repeat(64) },
          { candidate_id: "c3", text: "A third distinct revision.", rationale: "Tightens the phrasing.", sha256: "3".repeat(64) },
        ], budget: { cap_usd: 5, estimated_usd: 0.003, reserved_usd: 0 },
      });
      if (path === "/api/editorial-ai/critique" && method === "POST") return json({
        worker_request_id: "wrq-2", candidate_sha256: "d".repeat(64), critic: { observed: { model: "gpt-6-luna" }, cost: { high_usd: 0.0002 } },
        critique: { issues: [], clarity: 4, technical_accuracy: 5, meaning_preserved: true, reader_comprehension: 4, authorial_voice: 3, formatting: 4, protected_content_preserved: true, genuinely_preferable: true, recommendation: "accept" },
      });
      return apiError(404, `Unexpected request ${method} ${path}`);
    });
    function ControlledWorkbench() {
      const [revision, setRevision] = useState(binding.selected_text);
      return <EditorialWorkbench binding={binding} instruction="Stay restrained" setInstruction={setInstruction}
        manualRevision={revision} setManualRevision={setRevision} savedSession={false}
        sessionKey="mission-review:test" saveEditorialSession={saveEditorialSession} exportExactText={vi.fn()} retainProposal={async () => ({ conversationId: "conversation-test", proposalId: "proposal-test" })} />;
    }
    renderRoute(<ControlledWorkbench />);

    await screen.findByText(/Investigation budget/);
    fireEvent.click(screen.getByRole("button", { name: /Generate alternatives/ }));
    expect((await screen.findAllByText("A restrained first revision.")).length).toBeGreaterThanOrEqual(2);
    expect(screen.getByLabelText("Working revision")).toHaveProperty("value", "A restrained first revision.");
    const generateCall = calls.find((call) => call.path === "/api/editorial-ai/generate");
    expect(generateCall?.body).toMatchObject({ ...binding, operation: "alternatives", instruction: "Stay restrained" });
    fireEvent.click(screen.getByRole("button", { name: /Alternative 2/ }));
    expect(screen.getByLabelText("Working revision")).toHaveProperty("value", "A second distinct revision.");
    fireEvent.click(screen.getByRole("button", { name: "Run independent critique" }));
    expect(await screen.findByText(/Meaning preserved: true/)).toBeTruthy();
    expect(screen.getByText(/Rubric \(1-5\): clarity 4 · technical accuracy 5/)).toBeTruthy();
    expect(screen.getByText(/gpt-6-luna/)).toBeTruthy();
    expect(calls.find((call) => call.path === "/api/editorial-ai/critique")?.body).toMatchObject({ ...binding, candidate: "A second distinct revision." });
    fireEvent.change(screen.getByLabelText("Working revision"), { target: { value: "A human-refined second revision." } });
    expect(screen.queryByLabelText("Independent critique")).toBeNull();
    fireEvent.click(screen.getByRole("button", { name: "Run independent critique" }));
    expect(await screen.findByText(/Meaning preserved: true/)).toBeTruthy();
    expect(calls.filter((call) => call.path === "/api/editorial-ai/critique").at(-1)?.body).toMatchObject({ candidate: "A human-refined second revision." });
    fireEvent.click(screen.getByRole("button", { name: "Save browser session" }));
    expect(saveEditorialSession).toHaveBeenCalledWith(expect.objectContaining({
      operation: "alternatives", selectedCandidate: 1,
      generated: expect.objectContaining({ task_id: "task-1", worker_request_id: "wrq-1", candidates: expect.any(Array) }),
      critique: expect.objectContaining({ worker_request_id: "wrq-2", candidate_sha256: "d".repeat(64), critic: expect.objectContaining({ observed: { model: "gpt-6-luna" } }) }),
    }));
  });

  it("restores generated alternatives, selected candidate, critique and operation from the browser session", async () => {
    sessionStorage.setItem("mission-review:restore", JSON.stringify({
      operation: "precision", selectedCandidate: 1,
      generated: { task_id: "restored-task", worker_request_id: "wrq-restored", candidates: [
        { candidate_id: "restored-1", text: "Restored alternative one.", rationale: "First.", status: "draft" },
        { candidate_id: "restored-2", text: "Restored alternative two.", rationale: "Second.", status: "draft" },
        { candidate_id: "restored-3", text: "Restored alternative three.", rationale: "Third.", status: "draft" },
      ] },
      critique: { worker_request_id: "wrq-critique-restored", candidate_sha256: "e".repeat(64), critic: { observed: { model: "gpt-6-luna" } },
        critique: { issues: [], clarity: 4, technical_accuracy: 5, meaning_preserved: true, reader_comprehension: 4, authorial_voice: 3, formatting: 4, protected_content_preserved: true, genuinely_preferable: true, recommendation: "accept" } },
    }));
    mockFetch(({ path }) => path === "/api/editorial-ai/capabilities"
      ? json({ available: true, budget: { cap_usd: 5, estimated_usd: 0.01, reserved_usd: 0 } })
      : apiError(404, `Unexpected request ${path}`));
    renderRoute(<EditorialWorkbench binding={binding} instruction="Stay precise" setInstruction={vi.fn()}
      manualRevision="Restored human refinement." setManualRevision={vi.fn()} savedSession={true}
      sessionKey="mission-review:restore" saveEditorialSession={vi.fn()} exportExactText={vi.fn()} retainProposal={async () => ({ conversationId: "conversation-test", proposalId: "proposal-test" })} />);

    expect(await screen.findByText("Restored alternative two.")).toBeTruthy();
    expect(screen.getByRole("button", { name: /Alternative 2/ }).getAttribute("aria-pressed")).toBe("true");
    expect(screen.getByText(/gpt-6-luna/)).toBeTruthy();
    expect(screen.getByLabelText("Editorial operation")).toHaveProperty("value", "precision");
    expect(screen.getByLabelText("Working revision")).toHaveProperty("value", "Restored human refinement.");
  });

  it("ignores a late generation response after the selected passage has changed", async () => {
    const delayed: { resolve?: (response: Response) => void } = {};
    const calls = mockFetch(({ path }) => {
      if (path === "/api/editorial-ai/capabilities") return json({ available: true, budget: { cap_usd: 5, estimated_usd: 0.01, reserved_usd: 0 } });
      if (path === "/api/editorial-ai/generate") return new Promise<Response>((resolve) => { delayed.resolve = resolve; });
      return apiError(404, `Unexpected request ${path}`);
    });
    const nextBinding = { ...binding, start: 40, end: 70, selected_text: "A different source paragraph.", selected_sha256: "c".repeat(64) };
    function SwitchingWorkbench() {
      const [current, setCurrent] = useState(binding);
      const [revision, setRevision] = useState(binding.selected_text);
      return <>
        <button onClick={() => { setCurrent(nextBinding); setRevision(nextBinding.selected_text); }}>Switch passage</button>
        <EditorialWorkbench key={`${current.start}:${current.end}`} binding={current} instruction="Keep meaning" setInstruction={vi.fn()}
          manualRevision={revision} setManualRevision={setRevision} savedSession={false} sessionKey={`session:${current.start}`}
          saveEditorialSession={vi.fn()} exportExactText={vi.fn()} retainProposal={async () => ({ conversationId: "conversation-test", proposalId: "proposal-test" })} />
      </>;
    }
    renderRoute(<SwitchingWorkbench />);
    await screen.findByRole("button", { name: /Generate alternatives/ });
    fireEvent.click(screen.getByRole("button", { name: /Generate alternatives/ }));
    await screen.findByRole("button", { name: /Working/ });
    fireEvent.click(screen.getByRole("button", { name: "Switch passage" }));
    expect(screen.getByLabelText("Working revision")).toHaveProperty("value", nextBinding.selected_text);
    delayed.resolve?.(json({ task_id: "stale", candidates: [
      { candidate_id: "stale-1", text: "Stale candidate must not appear.", rationale: "Late." },
    ] }));
    await new Promise((resolve) => setTimeout(resolve, 0));
    expect(screen.getByLabelText("Working revision")).toHaveProperty("value", nextBinding.selected_text);
    expect(screen.queryByText("Stale candidate must not appear.")).toBeNull();
    expect(calls.find((call) => call.path === "/api/editorial-ai/generate")?.body).toMatchObject(binding);
  });

  it("does not attach a late critique to a newly selected candidate", async () => {
    const delayed: { resolve?: (response: Response) => void } = {};
    mockFetch(({ path }) => {
      if (path === "/api/editorial-ai/capabilities") return json({ available: true, budget: { cap_usd: 5, estimated_usd: 0.01, reserved_usd: 0 } });
      if (path === "/api/editorial-ai/generate") return json({
        task_id: "task-late-critique", worker_request_id: "wrq-generate", worker: { observed: { model: "deepseek-v4.1-flash" } },
        candidates: [
          { candidate_id: "one", text: "First candidate.", rationale: "First.", sha256: "1".repeat(64) },
          { candidate_id: "two", text: "Second candidate.", rationale: "Second.", sha256: "2".repeat(64) },
        ], budget: { cap_usd: 5, estimated_usd: 0.01, reserved_usd: 0 },
      });
      if (path === "/api/editorial-ai/critique") return new Promise<Response>((resolve) => { delayed.resolve = resolve; });
      return apiError(404, `Unexpected request ${path}`);
    });
    function SwitchingCandidate() {
      const [revision, setRevision] = useState(binding.selected_text);
      return <EditorialWorkbench binding={binding} instruction="Keep meaning" setInstruction={vi.fn()}
        manualRevision={revision} setManualRevision={setRevision} savedSession={false}
        sessionKey="mission-review:late-critique" saveEditorialSession={vi.fn()}
        exportExactText={vi.fn()} retainProposal={async () => ({ conversationId: "conversation-test", proposalId: "proposal-test" })} />;
    }
    renderRoute(<SwitchingCandidate />);
    fireEvent.click(await screen.findByRole("button", { name: /Generate alternatives/ }));
    fireEvent.click(await screen.findByRole("button", { name: /Alternative 1/ }));
    fireEvent.click(screen.getByRole("button", { name: "Run independent critique" }));
    await screen.findByRole("button", { name: /Working/ });
    fireEvent.click(screen.getByRole("button", { name: /Alternative 2/ }));
    expect(screen.getByLabelText("Working revision")).toHaveProperty("value", "Second candidate.");
    await act(async () => {
      delayed.resolve?.(json({
        worker_request_id: "wrq-critique-one", candidate_sha256: "a".repeat(64),
        critique: { issues: [], clarity: 4, technical_accuracy: 5, meaning_preserved: true, reader_comprehension: 4, authorial_voice: 3, formatting: 4, protected_content_preserved: true, genuinely_preferable: true, recommendation: "accept" },
      }));
    });
    await waitFor(() => expect(screen.queryByLabelText("Independent critique")).toBeNull());
    expect(screen.getByRole("button", { name: "Retain durable Workbench proposal" })).toHaveProperty("disabled", true);
  });
});
