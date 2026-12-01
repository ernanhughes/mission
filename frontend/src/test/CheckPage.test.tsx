import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";
import { CheckPage } from "../pages/CheckPage";
import { apiError, json, mockFetch, renderRoute } from "./helpers";

const STATUS = {
  available: true,
  detail: "ok",
  error: null,
  active_run: null,
  latest_run: {
    id: "2026-11-30_154106", status: "completed", repos_reviewed: 8,
    findings: 18, ai_calls: 38, ai_cost_usd: "0.1217 (measured over 212 agent steps)",
    finished_at: 1796034000,
  },
  configuration: {
    hours: 48, backend: "postgres", model: "meta/muse-spark-1.3-contributor",
    repair_auto: true, apply_to: [], mode: "repair-pending",
    budgets: { max_calls: 60, max_review_calls: 30, max_repair_calls: 20, max_verify_calls: 10, max_spend_usd: 5 },
  },
  schedule: { registered: true, next_run: "12/1/2026 5:00:00 AM" },
  attention: [{ kind: "pending_repairs", text: "2 verified repairs await application" }],
};

function baseHandler(overrides: Record<string, Response> = {}) {
  return ({ path, method }: { path: string; method: string }) => {
    const key = `${method} ${path}`;
    if (overrides[key]) return overrides[key];
    if (path === "/api/check/status" && method === "GET") return json(STATUS);
    if (path === "/api/check/overview" && method === "GET")
      return json({
        available: true,
        latest_run: STATUS.latest_run,
        counts: { by_status: { OPEN: 18 }, by_severity: { HIGH: 8 } },
        repairs: { verified: 0, applied: 0, pending: 0, failed: 0, blocked: 0 },
        cost: { total_measured: 0.1217, runs_measured: 1, note: "" },
        attention: STATUS.attention,
      });
    if (path === "/api/check/repositories" && method === "GET")
      return json({
        available: true,
        items: [{ name: "writer", path: "C:\\Projects\\writer", branch: "main", head: "abc123", mode: "repair-pending", configured: true, open_findings: 4, pending_repairs: 0, last_seen: 1796034000, reachable: true }],
        total: 1,
      });
    if (path === "/api/check/findings" && method === "GET")
      return json({
        available: true,
        items: [{ id: "CHK-AAAAAAAAAAAA", repo: "writer", rev: "abc", severity: "HIGH", confidence: "high", status: "OPEN", path: "a.py", check_key: "k", title: "Scope not enforced", lens: "security", first_seen: 1, last_seen: 2, attempts: 1 }],
        total: 1,
      });
    if (path === "/api/check/repairs" && method === "GET") return json({ available: true, items: [], total: 0 });
    if (path === "/api/check/history" && method === "GET")
      return json({ available: true, items: [{ id: "2026-11-30_154106", status: "interrupted", repos_reviewed: 1, findings: 15, ai_cost_usd: "0.1031 (measured over 212 agent steps)", started_at: 1796034000 }], total: 1 });
    if (path === "/api/check/config" && method === "GET")
      return json({ available: true, mode: "repair-pending", apply_to: [], budgets: {}, model: "m", hours: 48 });
    return apiError(404, `Unhandled ${method} ${path}`);
  };
}

describe("CheckPage", () => {
  it("renders overview stats, attention, and recent findings", async () => {
    mockFetch(baseHandler());
    renderRoute(<CheckPage />, "/check");
    await screen.findByRole("heading", { name: "Check" });
    expect(await screen.findByText("Scope not enforced")).toBeInTheDocument();
    expect(screen.getByText(/verified repairs await application/)).toBeInTheDocument();
  });

  it("shows an explicit unavailable state instead of invented data", async () => {
    mockFetch(baseHandler({ "GET /api/check/overview": json({ available: false, detail: "down" }) }));
    renderRoute(<CheckPage />, "/check");
    expect(await screen.findByText("Check is unavailable")).toBeInTheDocument();
  });

  it("switches to the repositories tab and lists repos", async () => {
    mockFetch(baseHandler());
    const user = userEvent.setup();
    renderRoute(<CheckPage />, "/check");
    await screen.findByRole("heading", { name: "Check" });
    await user.click(screen.getByRole("tab", { name: "Repositories" }));
    expect(await screen.findByText("writer")).toBeInTheDocument();
    expect(screen.getByText(/Projects.*writer/)).toBeInTheDocument();
  });

  it("dispatches a review-only run with the selected repos", async () => {
    const calls = mockFetch(
      baseHandler({ "POST /api/check/runs": json({ accepted: true, mode: "review-only" }) }),
    );
    const user = userEvent.setup();
    renderRoute(<CheckPage />, "/check");
    await screen.findByRole("heading", { name: "Check" });
    await user.click(screen.getByRole("tab", { name: "Settings" }));
    await user.click(screen.getByRole("button", { name: "Run review-only" }));
    await waitFor(() => {
      expect(calls.some((c) => c.path === "/api/check/runs" && (c.body as { review_only?: boolean }).review_only === true)).toBe(true);
    });
  });

  it("states that applying repairs is not available in Mission Control", async () => {
    mockFetch(baseHandler());
    const user = userEvent.setup();
    renderRoute(<CheckPage />, "/check");
    await screen.findByRole("heading", { name: "Check" });
    await user.click(screen.getByRole("tab", { name: "Repairs" }));
    expect(await screen.findByText(/explicit author authorization/)).toBeInTheDocument();
  });
});
