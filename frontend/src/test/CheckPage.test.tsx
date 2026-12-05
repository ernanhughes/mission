import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { CheckPage } from "../pages/CheckPage";
import type {
  CheckConfig,
  CheckFinding,
  CheckFindingDetail,
  CheckHistoryAnalytics,
  CheckOverview,
  CheckQualification,
  CheckRepair,
  CheckRepairDetail,
  CheckRepo,
  CheckRepoDetail,
  CheckReport,
  CheckRun,
  CheckStatus,
} from "../types/check";
import { apiError, json, mockFetch, renderRoute } from "./helpers";

const RUN: CheckRun = {
  id: "2026-11-30_154106",
  started_at: 1796034000,
  finished_at: 1796035600,
  duration_s: 1600,
  status: "completed",
  hours: 48,
  repos_discovered: 44,
  repos_reviewed: 8,
  findings: 18,
  fixed_verified: 1,
  pending: 2,
  unresolved: 15,
  tests_passed: 4,
  tests_failed: 0,
  tests_notrun: 0,
  ai_calls: 38,
  ai_cost_usd: "0.1217 (measured over 242 agent steps)",
  cost: { raw: "0.1217 (measured over 242 agent steps)", usd: 0.1217, measured: true, agent_steps: 242 },
  commits_reviewed: 54,
  files_reviewed: 93,
  repos_with_changes: 8,
  partial: true,
  partial_repos: ["alive"],
  report_available: true,
};

const FINDING: CheckFinding = {
  id: "CHK-AAAAAAAAAAAA",
  repo: "writer",
  rev: "abc123",
  severity: "HIGH",
  confidence: "high",
  design_question: 0,
  status: "OPEN",
  path: "writer/app.py",
  check_key: "scope-enforcement",
  title: "Consumer scope enforcement",
  lens: "security",
  first_seen: 1796034000,
  last_seen: 1796035000,
  attempts: 1,
  detail: "The consumer can read outside its declared scope.",
  reproduction: "Call the endpoint with a foreign project id.",
  repair_commit: null,
  repair_note: null,
  verify_note: null,
  run_id: "2026-11-30_154106",
  repair_state: "failed",
  repair_verified: false,
  repair_applied: false,
  is_design_question: false,
  is_high_confidence: true,
  is_low_confidence: false,
  status_history_available: false,
};

const PENDING_REPAIR: CheckRepair = {
  ...FINDING,
  id: "CHK-BBBBBBBBBBBB",
  title: "Repair candidate",
  status: "PENDING_APPLICATION",
  repair_state: "pending",
  repair_verified: true,
  repair_applied: false,
  repair_commit: "deadbee",
  repair_note: "Narrowed the scope check.",
  verify_note: "verifier PASS: regression test passes",
  state: "pending",
  verified: true,
  applied: false,
  candidate_branch: "check/2026-11-30_154106/writer",
  baseline_revision: "abc123",
  repair_revision: "deadbee",
  summary: "Narrowed the scope check.",
  verification: "verifier PASS: regression test passes",
};

const REPO: CheckRepo = {
  name: "writer",
  path: "C:\\Projects\\writer",
  branch: "main",
  head: "abc123",
  reachable: true,
  enabled: true,
  configured: true,
  included: true,
  mode: "repair-pending",
  priority: null,
  priority_note: "Check has no repository priority field.",
  last_review: 1796034000,
  last_review_run: "2026-11-30_154106",
  last_review_status: "completed",
  last_successful_review: 1796034000,
  review_status: "reviewed",
  coverage: { branch: "main", head: "abc123", commits: 10, packages: 5, files: 12, lenses: ["integrity"], partial: false, findings: 2, tests: null },
  recent_activity: { last_commit_at: 1796033000, last_commit_subject: "feat: writer change" },
  open_findings: 1,
  pending_repairs: 1,
  applied_repairs: 0,
  failed_repairs: 1,
  blocked_repairs: 0,
  last_seen: 1796035000,
  latest_execution_cost: null,
  latest_execution_cost_note: "Cost is per execution.",
  operational_status: "reachable",
};

const STATUS: CheckStatus = {
  available: true,
  detail: "ok",
  active_run: null,
  dispatch_pending: false,
  latest_run: RUN,
  progress: { available: false },
  configuration: {
    hours: 48,
    mode: "repair-pending",
    repair_auto: true,
    apply_to: [],
    model: "meta/muse-spark-1.3-contributor",
    backend: "opencode",
    configured_repositories: 8,
    budgets: {},
    scan_roots: ["C:\\Projects"],
    config_path: "C:\\Projects\\check\\ops\\daily.toml",
  },
  schedule: {
    supported: true,
    registered: true,
    enabled: true,
    state: "Enabled",
    task: "Check daily engineering review",
    next_run: "12/4/2026 5:00:00 AM",
    last_run: "12/3/2026 9:29:35 AM",
    last_result: "0",
    last_result_ok: true,
    run_as: "ernan",
  },
  attention: [
    {
      severity: "critical",
      kind: "high_severity_open",
      finding_id: FINDING.id,
      repo: FINDING.repo,
      title: FINDING.title,
      text: `CRITICAL open finding ${FINDING.id} in ${FINDING.repo}: ${FINDING.title}`,
      tab: "findings",
      filter: { finding: FINDING.id },
      actions: [
        { id: "fix", label: "Fix with Check", available: true, reason: null, primary: true },
        { id: "prompt", label: "Generate AI repair prompt", available: true, reason: null, primary: true },
        { id: "inspect", label: "Inspect finding", available: true, reason: null },
        { id: "recheck", label: "Recheck finding", available: true, reason: null },
      ],
    },
    { severity: "warning", kind: "pending_repairs", text: "1 verified repair awaits application." },
  ],
};

const OVERVIEW: CheckOverview = {
  available: true,
  latest_run: RUN,
  report: { available: true, reason: null, partial_repos: ["alive"], incomplete: ["alive: review partial"], files: ["SUMMARY.md"] },
  counts: {
    total: 20,
    open: 18,
    blocked: 0,
    pending: 2,
    applied: 1,
    high_confidence_open: 12,
    design_questions: 2,
    low_confidence_open: 1,
    by_status: { OPEN: 18, PENDING_APPLICATION: 2, FIXED_VERIFIED: 1 },
    by_severity: { HIGH: 8 },
    available: true,
  },
  repairs: { verified: 3, applied: 1, pending: 2, unverified: 0, failed: 1, blocked: 0, available: true },
  totals: {
    repositories_discovered: 44,
    repositories_with_changes: 8,
    repositories_reviewed: 8,
    repositories_partial: 1,
    commits_reviewed: 54,
    files_reviewed: 93,
    findings_discovered: 18,
    tests_passed: 4,
    tests_failed: 0,
    tests_not_run: 0,
    ai_calls: 38,
    duration_s: 1600,
    confirmed_defects: 12,
    design_questions: 2,
    unresolved: 18,
    verified_repairs: 3,
    pending_applications: 2,
    applied_repairs: 1,
    blocked_repairs: 0,
    failed_repairs: 1,
  },
  cost: {
    latest: { raw: "0.1217 (measured over 242 agent steps)", usd: 0.1217, measured: true, agent_steps: 242 },
    today: { measured_usd: 0.1217, unknown_runs: 0 },
    total: { measured_usd: 0.225, unknown_runs: 2, runs: 4 },
    note: "Unknown costs are excluded.",
  },
  recent_findings: [FINDING],
  recent_repairs: [PENDING_REPAIR],
  attention: STATUS.attention ?? [],
  schedule: STATUS.schedule!,
};

const QUALIFICATION: CheckQualification = {
  available: true,
  precision: { value: 0.83, scope: "frozen corpus", note: "5/6 confirmed." },
  recall_corpus: { value: 0.5, scope: "10 cases", note: "Missed target." },
  recall_heldout: { value: 0.25, scope: "4 cases", note: "Missed target." },
  known_weakness: "silent missing-operation defects",
  known_limitation: "model nondeterminism",
  caveat: "A clean report does not prove a repository is defect-free.",
};

const CONFIG: CheckConfig = {
  available: true,
  source: "C:\\Projects\\check\\ops\\daily.toml",
  mode: "repair-pending",
  window: { hours: 48, max_package_chars: 12000 },
  ai: { backend: "opencode", model: "meta/muse-spark-1.3-contributor", verify_model: "meta/muse-spark-1.3-contributor", max_calls: 60, timeout: 600 },
  budgets: { max_review_calls: 30, max_repair_calls: 20, max_verify_calls: 10, max_calls_per_repo: 25, max_spend_usd: 5 },
  repair: { auto: true, apply_to: [], max_attempts: 2, push: false },
  scan: { roots: ["C:\\Projects"], include: ["writer"], exclude: [], inactive: [] },
  run: { dir: "C:\\Temp\\check\\runs", timeout: 5400 },
  store: { backend: "postgres", dsn_env: "CHECK_DSN", note: "Connection strings are never exposed." },
  editable: { supported: true, fields: ["window.hours"], note: "Execution settings are editable." },
  applies: "next execution",
  restart_required: false,
};

const HISTORY = {
  available: true,
  items: [RUN],
  total: 1,
  note: "Trigger is not recorded.",
};

const ANALYTICS: CheckHistoryAnalytics = {
  available: true,
  days: 30,
  series: [
    { date: "2026-11-29", runs: 1, cost_measured_usd: 0.1031, cost_unknown_runs: 0, findings: 15, verified_repairs: 0, applied_repairs: 0, outstanding: 15, repos_discovered: 44, repos_reviewed: 1, duration_s: 900, review_coverage_pct: 2.3 },
    { date: "2026-11-30", runs: 2, cost_measured_usd: 0.1217, cost_unknown_runs: 1, findings: 18, verified_repairs: 2, applied_repairs: 1, outstanding: 18, repos_discovered: 44, repos_reviewed: 8, duration_s: 1648, review_coverage_pct: 18.2 },
  ],
  sufficient: true,
  note: "Actual runs only.",
};

const REPORT: CheckReport = {
  available: true,
  run_id: RUN.id,
  summary: { run_id: RUN.id, status: "completed", commits_reviewed: 54, files_reviewed: 93, ai_cost_usd: "0.1217" },
  repos: { writer: REPO.coverage! },
  partial_repos: ["alive"],
  incomplete: ["alive: review partial"],
  files: ["SUMMARY.md", "writer.md"],
};

const FINDING_DETAIL: CheckFindingDetail = {
  available: true,
  finding: FINDING,
  run: RUN,
  repository: { name: "writer", path: "C:\\Projects\\writer", report: "/api/check/repositories/writer" },
  repair: PENDING_REPAIR,
  evidence: {
    description: FINDING.detail ?? null,
    reproduction: FINDING.reproduction ?? null,
    source_path: FINDING.path,
    source_available: true,
    check_key: FINDING.check_key ?? null,
    revision: FINDING.rev,
    report_coverage: REPO.coverage,
  },
  report: { run_id: RUN.id, endpoint: `/api/check/reports/${RUN.id}` },
  history: [],
  history_note: "Check stores first/last observation only.",
  dispositions: { supported: true, note: "Defer and dismiss are recorded with a reason." },
  actions: [
    { id: "fix", label: "Fix with Check", available: true, reason: null, primary: true },
    { id: "prompt", label: "Generate AI repair prompt", available: true, reason: null, primary: true },
    { id: "inspect", label: "Inspect finding", available: true, reason: null },
    { id: "recheck", label: "Recheck finding", available: true, reason: null },
    { id: "apply", label: "Apply verified candidate", available: false, reason: "no verified candidate is awaiting application" },
  ],
  fix_plan: {
    model: "meta/muse-spark-1.3-contributor",
    verify_model: "meta/muse-spark-1.3-contributor",
    budgets: { max_repair_calls: 20, max_verify_calls: 10, max_calls_per_repo: 25, max_spend_usd: 5, reserve_verify: true, max_attempts: 2 },
    scope: { repository: "writer", repository_path: "C:\\Projects\\writer", affected_file: FINDING.path, finding_id: FINDING.id, expands_to_repository_wide_repair: false },
    phases: ["retrieve", "investigate", "repair", "test", "verify", "candidate"],
    application_approval_separate: true,
    note: "Authorising prepares a verified candidate; it does not approve an unseen patch.",
  },
  solution: {
    attempted: false,
    repair_state: "failed",
    status: "OPEN",
    root_cause: "No confirmed root cause recorded.",
    proposed_solution: "No repair has been attempted.",
    repair_commit: null,
    candidate_branch: null,
    files_changed: [],
    diff: "",
    git_available: false,
    git_reason: "no candidate commit recorded",
    tests: "No per-repair test output is persisted by Check's ledger.",
    verification: "No independent verification note recorded.",
    cost: { raw: "unknown", usd: null, measured: false, note: "Check records execution cost, not per-finding cost." },
    application: {
      supported: true,
      status: "not_applicable",
      reason: "No candidate is pending application.",
      authorised_repository: false,
      blockers: [],
      endpoint: `/api/check/findings/${FINDING.id}/apply`,
      requirements: ["Explicit approval of this exact verified candidate."],
    },
    remaining_risks: "Not recorded separately by Check.",
    next_action: "Fix with Check, or generate a complete repair prompt for an independent coding agent.",
    workflow: null,
  },
  workflow_endpoint: `/api/check/findings/${FINDING.id}/workflow`,
  log: { available: false, reason: "no dispatch log recorded" },
  qualification: QUALIFICATION,
};

const REPAIR_DETAIL: CheckRepairDetail = {
  available: true,
  repair: PENDING_REPAIR,
  finding: FINDING,
  run: RUN,
  repository: { name: "writer", path: "C:\\Projects\\writer", report: "/api/check/repositories/writer" },
  evidence: {
    before: { revision: "abc123", description: FINDING.detail ?? null, reproduction: FINDING.reproduction ?? null },
    after: { summary: "Narrowed the scope check.", verification: "verifier PASS", commit: "deadbee" },
    report: `/api/check/reports/${RUN.id}`,
    report_available: true,
    test_output: null,
    test_output_note: "Check does not persist per-repair test output.",
  },
  git: {
    available: true,
    reason: null,
    branch_exists: true,
    changed_files: ["writer/app.py", "writer/tests/test_scope.py"],
    diff: "diff --git a/writer/app.py b/writer/app.py\n+scope check\n",
    target_head: "abc123",
    target_branch: "main",
    target_dirty: false,
    blockers: [],
  },
  application: {
    supported: false,
    reason: "Check's CLI has no post-hoc repair-apply operation.",
    requirements_if_applied_by_check: ["Target revision matches."],
  },
  warning: "This repair is displayed for inspection only.",
};

const REPO_DETAIL: CheckRepoDetail = {
  available: true,
  repository: REPO,
  recent_commits: [{ sha: "abc123", timestamp: 1796033000, author: "Ernan", subject: "feat: writer change" }],
  findings: [FINDING],
  repairs: [PENDING_REPAIR],
  outstanding: [FINDING],
  execution_history: [{ run: RUN, coverage: REPO.coverage, partial: false }],
  reports: [{ run_id: RUN.id, report: `/api/check/reports/${RUN.id}` }],
  configuration: { enabled: true, included: true, mode: "repair-pending", priority: null, review_window_hours: 48, apply_to: [] },
  actions: { can_run: true, blockers: [], run_endpoint: "/api/check/runs", run_repos: ["writer"] },
  limitations: ["Check stores findings and repair notes, not a full status-transition history."],
};

function baseHandler(overrides: Record<string, Response> = {}) {
  return ({ path, method }: { path: string; method: string }) => {
    const key = `${method} ${path}`;
    if (overrides[key]) return overrides[key];
    if (path === "/api/check/status" && method === "GET") return json(STATUS);
    if (path === "/api/check/overview" && method === "GET") return json(OVERVIEW);
    if (path === "/api/check/qualifications" && method === "GET") return json(QUALIFICATION);
    if (path === "/api/check/repositories" && method === "GET") return json({ available: true, items: [REPO], total: 1, note: "" });
    if (path === "/api/check/repositories/writer" && method === "GET") return json(REPO_DETAIL);
    if (path === "/api/check/findings" && method === "GET") return json({ available: true, items: [FINDING], total: 1 });
    if (path === `/api/check/findings/${FINDING.id}` && method === "GET") return json(FINDING_DETAIL);
    if (path === `/api/check/findings/${FINDING.id}/prompts/comprehensive` && method === "GET")
      return json({
        available: true,
        kind: "comprehensive",
        finding_id: FINDING.id,
        markdown: "# Check engineering prompt — comprehensive\n\n## Finding identity\n- Finding ID: CHK-AAAAAAAAAAAA\n\n## Reporting requirements\n- State the verdict and remaining risks.",
        json_payload: { kind: "comprehensive", finding_id: FINDING.id },
      });
    if (path === `/api/check/findings/${FINDING.id}/workflow` && method === "GET")
      return json({
        available: true,
        finding_id: FINDING.id,
        state: "running",
        current_phase: "investigate",
        workflow: {
          finding_id: FINDING.id,
          operation: "resolve",
          state: "running",
          current_phase: "investigate",
          phases: [
            { id: "retrieve", label: "Retrieve finding and original evidence", state: "done", detail: "Retrieved.", started_at: 1, finished_at: 2 },
            { id: "investigate", label: "Investigate the current repository and reproduce the defect", state: "running", detail: "Rechecking.", started_at: 2, finished_at: null },
          ],
        },
        log: { available: false, reason: "no dispatch log recorded" },
      });
    if (path === `/api/check/findings/${FINDING.id}/resolve` && method === "POST")
      return json({ accepted: true, operation: "resolve", finding_id: FINDING.id, dispatch_id: "fix123", workflow_endpoint: `/api/check/findings/${FINDING.id}/workflow` });
    if (path === "/api/check/repairs" && method === "GET")
      return json({ available: true, items: [PENDING_REPAIR], total: 1, application: { supported: false, reason: "Check's CLI has no post-hoc repair-apply operation." } });
    if (path === `/api/check/repairs/${PENDING_REPAIR.id}` && method === "GET") return json(REPAIR_DETAIL);
    if (path === "/api/check/history" && method === "GET") return json(HISTORY);
    if (path === "/api/check/history/analytics" && method === "GET") return json(ANALYTICS);
    if (path === "/api/check/costs/summary" && method === "GET")
      return json({
        available: true,
        days: 30,
        total_measured: 0.225,
        runs_measured: 2,
        runs_unknown: 2,
        runs: 4,
        by_day: [],
        findings_observed: 33,
        verified_repairs_observed: 3,
        cost_per_finding_usd: 0.0068,
        cost_per_verified_repair_usd: 0.075,
        by_repository: null,
        by_model: null,
        attribution_note: "Cost attribution is not recorded.",
        note: "Unknown costs are excluded.",
      });
    if (path === "/api/check/config" && method === "GET") return json(CONFIG);
    if (path === `/api/check/reports/${RUN.id}` && method === "GET") return json(REPORT);
    if (path === `/api/check/reports/${RUN.id}/file` && method === "GET")
      return json({ content: "# CHECK\n\nreal report", truncated: false });
    if (path === "/api/check/runs" && method === "POST")
      return json({ accepted: true, dispatch_id: "abc123def456", mode: "review-only", note: "accepted" });
    if (path === "/api/check/config" && method === "POST")
      return json({ ok: true, check: { ok: true, changed: { "window.hours": 24 } }, applies: "next execution" });
    if (path === "/api/check/schedule/pause" && method === "POST")
      return json({ ok: true, enabled: false, task: "Check daily engineering review" });
    if (path === "/api/check/schedule/enable" && method === "POST")
      return json({ ok: true, enabled: true, task: "Check daily engineering review" });
    return apiError(404, `Unhandled ${method} ${path}`);
  };
}

describe("CheckPage", () => {  it("renders the overnight outcome, attention and recent records", async () => {
    mockFetch(baseHandler());
    renderRoute(<CheckPage />, "/check");
    expect(await screen.findByRole("heading", { name: "Check", level: 1 })).toBeInTheDocument();
    expect(await screen.findByText("Repositories checked")).toBeInTheDocument();
    expect(screen.getByText("Consumer scope enforcement")).toBeInTheDocument();
    expect(screen.getByText(/verified repair awaits application/)).toBeInTheDocument();
    expect(screen.getByText("Problems requiring attention")).toBeInTheDocument();
    expect(screen.getAllByRole("button", { name: /Fix with Check/ }).length).toBeGreaterThan(0);
    expect(screen.getAllByRole("button", { name: /Generate AI repair prompt/ }).length).toBeGreaterThan(0);
    expect(screen.getByText("Latest execution")).toBeInTheDocument();
    expect(screen.queryByText("Qualification and known limits")).not.toBeInTheDocument();
  });

  it("shows an explicit unavailable state instead of invented data", async () => {
    mockFetch(baseHandler({ "GET /api/check/overview": json({ available: false, detail: "database down" }) }));
    renderRoute(<CheckPage />, "/check");
    expect(await screen.findByText("Check is unavailable")).toBeInTheDocument();
    expect(screen.getByText("database down")).toBeInTheDocument();
  });

  it("loads every principal tab", async () => {
    mockFetch(baseHandler());
    renderRoute(<CheckPage />, "/check");
    const user = userEvent.setup();
    await screen.findByRole("heading", { name: "Check", level: 1 });

    await user.click(screen.getByRole("tab", { name: "Repositories" }));
    expect(await screen.findByText("Repositories known to Check")).toBeInTheDocument();

    await user.click(screen.getByRole("tab", { name: "Findings" }));
    expect(await screen.findByText("Findings ledger")).toBeInTheDocument();

    await user.click(screen.getByRole("tab", { name: "Repairs" }));
    expect(await screen.findByText("Repair candidates")).toBeInTheDocument();

    await user.click(screen.getByRole("tab", { name: "History" }));
    expect(await screen.findByText("Execution history")).toBeInTheDocument();
    expect(await screen.findByText("Cost and usage")).toBeInTheDocument();
    expect(await screen.findByText("History charts")).toBeInTheDocument();

    await user.click(screen.getByRole("tab", { name: "Settings" }));
    expect(await screen.findByText("Operating posture")).toBeInTheDocument();
    expect(await screen.findByText("Windows schedule")).toBeInTheDocument();
    expect(await screen.findByText("Bounded execution settings")).toBeInTheDocument();

    await user.click(screen.getByRole("tab", { name: "Qualification" }));
    expect(await screen.findByText("Qualification evidence")).toBeInTheDocument();
    expect(await screen.findByText("Why this is secondary")).toBeInTheDocument();
  });

  it("filters findings and opens the actual retained evidence", async () => {
    const calls = mockFetch(baseHandler());
    renderRoute(<CheckPage />, "/check");
    const user = userEvent.setup();
    await screen.findByRole("heading", { name: "Check", level: 1 });
    await user.click(screen.getByRole("tab", { name: "Findings" }));
    await screen.findByText("Findings ledger");
    await user.selectOptions(await screen.findByLabelText("Severity"), "HIGH");
    await waitFor(() => {
      expect(calls.some((call) => call.path === "/api/check/findings" && call.query.get("severity") === "HIGH")).toBe(true);
    });
    await user.click(await screen.findByText("Consumer scope enforcement"));
    const dialog = await screen.findByRole("dialog");
    expect(within(dialog).getByText(/The consumer can read outside/)).toBeInTheDocument();
    expect(within(dialog).getByText(/Call the endpoint with a foreign project id/)).toBeInTheDocument();
    expect(within(dialog).getByText(/Check stores first\/last observation only/)).toBeInTheDocument();
  });

  it("opens a repository and a repair with their real state distinctions", async () => {
    mockFetch(baseHandler());
    renderRoute(<CheckPage />, "/check");
    const user = userEvent.setup();
    await screen.findByRole("heading", { name: "Check", level: 1 });

    await user.click(screen.getByRole("tab", { name: "Repositories" }));
    await user.click(await screen.findByText("Repositories known to Check"));
    // Open the repository row (the name appears in the table).
    await user.click(screen.getAllByText("writer")[0]);
    const repoDialog = await screen.findByRole("dialog");
    expect(within(repoDialog).getByText(/Recent commits/)).toBeInTheDocument();
    expect(within(repoDialog).getAllByText("feat: writer change").length).toBeGreaterThan(0);
    await user.click(within(repoDialog).getByRole("button", { name: "Close dialog" }));

    await user.click(screen.getByRole("tab", { name: "Repairs" }));
    expect(await screen.findByText("Repair candidate")).toBeInTheDocument();
    await user.click(screen.getByText("Repair candidate"));
    const repairDialog = await screen.findByRole("dialog");
    expect(within(repairDialog).getAllByText(/Pending application/).length).toBeGreaterThan(0);
    expect(within(repairDialog).getByText(/no post-hoc repair-apply/)).toBeInTheDocument();
    expect(within(repairDialog).getAllByText(/writer\/app.py/).length).toBeGreaterThan(0);
  });

  it("copies the full repair detail for sharing", async () => {
    const writeText = vi.fn().mockResolvedValue(undefined);
    mockFetch(baseHandler());
    renderRoute(<CheckPage />, "/check");
    const user = userEvent.setup();
    Object.defineProperty(window.navigator, "clipboard", {
      configurable: true,
      value: { writeText },
    });
    expect(window.navigator.clipboard.writeText).toBe(writeText);
    await screen.findByRole("heading", { name: "Check", level: 1 });
    await user.click(screen.getByRole("tab", { name: "Repairs" }));
    await user.click(await screen.findByText("Repair candidate"));
    const dialog = await screen.findByRole("dialog");
    await user.click(within(dialog).getByRole("button", { name: "Copy full repair" }));
    await waitFor(() => expect(writeText).toHaveBeenCalledTimes(1));
    const text = String(writeText.mock.calls[0][0]);
    expect(text).toContain("Check repair");
    expect(text).toContain("Repair candidate");
    expect(text).toContain("Original defect:");
    expect(text).toContain("Reproduction:");
    expect(text).toContain("writer/app.py");
    expect(text).toContain("Git diff:");
    expect(text).toContain("verifier PASS");
    expect(text).toContain("Revalidation requirements:");
    expect(await screen.findByText("Repair copied")).toBeInTheDocument();
  });

  it("renders real history analytics and loads a retained report file", async () => {
    mockFetch(baseHandler());
    renderRoute(<CheckPage />, "/check");
    const user = userEvent.setup();
    await screen.findByRole("heading", { name: "Check", level: 1 });
    await user.click(screen.getByRole("tab", { name: "History" }));
    expect(await screen.findByText("Daily AI cost")).toBeInTheDocument();
    await user.click(await screen.findByRole("button", { name: "Report" }));
    const dialog = await screen.findByRole("dialog");
    expect(await within(dialog).findByText(/real report/)).toBeInTheDocument();
  });

  it("dispatches an explicit review-only run with selected repositories", async () => {
    const calls = mockFetch(baseHandler());
    renderRoute(<CheckPage />, "/check");
    const user = userEvent.setup();
    await screen.findByRole("heading", { name: "Check", level: 1 });
    await user.click(await screen.findByRole("button", { name: "writer" }));
    await user.click(screen.getByRole("button", { name: "Run now" }));
    await waitFor(() => {
      const call = calls.find((item) => item.path === "/api/check/runs" && item.method === "POST");
      expect(call).toBeTruthy();
      expect((call?.body as { review_only?: boolean; repos?: string[] }).review_only).toBe(true);
      expect((call?.body as { repos?: string[] }).repos).toEqual(["writer"]);
    });
    expect(await screen.findByText(/accepted\. Check owns the run identifier/)).toBeInTheDocument();
  });

  it("saves bounded settings through Check's authoritative config endpoint", async () => {
    const calls = mockFetch(baseHandler());
    renderRoute(<CheckPage />, "/check");
    const user = userEvent.setup();
    await screen.findByRole("heading", { name: "Check", level: 1 });
    await user.click(screen.getByRole("tab", { name: "Settings" }));
    await screen.findByText("Bounded execution settings");
    const hours = screen.getByLabelText(/Review window \(hours\) window\.hours/i);
    await user.clear(hours);
    await user.type(hours, "24");
    await user.click(screen.getByRole("button", { name: "Save execution settings" }));
    await waitFor(() => {
      const call = calls.find((item) => item.path === "/api/check/config" && item.method === "POST");
      expect(call).toBeTruthy();
      expect((call?.body as { values: Record<string, number> }).values["window.hours"]).toBe(24);
    });
  });

  it("shows unknown cost as unknown, not zero", async () => {
    mockFetch(baseHandler({
      "GET /api/check/overview": json({
        ...OVERVIEW,
        cost: {
          latest: { raw: "unknown", usd: null, measured: false, agent_steps: null },
          today: { measured_usd: 0, unknown_runs: 1 },
          total: { measured_usd: 0, unknown_runs: 2, runs: 3 },
          note: "Unknown stays unknown.",
        },
      }),
    }));
    renderRoute(<CheckPage />, "/check");
    expect(await screen.findAllByText("unknown")).not.toHaveLength(0);
  });

  it("keeps an empty findings ledger useful", async () => {
    mockFetch(baseHandler({
      "GET /api/check/findings": json({ available: true, items: [], total: 0 }),
    }));
    renderRoute(<CheckPage />, "/check");
    const user = userEvent.setup();
    await screen.findByRole("heading", { name: "Check", level: 1 });
    await user.click(screen.getByRole("tab", { name: "Findings" }));
    expect(await screen.findByText("No findings match")).toBeInTheDocument();
  });

  it("keeps application authority out of band and requires exact candidate approval", async () => {
    mockFetch(baseHandler());
    renderRoute(<CheckPage />, "/check");
    const user = userEvent.setup();
    await screen.findByRole("heading", { name: "Check", level: 1 });
    await user.click(screen.getByRole("tab", { name: "Settings" }));
    expect(await screen.findByText("Application authority is out of band.")).toBeInTheDocument();
    expect(screen.getByText(/explicit approval of that exact commit/)).toBeInTheDocument();
    expect(screen.getAllByText(/never grants/).length).toBeGreaterThan(0);
  });

  it("opens the finding workspace with both primary resolution actions", async () => {
    mockFetch(baseHandler());
    renderRoute(<CheckPage />, "/check");
    const user = userEvent.setup();
    await screen.findByRole("heading", { name: "Check", level: 1 });
    await user.click(screen.getByRole("tab", { name: "Findings" }));
    await user.click(await screen.findByText("Consumer scope enforcement"));
    const dialog = await screen.findByRole("dialog");
    expect(within(dialog).getByRole("button", { name: /Fix with Check/ })).toBeInTheDocument();
    expect(within(dialog).getByRole("button", { name: /Generate AI Repair Prompt/ })).toBeInTheDocument();
    expect(within(dialog).getByText(/No repair has been attempted/)).toBeInTheDocument();
  });

  it("generates an editable comprehensive prompt directly in the finding workspace", async () => {
    mockFetch(baseHandler());
    renderRoute(<CheckPage />, "/check");
    const user = userEvent.setup();
    await screen.findByRole("heading", { name: "Check", level: 1 });
    await user.click(screen.getByRole("tab", { name: "Findings" }));
    await user.click(await screen.findByText("Consumer scope enforcement"));
    const dialog = await screen.findByRole("dialog");
    await user.click(within(dialog).getByRole("button", { name: /Generate AI Repair Prompt/ }));
    const editor = await within(dialog).findByLabelText("Editable repair prompt");
    expect((editor as HTMLTextAreaElement).value).toContain("Check engineering prompt — comprehensive");
    expect(within(dialog).getByRole("button", { name: /Copy prompt/ })).toBeInTheDocument();
    expect(within(dialog).getByRole("button", { name: /Export Markdown/ })).toBeInTheDocument();
    expect(within(dialog).getByRole("button", { name: /Export JSON/ })).toBeInTheDocument();
  });

  it("starts the finding-scoped workflow without applying an unseen patch", async () => {
    const calls = mockFetch(baseHandler());
    renderRoute(<CheckPage />, "/check");
    const user = userEvent.setup();
    await screen.findByRole("heading", { name: "Check", level: 1 });
    await user.click(screen.getByRole("tab", { name: "Findings" }));
    await user.click(await screen.findByText("Consumer scope enforcement"));
    const dialog = await screen.findByRole("dialog");
    await user.click(within(dialog).getByRole("button", { name: /Fix with Check/ }));
    expect(within(dialog).getByText(/Single finding, isolated worktree/)).toBeInTheDocument();
    const authorise = within(dialog).getByRole("checkbox");
    await user.click(authorise);
    await user.click(within(dialog).getByRole("button", { name: /Authorise and run repair workflow/ }));
    await waitFor(() => {
      const call = calls.find((item) => item.path === `/api/check/findings/${FINDING.id}/resolve`);
      expect(call?.method).toBe("POST");
      expect((call?.body as { authorised?: boolean }).authorised).toBe(true);
    });
    expect(await within(dialog).findByText(/Investigate the current repository/)).toBeInTheDocument();
    expect(within(dialog).getByText(/Applying the unseen patch remains a separate explicit approval/)).toBeInTheDocument();
  });
});
