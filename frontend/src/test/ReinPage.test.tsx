import { fireEvent, screen, render, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, useLocation } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import { ReinPage } from "../pages/ReinPage";
import { apiError, json, mockFetch } from "./helpers";

type EnvelopeOverrides = {
  status?: Record<string, unknown>;
  portfolio?: Record<string, unknown>;
  investigations?: Record<string, unknown>;
  operations?: Record<string, unknown>;
};

const SOURCE = "REIN fixture snapshot; read-only acceptance";
const DIGEST = "81f185647eb167d2";
const OBSERVED = daysAgo(3);

function daysAgo(days: number): string {
  const date = new Date();
  date.setUTCDate(date.getUTCDate() - days);
  return date.toISOString().slice(0, 10);
}

const counts = {
  repos_inventoried: 3,
  repos_profiled: 3,
  confirmed_defects: 1,
  integration_limitations: 1,
  repairs_pending: 0,
  deferred_opportunities: 3,
  improvement_records: 26,
  underutilised_capabilities: 393,
  workflows_attempted: 2,
  workflows_production_complete: 0,
  research_discoveries: 9,
  w2_experiments: 4,
  research_outcomes: 15,
  retrieval_eval_queries: 32,
};

const portfolioItems = [
  {
    repo: "alpha",
    head: "aaa111",
    verdict: "inventoried",
    detail: "eval_files=1 claim_docs=0",
    depth: "survey",
  },
  {
    repo: "next",
    head: "bbb222",
    verdict: "methodological_defect",
    detail: "INV-001 defect remains; repair approval pending",
    depth: "deep",
  },
  {
    repo: "translator",
    head: "ccc333",
    verdict: "confirmed_clean",
    detail: "0 claims",
    depth: "deep",
  },
];

const attentionItems = [
  {
    id: "W1-cross-system",
    state: "test_qualified_pending_production_approval",
    note: "Next and Writer test-only apply passed; production approval pending.",
  },
  {
    id: "v3-candidate",
    state: "blocked",
    note: "Independent reviewer unavailable; integration evidence remains blocked.",
  },
  {
    id: "stephanie-profiles",
    state: "resolved",
    note: "Current and target profiles reconciled; ecosystem integration not operational.",
  },
];

const workflows = [
  {
    id: "W1",
    workflow_id: "W1-fixture-001",
    name: "Research discovery -> governed book improvement",
    status: "test_qualified",
    steps: [
      { system: "next", state: "executed", evidence: "fixture discovery evidence" },
      { system: "writer", state: "completed", evidence: "fixture writer receipt" },
      { system: "mission", state: "recorded", evidence: "fixture workflow record" },
    ],
    blocker: "Production approval pending.",
  },
  {
    id: "W2-C08",
    workflow_id: "W2-C08-fixture",
    name: "Research -> bounded W2 experiment",
    status: "regression",
    steps: [
      { system: "research", state: "completed", evidence: "fixture research evidence" },
      { system: "worker", state: "not_invoked", evidence: "no implementation requested" },
    ],
    blocker: "Independent verification blocked.",
  },
];

function fixtures(overrides: EnvelopeOverrides = {}) {
  return {
    status: {
      available: true,
      reason: "ok",
      source: SOURCE,
      digest: DIGEST,
      observed_at: OBSERVED,
      counts,
      ...overrides.status,
    },
    portfolio: {
      available: true,
      reason: "ok",
      source: SOURCE,
      digest: DIGEST,
      observed_at: OBSERVED,
      items: portfolioItems,
      total: portfolioItems.length,
      ...overrides.portfolio,
    },
    investigations: {
      available: true,
      reason: "ok",
      source: SOURCE,
      digest: DIGEST,
      observed_at: OBSERVED,
      items: portfolioItems.filter((item) => item.verdict !== "inventoried"),
      total: 2,
      ...overrides.investigations,
    },
    operations: {
      available: true,
      reason: "ok",
      source: SOURCE,
      digest: DIGEST,
      observed_at: OBSERVED,
      items: attentionItems,
      total: attentionItems.length,
      lanes: {
        read_only_scheduling: "active",
        protected_execution: "qualified",
        hosted_investigation: "blocked",
      },
      workflows,
      ...overrides.operations,
    },
  };
}

function installApi(overrides: EnvelopeOverrides = {}) {
  const data = fixtures(overrides);
  return mockFetch((call) => {
    if (call.path === "/api/rein/status") return json(data.status);
    if (call.path === "/api/rein/portfolio") return json(data.portfolio);
    if (call.path === "/api/rein/investigations") return json(data.investigations);
    if (call.path === "/api/rein/operations") return json(data.operations);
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

async function waitForHeader() {
  await screen.findByText(SOURCE);
}

describe("ReinPage", () => {
  it("renders source metadata, reliable metrics, and the default overview", async () => {
    installApi();
    renderPage();
    await waitForHeader();

    expect(
      screen.getByRole("heading", { level: 1, name: "REIN — Portfolio Integrity & Improvement" }),
    ).toBeInTheDocument();
    expect(screen.getByText(DIGEST)).toBeInTheDocument();
    expect(screen.getByText(/3 days old/)).toBeInTheDocument();
    expect(screen.getByText(/read-only boundary/i)).toBeInTheDocument();
    expect(screen.getByRole("tab", { name: /Overview/ })).toHaveAttribute("aria-selected", "true");

    const repositories = screen.getByRole("button", { name: /Repositories inventoried/ });
    expect(within(repositories).getByText("3", { selector: ".rein-metric-value" })).toBeInTheDocument();
    const workflowsMetric = screen.getByRole("button", { name: /Workflows needing attention/ });
    expect(within(workflowsMetric).getByText("2", { selector: ".rein-metric-value" })).toBeInTheDocument();

    expect(screen.getByText(/Highest-priority open attention/)).toBeInTheDocument();
    expect(screen.getByText(/Individual opportunity and research inventories are not exposed/)).toBeInTheDocument();
    expect(screen.queryByText(/integrity score/i)).not.toBeInTheDocument();
  });

  it("keeps the selected tab in URL search state and honours a reloaded URL", async () => {
    installApi();
    const user = userEvent.setup();
    renderPage();
    await waitForHeader();

    await user.click(screen.getByRole("tab", { name: /Attention/ }));
    expect(screen.getByTestId("location")).toHaveTextContent("view=attention");
    expect(screen.getByRole("tab", { name: /Attention/ })).toHaveAttribute("aria-selected", "true");
    expect(
      await screen.findByRole("heading", { name: /Open findings, blockers and historical records/ }),
    ).toBeInTheDocument();

    await user.click(screen.getByRole("tab", { name: /Portfolio/ }));
    expect(screen.getByTestId("location")).toHaveTextContent("view=portfolio");
    expect(
      await screen.findByRole("heading", { name: /Repository inventory and recorded verdicts/ }),
    ).toBeInTheDocument();
  });

  it("defaults attention to open records and supports search plus group/state filters", async () => {
    installApi();
    const user = userEvent.setup();
    renderPage("/rein?view=attention");
    await screen.findByRole("heading", { name: /Open findings, blockers and historical records/ });

    expect(screen.getByRole("heading", { level: 4, name: "W1 Cross System" })).toBeInTheDocument();
    expect(screen.getByRole("heading", { level: 4, name: "V3 Candidate" })).toBeInTheDocument();
    expect(screen.queryByRole("heading", { level: 4, name: "Stephanie Profiles" })).not.toBeInTheDocument();

    await user.type(screen.getByLabelText("Search attention"), "integration");
    expect(screen.getByRole("heading", { level: 4, name: "V3 Candidate" })).toBeInTheDocument();
    expect(screen.queryByRole("heading", { level: 4, name: "W1 Cross System" })).not.toBeInTheDocument();
    expect(screen.getByTestId("location")).toHaveTextContent("aq=integration");

    await user.clear(screen.getByLabelText("Search attention"));
    await user.selectOptions(screen.getByLabelText("Attention group"), "historical");
    expect(screen.getByRole("heading", { level: 4, name: "Stephanie Profiles" })).toBeInTheDocument();
    expect(screen.getByTestId("location")).toHaveTextContent("ag=historical");

    await user.selectOptions(screen.getByLabelText("Attention state"), "test_qualified_pending_production_approval");
    expect(screen.getByRole("heading", { level: 4, name: "W1 Cross System" })).toBeInTheDocument();
    expect(screen.queryByRole("heading", { level: 4, name: "Stephanie Profiles" })).not.toBeInTheDocument();
    expect(screen.getByTestId("location")).toHaveTextContent("ag=all");
  });

  it("filters the sortable portfolio and preserves verdict semantics", async () => {
    installApi();
    const user = userEvent.setup();
    renderPage("/rein?view=portfolio");
    await screen.findByRole("heading", { name: /Repository inventory and recorded verdicts/ });

    expect(screen.getByText("Inventory only")).toBeInTheDocument();
    expect(screen.getByText("Inventory/profile only — not verified.")).toBeInTheDocument();
    expect(screen.getAllByText("Confirmed clean").length).toBeGreaterThan(0);

    await user.click(screen.getByRole("button", { name: "Repository" }));
    expect(screen.getByTestId("location")).toHaveTextContent("pdir=desc");

    await user.selectOptions(screen.getByLabelText("Portfolio verdict"), "methodological_defect");
    expect(screen.getByText("next")).toBeInTheDocument();
    expect(screen.queryByText("alpha")).not.toBeInTheDocument();
    expect(screen.getByTestId("location")).toHaveTextContent("pv=methodological_defect");

    await user.selectOptions(screen.getByLabelText("Portfolio verdict"), "");
    await user.type(screen.getByLabelText("Search portfolio"), "translator");
    expect(screen.getByText("translator")).toBeInTheDocument();
    expect(screen.queryByText("next")).not.toBeInTheDocument();
  });

  it("renders workflow stage states, classifications, blockers, and evidence", async () => {
    installApi();
    const user = userEvent.setup();
    renderPage("/rein?view=workflows");
    await screen.findByRole("heading", { name: /Recorded cross-system progression/ });

    expect(screen.getAllByText("executed").length).toBeGreaterThan(0);
    expect(screen.getAllByText("not_invoked").length).toBeGreaterThan(0);
    expect(screen.getAllByText("Test-qualified").length).toBeGreaterThan(0);
    expect(screen.getAllByText("Failed / regression").length).toBeGreaterThan(0);
    expect(screen.getByText("Production approval pending.")).toBeInTheDocument();
    expect(screen.getByText(/Source counts report 2 attempted and 0 production-complete/)).toBeInTheDocument();
    expect(screen.getByText(/No separate L0–L7 maturity field/)).toBeInTheDocument();

    await user.click(screen.getAllByText("Step evidence and workflow metadata")[0]);
    expect(screen.getByText("fixture discovery evidence")).toBeInTheDocument();
    expect(screen.getByText("W1-fixture-001")).toBeInTheDocument();
  });

  it("generates an editable prompt with no fetch or POST, then copies via the Clipboard API", async () => {
    const calls = installApi();
    const user = userEvent.setup();
    const writeText = vi.fn().mockResolvedValue(undefined);
    Object.defineProperty(navigator, "clipboard", {
      configurable: true,
      value: { writeText },
    });
    renderPage("/rein?view=attention");
    await screen.findByRole("heading", { name: /Open findings, blockers and historical records/ });

    const before = calls.length;
    const w1Row = screen.getByRole("heading", { level: 4, name: "W1 Cross System" }).closest("article");
    expect(w1Row).not.toBeNull();
    const promptButton = within(w1Row as HTMLElement).getByRole("button", { name: "Draft engineering prompt" });
    await user.click(promptButton);
    const dialog = await screen.findByRole("dialog");
    const textarea = within(dialog).getByLabelText("Engineering prompt preview") as HTMLTextAreaElement;

    expect(textarea.value).toContain("Source finding:");
    expect(textarea.value).toContain("W1-cross-system");
    expect(textarea.value).toContain(SOURCE);
    expect(textarea.value).toContain(DIGEST);
    expect(textarea.value).toContain("Derived category:** `REQUEST_APPROVAL`");
    expect(textarea.value).toContain("## Scope");
    expect(textarea.value).toContain("## Restrictions");
    expect(textarea.value).toContain("## Required tests and evidence");
    expect(textarea.value).toContain("## Completion criteria");
    expect(textarea.value).toContain("Save as a pending REIN action proposal");
    expect(textarea.value).toContain("Required tests and evidence");

    expect(calls.length).toBe(before);
    expect(calls.every((call) => call.method === "GET")).toBe(true);

    fireEvent.change(textarea, { target: { value: "edited prompt for copy" } });
    await user.click(within(dialog).getByRole("button", { name: "Copy prompt" }));
    expect(writeText).toHaveBeenCalledWith("edited prompt for copy");
    expect(await within(dialog).findByText("Copied to clipboard.")).toBeInTheDocument();
    expect(calls.every((call) => call.method === "GET")).toBe(true);
  });

  it("shows explicit unavailable states and never invents zeroes", async () => {
    installApi({
      status: { available: false, reason: "rein snapshot unavailable", counts: undefined, source: undefined, digest: undefined, observed_at: undefined },
      portfolio: { available: false, reason: "rein snapshot unavailable", items: [] },
      investigations: { available: false, reason: "rein snapshot unavailable", items: [] },
      operations: { available: false, reason: "rein snapshot unavailable", items: [], workflows: [], lanes: {} },
    });
    renderPage();
    await screen.findByText(/Snapshot metadata is unavailable/);

    expect(screen.queryByRole("button", { name: /Repositories inventoried/ })).not.toBeInTheDocument();
    expect(screen.queryByText("393")).not.toBeInTheDocument();
    expect(screen.getAllByText(/rein snapshot unavailable/i).length).toBeGreaterThan(0);
  });

  it("shows a partial-source message without fabricating workflow records", async () => {
    installApi({
      operations: {
        available: false,
        reason: "operations source unavailable",
        items: [],
        workflows: [],
        lanes: {},
      },
    });
    renderPage();
    await waitForHeader();
    expect(screen.getByText("Attention unavailable")).toBeInTheDocument();
    expect(screen.queryByText("No workflow blockers")).not.toBeInTheDocument();
  });

  it("renders a real API error with a retry control", async () => {
    const data = fixtures();
    mockFetch((call) => {
      if (call.path === "/api/rein/status") return apiError(503, "snapshot service unavailable");
      if (call.path === "/api/rein/portfolio") return json(data.portfolio);
      if (call.path === "/api/rein/investigations") return json(data.investigations);
      if (call.path === "/api/rein/operations") return json(data.operations);
      return apiError(404, "Unexpected path");
    });
    renderPage();
    expect(await screen.findByText("Could not load this view")).toBeInTheDocument();
    expect(screen.getAllByText("snapshot service unavailable").length).toBeGreaterThan(0);
    expect(screen.getByRole("button", { name: /Retry/ })).toBeInTheDocument();
  });

  it("shows explicit empty states for attention, portfolio, and workflows", async () => {
    installApi({
      portfolio: { available: true, reason: "ok", items: [], total: 0 },
      investigations: { available: true, reason: "ok", items: [], total: 0 },
      operations: { available: true, reason: "ok", items: [], workflows: [], lanes: {} },
    });
    const user = userEvent.setup();
    renderPage("/rein?view=attention");
    expect(await screen.findByText("No attention records")).toBeInTheDocument();
    await user.click(screen.getByRole("tab", { name: /Portfolio/ }));
    expect(await screen.findByText("No repository profiles")).toBeInTheDocument();
    await user.click(screen.getByRole("tab", { name: /Workflows/ }));
    expect(await screen.findByText("No workflow records")).toBeInTheDocument();
  });
});
