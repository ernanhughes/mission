import { screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi, beforeEach, afterEach } from "vitest";
import { CultivationWorkspacePage } from "../pages/CultivationWorkspacePage";
import type { CacCatalogue, CacSummary } from "../types/cac";
import { json, mockFetch, renderRoute } from "./helpers";

const SUMMARY: CacSummary = {
  available: true,
  inventoried: 48,
  cac_participants: 5,
  coverage_pct: 10.4,
  applications_registered: 7,
  manifest_roots: ["C:\\Projects"],
  note: "Inventory from repo-state; participation from manifests.",
};

const CATALOGUE: CacCatalogue = {
  available: true,
  items: [],
  total: 0,
  duplicate_app_ids: [],
  inventory: { available: true, inventoried: 48, applications_registered: 7 },
  note: "Declared participation and independent qualification are separate.",
};

describe("CultivationWorkspacePage", () => {
  beforeEach(() => {
    mockFetch((call) => {
      if (call.path === "/api/cac/summary") return json(SUMMARY);
      if (call.path === "/api/cac/query") return json({ kind: "blockers", answer: "0 blockers", results: [], unknowns: [] });
      if (call.path === "/api/cac/catalogue") return json(CATALOGUE);
      if (call.path === "/api/cac/observations") return json({ available: true, observed_at: new Date().toISOString(), observed: {}, declared: {}, note: "none" });
      if (call.path === "/api/cac/dependencies") return json({ available: true, nodes: [], edges: [], declared: 0, verified: 0, cycles: [], missing_required: [], note: "none" });
      if (call.path.startsWith("/api/cultivation/")) return json([]);
      return json({});
    });
  });

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("renders the workspace with Direction selected by default", async () => {
    renderRoute(<CultivationWorkspacePage />);
    expect(screen.getByRole("tab", { name: /Direction/i })).toHaveAttribute("aria-selected", "true");
    expect(screen.getByRole("tab", { name: /Direction/i })).toHaveAttribute("aria-selected", "true");
  });

  it("switches to the Environment tab", async () => {
    const user = userEvent.setup();
    renderRoute(<CultivationWorkspacePage />);
    await user.click(screen.getByRole("tab", { name: /Environment/i }));
    expect(screen.getByRole("tab", { name: /Environment/i })).toHaveAttribute("aria-selected", "true");
    expect(await screen.findByRole("heading", { name: /Application Explorer/i })).toBeInTheDocument();
  });

  it("switches to the Improvement tab and shows summary counts", async () => {
    const user = userEvent.setup();
    renderRoute(<CultivationWorkspacePage />);
    await user.click(screen.getByRole("tab", { name: /Improvement/i }));
    expect(screen.getByRole("tab", { name: /Improvement/i })).toHaveAttribute("aria-selected", "true");
    expect(await screen.findByText(/Discovered projects/i)).toBeInTheDocument();
    expect(screen.getByText("48")).toBeInTheDocument();
  });
});
