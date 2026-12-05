import { useMemo, useState } from "react";
import { Boxes, RefreshCw, Search } from "lucide-react";
import { apiPath, errorMessage } from "../api/client";
import { useApi } from "../api/useApi";
import { Modal } from "../components/Modal";
import {
  EmptyState,
  ErrorState,
  InlineError,
  KeyValue,
  LoadingBlock,
  PageHeader,
  Section,
  SimpleStatusBadge,
  Stat,
  Tag,
} from "../components/ui";
import type {
  CacCapability,
  CacCatalogue,
  CacDetail,
  CacDimension,
  CacDependencies,
  CacObservationResult,
  CacObservations,
  CacSummary,
  CacSummaryItem,
} from "../types/cac";

const VIEWS = [
  { id: "overview", label: "Overview" },
  { id: "capabilities", label: "Capabilities" },
  { id: "health", label: "Health" },
  { id: "activity", label: "Activity" },
  { id: "quality", label: "Quality" },
  { id: "problems", label: "Problems" },
  { id: "dependencies", label: "Dependencies" },
  { id: "evidence", label: "Evidence" },
  { id: "cultivation", label: "Cultivation" },
] as const;

type ViewId = (typeof VIEWS)[number]["id"];

function statusState(status: string): string {
  const key = (status || "").toLowerCase();
  if (key === "healthy") return "complete";
  if (["degraded", "unknown", "unsupported"].includes(key)) return "pending";
  if (["unavailable", "blocked"].includes(key)) return "blocked";
  return "unknown";
}

function ctxText(value: unknown): string {
  if (value === null || value === undefined || value === "") return "—";
  if (typeof value === "boolean") return value ? "Yes" : "No";
  if (typeof value === "object") return JSON.stringify(value);
  return String(value);
}

function fmtPct(value: number | null | undefined): string {
  if (value === null || value === undefined) return "—";
  return `${value.toFixed(1)}%`;
}

function participationLabel(level: number | null | undefined): string {
  if (level === null || level === undefined) return "Unknown";
  return `Level ${level}`;
}

export function ApplicationExplorerPage() {
  const [q, setQ] = useState("");
  const [category, setCategory] = useState("");
  const [stale, setStale] = useState("");
  const [selected, setSelected] = useState<string | null>(null);
  const summary = useApi<CacSummary>(apiPath("/api/cac/summary"));
  const cataloguePath = useMemo(
    () => apiPath("/api/cac/catalogue", { q, category, stale: stale || undefined }),
    [q, category, stale],
  );
  const catalogue = useApi<CacCatalogue>(cataloguePath);

  const items = catalogue.data?.items ?? [];
  const categories = useMemo(
    () => Array.from(new Set(items.map((item) => item.category).filter(Boolean))).sort(),
    [items],
  );

  return (
    <div className="page">
      <PageHeader
        eyebrow="Cultivation"
        title="Application Explorer"
        description="Understand any application without opening its repository. Declared, observed, qualified and inferred facts are kept separate."
        actions={
          <button className="button button-secondary button-small" onClick={() => { summary.reload(); catalogue.reload(); }}>
            <RefreshCw size={14} /> Refresh
          </button>
        }
      />

      {summary.error ? <InlineError message={errorMessage(summary.error)} /> : null}
      {summary.data && !summary.data.available ? (
        <div className="check-callout is-warning">{summary.data.note || "Catalogue unavailable."}</div>
      ) : null}

      <div className="stat-strip" style={{ marginBottom: 16 }}>
        <Stat label="Inventoried" value={String(summary.data?.inventoried ?? "—")} detail="From the existing repo inventory" />
        <Stat label="CAC participants" value={String(summary.data?.cac_participants ?? "—")} detail="Readable cultivation-app.json manifests" />
        <Stat label="Coverage" value={fmtPct(summary.data?.coverage_pct)} detail="Participants / inventoried" />
        <Stat label="Applications registered" value={String(summary.data?.applications_registered ?? "—")} detail="Mission launch registry" />
      </div>

      <Section
        title="CAC application catalogue"
        description="Only manifests under the configured roots are read. No project code is executed and manifest content is treated as data."
      >
        <div className="check-filters" style={{ display: "flex", gap: 10, flexWrap: "wrap", marginBottom: 12 }}>
          <label className="check-field check-field-grow" style={{ flex: 1, minWidth: 220 }}>
            <span>Search</span>
            <span style={{ display: "flex", alignItems: "center", gap: 6 }}>
              <Search size={14} />
              <input value={q} placeholder="Application, capability or purpose…" onChange={(event) => setQ(event.target.value)} />
            </span>
          </label>
          <label className="check-field">
            <span>Category</span>
            <select value={category} onChange={(event) => setCategory(event.target.value)}>
              <option value="">All categories</option>
              {categories.map((value) => <option key={value} value={value}>{value}</option>)}
            </select>
          </label>
          <label className="check-field">
            <span>Observation</span>
            <select value={stale} onChange={(event) => setStale(event.target.value)}>
              <option value="">Any freshness</option>
              <option value="true">Stale only</option>
              <option value="false">Current only</option>
            </select>
          </label>
        </div>

        {catalogue.loading && !catalogue.data ? <LoadingBlock label="Loading CAC catalogue" /> : null}
        {catalogue.error ? <ErrorState message={errorMessage(catalogue.error)} onRetry={catalogue.reload} /> : null}
        {catalogue.data?.duplicate_app_ids?.length ? (
          <div className="check-callout is-warning" style={{ marginBottom: 10 }}>
            <strong>Duplicate application identities:</strong> {catalogue.data.duplicate_app_ids.join(", ")}.
            Collisions are reported, never merged arbitrarily.
          </div>
        ) : null}
        {!items.length && catalogue.data ? (
          <EmptyState
            title="No CAC applications found"
            description="No readable cultivation-app.json manifest matched the filters. Inventoried projects without a manifest are not CAC participants."
          />
        ) : (
          <div className="check-table-wrap">
            <table className="check-table">
              <thead>
                <tr>
                  <th>Application</th>
                  <th>Category</th>
                  <th>Declared participation</th>
                  <th>Independently qualified</th>
                  <th>Readiness</th>
                  <th>Capabilities</th>
                  <th />
                </tr>
              </thead>
              <tbody>
                {items.map((item) => (
                  <tr key={item.manifest_path} className="is-clickable" tabIndex={0}
                      onClick={() => setSelected(item.app_id)}
                      onKeyDown={(event) => { if (event.key === "Enter" || event.key === " ") { event.preventDefault(); setSelected(item.app_id); } }}>
                    <td>
                      <strong>{item.name || item.app_id}</strong>
                      <span className="check-sub"><code>{item.app_id}</code> · {item.kind}</span>
                      <span className="check-sub check-clamp" title={item.purpose || undefined}>{item.purpose || "No purpose recorded"}</span>
                    </td>
                    <td>{item.category || "—"}</td>
                    <td>{participationLabel(item.declared_participation)}<span className="check-sub">{item.participation_basis || "declared"}</span></td>
                    <td>
                      {item.independent_qualification === null
                        ? <Tag>unqualified</Tag>
                        : <Tag tone="accent">Level {item.independent_qualification}</Tag>}
                      <span className="check-sub">{item.qualification_basis || "declared"}</span>
                    </td>
                    <td>
                      <SimpleStatusBadge state={statusState(item.readiness)} label={item.readiness} />
                      {item.any_stale ? <span className="check-sub">stale observation</span> : null}
                      {item.has_error ? <span className="check-sub" style={{ color: "var(--danger, #b00)" }}>manifest error</span> : null}
                    </td>
                    <td className="num">{item.capability_count}</td>
                    <td className="actions">
                      <button className="button button-ghost button-small" onClick={(event) => { event.stopPropagation(); setSelected(item.app_id); }}>
                        Open
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
        <p className="check-inline-note">{catalogue.data?.note}</p>
      </Section>

      <Section
        title="Operational observations"
        description="Observed values come only from explicitly registered loopback health surfaces. Unavailable surfaces stay unknown; declarations are not observations."
      >
        <ObservationPanel />
      </Section>

      <Section
        title="Dependency projection"
        description="Declared relationships with provenance. None is independently verified here; event subscriptions are not assumed to be required runtime dependencies."
      >
        <DependencyPanel />
      </Section>

      {selected ? <ApplicationDetailModal appId={selected} onClose={() => setSelected(null)} /> : null}
    </div>
  );
}

function ObservationPanel() {
  const observations = useApi<CacObservations>(apiPath("/api/cac/observations"));
  if (observations.loading && !observations.data) return <LoadingBlock label="Reading observations" compact />;
  if (observations.error) return <InlineError message={errorMessage(observations.error)} />;
  const data = observations.data;
  if (!data?.available) return <p className="check-inline-note">Observation endpoint unavailable.</p>;
  const observedEntries = Object.entries(data.observed ?? {});
  return (
    <>
      <p className="check-inline-note">
        Observed at {data.observed_at}. {data.note}
      </p>
      {observedEntries.length ? (
        <div className="check-table-wrap">
          <table className="check-table compact">
            <thead><tr><th>Application</th><th>Declared readiness</th><th>Observed</th><th>Latency</th><th>Observed at</th><th>Surface / reason</th></tr></thead>
            <tbody>
              {observedEntries.map(([appId, result]: [string, CacObservationResult]) => {
                const declared = data.declared[appId];
                return (
                  <tr key={appId}>
                    <td><strong>{appId}</strong></td>
                    <td>
                      {declared
                        ? <SimpleStatusBadge state={statusState(declared.readiness)} label={declared.readiness} />
                        : <span className="muted">not declared</span>}
                      {declared?.any_stale ? <span className="check-sub">stale declaration</span> : null}
                    </td>
                    <td><SimpleStatusBadge state={statusState(result.status)} label={result.status} /></td>
                    <td>{result.latency_ms === null ? "—" : `${result.latency_ms} ms`}</td>
                    <td className="nowrap">{result.observed_at || "—"}</td>
                    <td className="check-sub">{result.reason || result.surface || "—"}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      ) : <p className="check-inline-note">No observation surfaces are registered.</p>}
    </>
  );
}

function DependencyPanel() {
  const deps = useApi<CacDependencies>(apiPath("/api/cac/dependencies"));
  if (deps.loading && !deps.data) return <LoadingBlock label="Loading dependencies" compact />;
  if (deps.error) return <InlineError message={errorMessage(deps.error)} />;
  const data = deps.data;
  if (!data?.available) return <p className="check-inline-note">Dependency projection unavailable.</p>;
  return (
    <>
      <div className="stat-strip">
        <Stat label="Applications" value={String(data.nodes.length)} detail="Nodes with manifests" />
        <Stat label="Declared edges" value={String(data.declared)} detail="None independently verified" />
        <Stat label="Declared cycles" value={String(data.cycles.length)} detail="Reported, not resolved" />
        <Stat label="Missing required" value={String(data.missing_required.length)} detail="Required but unavailable/unknown" />
      </div>
      {data.cycles.length ? (
        <div className="check-callout is-warning" style={{ marginTop: 10 }}>
          <strong>Declared dependency cycles:</strong>
          <ul className="check-list" style={{ marginTop: 6 }}>
            {data.cycles.map((cycle, index) => <li key={index}>{cycle.join(" → ")}</li>)}
          </ul>
        </div>
      ) : null}
      {data.edges.length ? (
        <div className="check-table-wrap" style={{ marginTop: 10 }}>
          <table className="check-table compact">
            <thead><tr><th>From</th><th>To</th><th>Kind</th><th>Required</th><th>Status</th><th>Provenance</th></tr></thead>
            <tbody>
              {data.edges.slice(0, 60).map((edge, index) => (
                <tr key={`${edge.from}-${edge.to}-${index}`}>
                  <td><strong>{edge.from}</strong></td>
                  <td>{edge.to}</td>
                  <td>{edge.kind}</td>
                  <td>{edge.required ? "Yes" : "No"}</td>
                  <td><SimpleStatusBadge state={statusState(edge.status)} label={edge.status} /></td>
                  <td className="check-sub">{edge.provenance}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : <p className="check-inline-note">No declared dependency edges.</p>}
      <p className="check-inline-note">{data.note}</p>
    </>
  );
}

function ApplicationDetailModal({ appId, onClose }: { appId: string; onClose: () => void }) {
  const detail = useApi<CacDetail>(apiPath(`/api/cac/applications/${encodeURIComponent(appId)}`));
  const [view, setView] = useState<ViewId>("overview");
  const data = detail.data;
  return (
    <Modal title={data?.summary?.name || appId} eyebrow="CAC application" wide onClose={onClose}>
      {detail.loading && !data ? <LoadingBlock label="Loading application" /> : null}
      {detail.error ? <ErrorState message={errorMessage(detail.error)} onRetry={detail.reload} /> : null}
      {data?.available ? (
        <>
          <div className="check-detail-head">
            <div>
              <div className="check-detail-tags">
                <Tag>{data.summary.kind}</Tag>
                <Tag>{data.summary.category}</Tag>
                <SimpleStatusBadge state={statusState(data.summary.readiness)} label={`readiness: ${data.summary.readiness}`} />
                <Tag>declared L{data.summary.declared_participation ?? "?"}</Tag>
                <Tag>{data.summary.independent_qualification === null ? "unqualified" : `qualified L${data.summary.independent_qualification}`}</Tag>
                {data.summary.any_stale ? <Tag tone="accent">stale observation</Tag> : null}
              </div>
              <p><code>{data.app_id}</code> · {data.summary.manifest_path}</p>
            </div>
          </div>

          <div className="check-tabs" role="tablist" aria-label="Application views" style={{ marginTop: 12 }}>
            {VIEWS.map((item) => (
              <button key={item.id} type="button" role="tab" className="check-tab" aria-selected={view === item.id}
                      onClick={() => setView(item.id)}>{item.label}</button>
            ))}
          </div>

          <div style={{ marginTop: 12 }}>
            {view === "overview" ? <OverviewView detail={data} /> : null}
            {view === "capabilities" ? <CapabilitiesView capabilities={data.views.capabilities} /> : null}
            {view === "health" ? <HealthView detail={data} /> : null}
            {view === "activity" ? <JsonView title="Activity" value={data.views.activity} note="Empty or unknown means no activity was observed; it is not a claim of health." /> : null}
            {view === "quality" ? <JsonView title="Quality" value={data.views.quality} note="Quality is a separate understanding dimension; unknown is expected early." /> : null}
            {view === "problems" ? <ProblemsView problems={data.views.problems} /> : null}
            {view === "dependencies" ? <DependenciesView dependencies={data.views.dependencies} /> : null}
            {view === "evidence" ? <EvidenceView evidence={data.views.evidence} /> : null}
            {view === "cultivation" ? <JsonView title="Cultivation understanding" value={data.views.cultivation} note="Interpretation derived from declared evidence; it never grants authority." /> : null}
          </div>
          <p className="check-inline-note">{data.note}</p>
        </>
      ) : null}
    </Modal>
  );
}

function OverviewView({ detail }: { detail: CacDetail }) {
  const app = detail.views.overview.application;
  return (
    <>
      <div className="check-text-block check-modal-section">
        <strong>Purpose</strong>
        <p>{String(app.purpose ?? "No purpose recorded.")}</p>
      </div>
      <dl className="key-values check-modal-section">
        {detail.source_observation ? (
          <>
            <KeyValue label="Source revision (live)">{ctxText(detail.source_observation.revision)}</KeyValue>
            <KeyValue label="Source branch">{ctxText(detail.source_observation.branch)}</KeyValue>
            <KeyValue label="Source dirty">{ctxText(detail.source_observation.dirty)}</KeyValue>
            <KeyValue label="Source observed at">{ctxText(detail.source_observation.observed_at)}</KeyValue>
            {detail.source_observation.stale_manifest_evidence ? (
              <KeyValue label="Manifest source evidence">
                <Tag tone="accent">stale (revision mismatch)</Tag>
              </KeyValue>
            ) : null}
          </>
        ) : null}
        <KeyValue label="Purpose authority">{ctxText(app.purpose_authority)}</KeyValue>
        <KeyValue label="Owner">{ctxText(app.owner)}</KeyValue>
        <KeyValue label="Version">{ctxText(app.version)}</KeyValue>
        <KeyValue label="Repository">{ctxText(app.repository)}</KeyValue>
        <KeyValue label="Declared participation">{participationLabel(detail.summary.declared_participation)}</KeyValue>
        <KeyValue label="Participation basis">{ctxText(detail.summary.participation_basis)}</KeyValue>
        <KeyValue label="Independent qualification">
          {detail.summary.independent_qualification === null ? "Unqualified (no independent record)" : `Level ${detail.summary.independent_qualification}`}
        </KeyValue>
        <KeyValue label="Manifest path"><code>{detail.summary.manifest_path}</code></KeyValue>
      </dl>
    </>
  );
}

function CapabilitiesView({ capabilities }: { capabilities: CacCapability[] }) {
  if (!capabilities.length) return <EmptyState title="No declared capabilities" description="The manifest declares no capabilities." />;
  return (
    <div className="check-table-wrap">
      <table className="check-table compact">
        <thead><tr><th>Capability</th><th>Side effects</th><th>Approval</th><th>Risk</th><th>Maturity</th><th>Operational status</th></tr></thead>
        <tbody>
          {capabilities.map((cap) => (
            <tr key={cap.id}>
              <td>
                <strong>{cap.name}</strong>
                <span className="check-sub"><code>{cap.qualified_id}</code></span>
                <span className="check-sub check-clamp">{cap.description}</span>
              </td>
              <td>{cap.side_effects}{cap.read_only ? " · read-only" : ""}</td>
              <td>{cap.requires_approval ? "Required" : "Not required"}</td>
              <td>{cap.risk}</td>
              <td>{cap.maturity}</td>
              <td>{cap.operational_status}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function HealthView({ detail }: { detail: CacDetail }) {
  const dims = detail.views.health.dimensions;
  return (
    <>
      <div className="check-detail-tags" style={{ marginBottom: 8 }}>
        <SimpleStatusBadge state={statusState(detail.views.health.readiness)} label={`readiness: ${detail.views.health.readiness}`} />
        {detail.views.health.stale ? <Tag tone="accent">stale observation</Tag> : null}
      </div>
      <div className="check-table-wrap">
        <table className="check-table compact">
          <thead><tr><th>Dimension</th><th>Status</th><th>Declared</th><th>Source</th><th>Observed</th><th>Expires</th><th>Qualification</th></tr></thead>
          <tbody>
            {Object.entries(dims).map(([name, dim]: [string, CacDimension]) => (
              <tr key={name}>
                <td><strong>{name}</strong></td>
                <td><SimpleStatusBadge state={statusState(dim.status)} label={dim.status} />{dim.stale ? <span className="check-sub">stale</span> : null}</td>
                <td>{dim.declared_status}</td>
                <td>{dim.source}</td>
                <td className="nowrap">{dim.observed_at || "—"}</td>
                <td className="nowrap">{dim.expires_at || "—"}</td>
                <td>{dim.qualification}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  );
}

function ProblemsView({ problems }: { problems: Array<Record<string, unknown>> }) {
  if (!problems.length) return <p className="check-inline-note">No declared problems.</p>;
  return (
    <ul className="check-list">
      {problems.map((problem, index) => (
        <li key={index}>
          <strong>{ctxText(problem.id)}</strong> · {ctxText(problem.severity)} · {ctxText(problem.status)}
          <div>{ctxText(problem.summary)}</div>
        </li>
      ))}
    </ul>
  );
}

function DependenciesView({ dependencies }: { dependencies: Array<Record<string, unknown>> }) {
  if (!dependencies.length) return <p className="check-inline-note">No declared dependencies.</p>;
  return (
    <div className="check-table-wrap">
      <table className="check-table compact">
        <thead><tr><th>Name</th><th>Kind</th><th>Required</th><th>Status</th><th>Notes</th></tr></thead>
        <tbody>
          {dependencies.map((dep, index) => (
            <tr key={index}>
              <td><strong>{ctxText(dep.name)}</strong></td>
              <td>{ctxText(dep.kind)}</td>
              <td>{dep.required ? "Yes" : "No"}</td>
              <td><SimpleStatusBadge state={statusState(ctxText(dep.status))} label={ctxText(dep.status)} /></td>
              <td>{ctxText(dep.notes)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function EvidenceView({ evidence }: { evidence: CacDetail["views"]["evidence"] }) {
  return (
    <>
      <Section title="Declared evidence" description="Self-reported; not independent qualification.">
        {evidence.declared.length ? (
          <ul className="check-list">
            {evidence.declared.map((row, index) => (
              <li key={index}><strong>{ctxText(row.capability)}</strong> · {JSON.stringify(row.evidence)}</li>
            ))}
          </ul>
        ) : <p className="check-inline-note">No declared capability evidence.</p>}
      </Section>
      <Section title="Qualification" description="Claimed vs independently demonstrated.">
        <JsonView title="Qualification record" value={evidence.qualification} note="A self-reported conformance block is never independent qualification." />
      </Section>
      <Section title="Source observation" description="What was observed about the source tree.">
        <JsonView title="Source" value={evidence.source} note="Dirty worktrees require a fingerprint to be reproducible." />
      </Section>
    </>
  );
}

function JsonView({ title, value, note }: { title: string; value: unknown; note: string }) {
  return (
    <div className="check-modal-section">
      <strong>{title}</strong>
      {value === null || value === undefined ? <p className="check-inline-note">Not available.</p> : <pre className="check-pre">{JSON.stringify(value, null, 2)}</pre>}
      <p className="check-inline-note">{note}</p>
    </div>
  );
}
