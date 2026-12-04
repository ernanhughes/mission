import { screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";
import { ApplicationExplorerPage } from "../pages/ApplicationExplorerPage";
import type { CacCatalogue, CacDetail, CacDependencies, CacSummary } from "../types/cac";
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

const ITEM = {
  app_id: "alpha",
  name: "Alpha",
  kind: "service",
  category: "test",
  purpose: "Alpha purpose.",
  manifest_path: "C:\\Projects\\alpha\\cultivation-app.json",
  repo_path: "C:\\Projects\\alpha",
  declared_participation: 2,
  participation_basis: "declared",
  independent_qualification: null,
  qualification_basis: "declared",
  readiness: "unknown",
  any_stale: false,
  dimensions: { infrastructure: "healthy", functional: "unknown", operational: "unknown" },
  capability_count: 1,
  has_error: false,
  error: null,
};

const CATALOGUE: CacCatalogue = {
  available: true,
  items: [ITEM],
  total: 1,
  duplicate_app_ids: [],
  inventory: { available: true, inventoried: 48, applications_registered: 7 },
  note: "Declared participation and independent qualification are separate.",
};

const DETAIL: CacDetail = {
  available: true,
  app_id: "alpha",
  summary: ITEM,
  views: {
    overview: { application: { id: "alpha", purpose: "Alpha purpose.", purpose_authority: "readme", owner: "tests", version: "1.0.0", repository: "C:\\Projects\\alpha" }, purpose: "Alpha purpose.", category: "test", kind: "service" },
    capabilities: [{
      id: "shared.read", qualified_id: "alpha:shared.read", name: "Read", description: "Read-only.",
      side_effects: "none", read_only: true, requires_approval: false, risk: "read-only",
      maturity: "implemented", operational_status: "source-inspected-only",
      accessibility: ["public-cli"], evidence: [{ kind: "source", detail: "x" }], limitations: {},
    }],
    health: {
      readiness: "unknown",
      dimensions: {
        infrastructure: { status: "healthy", declared_status: "healthy", stale: false, summary: "", source: "declared", observed_at: null, revision: null, expires_at: null, qualification: "declared", evidence: [] },
        functional: { status: "unknown", declared_status: "unknown", stale: false, summary: "", source: "declared", observed_at: null, revision: null, expires_at: null, qualification: "declared", evidence: [] },
      },
      stale: false,
      problems: [],
    },
    activity: {},
    quality: {},
    problems: [],
    dependencies: [],
    evidence: { declared: [{ capability: "shared.read", evidence: [{ kind: "source", detail: "x" }] }], qualification: { claimed_basis: "declared" }, source: { revision: "rev-1" } },
    cultivation: { uncertainty: "interpretation only" },
  },
  representations: {},
  unsupported_views: [],
  note: "Every view states its provenance.",
};

const OBSERVATIONS = {
  available: true,
  observed_at: "2026-12-04T00:00:00Z",
  observed: {
    worker: {
      status: "healthy", http_status: 200, latency_ms: 4.2,
      observed_at: "2026-12-04T00:00:00Z", payload: { ok: true }, reason: null,
      surface: "http://127.0.0.1:7317/health", source: "on-demand read-only probe",
      declared_in_catalogue: true,
    },
  },
  declared: {
    worker: { readiness: "unknown", any_stale: false, source: "declaration", manifest_path: "C:\\Projects\\worker\\cultivation-app.json" },
  },
  note: "Observed values come only from registered loopback surfaces.",
};

const DEPS: CacDependencies = {
  available: true,
  nodes: [{ app_id: "alpha", name: "Alpha", category: "test" }],
  edges: [],
  declared: 0,
  verified: 0,
  cycles: [],
  missing_required: [],
  note: "Declared only.",
};

function handler(call: { path: string }) {
  if (call.path === "/api/cac/summary") return json(SUMMARY);
  if (call.path === "/api/cac/catalogue") return json(CATALOGUE);
  if (call.path === "/api/cac/dependencies") return json(DEPS);
  if (call.path === "/api/cac/observations") return json(OBSERVATIONS);
  if (call.path === "/api/cac/applications/alpha") return json(DETAIL);
  return json({}, 404);
}

describe("Application Explorer", () => {
  it("renders inventory, participation and the declared/qualified distinction", async () => {
    mockFetch(handler);
    renderRoute(<ApplicationExplorerPage />, "/explorer");
    await waitFor(() => expect(screen.getByText("CAC application catalogue")).toBeTruthy());
    expect(screen.getByText("48")).toBeTruthy();
    expect(screen.getByText("10.4%")).toBeTruthy();
    expect(screen.getByText("Alpha")).toBeTruthy();
    expect(screen.getByText("unqualified")).toBeTruthy();
    expect(screen.getAllByText("unknown").length).toBeGreaterThan(0);
  });

  it("opens the nine-view detail and shows qualified capability ids", async () => {
    mockFetch(handler);
    renderRoute(<ApplicationExplorerPage />, "/explorer");
    await waitFor(() => expect(screen.getByText("Alpha")).toBeTruthy());
    await userEvent.click(screen.getByRole("button", { name: "Open" }));
    await waitFor(() => expect(screen.getByText("CAC application")).toBeTruthy());
    for (const label of ["Overview", "Capabilities", "Health", "Activity", "Quality", "Problems", "Dependencies", "Evidence", "Cultivation"]) {
      expect(screen.getByRole("tab", { name: label })).toBeTruthy();
    }
    await userEvent.click(screen.getByRole("tab", { name: "Capabilities" }));
    expect(screen.getByText("alpha:shared.read")).toBeTruthy();
    expect(screen.getByText("Read-only.")).toBeTruthy();
  });

  it("shows declared readiness and observed health as separate facts", async () => {
    mockFetch(handler);
    renderRoute(<ApplicationExplorerPage />, "/explorer");
    await waitFor(() => expect(screen.getByText("Operational observations")).toBeTruthy());
    expect(screen.getByText("http://127.0.0.1:7317/health")).toBeTruthy();
    expect(screen.getAllByText("unknown").length).toBeGreaterThan(0); // declared readiness
    expect(screen.getAllByText("healthy").length).toBeGreaterThan(0); // observed status
  });

  it("reports duplicate identities instead of merging them", async () => {
    mockFetch((call) => call.path === "/api/cac/summary"
      ? json(SUMMARY)
      : call.path === "/api/cac/dependencies"
        ? json(DEPS)
        : json({ ...CATALOGUE, duplicate_app_ids: ["alpha"] }));
    renderRoute(<ApplicationExplorerPage />, "/explorer");
    await waitFor(() => expect(screen.getByText(/Duplicate application identities/)).toBeTruthy());
    expect(screen.getAllByText(/alpha/i).length).toBeGreaterThan(0);
  });
});
