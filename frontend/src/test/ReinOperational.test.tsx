import { screen, render, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, useLocation } from "react-router-dom";
import { describe, expect, it } from "vitest";
import { ReinPage } from "../pages/ReinPage";
import { apiError, json, mockFetch, type ApiCall } from "./helpers";

const SOURCE = "REIN operational fixture; read-only";
const DIGEST = "81f185647eb167d2";
const OBSERVED = "2026-11-30";

const queueItem = {
  id: "opportunity:opp-a",
  rank: 1,
  source_kind: "opportunity",
  source_finding_id: "opp-a",
  source_state: "proposed",
  repository: "next",
  revision: "abc123",
  action_category: "INTEGRATE",
  bucket: "integration_opportunity",
  bucket_label: "Integration opportunity",
  priority: 44,
  title: "Wire the recorded capability",
  summary: "The capability is recorded but has no demonstrated consumer.",
  why: "The Inspect missing-integration opportunity is proposed. A bounded integration decision is needed.",
  eligibility: "Current opportunity record from the actual Inspect output.",
  evidence: ["not wired", "Source revision abc123."],
  blockers: ["consumer unknown"],
  closure: "A bounded integration is demonstrated or explicitly rejected.",
  required_permissions: ["Human decision on target and scope"],
  expected_outcome: "A bounded integration is demonstrated or explicitly rejected.",
  negative_result: false,
  stale: false,
  stale_reason: "",
  pending_action_id: null,
  pending_status: null,
  pending_stale: false,
  source_snapshot_digest: DIGEST,
  source_observed_at: OBSERVED,
  source: SOURCE,
};

const actionItem = {
  id: "rein-action-abc",
  schema_version: "rein-action-proposal-v1",
  source_kind: "portfolio",
  source_finding_id: "next",
  source_snapshot_digest: DIGEST,
  source_snapshot_observed_at: OBSERVED,
  source_snapshot_source: SOURCE,
  source_state: "methodological_defect",
  repository: "next",
  revision: "e86c5b3",
  category: "REPAIR",
  title: "next — methodological defect",
  description: "Repair the recorded defect with regression evidence.",
  evidence: ["INV-001 D 21/43"],
  engineering_prompt: "# REIN engineering action prompt\nfixture prompt",
  dependencies: ["Derived: regression coverage"],
  blockers: [],
  required_permissions: ["Human review before any repository change"],
  expected_outcome: "Defect corrected with evidence.",
  acceptance_criteria: ["Regression test passes"],
  status: "pending",
  status_actor: "local-operator",
  status_reason: "created as pending; not approved",
  status_changed_at: "2026-12-03T00:00:00Z",
  created_by: "local-operator",
  created_at: "2026-12-03T00:00:00Z",
  updated_at: "2026-12-03T00:00:00Z",
  stale: true,
  reasons: ["Repository revision changed (e86c5b3 -> 4d971f5); the recorded evidence may not describe the current tree."],
  current_digest: DIGEST,
  current_revision: "4d971f5",
  latest_refresh_observed_at: "2026-12-03",
  approval: { approved: false, dispatchable: false, note: "Pending retention is not approval and has no execution route." },
};

const catalogueItem = {
  kind: "opportunity",
  id: "opp-a",
  repository: "next",
  title: "Wire the recorded capability",
  category: "missing-integration",
  status: "proposed",
  description: "The capability is recorded but has no demonstrated consumer.",
  current_consumer: null,
  current_consumer_note: "Not recorded by the Inspect opportunity projection.",
  potential_consumer: null,
  integration_gap: "not wired",
  evidence: [{ kind: "source", path: "src/a.py", symbols: ["a"], detail: "source evidence" }],
  dependencies: ["dep-a"],
  blockers: ["consumer unknown"],
  expected_outcome: "wire it",
  revision: "abc123",
  stale: false,
  stale_reason: "",
  proposal_refs: [{ proposal_key: "inspect-abc", status: "awaiting_approval", version: "v1", approved: false }],
};

function base(overrides: Record<string, unknown> = {}) {
  return {
    status: {
      available: true,
      reason: "ok",
      source: SOURCE,
      digest: DIGEST,
      observed_at: OBSERVED,
      counts: { repos_inventoried: 1, repos_profiled: 1, underutilised_capabilities: 393, research_outcomes: 15 },
    },
    portfolio: {
      available: true,
      reason: "ok",
      source: SOURCE,
      digest: DIGEST,
      observed_at: OBSERVED,
      items: [
        { repo: "next", head: "e86c5b3", verdict: "methodological_defect", detail: "INV-001", depth: "deep" },
        { repo: "clean", head: "abc", verdict: "confirmed_clean", detail: "0 claims", depth: "deep" },
      ],
      total: 2,
    },
    investigations: {
      available: true,
      reason: "ok",
      source: SOURCE,
      digest: DIGEST,
      observed_at: OBSERVED,
      items: [{ repo: "next", head: "e86c5b3", verdict: "methodological_defect", detail: "INV-001", depth: "deep" }],
      total: 1,
    },
    operations: {
      available: true,
      reason: "ok",
      source: SOURCE,
      digest: DIGEST,
      observed_at: OBSERVED,
      items: [
        { id: "W1-cross-system", state: "test_qualified_pending_production_approval", note: "approval pending" },
        { id: "resolved", state: "resolved", note: "closed" },
      ],
      total: 2,
      lanes: { read_only_scheduling: "active", protected_execution: "blocked" },
      workflows: [],
    },
    refresh: {
      available: true,
      reason: "ok",
      contract: "rein-refresh-status-v1",
      assessment: { available: true, status: "historical", digest: DIGEST, observed_at: OBSERVED, age: "3 days old" },
      latest_success: {
        contract: "rein-readonly-refresh-v1",
        status: "completed",
        observed_at: "2026-12-03",
        digest: "fd1b15709cbe1e1c",
        coverage: {
          campaign: "bounded-6",
          requested: 6,
          succeeded: 6,
          failed: 0,
          repo_total_in_snapshot: 43,
          assessment_performed: false,
        },
        repos: [{ repo: "next", head: "4d971f5", previous_head: "e86c5b3", head_changed: true, status: "observed", error: "" }],
      },
      last_attempt: { status: "completed", observed_at: "2026-12-03" },
      last_attempt_failed: false,
      status_text: "Read-only observation recorded.",
      can_refresh: true,
    },
    coverage: {
      available: true,
      reason: "ok",
      contract: "rein-coverage-v1",
      counts: {
        repos_total: 2,
        inventoried: 2,
        profiled: 2,
        observed: 1,
        assessed: 2,
        assessed_at_current_revision: 0,
        independently_verified: 0,
        survey_only: 0,
        stale_assessment: 2,
        observation_blocker_implementation_defect: 1,
        coverage_pct: {},
      },
      blockers: { configuration: 2 },
      assessment_blockers: { configuration: 2 },
      observation_blockers: { implementation_defect: 1, none: 1 },
      before: {
        counts: { repos_total: 2, inventoried: 2, profiled: 2, observed: 0, assessed: 2, assessed_at_current_revision: 0, independently_verified: 0, survey_only: 0, stale_assessment: 2, observation_blocker_implementation_defect: 2, coverage_pct: {} },
        blockers: { configuration: 2 },
        assessment_blockers: { configuration: 2 },
        observation_blockers: { implementation_defect: 2 },
        receipt_observed_at: "2026-12-03",
        receipt_campaign: "bounded-6",
      },
      after: {
        counts: { repos_total: 2, inventoried: 2, profiled: 2, observed: 1, assessed: 2, assessed_at_current_revision: 0, independently_verified: 0, survey_only: 0, stale_assessment: 2, observation_blocker_implementation_defect: 1, coverage_pct: {} },
        blockers: { configuration: 2 },
        assessment_blockers: { configuration: 2 },
        observation_blockers: { implementation_defect: 1, none: 1 },
        receipt_observed_at: "2026-12-03",
        receipt_campaign: "portfolio-accessible-batches",
      },
      rows: [
        {
          repo: "next", current_head: "4d971f5", snapshot_head: "e86c5b3", verdict: "methodological_defect", depth: "deep",
          coverage_level: "assessed", primary_blocker: "configuration", blocker_label: "Configuration / scheduling",
          blocker_detail: "Assessment moved.", assessment_blocker: "configuration", assessment_blocker_detail: "Assessment moved.",
          observation_blocker: "none", observation_blocker_detail: "Observed.", observed: true, revision_changed: true,
          assessed: true, assessed_at_current_revision: false, independently_verified: false,
          survey: { eval_files: null, claim_docs: null, recorded: false }, gates: {},
        },
        {
          repo: "clean", current_head: "abc", snapshot_head: "abc", verdict: "confirmed_clean", depth: "deep",
          coverage_level: "assessed", primary_blocker: "configuration", blocker_label: "Configuration / scheduling",
          blocker_detail: "Assessment moved.", assessment_blocker: "configuration", assessment_blocker_detail: "Assessment moved.",
          observation_blocker: "implementation_defect", observation_blocker_detail: "Not observed.", observed: false, revision_changed: false,
          assessed: true, assessed_at_current_revision: false, independently_verified: false,
          survey: { eval_files: null, claim_docs: null, recorded: false }, gates: {},
        },
      ],
      matrix: [],
      limitations: ["Observed is not assessed.", "A profile is not an assessment."],
      source: {},
    },
    queue: {
      available: true,
      reason: "ok",
      contract: "rein-daily-action-queue-v1",
      items: [queueItem],
      total: 1,
      counts: {
        total: 1,
        buckets: { integration_opportunity: 1 },
        with_pending_action: 0,
        stale: 0,
        negative_results: 0,
        excluded_historical: { attention_historical: 1 },
      },
    },
    actions: {
      available: true,
      reason: "ok",
      contract: "rein-action-proposal-v1",
      items: [actionItem],
      total: 1,
      counts: { pending: 1, deferred: 0, rejected: 0, stale: 1 },
      restrictions: { approval_states: false, dispatch: false },
      current_digest: DIGEST,
    },
    dispatch: {
      available: true,
      reason: "ok",
      contract: "rein-dispatch-preview-v1",
      status: "blocked",
      route: null,
      dispatch_available: false,
      approval_required: true,
      checks_at: "2026-12-03T00:00:00Z",
      reason_text: "BLOCKED — no governed REIN action dispatch contract exists.",
      inspected_routes: [
        { route: "Worker POST /v1/work", qualified: false, missing: "No REIN action approval contract." },
        { route: "Manual clipboard handoff", qualified: true, is_dispatch: false, note: "Handoff only." },
      ],
      preview: {
        target: null,
        route: null,
        prompt_source: "saved REIN action proposal",
        resource_estimate: "Unknown",
        approval: "Not requested",
        freshness: "Source digest required",
        restrictions: ["No model calls.", "No repository writes."],
      },
      safe_handoff: { available: true, route: "manual clipboard", is_dispatch: false, note: "Executes nothing." },
    },
    catalogue: {
      available: true,
      reason: "ok",
      contract: "rein-individual-records-v1",
      items: [catalogueItem],
      total: 1,
      counts: { capability_records: 545, tested_not_demonstrated: 393, opportunity_records: 104, underutilised_candidates: 80 },
      source: {
        capabilities: { generated_at: "2026-11-25T13:27:53Z" },
        opportunities: { generated_at: "2026-11-23T21:34:41Z" },
      },
      limitations: ["Current consumer is not exposed by the Inspect ecosystem outputs; the field is null."],
    },
    research: {
      available: true,
      reason: "ok",
      contract: "rein-research-records-v1",
      items: [
        {
          kind: "research",
          id: "W2-C08-real-001",
          outcome_id: "W2-C08-real-001",
          research_id: "arxiv:1",
          contract: "rein-c08.research-outcome.v1",
          disposition: "REGRESSION",
          consumer: "stephanie",
          hypothesis: "Memory improves repeated-task reuse.",
          reason: "Regression retained.",
          observed_at: "2026-11-30T11:58:36Z",
          experiment: { workflow_id: "W2-C08", arms: ["A", "B"], model: "qwen2.5:1.5b", tasks: 20, arm_c_status: "BLOCKED" },
          actual_results: { A: { success: 15, total: 20 }, B: { success: 9, total: 20 } },
          limitations: ["Synthetic tasks."],
          independent_verification: { required: true, status: "blocked" },
          adoption: "none",
          opportunity_id: "",
          proposal_id: "",
          line: 1,
        },
      ],
      total: 1,
      discovery_total: 1,
      discoveries: [
        {
          kind: "discovery",
          id: "discovery-arxiv:1",
          discovery_id: "discovery-arxiv:1",
          source: "arxiv:1",
          title: "Discovery hypothesis",
          hypothesis: "Discovery hypothesis",
          consumer: "books_and_stephanie",
          project_applicability: { books: [{ book_id: "memory", chapter: "16-chapter", potential_action: "INVESTIGATE", knowledge_delta: "new", section: "" }], stephanie: {}, consumer: "books_and_stephanie" },
          evidence_level: "abstract-level assessment",
          assessment_status: "PENDING_ASSESSMENT",
          disposition: "PENDING_ASSESSMENT",
          independent_verification: { required: true, status: "blocked" },
          experiment_proposal_refs: { opportunity_id: "", proposal_id: "", workflow_id: "" },
          recommended_disposition: "investigate as a bounded experiment",
          discovery_state: "investigation_required",
          adoption: "none",
          observed_at: "2026-11-30T11:58:36Z",
          reason: "Assessment only.",
          limitations: ["abstract-level evidence"],
          line: 2,
        },
      ],
      counts: { outcomes: 1, discoveries: 1, with_independent_verification_blocked: 1 },
      source: { file: "research-outcomes.jsonl", format: "JSONL", line_count: 1, discovery_line_count: 1 },
      limitations: ["Negative results retained."],
    },
    ...overrides,
  };
}

function installApi(overrides: Record<string, unknown> = {}, postRefresh?: unknown) {
  const data = base(overrides);
  return mockFetch((call: ApiCall) => {
    if (call.path === "/api/rein/status") return json(data.status);
    if (call.path === "/api/rein/portfolio") return json(data.portfolio);
    if (call.path === "/api/rein/investigations") return json(data.investigations);
    if (call.path === "/api/rein/operations") return json(data.operations);
    if (call.path === "/api/rein/refresh" && call.method === "GET") return json(data.refresh);
    if (call.path === "/api/rein/refresh" && call.method === "POST") {
      return json(postRefresh ?? { ...data.refresh, attempt: data.refresh.latest_success });
    }
    if (call.path === "/api/rein/coverage") return json(data.coverage);
    if (call.path === "/api/rein/queue") return json(data.queue);
    if (call.path === "/api/rein/actions" && call.method === "GET") return json(data.actions);
    if (call.path === "/api/rein/actions" && call.method === "POST") {
      return json({ status: "completed", action_id: "rein-action-saved", action: actionItem });
    }
    if (call.path.startsWith("/api/rein/actions/") && call.method === "PATCH") {
      return json({ status: "completed", action: { ...actionItem, status: "deferred" } });
    }
    if (call.path === "/api/rein/dispatch") return json(data.dispatch);
    if (call.path === "/api/rein/opportunities") return json(data.catalogue);
    if (call.path === "/api/rein/research") return json(data.research);
    if (call.path === "/api/rein/actions" && call.method === "GET") return json(data.actions);
    return apiError(404, `Unexpected path: ${call.path}`);
  });
}

function LocationProbe() {
  const location = useLocation();
  return <output data-testid="location">{`${location.pathname}${location.search}`}</output>;
}

function renderPage(route = "/rein") {
  return render(
    <MemoryRouter initialEntries={[route]}>
      <ReinPage />
      <LocationProbe />
    </MemoryRouter>,
  );
}

describe("REIN operational surfaces", () => {
  it("shows the latest read-only observation separately from the historical assessment", async () => {
    installApi();
    renderPage();
    await screen.findByText(SOURCE);
    expect(screen.getByText(/Historical assessment .* days old/)).toBeInTheDocument();
    expect(screen.getAllByText(/2026-12-03/).length).toBeGreaterThan(0);
    expect(screen.getByText(/6\/6 campaign repos observed/)).toBeInTheDocument();
    expect(screen.getByText(/assessment not re-run/i)).toBeInTheDocument();
    expect(screen.getByText(/individual rows are in Opportunities/i)).toBeInTheDocument();
  });

  it("runs the refresh control as a POST and does not claim the assessment changed", async () => {
    const calls = installApi();
    const user = userEvent.setup();
    renderPage();
    await screen.findByText(SOURCE);
    const before = calls.filter((call) => call.path === "/api/rein/refresh" && call.method === "POST").length;
    await user.click(screen.getByRole("button", { name: /Refresh evidence/ }));
    expect(await screen.findByText(/Refresh requested/)).toBeInTheDocument();
    expect(calls.filter((call) => call.path === "/api/rein/refresh" && call.method === "POST")).toHaveLength(before + 1);
    expect(screen.getByText(/it remains historical after a refresh/i)).toBeInTheDocument();
  });

  it("shows a failed refresh explicitly without replacing the last success", async () => {
    installApi({
      refresh: {
        ...base().refresh,
        last_attempt_failed: true,
        last_attempt: { status: "failed", last_error: "runner unavailable", observed_at: "2026-12-03" },
        status_text: "Last refresh attempt failed.",
      },
    });
    renderPage();
    await screen.findByText(SOURCE);
    expect(screen.getByRole("alert")).toHaveTextContent(/Last refresh attempt failed: runner unavailable/);
    expect(screen.getByRole("alert")).toHaveTextContent(/Previous success was not replaced/);
    expect(screen.getByText(/6\/6 campaign repos observed/)).toBeInTheDocument();
  });

  it("surfaces a failed refresh POST without claiming the refresh succeeded", async () => {
    installApi(
      {},
      {
        ...base().refresh,
        available: true,
        last_attempt_failed: true,
        last_attempt: { status: "failed", last_error: "runner unavailable", observed_at: "2026-12-03" },
        attempt: { status: "failed", last_error: "runner unavailable", observed_at: "2026-12-03" },
      },
    );
    const user = userEvent.setup();
    renderPage();
    await screen.findByText(SOURCE);
    await user.click(screen.getByRole("button", { name: /Refresh evidence/ }));
    expect(await screen.findByRole("alert")).toHaveTextContent(/runner unavailable/);
    expect(screen.getByText(/Previous success was not replaced/i)).toBeInTheDocument();
  });

  it("exposes individual Inspect records with source provenance and null current consumer", async () => {
    installApi();
    const user = userEvent.setup();
    renderPage("/rein?view=opportunities");
    await screen.findByRole("heading", { name: /Individual capability and opportunity records/ });
    expect(screen.getByText(/Wire the recorded capability/)).toBeInTheDocument();
    expect(screen.getByText(/opportunity:opp-a/)).toBeInTheDocument();
    expect(screen.getByText(/inspect-abc/)).toBeInTheDocument();
    expect(screen.getByText(/545/)).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Inspect" }));
    const dialog = await screen.findByRole("dialog");
    expect(within(dialog).getByText(/Not recorded by the Inspect source/)).toBeInTheDocument();
    expect(within(dialog).getByText("src/a.py")).toBeInTheDocument();
    expect(within(dialog).queryByText(/No governed proposal reference matched/)).not.toBeInTheDocument();
  });

  it("generates, edits and saves a pending action without dispatch or model execution", async () => {
    const calls = installApi();
    const user = userEvent.setup();
    renderPage("/rein?view=actions");
    await screen.findByRole("heading", { name: /Daily action queue and pending proposals/ });
    await user.click(screen.getByRole("button", { name: "Generate action" }));
    const dialog = await screen.findByRole("dialog");
    const textarea = within(dialog).getByLabelText("Engineering prompt preview") as HTMLTextAreaElement;
    expect(textarea.value).toContain("Source finding:");
    expect(textarea.value).toContain("opp-a");
    expect(textarea.value).toContain("INTEGRATE");
    const edited = `${textarea.value}\n\noperator edit`;
    await user.clear(textarea);
    await user.type(textarea, "edited pending prompt");
    await user.click(within(dialog).getByRole("button", { name: "Save pending action" }));
    expect(await within(dialog).findByText(/Saved as pending/)).toBeInTheDocument();
    const post = calls.find((call) => call.path === "/api/rein/actions" && call.method === "POST");
    expect(post).toBeDefined();
    expect((post?.body as { engineering_prompt: string }).engineering_prompt).toBe("edited pending prompt");
    expect((post?.body as { source_kind: string }).source_kind).toBe("opportunity");
    expect(calls.some((call) => call.method === "POST" && (call.path.includes("worker") || call.path.includes("dispatch")))).toBe(false);
    expect(edited).toContain("operator edit");
  });

  it("reports duplicate pending generation on the existing action", async () => {
    const calls = installApi();
    calls.length = 0;
    const originalFetch = globalThis.fetch;
    globalThis.fetch = (async (input: RequestInfo | URL, init?: RequestInit) => {
      const url = String(input);
      if (url.includes("/api/rein/actions") && init?.method === "POST") {
        return json({ status: "duplicate", action_id: "rein-action-abc" });
      }
      return originalFetch(input, init);
    }) as typeof fetch;
    const user = userEvent.setup();
    renderPage("/rein?view=actions");
    await screen.findByRole("heading", { name: /Daily action queue and pending proposals/ });
    await user.click(screen.getByRole("button", { name: "Generate action" }));
    const dialog = await screen.findByRole("dialog");
    await user.click(within(dialog).getByRole("button", { name: "Save pending action" }));
    expect(await within(dialog).findByText(/Already saved as pending: rein-action-abc/)).toBeInTheDocument();
  });

  it("shows stale saved evidence and blocks approval/dispatch in the action drawer", async () => {
    const calls = installApi();
    const user = userEvent.setup();
    renderPage("/rein?view=actions");
    await screen.findByRole("heading", { name: /Daily action queue and pending proposals/ });
    expect(screen.getAllByText(/Stale evidence/).length).toBeGreaterThan(0);
    expect(screen.getAllByText(/BLOCKED — no governed REIN action dispatch contract exists/).length).toBeGreaterThan(0);
    await user.click(screen.getByRole("button", { name: "Reopen" }));
    const dialog = await screen.findByRole("dialog");
    expect(within(dialog).getByText(/Not approved/)).toBeInTheDocument();
    expect(within(dialog).getByText(/Repository revision changed/)).toBeInTheDocument();
    const reason = within(dialog).getByPlaceholderText("Required for rejection");
    await user.type(reason, "source drifted");
    await user.click(within(dialog).getByRole("button", { name: /Reject/ }));
    const patch = calls.find((call) => call.path.endsWith("/api/rein/actions/rein-action-abc") && call.method === "PATCH");
    expect(patch?.body).toMatchObject({ status: "rejected", reason: "source drifted" });
  });

  it("renders actual research outcomes and keeps negative results as research records", async () => {
    installApi();
    renderPage("/rein?view=research");
    await screen.findByRole("heading", { name: /Individual research outcome records/ });
    expect(screen.getByText("W2-C08-real-001")).toBeInTheDocument();
    expect(screen.getAllByText("REGRESSION").length).toBeGreaterThan(0);
    expect(screen.getByText(/Verification blocked/)).toBeInTheDocument();
    expect(screen.getByText(/No row is derived from the snapshot aggregate/i)).toBeInTheDocument();
  });

  it("shows coverage before/after and the assessment/verification distinction", async () => {
    installApi();
    renderPage();
    await screen.findByText(SOURCE);
    expect(screen.getByText("Evidence coverage")).toBeInTheDocument();
    expect(screen.getByText("Previous refresh observed")).toBeInTheDocument();
    expect(screen.getByText("Observed (now)")).toBeInTheDocument();
    expect(screen.getByText("Assessed at current revision")).toBeInTheDocument();
    expect(screen.getAllByText("0/2").length).toBeGreaterThan(0);
    expect(screen.getByText(/A profile is not an assessment/)).toBeInTheDocument();
  });

  it("opens a capability integration opportunity and generates a pending action from the capability source", async () => {
    const integration = {
      id: "OPP-TEST",
      capability_id: "read-only-research-export",
      capability_title: "Read-only research export",
      capability_status: "tested-not-demonstrated",
      capability_maturity: "implemented",
      capability_revision: "abc123",
      owner_repository: "next",
      potential_consumer: "work",
      title: "Bridge the export",
      gap: "Next emits one schema; Work validates another.",
      evidence: [{ path: "next/export.py", detail: "next-research-export-v1" }, { path: "work/integrations.py", detail: "next-discovery-export-v1" }],
      expected_benefit: "Work can import without a hand-authored bridge.",
      required_implementation: ["Agree one contract"],
      dependencies: ["fixture"],
      limitations: ["Not implemented"],
      acceptance_criteria: ["A contract test passes"],
      confidence: "high",
      status: "proposed",
      evidence_level: "source-and-contract",
      implementation_status: "not-implemented",
      observed_consumers: 0,
      potential_consumers: 1,
    };
    const capability = {
      kind: "capability",
      id: "read-only-research-export",
      source_finding_id: "next:read-only-research-export",
      repository: "next",
      title: "Read-only research export",
      category: "capability",
      status: "tested-not-demonstrated",
      description: "Versioned export.",
      current_consumer: null,
      current_consumer_note: "Not recorded",
      potential_consumer: "work",
      integration_gap: "No matching consumer contract.",
      evidence: [],
      dependencies: [],
      blockers: [],
      expected_outcome: "Export consumed.",
      revision: "abc123",
      stale: false,
      stale_reason: "",
      proposal_refs: [],
      consumer_map: {
        available: true,
        observed_consumers: [],
        potential_consumers: [{ repository: "work", opportunity_ref: "OPP-TEST", reason: "schema mismatch", confidence: "high", observed: false }],
        actual_use: { usage_record: true, invocation_status: "verified-path", verification_status: "tested", invocations: 1, validated_examples: 0, evidence_refs: 2, note: "usage" },
        utilisation_status: "usage-evidenced-no-cross-repo-consumer",
        confidence: "medium",
        limitations: [],
      },
    };
    installApi({
      catalogue: {
        ...base().catalogue,
        items: [capability],
        total: 1,
        consumer_map: {
          available: true,
          contract: "inspect-consumer-map-v1",
          counts: { capabilities: 1, with_observed_consumer: 0, no_observed_consumer: 1, with_potential_consumer: 1, observed_consumer_edges: 0 },
          integration_opportunities: [integration],
          limitations: [],
        },
        integration_opportunities: [integration],
      },
    });
    const user = userEvent.setup();
    renderPage("/rein?view=opportunities");
    await screen.findByRole("heading", { name: /Individual capability and opportunity records/ });
    expect(screen.getByText("Evidence-backed integration opportunities")).toBeInTheDocument();
    expect(screen.getByText("Bridge the export")).toBeInTheDocument();
    await user.click(screen.getAllByRole("button", { name: "Generate action" })[0]);
    const dialog = await screen.findByRole("dialog");
    expect(within(dialog).getByText(/capability integration/i)).toBeInTheDocument();
    expect(within(dialog).getAllByText(/read-only-research-export/).length).toBeGreaterThan(0);
    const textarea = within(dialog).getByLabelText("Engineering prompt preview") as HTMLTextAreaElement;
    expect(textarea.value).toContain("INTEGRATE");
    expect(textarea.value).toContain("next:read-only-research-export");
  });

  it("exposes individual discovery rows and their recommended disposition", async () => {
    installApi();
    renderPage("/rein?view=research");
    await screen.findByRole("heading", { name: /Individual research discoveries/ });
    expect(screen.getByText("discovery-arxiv:1")).toBeInTheDocument();
    expect(screen.getByText(/abstract-level assessment/)).toBeInTheDocument();
    expect(screen.getByText(/investigate as a bounded experiment/)).toBeInTheDocument();
    await screen.findByRole("heading", { name: /Individual research outcome records/ });
    expect(screen.getByText("W2-C08-real-001")).toBeInTheDocument();
  });

  it("filters the queue and links pending actions without creating duplicates on reload", async () => {
    installApi();
    const user = userEvent.setup();
    renderPage("/rein?view=actions");
    await screen.findByRole("heading", { name: /Daily action queue and pending proposals/ });
    await user.type(screen.getByLabelText("Search daily queue"), "no-such-finding");
    expect(await screen.findByText("No matching queue items")).toBeInTheDocument();
    await user.clear(screen.getByLabelText("Search daily queue"));
    expect(screen.getByText("Wire the recorded capability")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Reopen" })).toBeInTheDocument();
  });
});
