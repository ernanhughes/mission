import { useMemo, useState } from "react";
import { Sprout, Boxes, TrendingUp, RefreshCw } from "lucide-react";
import { apiPath, errorMessage } from "../api/client";
import { useApi } from "../api/useApi";
import {
  EmptyState,
  ErrorState,
  InlineError,
  LoadingBlock,
  PageHeader,
  Section,
  Stat,
  Tag,
} from "../components/ui";
import { ApplicationExplorerPage } from "./ApplicationExplorerPage";
import { CultivationPage } from "./CultivationPage";
import type { CacSummary } from "../types/cac";

const TABS = [
  { id: "direction", label: "Direction" },
  { id: "environment", label: "Environment" },
  { id: "improvement", label: "Improvement" },
] as const;
type TabId = (typeof TABS)[number]["id"];

export function CultivationWorkspacePage() {
  const [tab, setTab] = useState<TabId>("direction");
  const summary = useApi<CacSummary>(apiPath("/api/cac/summary"));
  type CacQueryResult = { kind?: string; answer?: string; results?: Array<Record<string, unknown>>; unknowns?: string[] };
  const blockers = useApi<CacQueryResult>(apiPath("/api/cac/query", { kind: "blockers" }));

  const refresh = () => {
    summary.reload();
    blockers.reload();
  };

  return (
    <div className="page">
      <PageHeader
        eyebrow="Cultivation"
        title="Cultivation"
        description="Understand, coordinate and improve the digital environment. Direction, environment and improvement in one workspace."
        actions={
          <button className="button button-secondary button-small" onClick={refresh}>
            <RefreshCw size={14} /> Refresh
          </button>
        }
      />

      <div className="check-tabs" role="tablist" aria-label="Cultivation areas" style={{ marginBottom: 16 }}>
        {TABS.map((item) => (
          <button
            key={item.id}
            type="button"
            role="tab"
            className="check-tab"
            aria-selected={tab === item.id}
            onClick={() => setTab(item.id)}
          >
            {item.label}
          </button>
        ))}
      </div>

      {tab === "direction" ? <CultivationPage /> : null}

      {tab === "environment" ? <ApplicationExplorerPage /> : null}

      {tab === "improvement" ? (
        <div>
          {summary.error ? <InlineError message={errorMessage(summary.error)} /> : null}
          {summary.loading && !summary.data ? <LoadingBlock label="Loading cultivation summary" /> : null}
          {summary.data ? (
            <div className="stat-strip" style={{ marginBottom: 16 }}>
              <Stat label="Discovered projects" value={String(summary.data.inventoried)} detail="Mission repository inventory (remote + local), not the 49-project CAC scope" />
              <Stat label="CAC participants" value={String(summary.data.cac_participants)} detail="Readable manifests" />
              <Stat label="Coverage" value={`${(summary.data.coverage_pct ?? 0).toFixed(1)}%`} detail="Participants / inventoried" />
              <Stat label="Registered applications" value={String(summary.data.applications_registered)} detail="Mission launch registry" />
            </div>
          ) : null}

          <Section title="Qualification and blockers" description="Independent review and operational blockers remain explicit.">
            {blockers.loading && !blockers.data ? <LoadingBlock label="Loading blockers" compact /> : null}
            {blockers.error ? <InlineError message={errorMessage(blockers.error)} /> : null}
            {blockers.data?.results?.length ? (
              <ul className="check-list">
                {blockers.data.results.map((row: Record<string, unknown>, index: number) => (
                  <li key={index}>
                    <strong>{String(row.app_id ?? row.application ?? "unknown")}</strong>
                    <div>{String(row.summary ?? row.problem ?? row.message ?? JSON.stringify(row))}</div>
                  </li>
                ))}
              </ul>
            ) : (
              <p className="check-inline-note">No blockers reported by the current query.</p>
            )}
            {blockers.data?.unknowns?.length ? (
              <ul className="check-list" style={{ marginTop: 8 }}>
                {blockers.data.unknowns.map((item: string, index: number) => (
                  <li key={index} className="muted">{item}</li>
                ))}
              </ul>
            ) : null}
          </Section>

          <Section title="Outstanding gates" description="Development-scope items that are not yet independently qualified.">
            <ul className="check-list">
              <li>Independent review of CAC-02 through CAC-05B has not been performed.</li>
              <li>Operational observation coverage is limited to Worker; other surfaces remain unknown.</li>
              <li>Application adoption covers 14 of approximately {summary.data?.inventoried ?? "—"} inventoried projects.</li>
              <li>SDK release tagging and reproducible dependency installation require owner authorisation.</li>
            </ul>
            <p className="check-inline-note">
              See the Application Explorer for declaration, observation, qualification and understanding details.
            </p>
          </Section>
        </div>
      ) : null}
    </div>
  );
}