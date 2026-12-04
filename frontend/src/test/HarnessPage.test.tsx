// @vitest-long: browser-level submit and ledger-reconciliation flows.
import { screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { Route, Routes } from "react-router-dom";
import { HarnessPage, ProjectHarnessPanel } from "../features/harness/HarnessPage";
import { apiError, json, mockFetch, renderRoute } from "./helpers";

const strategyRows = ["direct.v1", "structured.v1", "corrective.v1", "adaptive.v1"].map((key) => ({
  key, id: key.split(".")[0], version: "1", digest: `digest-${key}`, maximum_model_invocations: key.includes("corrective") || key.includes("adaptive") ? 2 : 1,
  internal_validation: key === "direct.v1" ? "none" : "json_schema", correction: key.includes("adaptive") || key.includes("corrective") ? "on_structural_failure_once" : "never",
  availability: "available", qualification: "not_asserted_by_catalogue",
  supported_backends: ["model"], behavior: `Worker behavior for ${key}`, known_limitations: ["Semantic truth is not established."],
}));
const episodes = [{ id: "ep:synthetic:1", title: "Synthetic bounded task", project_key: "synthetic", status: "established" }];
const catalogue = { schema_version: "mission.harness-catalogue.v1", worker: { reachable: true, status: "ok", version: "test", base_url: "http://127.0.0.1:7317" }, strategies: strategyRows, models: [{ id: "local-free", model: "local-model", economic_tier: "free", data_policy: "local_only", health: "unknown" }], policies: { local: { routes: ["local-free"], required_data_policy: "local_only", attempts_per_route: 1 } }, limits: {}, qualification_note: "Catalogue listing is not qualification." };

function mocks({ submit = true, submitError = null as null | { status: number; code: string; message: string; detail?: unknown }, disconnected = false, executionRows = [], executionsError = null as null | { status: number; message: string }, ledgerUnavailable = false }: { submit?: boolean; submitError?: null | { status: number; code: string; message: string; detail?: unknown }; disconnected?: boolean; executionRows?: Array<Record<string, any>>; executionsError?: null | { status: number; message: string }; ledgerUnavailable?: boolean } = {}) {
  return mockFetch(({ path, method, body }) => {
    if (path === "/api/harness/catalogue") return disconnected ? apiError(503, "Worker unavailable") : json(catalogue);
    if (path === "/api/harness/project-understanding") return json({
      profiles: ["mission", "worker", "harness"].map((project_id) => ({
        project_id, state: "observed", identity: { name: project_id, kind: project_id === "harness" ? "book" : "application" },
        intent: project_id === "harness"
          ? { status: "confirmed", purpose: "Teach the principles of harness engineering.", authority: "programme_owner_confirmation", revision: "1.0.0", source: "doc 27" }
          : { status: "unknown", purpose: null },
        unconfirmed_metadata: { description: `Description for ${project_id}`, authority: "descriptive_metadata_not_owner_intent" },
        observations: { repositories: [] },
        decision: { allowed_effects: project_id === "harness" ? ["candidate_artifact"] : ["read_only_profile"], canonical_source_mutation: false },
      })),
      cultivation_gate: { project_id: "harness", status: "preflight_only", permitted_effect: "candidate_artifact", canonical_source_mutation: false, live_execution: "requires_har02b_authorization", intent_authoritative: true, purpose_revision: "1.0.0" },
    });
    if (path === "/api/harness/cultivation/preflight" && method === "POST") return json({
      state: "preflight_only", candidate_id: "candidate-17-durable-journal",
      chapter_id: "chapter-03", finding_id: "edfinding:synthetic", start_line: 1, end_line: 2,
      objective: "Explain durable spend decisions and recovery.",
      source: { source_path: "C:/synthetic/book/03-chapter.md", source_sha256: "a".repeat(64) },
    });
    if (path === "/api/harness/executions" && method === "GET") {
      if (executionsError) return apiError(executionsError.status, executionsError.message);
      return json({ executions: executionRows, coverage: { source: "worker_h3_execution_ledger", read_window: executionRows.length, truncated: false, unavailable_is_not_zero: ledgerUnavailable, ...(ledgerUnavailable ? { ledger: { available: false, worker_http_status: 404, reason: "Worker execution ledger has no readable window on this Worker process" } } : { ledger: { available: true } }) } });
    }
    if (path === "/api/harness/jobs") return json({ jobs: [], cancellation: "unsupported" });
    if (path === "/api/work-episodes") return json({ episodes });
    if (path === "/api/work-intent/objectives") return json({ objectives: [{ id: "obj:synthetic:1", episode_id: episodes[0].id, text: "Return a JSON object with the answer to 19 + 23.", status: "confirmed", version: 1 }] });
    if (path === "/api/harness/executions" && method === "POST") {
      if (submitError) return apiError(submitError.status, submitError.message, submitError.code, submitError.detail);
      return submit ? json({ worker_result: { request_id: "wrq_abcdef123456", status: "AWAITING_ACCEPTANCE", output: "{\"answer\":42}" } }) : apiError(503, "Worker unavailable");
    }
    return apiError(404, `Unhandled ${method} ${path}`);
  });
}

describe("Mission Harness", () => {
  it("shows a fail-closed cultivation operator plan and permits only read-only source preflight", async () => {
    const user = userEvent.setup();
    const calls = mocks();
    renderRoute(<Routes><Route path="/harness" element={<HarnessPage />} /></Routes>, "/harness?tab=cultivation");
    expect(await screen.findByText(/1 generation \(DeepSeek V4\.1 Flash\) \+ 3 independent evaluations/)).toBeInTheDocument();
    expect(screen.getByText(/not authorized/)).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Check registered source binding (read only)" }));
    expect(await screen.findByText(/Source preflight: preflight_only/)).toBeInTheDocument();
    expect(await screen.findByText(/Explain durable spend decisions and recovery/)).toBeInTheDocument();
    expect(calls.some((call) => call.path === "/api/harness/cultivation/preflight" && call.method === "POST")).toBe(true);
    expect(calls.some((call) => call.path === "/api/harness/executions" && call.method === "POST")).toBe(false);
  });

  it("shows source-labelled project understanding and the candidate-only book gate", async () => {
    mocks();
    renderRoute(<Routes><Route path="/harness" element={<HarnessPage />} /></Routes>, "/harness?tab=project%20understanding");
    expect(await screen.findAllByText("Unknown: no confirmed owner charter")).toHaveLength(2);
    expect(await screen.findByText("Teach the principles of harness engineering.")).toBeInTheDocument();
    expect(screen.getByText("programme_owner_confirmation · revision 1.0.0 · source doc 27")).toBeInTheDocument();
    expect(screen.getByText("Authoritative book purpose: confirmed.")).toBeInTheDocument();
    expect(screen.getByText("Permitted effect: candidate_artifact. Live execution: requires_har02b_authorization.")).toBeInTheDocument();
    expect(screen.getAllByText(/not authoritative intent/).length).toBeGreaterThan(0);
  });

  it("loads the Worker strategy catalogue and shows qualification as unasserted", async () => {
    mocks();
    renderRoute(<Routes><Route path="/harness" element={<HarnessPage />} /></Routes>, "/harness?tab=strategies");
    expect(await screen.findByText("Worker behavior for adaptive.v1")).toBeInTheDocument();
    expect(screen.getAllByText("not_asserted_by_catalogue").length).toBeGreaterThan(0);
  });

  it("previews and submits an explicitly confirmed bounded Work Outcome request", async () => {
    const user = userEvent.setup();
    const calls = mocks();
    vi.stubGlobal("confirm", vi.fn(() => true));
    renderRoute(<Routes><Route path="/harness" element={<HarnessPage />} /></Routes>, "/harness?tab=execute");
    expect(await screen.findByText(/Return a JSON object with the answer/)).toBeInTheDocument();
    await user.type(screen.getByLabelText("Human actor"), "Owner");
    await user.type(screen.getByLabelText("Authorization note"), "Authorized synthetic task");
    await user.click(screen.getByRole("button", { name: "Review and authorize execution" }));
    await waitFor(() => expect(calls.some((call) => call.path === "/api/harness/executions" && call.method === "POST")).toBe(true));
    const request = calls.find((call) => call.path === "/api/harness/executions" && call.method === "POST")?.body as Record<string, unknown>;
    expect(request.strategy_id).toBe("adaptive.v1");
    expect(request.normalization_policy).toBe("json-fence.v1");
    expect(request.episode_id).toBe(episodes[0].id);
    expect(request.objective_id).toBe("obj:synthetic:1");
    expect(await screen.findByText("AWAITING_ACCEPTANCE")).toBeInTheDocument();
  });

  it("does not mark HARNESS_02B_REQUIRED as an ambiguous dispatch", async () => {
    const user = userEvent.setup();
    mocks({ submitError: { status: 409, code: "HARNESS_02B_REQUIRED", message: "Live execution requires HARNESS-02B." } });
    vi.stubGlobal("confirm", vi.fn(() => true));
    renderRoute(<Routes><Route path="/harness" element={<HarnessPage />} /></Routes>, "/harness?tab=execute");
    expect(await screen.findByText(/Return a JSON object with the answer/)).toBeInTheDocument();
    await user.type(screen.getByLabelText("Human actor"), "Owner");
    await user.type(screen.getByLabelText("Authorization note"), "Authorized synthetic task");
    await user.click(screen.getByRole("button", { name: "Review and authorize execution" }));
    expect(await screen.findByText("Live execution requires HARNESS-02B.")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Review and authorize execution" })).toBeEnabled();
  });

  it("inspects the existing envelope before resolving a duplicate submission", async () => {
    const user = userEvent.setup();
    const executionRows = [{ request_id: "wrq_existing", operation_id: "we:prior1234567890", status: "AWAITING_ACCEPTANCE",
      mission_correlation: { status: "verified", envelope_id: "we:prior1234567890" } }];
    mocks({ submitError: { status: 409, code: "DUPLICATE_SUBMISSION", message: "Duplicate submission.", detail: { envelope_id: "we:prior1234567890" } }, executionRows });
    vi.stubGlobal("confirm", vi.fn(() => true));
    renderRoute(<Routes><Route path="/harness" element={<HarnessPage />} /></Routes>, "/harness?tab=execute");
    expect(await screen.findByText(/Return a JSON object with the answer/)).toBeInTheDocument();
    await user.type(screen.getByLabelText("Human actor"), "Owner");
    await user.type(screen.getByLabelText("Authorization note"), "Authorized synthetic task");
    await user.click(screen.getByRole("button", { name: "Review and authorize execution" }));
    expect(await screen.findByText(/Duplicate submission inspected: the existing Worker result is shown below/)).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Review and authorize execution" })).toBeEnabled();
  });

  it("carries exact project scope from the project Harness into the launch request", async () => {
    const user = userEvent.setup();
    const calls = mocks();
    vi.stubGlobal("confirm", vi.fn(() => true));
    renderRoute(<Routes><Route path="/harness" element={<HarnessPage projectKey="synthetic" />} /></Routes>, "/harness?tab=execute");
    expect(await screen.findByText(/Return a JSON object with the answer/)).toBeInTheDocument();
    await user.type(screen.getByLabelText("Human actor"), "Owner");
    await user.type(screen.getByLabelText("Authorization note"), "Authorized project task");
    await user.click(screen.getByRole("button", { name: "Review and authorize execution" }));
    await waitFor(() => expect(calls.some((call) => call.path === "/api/harness/executions" && call.method === "POST")).toBe(true));
    const request = calls.find((call) => call.path === "/api/harness/executions" && call.method === "POST")?.body as Record<string, unknown>;
    expect(request.project_key).toBe("synthetic");
  });

  it("does not label executions comparable when temperature and reasoning conditions are unknown", async () => {
    const executionRows = ["direct.v1", "adaptive.v1"].map((strategy, index) => ({
      request_id: `wrq_compare_${index}`, task_id: "obj:synthetic:1", episode_id: "ep:synthetic:1",
      mission_correlation: { status: "verified", episode_id: "ep:synthetic:1", objective_id: "obj:synthetic:1" },
      strategy_execution: { strategy: { key: strategy } },
      requested: { engine: "model", policy: "local", timeout_ms: 30000, max_output_tokens: 256, data_policy: "local_only", temperature: null, reasoning_effort: null },
      resolved: { selected_executor: "model", resolved_model_route: "local-free" },
    }));
    mocks({ executionRows });
    renderRoute(<Routes><Route path="/harness" element={<HarnessPage />} /></Routes>, "/harness?tab=experiments");
    expect(await screen.findByText("Repeated or unmatched execution; comparison not established")).toBeInTheDocument();
  });

  it("labels Worker episode identity as unverified in the Decisions view", async () => {
    const executionRows = [{ request_id: "wrq_unlinked", task_id: "obj:foreign", episode_id: "ep:foreign",
      episode_link: "caller_supplied_unverified", mission_correlation: { status: "unmatched" },
      strategy_execution: { strategy: { key: "adaptive.v1" }, validation: { decisions: [{ selected_action: "ABSTAIN", outcome: "applied" }] } } }];
    mocks({ executionRows });
    renderRoute(<Routes><Route path="/harness" element={<HarnessPage />} /></Routes>, "/harness?tab=decisions");
    expect(await screen.findByText(/Worker episode unverified/)).toBeInTheDocument();
  });

  it("keeps Worker disconnection visible while leaving navigation usable", async () => {
    mocks({ disconnected: true });
    renderRoute(<Routes><Route path="/harness" element={<HarnessPage />} /></Routes>, "/harness");
    expect(await screen.findByText(/Worker unavailable/)).toBeInTheDocument();
    expect(screen.getByRole("tab", { name: "Strategies" })).toBeEnabled();
    expect(screen.getByRole("tab", { name: "Execute" })).toBeEnabled();
  });

  it("shows an empty project history with counts instead of an error", async () => {
    mocks();
    renderRoute(<Routes><Route path="/projects/:id" element={<ProjectHarnessPanel projectKey="jev" />} /></Routes>, "/projects/jev");
    expect(await screen.findByText("No Harness executions recorded")).toBeInTheDocument();
    expect(screen.getByText("Open project Harness history")).toBeInTheDocument();
  });

  it("shows Worker unavailability instead of zero executions when the ledger is unreadable", async () => {
    mocks({ ledgerUnavailable: true });
    renderRoute(<Routes><Route path="/projects/:id" element={<ProjectHarnessPanel projectKey="jev" />} /></Routes>, "/projects/jev");
    expect(await screen.findByText(/Worker is currently unavailable/)).toBeInTheDocument();
    expect(screen.queryByText("No Harness executions recorded")).not.toBeInTheDocument();
  });

  it("shows unknown projects as unknown instead of an empty history", async () => {
    mocks({ executionsError: { status: 404, message: "Unknown project 'nope': no such project in the Mission registry" } });
    renderRoute(<Routes><Route path="/projects/:id" element={<ProjectHarnessPanel projectKey="nope" />} /></Routes>, "/projects/nope");
    expect(await screen.findByText(/Unknown project/)).toBeInTheDocument();
  });
});
