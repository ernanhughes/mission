import { useEffect, useState, type ReactNode } from "react";
import { useSearchParams } from "react-router-dom";
import {
  AlertTriangle,
  ArrowDown,
  ArrowUp,
  Ban,
  Check,
  ChevronRight,
  Clock,
  Copy,
  Database,
  FileText,
  Lock,
  Pause,
  Play,
  RefreshCw,
  RotateCcw,
  Search,
  Send,
  ShieldCheck,
  X,
} from "lucide-react";
import { api } from "../api/client";
import { useApi } from "../api/useApi";
import { EmptyState, ErrorState, LoadingBlock, Section, Tag } from "../components/ui";
import { titleCase } from "../lib/format";
import {
  actionCategoryForCatalogue,
  actionCategoryForResearch,
  actionDraftFromFinding,
  actionDraftFromGeneric,
  actionStatusTone,
  attentionGroup,
  attentionPromptFinding,
  buildEngineeringPrompt,
  buildGenericEngineeringPrompt,
  catalogueSeed,
  countValue,
  deriveAffectedProjects,
  findingLabel,
  formatCount,
  integrationSeed,
  isEligibleAttention,
  isEligiblePortfolio,
  parseReinView,
  portfolioPromptFinding,
  promptCategory,
  queueSeed,
  refreshReceiptCoverage,
  researchSeed,
  REIN_VIEWS,
  snapshotAgeLabel,
  sortAttention,
  stateLabel,
  stateTone,
  stepTone,
  truncateNote,
  verdictMeta,
  workflowMeta,
  type ReinActionDraft,
  type ReinActionProposal,
  type ReinActionsResponse,
  type ReinAttention,
  type ReinCatalogueRecord,
  type ReinCatalogueResponse,
  type ReinCoverageResponse,
  type ReinCoverageRow,
  type ReinDiscoveryRecord,
  type ReinDispatchStatus,
  type ReinEnvelope,
  type ReinIntegrationOpportunity,
  type ReinProfile,
  type ReinPromptContext,
  type ReinGenericSeed,
  type ReinPromptFinding,
  type ReinQueueItem,
  type ReinQueueResponse,
  type ReinRefreshStatus,
  type ReinResearchRecord,
  type ReinResearchResponse,
  type ReinTone,
  type ReinView,
  type ReinWorkflow,
  type VerdictMeta,
} from "../features/rein/rein-model";

type ApiQuery<T> = {
  data: T | null;
  error: { message: string } | null;
  loading: boolean;
  reload: () => void;
};

type AttentionGroupFilter = "open" | "historical" | "all";
type PortfolioSort = "repo" | "head" | "verdict" | "detail" | "depth";

const LANE_LABELS: Record<string, string> = {
  historical_deterministic: "Historical deterministic",
  read_only_scheduling: "Read-only scheduling",
  protected_execution: "Protected execution",
  hosted_investigation: "Hosted investigation",
  v3_promotion: "v3 promotion",
};

const LANE_DESCRIPTIONS: Record<string, string> = {
  historical_deterministic: "Deterministic historical records and replay-safe evidence.",
  read_only_scheduling: "Read-only retrieval and scheduling surfaces.",
  protected_execution: "Qualified execution that remains behind approval gates.",
  hosted_investigation: "Hosted investigation capability; activation is blocked.",
  v3_promotion: "Promotion to v3; activation is blocked.",
};

const PORTFOLIO_SORTS: PortfolioSort[] = ["repo", "head", "verdict", "detail", "depth"];

function parseGroupFilter(value: string | null): AttentionGroupFilter {
  return value === "historical" || value === "all" ? value : "open";
}

function parsePortfolioSort(value: string | null): PortfolioSort {
  return value && PORTFOLIO_SORTS.includes(value as PortfolioSort)
    ? (value as PortfolioSort)
    : "repo";
}

function parsePromptSpec(value: string | null): { kind: "attention" | "portfolio"; id: string } | null {
  if (!value) return null;
  const separator = value.indexOf(":");
  if (separator < 0) return null;
  const kind = value.slice(0, separator);
  const id = value.slice(separator + 1);
  if ((kind === "attention" || kind === "portfolio") && id) return { kind, id };
  return null;
}

function envelopeError(data: ReinEnvelope<unknown> | null, fallback: string): string | null {
  if (!data || data.available) return null;
  return [data.reason || fallback, data.error].filter(Boolean).join(" — ");
}

function laneTone(value: string): ReinTone {
  switch (value) {
    case "active":
      return "good";
    case "qualified":
      return "info";
    case "blocked":
    case "unavailable":
      return "bad";
    default:
      return "neutral";
  }
}

export function ReinPage() {
  const [params, setSearchParams] = useSearchParams();
  const view = parseReinView(params.get("view"));
  const status = useApi<ReinEnvelope<never>>("/api/rein/status");
  const portfolio = useApi<ReinEnvelope<ReinProfile>>("/api/rein/portfolio");
  const investigations = useApi<ReinEnvelope<ReinProfile>>("/api/rein/investigations");
  const operations = useApi<ReinEnvelope<ReinAttention>>("/api/rein/operations");
  const refreshStatus = useApi<ReinRefreshStatus>("/api/rein/refresh");
  const coverageQuery = useApi<ReinCoverageResponse>("/api/rein/coverage");
  const queueQuery = useApi<ReinQueueResponse>("/api/rein/queue?limit=250");
  const actionsQuery = useApi<ReinActionsResponse>("/api/rein/actions?limit=250");
  const dispatchQuery = useApi<ReinDispatchStatus>("/api/rein/dispatch");
  const catalogueQuery = useApi<ReinCatalogueResponse>("/api/rein/opportunities?limit=600", {
    enabled: view === "opportunities",
  });
  const researchQuery = useApi<ReinResearchResponse>("/api/rein/research", {
    enabled: view === "research",
  });
  const [refreshedAt, setRefreshedAt] = useState<string | null>(null);
  const [refreshing, setRefreshing] = useState(false);
  const [refreshError, setRefreshError] = useState("");
  const [selectedQueue, setSelectedQueue] = useState<ReinQueueItem | null>(null);
  const [selectedRecord, setSelectedRecord] = useState<ReinCatalogueRecord | null>(null);
  const [selectedIntegration, setSelectedIntegration] = useState<ReinIntegrationOpportunity | null>(null);
  const [selectedDiscovery, setSelectedDiscovery] = useState<ReinDiscoveryRecord | null>(null);
  const [selectedResearch, setSelectedResearch] = useState<ReinResearchRecord | null>(null);
  const [genericPrompt, setGenericPrompt] = useState<{
    seed: ReinGenericSeed;
    generated: string;
    title: string;
    eyebrow: string;
    intro: string;
  } | null>(null);

  const attentionQuery = params.get("aq") ?? "";
  const attentionGroupFilter = parseGroupFilter(params.get("ag"));
  const attentionStateFilter = params.get("ast") ?? "";
  const portfolioQuery = params.get("pq") ?? "";
  const portfolioVerdictFilter = params.get("pv") ?? "";
  const portfolioDepthFilter = params.get("pd") ?? "";
  const portfolioSort = parsePortfolioSort(params.get("ps"));
  const portfolioDirection = params.get("pdir") === "desc" ? "desc" : "asc";

  const profiles = portfolio.data?.available ? (portfolio.data.items ?? []) : [];
  const repositories = profiles.map((item) => item.repo);
  const attentionItems = operations.data?.available ? (operations.data.items ?? []) : [];
  const workflows = operations.data?.available ? (operations.data.workflows ?? []) : [];
  const openAttention = sortAttention(attentionItems.filter((item) => attentionGroup(item.state) === "open"));
  const historicalAttention = sortAttention(
    attentionItems.filter((item) => attentionGroup(item.state) === "historical"),
  );
  const eligibleAttention = attentionItems.filter(isEligibleAttention);
  const eligiblePortfolio = profiles.filter(isEligiblePortfolio);
  const queue = queueQuery.data?.available ? (queueQuery.data.items ?? []) : [];
  const actions = actionsQuery.data?.available ? (actionsQuery.data.items ?? []) : [];
  const catalogue = catalogueQuery.data?.available ? (catalogueQuery.data.items ?? []) : [];
  const researchRecords = researchQuery.data?.available ? (researchQuery.data.items ?? []) : [];

  const fallbackMeta = [portfolio.data, investigations.data, operations.data].find(
    (item) => Boolean(item?.available),
  ) ?? undefined;
  const meta = status.data?.available ? status.data : status.data ? undefined : fallbackMeta;
  const statusError = status.data?.available
    ? null
    : status.error?.message ?? envelopeError(status.data, "REIN snapshot unavailable");
  const context: ReinPromptContext = {
    source: meta?.source ?? "Not recorded",
    observedAt: meta?.observed_at ?? "Not recorded",
    digest: meta?.digest ?? "Not recorded",
  };
  const age = snapshotAgeLabel(meta?.observed_at);

  const tabCounts: Partial<Record<ReinView, number>> = {};
  if (operations.data?.available) tabCounts.attention = attentionItems.length;
  if (portfolio.data?.available) tabCounts.portfolio = profiles.length;
  if (investigations.data?.available) tabCounts.investigations = investigations.data.items?.length ?? 0;
  if (operations.data?.available) tabCounts.workflows = workflows.length;
  if (operations.data?.available) tabCounts.operations = Object.keys(operations.data.lanes ?? {}).length;
  if (queueQuery.data?.available) {
    tabCounts.actions = queueQuery.data.total ?? queue.length;
  } else if (operations.data?.available && portfolio.data?.available) {
    tabCounts.actions = eligibleAttention.length + eligiblePortfolio.length;
  }
  if (catalogueQuery.data?.available) {
    tabCounts.opportunities = catalogueQuery.data.total;
  }
  if (researchQuery.data?.available) {
    tabCounts.research = researchQuery.data.total;
  }

  function updateParams(patch: Record<string, string | null>, replace = true) {
    const next = new URLSearchParams(params);
    for (const [key, value] of Object.entries(patch)) {
      if (value === null || value === "") next.delete(key);
      else next.set(key, value);
    }
    setSearchParams(next, { replace });
  }

  function navigate(nextView: ReinView, extra: Record<string, string> = {}) {
    const next = new URLSearchParams({ view: nextView, ...extra });
    setSearchParams(next);
  }

  function setFilter(key: string, value: string) {
    updateParams({ [key]: value });
  }

  function setAttentionGroup(value: AttentionGroupFilter) {
    updateParams({ ag: value === "open" ? null : value, ast: null });
  }

  function setAttentionState(value: string) {
    updateParams({
      ast: value,
      ag: value && attentionGroupFilter !== "all" ? "all" : attentionGroupFilter === "open" ? null : attentionGroupFilter,
    });
  }

  function togglePortfolioSort(nextSort: PortfolioSort) {
    if (portfolioSort === nextSort) {
      updateParams({ pdir: portfolioDirection === "asc" ? "desc" : "asc" });
      return;
    }
    updateParams({ ps: nextSort, pdir: "asc" });
  }

  function openAttentionRecord(id: string) {
    const next = new URLSearchParams(params);
    next.delete("prompt");
    next.delete("repo");
    next.delete("finding");
    next.set("finding", id);
    setSearchParams(next);
  }

  function openPortfolio(repo: string) {
    const next = new URLSearchParams(params);
    next.delete("prompt");
    next.delete("finding");
    next.delete("repo");
    next.set("repo", repo);
    setSearchParams(next);
  }

  function openPrompt(spec: string) {
    const next = new URLSearchParams(params);
    next.delete("finding");
    next.delete("repo");
    next.set("prompt", spec);
    setSearchParams(next);
  }

  function closeParam(key: string) {
    const next = new URLSearchParams(params);
    next.delete(key);
    setSearchParams(next, { replace: true });
  }

  function reloadViews() {
    status.reload();
    portfolio.reload();
    investigations.reload();
    operations.reload();
    refreshStatus.reload();
    coverageQuery.reload();
    queueQuery.reload();
    actionsQuery.reload();
    dispatchQuery.reload();
    if (view === "opportunities") catalogueQuery.reload();
    if (view === "research") researchQuery.reload();
  }

  async function refreshAll() {
    if (refreshing) return;
    setRefreshing(true);
    setRefreshError("");
    try {
      const result = await api.post<ReinRefreshStatus>("/api/rein/refresh", {});
      reloadViews();
      setRefreshedAt(new Date().toLocaleTimeString());
      if (result.available === false) {
        setRefreshError(result.reason || "Refresh unavailable.");
      } else if (result.last_attempt_failed || result.attempt?.status === "failed") {
        setRefreshError(
          `${result.attempt?.last_error || "Refresh attempt failed"}. Previous success was not replaced; old evidence is not current.`,
        );
      }
    } catch (caught) {
      setRefreshError(caught instanceof Error ? caught.message : "Refresh failed.");
      refreshStatus.reload();
      actionsQuery.reload();
      queueQuery.reload();
    } finally {
      setRefreshing(false);
    }
  }

  function openQueuePrompt(item: ReinQueueItem) {
    setSelectedQueue(null);
    if (item.source_kind === "attention") {
      openPrompt(`attention:${item.source_finding_id}`);
      return;
    }
    if (item.source_kind === "portfolio") {
      openPrompt(`portfolio:${item.source_finding_id}`);
      return;
    }
    const seed = queueSeed(item);
    setSelectedQueue(null);
    setGenericPrompt({
      seed,
      generated: buildGenericEngineeringPrompt(seed, context),
      title: seed.title,
      eyebrow: `${seed.sourceKind} · ${seed.category}`,
      intro: `Deterministic preview for ${seed.sourceKind} ${seed.sourceId}. Pending retention is not approval.`,
    });
  }

  function openCataloguePrompt(record: ReinCatalogueRecord) {
    const seed = catalogueSeed(record);
    setSelectedRecord(null);
    setGenericPrompt({
      seed,
      generated: buildGenericEngineeringPrompt(seed, context),
      title: seed.title,
      eyebrow: `${record.kind} · ${actionCategoryForCatalogue(record)}`,
      intro: `Deterministic preview for ${record.kind} ${record.id}. Source revision ${record.revision || "not recorded"}.`,
    });
  }

  function openIntegrationPrompt(opportunity: ReinIntegrationOpportunity) {
    const seed = integrationSeed(opportunity);
    setSelectedIntegration(null);
    setGenericPrompt({
      seed,
      generated: buildGenericEngineeringPrompt(seed, context),
      title: seed.title,
      eyebrow: `capability integration \u00b7 INTEGRATE`,
      intro: `Deterministic preview for ${opportunity.owner_repository}:${opportunity.capability_id} -> ${opportunity.potential_consumer}. No integration is implemented.`,
    });
  }

  function openResearchPrompt(record: ReinResearchRecord) {
    const seed = researchSeed(record);
    setSelectedResearch(null);
    setGenericPrompt({
      seed,
      generated: buildGenericEngineeringPrompt(seed, context),
      title: seed.title,
      eyebrow: `research · ${actionCategoryForResearch(record)}`,
      intro: `Deterministic preview for outcome ${record.outcome_id}. Negative results are retained, not repaired.`,
    });
  }

  const selectedAttention = params.get("finding")
    ? attentionItems.find((item) => item.id === params.get("finding"))
    : undefined;
  const selectedPortfolio = params.get("repo")
    ? profiles.find((item) => item.repo === params.get("repo"))
    : undefined;
  const promptSpec = parsePromptSpec(params.get("prompt"));
  let activePrompt: ReinPromptFinding | null = null;
  if (promptSpec?.kind === "attention") {
    const item = attentionItems.find((candidate) => candidate.id === promptSpec.id);
    if (item) activePrompt = attentionPromptFinding(item, repositories);
  } else if (promptSpec?.kind === "portfolio") {
    const item = profiles.find((candidate) => candidate.repo === promptSpec.id);
    if (item) activePrompt = portfolioPromptFinding(item);
  }

  const queries = { status, portfolio, investigations, operations, coverage: coverageQuery };

  return (
    <div className="page rein-page">
      <ReinHeader
        status={status}
        meta={meta}
        age={age}
        context={context}
        statusError={statusError}
        refreshStatus={refreshStatus.data}
        refreshedAt={refreshedAt}
        refreshError={refreshError}
        refreshing={refreshing}
        onRefresh={() => void refreshAll()}
        onReload={reloadViews}
      />

      <nav className="rein-tabs" aria-label="REIN views" role="tablist">
        {REIN_VIEWS.map((item) => {
          const selected = view === item.id;
          const count = tabCounts[item.id];
          return (
            <button
              key={item.id}
              type="button"
              role="tab"
              aria-selected={selected}
              className={`rein-tab ${selected ? "rein-tab-active" : ""}`}
              onClick={() => navigate(item.id)}
            >
              {item.label}
              {typeof count === "number" ? <span className="rein-tab-count">{count}</span> : null}
            </button>
          );
        })}
      </nav>

      <main className="rein-view" id="rein-view" role="region" aria-label={`${titleCase(view)} view`}>
        {view === "overview" ? (
          <OverviewView queries={queries} navigate={navigate} onOpenAttention={openAttentionRecord} onOpenPrompt={openPrompt} />
        ) : null}
        {view === "attention" ? (
          <AttentionView
            operations={operations}
            repositories={repositories}
            query={attentionQuery}
            group={attentionGroupFilter}
            stateFilter={attentionStateFilter}
            onQuery={(value) => setFilter("aq", value)}
            onGroup={setAttentionGroup}
            onState={setAttentionState}
            onOpen={openAttentionRecord}
            onPrompt={openPrompt}
          />
        ) : null}
        {view === "portfolio" ? (
          <PortfolioView
            portfolio={portfolio}
            coverage={coverageQuery}
            query={portfolioQuery}
            verdictFilter={portfolioVerdictFilter}
            depthFilter={portfolioDepthFilter}
            sort={portfolioSort}
            direction={portfolioDirection}
            onQuery={(value) => setFilter("pq", value)}
            onVerdict={(value) => setFilter("pv", value)}
            onDepth={(value) => setFilter("pd", value)}
            onSort={togglePortfolioSort}
            onOpen={openPortfolio}
          />
        ) : null}
        {view === "investigations" ? (
          <InvestigationsView
            investigations={investigations}
            onOpenPortfolio={openPortfolio}
            onPrompt={openPrompt}
            navigate={navigate}
          />
        ) : null}
        {view === "workflows" ? <WorkflowsView operations={operations} status={status} /> : null}
        {view === "opportunities" ? (
          <OpportunitiesView
            status={status}
            operations={operations}
            portfolio={portfolio}
            navigate={navigate}
            onOpenPortfolio={openPortfolio}
            catalogue={catalogueQuery}
            onOpenRecord={setSelectedRecord}
            onOpenIntegration={setSelectedIntegration}
            onIntegrationPrompt={openIntegrationPrompt}
          />
        ) : null}
        {view === "research" ? (
          <ResearchView
            status={status}
            operations={operations}
            navigate={navigate}
            research={researchQuery}
            onOpenRecord={setSelectedResearch}
            onOpenDiscovery={setSelectedDiscovery}
          />
        ) : null}
        {view === "actions" ? (
          <ActionsView
            operations={operations}
            portfolio={portfolio}
            attentionItems={eligibleAttention}
            portfolioItems={eligiblePortfolio}
            onPrompt={openPrompt}
            queue={queueQuery}
            actions={actionsQuery}
            dispatch={dispatchQuery}
            refreshStatus={refreshStatus.data}
            onSelectQueue={setSelectedQueue}
            onQueuePrompt={openQueuePrompt}
            onReload={reloadViews}
          />
        ) : null}
        {view === "operations" ? <OperationsView operations={operations} context={context} age={age} /> : null}
      </main>

      {selectedAttention ? (
        <AttentionDrawer
          item={selectedAttention}
          repositories={repositories}
          context={context}
          onClose={() => closeParam("finding")}
          onPrompt={() => openPrompt(`attention:${selectedAttention.id}`)}
        />
      ) : null}
      {selectedPortfolio ? (
        <PortfolioDrawer
          item={selectedPortfolio}
          context={context}
          onClose={() => closeParam("repo")}
          onPrompt={() => openPrompt(`portfolio:${selectedPortfolio.repo}`)}
        />
      ) : null}
      {promptSpec && activePrompt ? (
        <PromptDrawer
          key={params.get("prompt") ?? ""}
          title={activePrompt.kind === "portfolio" ? (activePrompt.repo ?? activePrompt.id) : findingLabel(activePrompt.id)}
          eyebrow={`${activePrompt.kind} · ${activePrompt.category}`}
          intro={`Deterministic preview for ${activePrompt.id}. Edit freely, then copy or save a pending action. No AI call or execution occurs.`}
          generated={buildEngineeringPrompt(activePrompt, context)}
          makeDraft={(text) => actionDraftFromFinding(activePrompt, context, text)}
          onClose={() => closeParam("prompt")}
          onSaved={reloadViews}
        />
      ) : null}
      {genericPrompt ? (
        <PromptDrawer
          key={`${genericPrompt.seed.sourceKind}:${genericPrompt.seed.sourceId}`}
          title={genericPrompt.title}
          eyebrow={genericPrompt.eyebrow}
          intro={genericPrompt.intro}
          generated={genericPrompt.generated}
          makeDraft={(text) => actionDraftFromGeneric(genericPrompt.seed, context, text)}
          onClose={() => setGenericPrompt(null)}
          onSaved={reloadViews}
        />
      ) : null}
      {selectedQueue ? (
        <QueueDrawer
          item={selectedQueue}
          context={context}
          onClose={() => setSelectedQueue(null)}
          onPrompt={() => openQueuePrompt(selectedQueue)}
        />
      ) : null}
      {selectedRecord ? (
        <CatalogueDrawer
          record={selectedRecord}
          context={context}
          onClose={() => setSelectedRecord(null)}
          onPrompt={() => openCataloguePrompt(selectedRecord)}
        />
      ) : null}
      {selectedResearch ? (
        <ResearchDrawer
          record={selectedResearch}
          context={context}
          onClose={() => setSelectedResearch(null)}
          onPrompt={() => openResearchPrompt(selectedResearch)}
        />
      ) : null}
      {selectedIntegration ? (
        <IntegrationDrawer
          opportunity={selectedIntegration}
          onClose={() => setSelectedIntegration(null)}
          onPrompt={() => openIntegrationPrompt(selectedIntegration)}
        />
      ) : null}
      {selectedDiscovery ? (
        <DiscoveryDrawer
          discovery={selectedDiscovery}
          onClose={() => setSelectedDiscovery(null)}
        />
      ) : null}
      {promptSpec && !activePrompt ? (
        <Drawer title="Engineering prompt" eyebrow="REIN action preview" onClose={() => closeParam("prompt")}>
          {operations.loading || portfolio.loading ? (
            <LoadingBlock compact label="Resolving finding" />
          ) : (
            <EmptyState
              title="Finding unavailable"
              description="This prompt is linked to a finding that is not present in the current REIN response."
            />
          )}
        </Drawer>
      ) : null}
    </div>
  );
}

function ReinHeader({
  status,
  meta,
  age,
  context,
  statusError,
  refreshStatus,
  refreshedAt,
  refreshError,
  refreshing,
  onRefresh,
  onReload,
}: {
  status: ApiQuery<ReinEnvelope<never>>;
  meta: ReinEnvelope<unknown> | undefined;
  age: string;
  context: ReinPromptContext;
  statusError: string | null;
  refreshStatus: ReinRefreshStatus | null;
  refreshedAt: string | null;
  refreshError: string;
  refreshing: boolean;
  onRefresh: () => void;
  onReload: () => void;
}) {
  const loading = status.loading && !status.data;
  const latest = refreshStatus?.latest_success;
  const attemptFailed = Boolean(refreshStatus?.last_attempt_failed);
  const coverage = latest?.coverage;
  const changed = (latest?.repos ?? []).filter((item) => item.head_changed).length;
  return (
    <header className="rein-header">
      <div className="rein-header-main">
        <span className="eyebrow">REIN · portfolio integrity ledger</span>
        <h1>REIN — Portfolio Integrity &amp; Improvement</h1>
        <p className="rein-purpose">
          A read-only engineering view of repository coverage, open attention, workflow evidence,
          individual capability records, a deterministic daily action queue, and a pending-only action store.
        </p>

        <div className="rein-source-strip" aria-label="Snapshot provenance">
          {loading ? <span className="rein-source-loading">Loading snapshot metadata…</span> : null}
          {!loading && statusError ? (
            <span className="rein-source-unavailable">
              <AlertTriangle size={14} /> {statusError}
            </span>
          ) : null}
          {!loading && !statusError && meta ? (
            <>
              <span className="rein-source-item rein-source-wide">
                <span className="rein-source-label">
                  <Database size={13} /> Assessment source
                </span>
                <span>{meta.source || "Not recorded"}</span>
              </span>
              <span className="rein-source-item">
                <span className="rein-source-label">
                  <Clock size={13} /> Assessment observed
                </span>
                <span>{meta.observed_at || "Not recorded"}</span>
              </span>
              <span className="rein-source-item">
                <span className="rein-source-label">Digest</span>
                <code>{meta.digest || "Not recorded"}</code>
              </span>
              <span className="rein-age-badge" title="Assessment snapshot age; this is not live data">
                Historical assessment · {age}
              </span>
            </>
          ) : null}
        </div>

        <div className={`rein-refresh-strip ${attemptFailed ? "rein-refresh-strip-failed" : ""}`} aria-label="Read-only refresh status">
          <div className="rein-refresh-strip-main">
            <span className="rein-source-label">
              <RefreshCw size={13} /> Latest read-only observation
            </span>
            {latest ? (
              <span>
                <strong>{latest.observed_at}</strong> · {refreshReceiptCoverage(latest)}
                {changed ? ` · ${changed} revision change${changed === 1 ? "" : "s"}.` : " · no head change recorded."}
              </span>
            ) : (
              <span>None recorded. The assessment snapshot below remains historical; use the refresh control to observe all accessible snapshot repositories in bounded batches.</span>
            )}
            {attemptFailed ? (
              <span className="rein-refresh-failure" role="alert">
                <AlertTriangle size={13} /> Last refresh attempt failed: {refreshStatus?.last_attempt?.last_error || "unknown error"}. Previous success was not replaced; old evidence is not presented as current.
              </span>
            ) : null}
            {refreshError ? <span className="rein-refresh-failure" role="alert">{refreshError}</span> : null}
          </div>
          <div className="rein-refresh-actions">
            <button
              type="button"
              className="button button-primary button-small"
              onClick={onRefresh}
              disabled={refreshing || refreshStatus?.can_refresh === false}
              title={refreshStatus?.cannot_refresh_reason ?? "Run the read-only HEAD observation for all accessible snapshot repositories"}
            >
              <RefreshCw size={14} className={refreshing ? "rein-spin" : ""} />
              {refreshing ? "Refreshing…" : "Refresh evidence"}
            </button>
            <button type="button" className="button button-ghost button-small" onClick={onReload}>
              Reload view
            </button>
            {refreshedAt ? <span className="rein-refresh-note">Refresh requested {refreshedAt}.</span> : null}
          </div>
        </div>

        <div className="rein-boundary-note">
          <Lock size={14} aria-hidden="true" />
          <span>
            Read-only boundary for source evidence: no repository writes, execution, model calls, approvals, or purchases.
            Mission stores only its own refresh receipts and pending proposals.
            {meta
              ? ` Assessment ${context.digest} observed ${context.observedAt}; it remains historical after a refresh.`
              : " Snapshot metadata is unavailable."}
          </span>
        </div>
      </div>
      <div className="rein-header-actions">
        <span className="rein-refresh-note">
          Refresh = read-only HEAD observation of all accessible snapshot repositories in bounded batches. It does not re-run inventory or assessment.
        </span>
      </div>
    </header>
  );
}

function OverviewView({
  queries,
  navigate,
  onOpenAttention,
  onOpenPrompt,
}: {
  queries: {
    status: ApiQuery<ReinEnvelope<never>>;
    portfolio: ApiQuery<ReinEnvelope<ReinProfile>>;
    investigations: ApiQuery<ReinEnvelope<ReinProfile>>;
    operations: ApiQuery<ReinEnvelope<ReinAttention>>;
    coverage: ApiQuery<ReinCoverageResponse>;
  };
  navigate: (view: ReinView, extra?: Record<string, string>) => void;
  onOpenAttention: (id: string) => void;
  onOpenPrompt: (spec: string) => void;
}) {
  const { status, portfolio, operations, coverage } = queries;
  const counts = status.data?.available ? status.data.counts : undefined;
  const profiles = portfolio.data?.available ? (portfolio.data.items ?? []) : null;
  const attention = operations.data?.available ? (operations.data.items ?? []) : null;
  const workflows = operations.data?.available ? (operations.data.workflows ?? []) : null;
  const openAttention = attention
    ? sortAttention(attention.filter((item) => attentionGroup(item.state) === "open"))
    : null;
  const historicalAttention = attention
    ? attention.filter((item) => attentionGroup(item.state) === "historical")
    : null;
  const workflowAttention = workflows
    ? workflows.filter((item) => Boolean(item.blocker) || workflowMeta(item.status).classification !== "Live verified")
    : null;

  if (status.loading && !status.data) return <LoadingBlock label="Loading REIN snapshot" />;
  if (status.error && !status.data?.available) return <ErrorState message={status.error.message} onRetry={status.reload} />;
  if (!status.data) return <LoadingBlock label="Loading REIN snapshot" />;
  if (!status.data.available) {
    return (
      <ErrorState
        message={envelopeError(status.data, "REIN snapshot unavailable") ?? "REIN snapshot unavailable"}
        onRetry={status.reload}
      />
    );
  }

  const inventoried = countValue(counts, "repos_inventoried");
  const profiled = countValue(counts, "repos_profiled");
  const coverageCounts = coverage.data?.available ? coverage.data.counts : undefined;
  const coverageBefore = coverage.data?.before?.counts;
  const coverageBlockers = coverage.data?.assessment_blockers ?? {};
  const confirmedDefects = countValue(counts, "confirmed_defects");
  const repairsPending = countValue(counts, "repairs_pending");
  const integrationLimitations = countValue(counts, "integration_limitations");
  const underutilised = countValue(counts, "underutilised_capabilities");
  const workflowsAttempted = countValue(counts, "workflows_attempted");
  const productionComplete = countValue(counts, "workflows_production_complete");
  const nonInventoried = profiles?.filter((item) => item.verdict !== "inventoried").length;
  const inventoriedOnly = profiles?.filter((item) => item.verdict === "inventoried").length;
  const workflowValue =
    operations.loading && !operations.data
      ? "…"
      : operations.data?.available
        ? String(workflowAttention?.length ?? 0)
        : "Unavailable";
  const workflowDetail =
    operations.data?.available
      ? `${workflows?.filter((item) => item.blocker).length ?? 0} with blockers of ${workflows?.length ?? 0} recorded${
          workflowsAttempted === undefined ? "" : `; source reports ${workflowsAttempted} attempted`
        }.`
      : operations.loading
        ? "Loading workflow records."
        : "Operations endpoint unavailable; no count inferred.";

  return (
    <>
      <div className="rein-metric-grid" aria-label="Primary REIN metrics">
        <MetricCard
          label="Repositories inventoried"
          value={formatCount(inventoried, true)}
          detail={
            profiled === undefined
              ? "Profile count not reported."
              : `${profiled} profiled; inventory is not verification.`
          }
          onClick={() => navigate("portfolio")}
        />
        <MetricCard
          label="Confirmed defects"
          value={formatCount(confirmedDefects, true)}
          detail={
            nonInventoried === undefined
              ? "Source aggregate; portfolio records loading."
              : `Source aggregate; ${nonInventoried} portfolio records carry a verdict.`
          }
          onClick={() => navigate("investigations")}
        />
        <MetricCard
          label="Open repairs"
          value={formatCount(repairsPending, true)}
          detail="Snapshot count for repairs_pending; zero is a recorded zero."
          onClick={() => navigate("attention")}
        />
        <MetricCard
          label="Integration limitations"
          value={formatCount(integrationLimitations, true)}
          detail="Source aggregate; no one-to-one limitation list is exposed."
          onClick={() => navigate("attention")}
        />
        <MetricCard
          label="Underutilised capabilities"
          value={formatCount(underutilised, true)}
          detail="393 tested-not-demonstrated capabilities; individual rows are in Opportunities."
          onClick={() => navigate("opportunities")}
        />
        <MetricCard
          label="Workflows needing attention"
          value={workflowValue}
          detail={workflowDetail}
          onClick={() => navigate("workflows")}
        />
      </div>

      <Section
        title="Evidence coverage"
        description="Observed is a read-only HEAD read. Assessed means a deep portfolio record at the snapshot revision. Verified means independent reproduction."
        className="rein-section"
        actions={<TextButton onClick={() => navigate("portfolio")}>Open coverage matrix</TextButton>}
      >
        {coverage.loading && !coverage.data ? <LoadingBlock compact label="Loading coverage" /> : null}
        {coverage.error ? <ErrorState message={coverage.error.message} onRetry={coverage.reload} /> : null}
        {coverage.data && !coverage.data.available ? (
          <UnavailableNote label="Coverage unavailable" reason={coverage.data.reason} />
        ) : null}
        {coverageCounts ? (
          <>
            <div className="rein-aggregate-grid rein-aggregate-grid-large">
              <AggregateStat label="Inventoried" value={`${coverageCounts.inventoried}/${coverageCounts.repos_total}`} />
              <AggregateStat
                label="Observed (now)"
                value={`${coverageCounts.observed}/${coverageCounts.repos_total}`}
              />
              <AggregateStat
                label="Previous refresh observed"
                value={coverageBefore ? `${coverageBefore.observed}/${coverageBefore.repos_total}` : "Not recorded"}
              />
              <AggregateStat label="Deep assessed" value={`${coverageCounts.assessed}/${coverageCounts.repos_total}`} />
              <AggregateStat
                label="Assessed at current revision"
                value={`${coverageCounts.assessed_at_current_revision}/${coverageCounts.repos_total}`}
              />
              <AggregateStat
                label="Independently verified"
                value={`${coverageCounts.independently_verified}/${coverageCounts.repos_total}`}
              />
            </div>
            <div className="rein-summary-strip rein-queue-summary">
              {Object.entries(coverageBlockers)
                .filter(([key, value]) => key !== "none" && Number(value) > 0)
                .map(([key, value]) => (
                  <AggregateStat key={key} label={titleCase(key)} value={value} />
                ))}
            </div>
            <p className="rein-integrity-note">
              {coverage.data?.limitations?.[1] ??
                "Inventory, profile and HEAD observation are not assessment."}
            </p>
          </>
        ) : null}
      </Section>

      <div className="rein-overview-grid">
        <Section
          title="Current integrity"
          description="Only counts and records present in this snapshot. No score is inferred."
          className="rein-section"
        >
          <dl className="rein-fact-list">
            <div>
              <dt>Repository coverage</dt>
              <dd>
                <strong>{formatCount(inventoried, true)}</strong> inventoried;{" "}
                <strong>{formatCount(profiled, true)}</strong> profiled;{" "}
                <strong>{coverageCounts ? `${coverageCounts.observed}/${coverageCounts.repos_total}` : "unknown"}</strong> observed;{" "}
                <strong>{coverageCounts ? `${coverageCounts.assessed}/${coverageCounts.repos_total}` : "unknown"}</strong> deep assessed;{" "}
                <strong>{coverageCounts ? `${coverageCounts.independently_verified}/${coverageCounts.repos_total}` : "unknown"}</strong> independently verified.
                <span className="rein-fact-note"> Inventory, survey and HEAD observation are not assessment.</span>
              </dd>
            </div>
            <div>
              <dt>Assessment depth</dt>
              <dd>
                {coverageCounts ? (
                  <>
                    <strong>{coverageCounts.assessed}</strong> deep assessed;{" "}
                    <strong>{coverageCounts.survey_only}</strong> survey/inventory only;{" "}
                    <strong>{coverageCounts.stale_assessment}</strong> assessed records have moved revisions.
                    <span className="rein-fact-note"> A profile is not a clean verdict or an assessment.</span>
                  </>
                ) : profiles ? (
                  <>
                    <strong>{inventoriedOnly}</strong> inventoried-only;{" "}
                    <strong>{nonInventoried}</strong> with a recorded verdict.
                    <span className="rein-fact-note"> Inventoried ≠ verified.</span>
                  </>
                ) : (
                  "Portfolio unavailable."
                )}
              </dd>
            </div>
            <div>
              <dt>Attention</dt>
              <dd>
                {openAttention && historicalAttention ? (
                  <>
                    <strong>{openAttention.length}</strong> open/actionable;{" "}
                    <strong>{historicalAttention.length}</strong> historical/resolved.
                  </>
                ) : (
                  "Attention endpoint unavailable."
                )}
              </dd>
            </div>
            <div>
              <dt>Workflows</dt>
              <dd>
                {workflows ? (
                  <>
                    <strong>{workflows.filter((item) => item.blocker).length}</strong> record a blocker;{" "}
                    <strong>{formatCount(productionComplete, true)}</strong> production-complete
                    {workflowsAttempted === undefined ? "" : ` of ${workflowsAttempted} attempted`}.
                  </>
                ) : (
                  "Workflow records unavailable."
                )}
              </dd>
            </div>
          </dl>
          <p className="rein-integrity-note">
            Source note: {status.data.source || "Not recorded"}. Counts are snapshot aggregates; a
            profile is not a clean verdict and an executed step is not live verification.
          </p>
        </Section>

        <Section
          title="Highest-priority open attention"
          description="Ranked by the recorded state, then id. Historical records stay in Attention."
          className="rein-section"
          actions={<TextButton onClick={() => navigate("attention")}>View all attention</TextButton>}
        >
          {operations.loading && !operations.data ? <LoadingBlock compact label="Loading attention" /> : null}
          {operations.error ? <ErrorState message={operations.error.message} onRetry={operations.reload} /> : null}
          {operations.data && !operations.data.available ? (
            <UnavailableNote label="Attention unavailable" reason={operations.data.reason} />
          ) : null}
          {openAttention ? (
            openAttention.length === 0 ? (
              <EmptyState title="No open attention" description="No records are currently classified open/actionable." />
            ) : (
              <div className="rein-mini-list">
                {openAttention.slice(0, 4).map((item) => {
                  const category = promptCategory("attention", item.state);
                  const affected = deriveAffectedProjects(item.id, item.note, profiles?.map((p) => p.repo) ?? []);
                  return (
                    <div className="rein-mini-row" key={item.id}>
                      <button type="button" className="rein-mini-main" onClick={() => onOpenAttention(item.id)}>
                        <span className="rein-mini-title">{findingLabel(item.id)}</span>
                        <StatePill label={stateLabel(item.state)} tone={stateTone(item.state)} raw={item.state} />
                        <span className="rein-mini-note">{truncateNote(item.note, 170)}</span>
                        <span className="rein-mini-meta">
                          {affected.length ? `Affected: ${affected.join(", ")} · ` : ""}
                          Derived: {category}
                        </span>
                      </button>
                      {isEligibleAttention(item) ? (
                        <button
                          type="button"
                          className="button button-secondary button-small"
                          onClick={() => onOpenPrompt(`attention:${item.id}`)}
                        >
                          Draft prompt
                        </button>
                      ) : null}
                    </div>
                  );
                })}
              </div>
            )
          ) : null}
        </Section>
      </div>

      <div className="rein-overview-grid rein-overview-grid-secondary">
        <Section
          title="Workflow blockers"
          description="Recorded blockers only; absence of a blocker is not production verification."
          className="rein-section"
          actions={<TextButton onClick={() => navigate("workflows")}>View all workflows</TextButton>}
        >
          {workflows ? (
            workflows.filter((item) => item.blocker).length === 0 ? (
              <EmptyState title="No workflow blockers" description="No blockers are recorded in this snapshot." />
            ) : (
              <div className="rein-mini-list">
                {workflows
                  .filter((item) => item.blocker)
                  .slice(0, 4)
                  .map((workflow) => {
                    const meta = workflowMeta(workflow.status);
                    return (
                      <button
                        type="button"
                        className="rein-mini-main rein-mini-main-block"
                        key={workflow.id}
                        onClick={() => navigate("workflows")}
                      >
                        <span className="rein-mini-title">{workflow.name}</span>
                        <span className="rein-mini-meta">
                          {workflow.id} · <StatePill label={meta.label} tone={meta.tone} raw={workflow.status} />
                        </span>
                        <span className="rein-mini-note">{workflow.blocker}</span>
                      </button>
                    );
                  })}
              </div>
            )
          ) : operations.loading ? (
            <LoadingBlock compact label="Loading workflows" />
          ) : (
            <UnavailableNote label="Workflow records unavailable" reason={operations.error?.message ?? "Operations endpoint unavailable"} />
          )}
        </Section>

        <Section
          title="Resolved / historical"
          description="Historical records remain accessible; they are not promoted to current action."
          className="rein-section"
          actions={
            <TextButton onClick={() => navigate("attention", { ag: "historical" })}>
              Open historical attention
            </TextButton>
          }
        >
          {historicalAttention ? (
            <>
              <div className="rein-history-count">
                <strong>{historicalAttention.length}</strong>
                <span>attention records classified historical/resolved by their actual state strings.</span>
              </div>
              <div className="rein-breakdown" aria-label="Historical attention state breakdown">
                {stateBreakdown(historicalAttention).slice(0, 5).map(([state, count]) => (
                  <span key={state}>
                    {stateLabel(state)} <strong>{count}</strong>
                  </span>
                ))}
              </div>
            </>
          ) : operations.loading ? (
            <LoadingBlock compact label="Loading history" />
          ) : (
            <UnavailableNote label="Historical records unavailable" reason={operations.error?.message ?? "Operations endpoint unavailable"} />
          )}
        </Section>
      </div>

      <Section
        title="Opportunity & research records"
        description="Snapshot aggregates plus separate read-only projections of actual Inspect and research records."
        className="rein-section rein-section-last"
        actions={
          <div className="button-row">
            <TextButton onClick={() => navigate("opportunities")}>Opportunities</TextButton>
            <TextButton onClick={() => navigate("research")}>Research</TextButton>
          </div>
        }
      >
        <div className="rein-aggregate-grid">
          <AggregateStat label="Underutilised capabilities" value={formatCount(underutilised, true)} />
          <AggregateStat label="Deferred opportunities" value={formatCount(countValue(counts, "deferred_opportunities"), true)} />
          <AggregateStat label="Improvement records" value={formatCount(countValue(counts, "improvement_records"), true)} />
          <AggregateStat label="Research discoveries" value={formatCount(countValue(counts, "research_discoveries"), true)} />
          <AggregateStat label="Research outcomes" value={formatCount(countValue(counts, "research_outcomes"), true)} />
          <AggregateStat label="W2 experiments" value={formatCount(countValue(counts, "w2_experiments"), true)} />
          <AggregateStat label="Retrieval eval queries" value={formatCount(countValue(counts, "retrieval_eval_queries"), true)} />
        </div>
        <div className="rein-limitation">
          <FileText size={16} aria-hidden="true" />
          <div>
            <strong>Individual opportunity and research inventories are not exposed by rein-mc-readonly-v1.</strong>
            <span>
              The cards above are snapshot aggregates. Separate read-only projections expose actual
              individual Inspect capability/opportunity records and research outcomes on their tabs;
              no row is derived from an aggregate.
            </span>
          </div>
        </div>
      </Section>
    </>
  );
}

function MetricCard({
  label,
  value,
  detail,
  onClick,
}: {
  label: string;
  value: ReactNode;
  detail: string;
  onClick: () => void;
}) {
  return (
    <button type="button" className="rein-metric" onClick={onClick}>
      <span className="rein-metric-label">
        {label} <ChevronRight size={13} aria-hidden="true" />
      </span>
      <strong className="rein-metric-value">{value}</strong>
      <span className="rein-metric-detail">{detail}</span>
    </button>
  );
}

function AggregateStat({ label, value }: { label: string; value: ReactNode }) {
  return (
    <div className="rein-aggregate-stat">
      <span>{label}</span>
      <strong>{value}</strong>
    </div>
  );
}

function TextButton({ children, onClick }: { children: ReactNode; onClick: () => void }) {
  return (
    <button type="button" className="text-link rein-text-button" onClick={onClick}>
      {children} <ChevronRight size={13} aria-hidden="true" />
    </button>
  );
}

function ViewHeading({
  eyebrow,
  title,
  description,
  meta,
}: {
  eyebrow: string;
  title: string;
  description: string;
  meta?: ReactNode;
}) {
  return (
    <div className="rein-view-heading">
      <div>
        <span className="eyebrow">{eyebrow}</span>
        <h2>{title}</h2>
        <p>{description}</p>
      </div>
      {meta ? <div className="rein-view-heading-meta">{meta}</div> : null}
    </div>
  );
}

function StatePill({ label, tone, raw }: { label: string; tone: ReinTone; raw: string }) {
  return (
    <span className={`rein-state rein-tone-${tone}`} title={raw} data-state={raw}>
      <span className="rein-state-dot" aria-hidden="true" />
      {label}
    </span>
  );
}

function UnavailableNote({ label, reason }: { label: string; reason?: string }) {
  return (
    <div className="rein-unavailable-note">
      <AlertTriangle size={16} aria-hidden="true" />
      <div>
        <strong>{label}</strong>
        {reason ? <span>{reason}</span> : null}
      </div>
    </div>
  );
}

function stateBreakdown(items: ReinAttention[]): Array<[string, number]> {
  const counts = new Map<string, number>();
  for (const item of items) counts.set(item.state, (counts.get(item.state) ?? 0) + 1);
  return [...counts.entries()].sort((left, right) => right[1] - left[1] || left[0].localeCompare(right[0]));
}

function AttentionView({
  operations,
  repositories,
  query,
  group,
  stateFilter,
  onQuery,
  onGroup,
  onState,
  onOpen,
  onPrompt,
}: {
  operations: ApiQuery<ReinEnvelope<ReinAttention>>;
  repositories: string[];
  query: string;
  group: AttentionGroupFilter;
  stateFilter: string;
  onQuery: (value: string) => void;
  onGroup: (value: AttentionGroupFilter) => void;
  onState: (value: string) => void;
  onOpen: (id: string) => void;
  onPrompt: (spec: string) => void;
}) {
  if (operations.loading && !operations.data) return <LoadingBlock label="Loading attention records" />;
  if (operations.error && !operations.data?.available) return <ErrorState message={operations.error.message} onRetry={operations.reload} />;
  if (!operations.data) return <LoadingBlock label="Loading attention records" />;
  if (!operations.data.available) {
    return (
      <ErrorState
        message={envelopeError(operations.data, "Attention records unavailable") ?? "Attention records unavailable"}
        onRetry={operations.reload}
      />
    );
  }

  const items = operations.data.items ?? [];
  const states = [...new Set(items.map((item) => item.state))].sort((left, right) => left.localeCompare(right));
  const openCount = items.filter((item) => attentionGroup(item.state) === "open").length;
  const historyCount = items.length - openCount;
  const normalizedQuery = query.trim().toLowerCase();
  const filtered = items.filter((item) => {
    if (group !== "all" && attentionGroup(item.state) !== group) return false;
    if (stateFilter && item.state !== stateFilter) return false;
    if (!normalizedQuery) return true;
    const affected = deriveAffectedProjects(item.id, item.note, repositories).join(" ");
    return `${item.id} ${item.state} ${item.note} ${affected}`.toLowerCase().includes(normalizedQuery);
  });
  const openFiltered = sortAttention(filtered.filter((item) => attentionGroup(item.state) === "open"));
  const historyFiltered = sortAttention(filtered.filter((item) => attentionGroup(item.state) === "historical"));

  return (
    <>
      <ViewHeading
        eyebrow="Attention"
        title="Open findings, blockers and historical records"
        description="State strings are preserved exactly. The default view is open/actionable; use the group and state filters to inspect history."
        meta={
          <>
            <span><strong>{openCount}</strong> open</span>
            <span><strong>{historyCount}</strong> historical</span>
            <span><strong>{items.length}</strong> total</span>
          </>
        }
      />

      <div className="rein-toolbar">
        <label className="search-field">
          <Search size={15} aria-hidden="true" />
          <span className="rein-visually-hidden">Search attention</span>
          <input
            aria-label="Search attention"
            placeholder="Search id, state, note or affected project"
            value={query}
            onChange={(event) => onQuery(event.target.value)}
          />
        </label>
        <label className="select-field">
          <span className="rein-visually-hidden">Attention group</span>
          <select aria-label="Attention group" value={group} onChange={(event) => onGroup(event.target.value as AttentionGroupFilter)}>
            <option value="open">Open / action needed</option>
            <option value="historical">Historical / resolved</option>
            <option value="all">All records</option>
          </select>
        </label>
        <label className="select-field">
          <span className="rein-visually-hidden">Attention state</span>
          <select aria-label="Attention state" value={stateFilter} onChange={(event) => onState(event.target.value)}>
            <option value="">All states</option>
            {states.map((state) => (
              <option value={state} key={state}>
                {stateLabel(state)} — {state}
              </option>
            ))}
          </select>
        </label>
        <span className="toolbar-count">
          {filtered.length} of {items.length}
        </span>
      </div>

      {items.length === 0 ? (
        <EmptyState
          title="No attention records"
          description="The operations endpoint is available but contains no attention items."
        />
      ) : filtered.length === 0 ? (
        <EmptyState
          title="No matching attention records"
          description="Adjust the search, group, or exact state filter. Historical records are available in the Historical / resolved group."
        />
      ) : group === "all" ? (
        <div className="rein-attention-groups">
          <AttentionGroupSection
            title="Open / action needed"
            description="Incomplete, blocked, pending or negative records."
            items={openFiltered}
            repositories={repositories}
            onOpen={onOpen}
            onPrompt={onPrompt}
            empty="No open records match these filters."
          />
          <AttentionGroupSection
            title="Historical / resolved"
            description="Records closed by their recorded state. They remain accessible and are not promoted to action."
            items={historyFiltered}
            repositories={repositories}
            onOpen={onOpen}
            onPrompt={onPrompt}
            empty="No historical records match these filters."
            historical
          />
        </div>
      ) : (
        <AttentionGroupSection
          title={group === "open" ? "Open / action needed" : "Historical / resolved"}
          description={
            group === "open"
              ? "Incomplete, blocked, pending or negative records."
              : "Records closed by their recorded state. They remain accessible and are not promoted to action."
          }
          items={group === "open" ? openFiltered : historyFiltered}
          repositories={repositories}
          onOpen={onOpen}
          onPrompt={onPrompt}
          empty="No records match these filters."
          historical={group === "historical"}
        />
      )}
    </>
  );
}

function AttentionGroupSection({
  title,
  description,
  items,
  repositories,
  onOpen,
  onPrompt,
  empty,
  historical = false,
}: {
  title: string;
  description: string;
  items: ReinAttention[];
  repositories: string[];
  onOpen: (id: string) => void;
  onPrompt: (spec: string) => void;
  empty: string;
  historical?: boolean;
}) {
  return (
    <section className={`rein-attention-group ${historical ? "rein-attention-group-history" : ""}`}>
      <div className="rein-group-heading">
        <h3>{title}</h3>
        <span>{items.length}</span>
      </div>
      <p className="rein-group-description">{description}</p>
      {items.length === 0 ? (
        <p className="rein-group-empty">{empty}</p>
      ) : (
        <div className="rein-attention-list">
          {items.map((item) => {
            const affected = deriveAffectedProjects(item.id, item.note, repositories);
            const category = promptCategory("attention", item.state);
            const eligible = isEligibleAttention(item);
            return (
              <article className="rein-attention-row" key={item.id}>
                <div className="rein-row-head">
                  <div className="rein-row-title-wrap">
                    <h4>{findingLabel(item.id)}</h4>
                    <code className="rein-row-id">{item.id}</code>
                  </div>
                  <div className="rein-row-actions">
                    {eligible ? (
                      <button
                        type="button"
                        className="button button-secondary button-small"
                        onClick={() => onPrompt(`attention:${item.id}`)}
                      >
                        Draft engineering prompt
                      </button>
                    ) : null}
                    <button
                      type="button"
                      className="button button-ghost button-small"
                      onClick={() => onOpen(item.id)}
                    >
                      Details
                    </button>
                  </div>
                </div>
                <div className="rein-row-badges">
                  <StatePill label={stateLabel(item.state)} tone={stateTone(item.state)} raw={item.state} />
                  <Tag tone={eligible ? "accent" : "default"}>Derived: {category}</Tag>
                  <Tag>{historical ? "Historical / resolved" : "Open / action needed"}</Tag>
                </div>
                <p className="rein-row-note">
                  <span>Recorded evidence / next action</span>
                  {truncateNote(item.note, 300)}
                </p>
                <div className="rein-row-meta">
                  <span>
                    <strong>Affected project:</strong>{" "}
                    {affected.length ? `${affected.join(", ")} (inferred)` : "Not inferable from the snapshot"}
                  </span>
                  <span>
                    <strong>Exact state:</strong> <code>{item.state}</code>
                  </span>
                </div>
              </article>
            );
          })}
        </div>
      )}
    </section>
  );
}

function PortfolioView({
  portfolio,
  coverage,
  query,
  verdictFilter,
  depthFilter,
  sort,
  direction,
  onQuery,
  onVerdict,
  onDepth,
  onSort,
  onOpen,
}: {
  portfolio: ApiQuery<ReinEnvelope<ReinProfile>>;
  coverage: ApiQuery<ReinCoverageResponse>;
  query: string;
  verdictFilter: string;
  depthFilter: string;
  sort: PortfolioSort;
  direction: "asc" | "desc";
  onQuery: (value: string) => void;
  onVerdict: (value: string) => void;
  onDepth: (value: string) => void;
  onSort: (value: PortfolioSort) => void;
  onOpen: (repo: string) => void;
}) {
  const [blockerFilter, setBlockerFilter] = useState("");
  if (portfolio.loading && !portfolio.data) return <LoadingBlock label="Loading portfolio" />;
  if (portfolio.error && !portfolio.data?.available) return <ErrorState message={portfolio.error.message} onRetry={portfolio.reload} />;
  if (!portfolio.data) return <LoadingBlock label="Loading portfolio" />;
  if (!portfolio.data.available) {
    return (
      <ErrorState
        message={envelopeError(portfolio.data, "Portfolio unavailable") ?? "Portfolio unavailable"}
        onRetry={portfolio.reload}
      />
    );
  }

  const items = portfolio.data.items ?? [];
  const coverageRows = coverage.data?.available ? coverage.data.rows ?? [] : [];
  const coverageByRepo = new Map(coverageRows.map((row) => [row.repo, row]));
  const blockers = [...new Set(coverageRows.map((row) => row.primary_blocker).filter(Boolean))].sort();
  const verdicts = [...new Set(items.map((item) => item.verdict))].sort((left, right) => left.localeCompare(right));
  const depths = [...new Set(items.map((item) => item.depth))].sort((left, right) => left.localeCompare(right));
  const normalizedQuery = query.trim().toLowerCase();
  const filtered = items.filter((item) => {
    if (verdictFilter && item.verdict !== verdictFilter) return false;
    if (depthFilter && item.depth !== depthFilter) return false;
    if (blockerFilter) {
      const row = coverageByRepo.get(item.repo);
      if (!row || row.primary_blocker !== blockerFilter) return false;
    }
    if (!normalizedQuery) return true;
    return `${item.repo} ${item.head} ${item.verdict} ${item.detail} ${item.depth}`
      .toLowerCase()
      .includes(normalizedQuery);
  });
  const sorted = [...filtered].sort((left, right) => {
    const result = String(left[sort]).localeCompare(String(right[sort]), undefined, {
      numeric: true,
      sensitivity: "base",
    });
    return direction === "asc" ? result : -result;
  });
  const inventoriedOnly = items.filter((item) => item.verdict === "inventoried").length;

  return (
    <>
      <ViewHeading
        eyebrow="Portfolio"
        title="Repository inventory and recorded verdicts"
        description="Inventoried means present in the inventory/profile, not verified. Verdicts are preserved exactly and are never upgraded by a profile."
        meta={
          <>
            <span><strong>{items.length}</strong> repositories</span>
            <span><strong>{coverage.data?.counts.observed ?? "?"}</strong> observed</span>
            <span><strong>{coverage.data?.counts.assessed ?? "?"}</strong> deep assessed</span>
            <span><strong>{coverage.data?.counts.independently_verified ?? "?"}</strong> independently verified</span>
          </>
        }
      />

      {coverage.data?.available ? (
        <>
          <div className="rein-aggregate-grid rein-aggregate-grid-large">
            <AggregateStat label="Previous refresh observed" value={coverage.data.before ? `${coverage.data.before.counts.observed}/${coverage.data.before.counts.repos_total}` : "Not recorded"} />
            <AggregateStat label="Observed now" value={`${coverage.data.counts.observed}/${coverage.data.counts.repos_total}`} />
            <AggregateStat label="Deep assessed" value={`${coverage.data.counts.assessed}/${coverage.data.counts.repos_total}`} />
            <AggregateStat label="Assessed at current revision" value={`${coverage.data.counts.assessed_at_current_revision}/${coverage.data.counts.repos_total}`} />
          </div>
          <div className="rein-summary-strip rein-queue-summary">
            {Object.entries(coverage.data.assessment_blockers)
              .filter(([key, value]) => key !== "none" && Number(value) > 0)
              .map(([key, value]) => (
                <AggregateStat key={key} label={titleCase(key)} value={value} />
              ))}
          </div>
        </>
      ) : null}

      <div className="rein-toolbar">
        <label className="search-field">
          <Search size={15} aria-hidden="true" />
          <span className="rein-visually-hidden">Search portfolio</span>
          <input
            aria-label="Search portfolio"
            placeholder="Search repository, revision, verdict or detail"
            value={query}
            onChange={(event) => onQuery(event.target.value)}
          />
        </label>
        <label className="select-field">
          <span className="rein-visually-hidden">Portfolio verdict</span>
          <select aria-label="Portfolio verdict" value={verdictFilter} onChange={(event) => onVerdict(event.target.value)}>
            <option value="">All verdicts</option>
            {verdicts.map((verdict) => (
              <option value={verdict} key={verdict}>
                {verdictMeta(verdict).label} — {verdict}
              </option>
            ))}
          </select>
        </label>
        <label className="select-field">
          <span className="rein-visually-hidden">Portfolio depth</span>
          <select aria-label="Portfolio depth" value={depthFilter} onChange={(event) => onDepth(event.target.value)}>
            <option value="">All depths</option>
            {depths.map((depth) => (
              <option value={depth} key={depth}>
                {depth}
              </option>
            ))}
          </select>
        </label>
        <label className="select-field">
          <span className="rein-visually-hidden">Coverage blocker</span>
          <select aria-label="Coverage blocker" value={blockerFilter} onChange={(event) => setBlockerFilter(event.target.value)}>
            <option value="">All coverage blockers</option>
            {blockers.map((blocker) => (
              <option value={blocker} key={blocker}>
                {titleCase(blocker)} ({coverage.data?.assessment_blockers[blocker] ?? 0})
              </option>
            ))}
          </select>
        </label>
        <span className="toolbar-count">
          {filtered.length} of {items.length}
        </span>
      </div>

      {items.length === 0 ? (
        <EmptyState
          title="No repository profiles"
          description="The portfolio endpoint is available but contains no repository profiles."
        />
      ) : sorted.length === 0 ? (
        <EmptyState title="No matching repositories" description="Adjust the search or verdict/depth filter." />
      ) : (
        <>
          <div className="table-wrap rein-table-wrap">
            <table className="data-table rein-portfolio-table">
              <thead>
                <tr>
                  <SortHeader label="Repository" sortKey="repo" active={sort} direction={direction} onSort={onSort} />
                  <SortHeader label="Revision" sortKey="head" active={sort} direction={direction} onSort={onSort} />
                  <SortHeader label="Verdict / status" sortKey="verdict" active={sort} direction={direction} onSort={onSort} />
                  <SortHeader label="Detail" sortKey="detail" active={sort} direction={direction} onSort={onSort} />
                  <SortHeader label="Depth / evidence" sortKey="depth" active={sort} direction={direction} onSort={onSort} />
                  <th scope="col"><span className="rein-visually-hidden">Actions</span></th>
                </tr>
              </thead>
              <tbody>
                {sorted.map((item) => {
                  const meta = verdictMeta(item.verdict);
                  const coverageRow = coverageByRepo.get(item.repo);
                  return (
                    <tr
                      key={item.repo}
                      tabIndex={0}
                      onClick={() => onOpen(item.repo)}
                      onKeyDown={(event) => {
                        if (event.key === "Enter" || event.key === " ") {
                          event.preventDefault();
                          onOpen(item.repo);
                        }
                      }}
                    >
                      <td>
                        <strong>{item.repo}</strong>
                        <span className="table-note">{item.verdict === "inventoried" ? "Inventory only" : "Recorded verdict"}</span>
                      </td>
                      <td><code>{item.head}</code></td>
                      <td>
                        <VerdictPill meta={meta} verdict={item.verdict} />
                        <span className="table-note">{meta.description}</span>
                      </td>
                      <td className="rein-detail-cell">{item.detail}</td>
                      <td>
                        <Tag>{item.depth}</Tag>
                        {coverageRow ? (
                          <>
                            <span className="table-note">
                              {coverageRow.observed ? "observed" : "not observed"} ·{" "}
                              {coverageRow.assessed ? "assessed (snapshot revision)" : "survey/inventory only"} ·{" "}
                              {coverageRow.independently_verified ? "independently verified" : "not independently verified"}
                            </span>
                            <span className="table-note">
                              Blocker: {coverageRow.blocker_label}
                              {coverageRow.revision_changed ? " · revision moved" : ""}
                            </span>
                          </>
                        ) : null}
                      </td>
                      <td className="table-actions">
                        <button
                          type="button"
                          className="button button-ghost button-small"
                          onClick={(event) => {
                            event.stopPropagation();
                            onOpen(item.repo);
                          }}
                        >
                          Details
                        </button>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
          <p className="rein-table-footnote">
            Inventoried = inventory/profile presence only. Observed = a read-only HEAD read. Deep
            assessed = a portfolio record at the snapshot revision; independently verified = a separate
            reproduction. Selecting a row opens the recorded fields and evidence.
          </p>
        </>
      )}
    </>
  );
}

function SortHeader({
  label,
  sortKey,
  active,
  direction,
  onSort,
}: {
  label: string;
  sortKey: PortfolioSort;
  active: PortfolioSort;
  direction: "asc" | "desc";
  onSort: (value: PortfolioSort) => void;
}) {
  const selected = active === sortKey;
  const ariaSort = selected ? (direction === "asc" ? "ascending" : "descending") : "none";
  return (
    <th scope="col" aria-sort={ariaSort}>
      <button type="button" className="rein-sort-button" onClick={() => onSort(sortKey)}>
        {label}
        {selected ? direction === "asc" ? <ArrowUp size={12} /> : <ArrowDown size={12} /> : null}
      </button>
    </th>
  );
}

function VerdictPill({ meta, verdict }: { meta: VerdictMeta; verdict: string }) {
  return (
    <span className={`rein-state rein-tone-${meta.tone}`} title={verdict} data-verdict={verdict}>
      <span className="rein-state-dot" aria-hidden="true" />
      {meta.label}
    </span>
  );
}

function InvestigationsView({
  investigations,
  onOpenPortfolio,
  onPrompt,
  navigate,
}: {
  investigations: ApiQuery<ReinEnvelope<ReinProfile>>;
  onOpenPortfolio: (repo: string) => void;
  onPrompt: (spec: string) => void;
  navigate: (view: ReinView, extra?: Record<string, string>) => void;
}) {
  if (investigations.loading && !investigations.data) return <LoadingBlock label="Loading investigations" />;
  if (investigations.error && !investigations.data?.available) return <ErrorState message={investigations.error.message} onRetry={investigations.reload} />;
  if (!investigations.data) return <LoadingBlock label="Loading investigations" />;
  if (!investigations.data.available) {
    return (
      <ErrorState
        message={envelopeError(investigations.data, "Investigations unavailable") ?? "Investigations unavailable"}
        onRetry={investigations.reload}
      />
    );
  }

  const data = investigations.data;
  const items = data.items ?? [];
  const sorted = [...items].sort((left, right) => {
    const severity = verdictSeverity(left.verdict) - verdictSeverity(right.verdict);
    return severity || left.repo.localeCompare(right.repo);
  });

  return (
    <>
      <ViewHeading
        eyebrow="Investigations"
        title="Non-inventoried portfolio findings"
        description="All records outside the inventoried-only subset, including clean and historical outcomes. Full exposed fields are available under progressive disclosure."
        meta={
          <>
            <span><strong>{items.length}</strong> records</span>
            <span><strong>{items.filter((item) => item.verdict === "confirmed_clean").length}</strong> clean</span>
            <span><strong>{items.filter((item) => isEligiblePortfolio(item)).length}</strong> prompt-eligible</span>
          </>
        }
      />

      {items.length === 0 ? (
        <EmptyState
          title="No investigations"
          description="The investigations endpoint is available but every portfolio item is inventoried-only or none are present."
        />
      ) : (
        <div className="rein-investigation-list">
          {sorted.map((item) => {
            const meta = verdictMeta(item.verdict);
            return (
              <article className="rein-investigation-card" key={item.repo}>
                <div className="rein-row-head">
                  <div>
                    <div className="rein-investigation-title">
                      <h3>{item.repo}</h3>
                      <code>{item.head}</code>
                      <VerdictPill meta={meta} verdict={item.verdict} />
                      <Tag>{item.depth}</Tag>
                    </div>
                    <p className="rein-row-note">{item.detail}</p>
                  </div>
                  <div className="rein-row-actions">
                    {isEligiblePortfolio(item) ? (
                      <button
                        type="button"
                        className="button button-secondary button-small"
                        onClick={() => onPrompt(`portfolio:${item.repo}`)}
                      >
                        Draft engineering prompt
                      </button>
                    ) : null}
                    <button type="button" className="button button-ghost button-small" onClick={() => onOpenPortfolio(item.repo)}>
                      Portfolio record
                    </button>
                  </div>
                </div>
                <details className="rein-evidence-details">
                  <summary>Evidence and assessment fields</summary>
                  <dl className="key-values">
                    <div><dt>Repository</dt><dd>{item.repo}</dd></div>
                    <div><dt>Revision</dt><dd><code>{item.head}</code></dd></div>
                    <div><dt>Recorded verdict</dt><dd><code>{item.verdict}</code> — {meta.description}</dd></div>
                    <div><dt>Depth / coverage</dt><dd>{item.depth}</dd></div>
                    <div><dt>Evidence detail</dt><dd>{item.detail}</dd></div>
                    <div><dt>Source</dt><dd>{data.source || "Not recorded"} · digest {data.digest || "Not recorded"} · observed {data.observed_at || "Not recorded"}</dd></div>
                  </dl>
                  <p className="rein-details-limitation">
                    This is the full evidence payload exposed by the snapshot for this record; the
                    read-only API does not expose additional assessment artifacts here.
                  </p>
                </details>
              </article>
            );
          })}
        </div>
      )}

      <p className="rein-table-footnote">
        Confirmed clean and historical findings remain visible.{" "}
        <button type="button" className="text-link rein-text-button" onClick={() => navigate("portfolio")}>
          Open the full portfolio
        </button>
      </p>
    </>
  );
}

function verdictSeverity(verdict: string): number {
  if (verdict.includes("defect") || verdict.includes("blocked")) return 0;
  if (verdict.includes("unresolved") || verdict.includes("gap")) return 1;
  if (verdict.includes("caveat")) return 2;
  if (verdict === "confirmed_clean") return 3;
  return 4;
}

function WorkflowsView({
  operations,
  status,
}: {
  operations: ApiQuery<ReinEnvelope<ReinAttention>>;
  status: ApiQuery<ReinEnvelope<never>>;
}) {
  if (operations.loading && !operations.data) return <LoadingBlock label="Loading workflows" />;
  if (operations.error && !operations.data?.available) return <ErrorState message={operations.error.message} onRetry={operations.reload} />;
  if (!operations.data) return <LoadingBlock label="Loading workflows" />;
  if (!operations.data.available) {
    return (
      <ErrorState
        message={envelopeError(operations.data, "Workflow records unavailable") ?? "Workflow records unavailable"}
        onRetry={operations.reload}
      />
    );
  }

  const workflows = operations.data.workflows ?? [];
  const sourceCounts = status.data?.available ? status.data.counts : undefined;
  const classificationCounts = new Map<string, number>();
  for (const workflow of workflows) {
    const classification = workflowMeta(workflow.status).classification;
    classificationCounts.set(classification, (classificationCounts.get(classification) ?? 0) + 1);
  }
  const count = (classification: string) => classificationCounts.get(classification) ?? 0;

  return (
    <>
      <ViewHeading
        eyebrow="Workflows"
        title="Recorded cross-system progression"
        description="Stages show the actual system → state pairs. Test-qualified, approval-pending, negative and live-verified records stay distinct."
        meta={
          <>
            <span><strong>{workflows.length}</strong> records</span>
            <span><strong>{count("Live verified")}</strong> live verified</span>
            <span><strong>{count("Approval pending")}</strong> approval pending</span>
          </>
        }
      />

      {workflows.length === 0 ? (
        <EmptyState
          title="No workflow records"
          description="The operations endpoint is available but contains no workflow records."
        />
      ) : (
        <>
          <div className="rein-summary-strip" aria-label="Workflow classifications">
            <AggregateStat label="Test-qualified" value={count("Test-qualified")} />
            <AggregateStat label="Oracle-qualified" value={count("Oracle-qualified")} />
            <AggregateStat label="Approval pending" value={count("Approval pending")} />
            <AggregateStat label="Research executed" value={count("Research executed")} />
            <AggregateStat label="Negative / blocked" value={count("Failed / blocked") + count("Failed / regression") + count("Inconclusive / ceiling")} />
            <AggregateStat label="Live verified" value={count("Live verified")} />
          </div>
          <p className="rein-table-footnote">
            Source counts report {countValue(sourceCounts, "workflows_attempted") ?? "Not reported"} attempted and{" "}
            {countValue(sourceCounts, "workflows_production_complete") ?? "Not reported"} production-complete.
            {" "}{workflows.length} workflow records are exposed. No separate L0–L7 maturity field is present in this snapshot;
            the recorded status strings are preserved below.
          </p>

          <div className="rein-workflow-list">
            {workflows.map((workflow) => (
              <WorkflowCard key={workflow.id} workflow={workflow} />
            ))}
          </div>
        </>
      )}
    </>
  );
}

function WorkflowCard({ workflow }: { workflow: ReinWorkflow }) {
  const meta = workflowMeta(workflow.status);
  return (
    <article className="rein-workflow-card">
      <div className="rein-workflow-head">
        <div>
          <span className="rein-workflow-id">{workflow.id}{workflow.workflow_id ? ` · ${workflow.workflow_id}` : ""}</span>
          <h3>{workflow.name}</h3>
        </div>
        <div className="rein-workflow-badges">
          <StatePill label={meta.label} tone={meta.tone} raw={workflow.status} />
          <Tag tone={meta.tone === "bad" ? "accent" : "default"}>{meta.classification}</Tag>
        </div>
      </div>

      <div className="rein-stage-flow" aria-label={`${workflow.name} stages`}>
        {workflow.steps.map((step, index) => (
          <div className="rein-stage-wrap" key={`${workflow.id}-${step.system}-${index}`}>
            <div className="rein-stage" data-state={step.state}>
              <span className="rein-stage-system">{step.system}</span>
              <ChevronRight size={12} className="rein-stage-arrow" aria-hidden="true" />
              <span className={`rein-stage-state rein-stage-${stepTone(step.state)}`} title={stateLabel(step.state)}>
                {step.state}
              </span>
            </div>
            {index < workflow.steps.length - 1 ? <span className="rein-stage-separator" aria-hidden="true" /> : null}
          </div>
        ))}
      </div>

      {workflow.blocker ? (
        <div className="rein-blocker">
          <AlertTriangle size={15} aria-hidden="true" />
          <div>
            <strong>Blocker</strong>
            <span>{workflow.blocker}</span>
          </div>
        </div>
      ) : null}

      <details className="rein-evidence-details">
        <summary>Step evidence and workflow metadata</summary>
        <ol className="rein-step-evidence">
          {workflow.steps.map((step, index) => (
            <li key={`${workflow.id}-evidence-${index}`}>
              <span><strong>{step.system}</strong> <code>{step.state}</code></span>
              <p>{step.evidence}</p>
            </li>
          ))}
        </ol>
        <dl className="key-values">
          <div><dt>Workflow id</dt><dd>{workflow.id}</dd></div>
          <div><dt>Recorded workflow_id</dt><dd>{workflow.workflow_id || "Not recorded"}</dd></div>
          <div><dt>Raw status</dt><dd><code>{workflow.status}</code></dd></div>
          <div><dt>Maturity field</dt><dd>Not separately exposed by rein-mc-readonly-v1; status strings preserved.</dd></div>
        </dl>
      </details>
    </article>
  );
}

function OpportunitiesView({
  status,
  operations,
  portfolio,
  navigate,
  onOpenPortfolio,
  catalogue,
  onOpenRecord,
  onOpenIntegration,
  onIntegrationPrompt,
}: {
  status: ApiQuery<ReinEnvelope<never>>;
  operations: ApiQuery<ReinEnvelope<ReinAttention>>;
  portfolio: ApiQuery<ReinEnvelope<ReinProfile>>;
  navigate: (view: ReinView, extra?: Record<string, string>) => void;
  onOpenPortfolio: (repo: string) => void;
  catalogue: ApiQuery<ReinCatalogueResponse>;
  onOpenRecord: (record: ReinCatalogueRecord) => void;
  onOpenIntegration: (opportunity: ReinIntegrationOpportunity) => void;
  onIntegrationPrompt: (opportunity: ReinIntegrationOpportunity) => void;
}) {
  const [recordKind, setRecordKind] = useState("");
  const [repository, setRepository] = useState("");
  const [recordStatus, setRecordStatus] = useState("");
  const [consumerFilter, setConsumerFilter] = useState("");
  const [query, setQuery] = useState("");
  const [limit, setLimit] = useState(50);

  if (catalogue.loading && !catalogue.data) return <LoadingBlock label="Loading individual Inspect records" />;
  if (catalogue.error) return <ErrorState message={catalogue.error.message} onRetry={catalogue.reload} />;
  if (!catalogue.data) return <LoadingBlock label="Loading individual Inspect records" />;
  if (!catalogue.data.available) {
    const fallback = status.data?.available ? status.data.counts : undefined;
    return (
      <>
        <ViewHeading eyebrow="Opportunities" title="Individual records unavailable" description={catalogue.data.reason} />
        <UnavailableNote label="Individual Inspect source unavailable" reason={catalogue.data.reason} />
        <div className="rein-aggregate-grid rein-aggregate-grid-large">
          <AggregateStat label="Underutilised capabilities (snapshot aggregate)" value={formatCount(countValue(fallback, "underutilised_capabilities"), true)} />
          <AggregateStat label="Deferred opportunities (snapshot aggregate)" value={formatCount(countValue(fallback, "deferred_opportunities"), true)} />
          <AggregateStat label="Improvement records (snapshot aggregate)" value={formatCount(countValue(fallback, "improvement_records"), true)} />
        </div>
        <div className="rein-limitation">
          <Lock size={16} aria-hidden="true" />
          <div>
            <strong>No individual rows are fabricated from aggregate counts.</strong>
            <span>Restore the Inspect ecosystem outputs or configure MISSION_CONTROL_INSPECT_ECOSYSTEM_DIR; then reload this view.</span>
          </div>
        </div>
      </>
    );
  }

  const items = catalogue.data.items ?? [];
  const repositories = [...new Set(items.map((item) => item.repository).filter(Boolean))].sort((left, right) => left.localeCompare(right));
  const statuses = [...new Set(items.map((item) => item.status).filter(Boolean))].sort((left, right) => left.localeCompare(right));
  const normalizedQuery = query.trim().toLowerCase();
  const integrationOpportunities = catalogue.data.integration_opportunities ?? catalogue.data.consumer_map?.integration_opportunities ?? [];
  const consumerCounts = catalogue.data.consumer_map?.counts;
  const filtered = items.filter((item) => {
    if (recordKind && item.kind !== recordKind) return false;
    if (repository && item.repository !== repository) return false;
    if (recordStatus && item.status !== recordStatus) return false;
    if (consumerFilter) {
      const mapping = item.consumer_map;
      if (consumerFilter === "observed" && !(mapping?.observed_consumers?.length)) return false;
      if (consumerFilter === "potential" && !(mapping?.potential_consumers?.length)) return false;
      if (consumerFilter === "none" && (mapping?.observed_consumers?.length || mapping?.potential_consumers?.length)) return false;
      if (consumerFilter === "unmapped" && !mapping) return false;
    }
    if (!normalizedQuery) return true;
    return `${item.id} ${item.repository} ${item.title} ${item.category} ${item.status} ${item.integration_gap} ${item.description}`
      .toLowerCase()
      .includes(normalizedQuery);
  });
  const visible = filtered.slice(0, limit);
  const counts = catalogue.data.counts;

  return (
    <>
      <ViewHeading
        eyebrow="Opportunities"
        title="Individual capability and opportunity records"
        description="Rows come from the actual Inspect ecosystem outputs. The consumer map separates observed consumers (with source/config/API evidence) from potential consumers; absence is not proof that no consumer exists."
        meta={
          <>
            <span><strong>{counts.capability_records ?? 0}</strong> capability records</span>
            <span><strong>{counts.tested_not_demonstrated ?? 0}</strong> tested-not-demonstrated</span>
            <span><strong>{counts.opportunity_records ?? 0}</strong> opportunities</span>
            <span><strong>{integrationOpportunities.length}</strong> integration opportunities</span>
          </>
        }
      />

      <div className="rein-aggregate-grid rein-aggregate-grid-large">
        <AggregateStat label="Underutilised capability records" value={counts.tested_not_demonstrated ?? "Not reported"} />
        <AggregateStat label="Underutilised candidates" value={counts.underutilised_candidates ?? "Not reported"} />
        <AggregateStat label="Opportunity records" value={counts.opportunity_records ?? "Not reported"} />
        <AggregateStat label="Observed consumer edges" value={consumerCounts?.observed_consumer_edges ?? "Not reported"} />
      </div>

      <div className="rein-limitation">
        <FileText size={16} aria-hidden="true" />
        <div>
          <strong>Consumer evidence is explicit, not inferred from names or documentation.</strong>
          <span>
            {consumerCounts
              ? `${consumerCounts.with_observed_consumer} capabilities have an observed cross-repository consumer; ${consumerCounts.no_observed_consumer} have none; ${consumerCounts.with_potential_consumer} have an evidence-backed potential consumer.`
              : "The consumer map is unavailable; no consumer is inferred."}{" "}
            Current consumer stays null where the Inspect source has no map.
          </span>
        </div>
      </div>

      <Section
        title="Evidence-backed integration opportunities"
        description="Small set derived from the capability consumer map and actual Inspect/contract evidence. None is implemented."
        className="rein-section"
        actions={<Tag>{integrationOpportunities.length} proposed</Tag>}
      >
        {integrationOpportunities.length === 0 ? (
          <UnavailableNote label="Integration opportunities unavailable" reason={catalogue.data.consumer_map?.limitations?.[0]} />
        ) : (
          <div className="rein-mini-list">
            {integrationOpportunities.map((opportunity) => (
              <div className="rein-mini-row" key={opportunity.id}>
                <button type="button" className="rein-mini-main" onClick={() => onOpenIntegration(opportunity)}>
                  <span className="rein-mini-title">{opportunity.title}</span>
                  <span className="rein-mini-meta">
                    <code>{opportunity.owner_repository}:{opportunity.capability_id}</code>{" "}
                    → {opportunity.potential_consumer} · {opportunity.confidence} confidence
                  </span>
                  <span className="rein-mini-note">{truncateNote(opportunity.gap, 220)}</span>
                </button>
                <button type="button" className="button button-secondary button-small" onClick={() => onIntegrationPrompt(opportunity)}>
                  Generate action
                </button>
              </div>
            ))}
          </div>
        )}
      </Section>

      <div className="rein-toolbar">
        <label className="search-field">
          <Search size={15} aria-hidden="true" />
          <span className="rein-visually-hidden">Search individual records</span>
          <input
            aria-label="Search individual records"
            placeholder="Search id, capability, opportunity, repository or gap"
            value={query}
            onChange={(event) => setQuery(event.target.value)}
          />
        </label>
        <label className="select-field">
          <span className="rein-visually-hidden">Record kind</span>
          <select aria-label="Record kind" value={recordKind} onChange={(event) => setRecordKind(event.target.value)}>
            <option value="">All record kinds</option>
            <option value="capability">Capabilities</option>
            <option value="opportunity">Opportunities</option>
          </select>
        </label>
        <label className="select-field">
          <span className="rein-visually-hidden">Record repository</span>
          <select aria-label="Record repository" value={repository} onChange={(event) => setRepository(event.target.value)}>
            <option value="">All repositories</option>
            {repositories.map((repo) => <option value={repo} key={repo}>{repo}</option>)}
          </select>
        </label>
        <label className="select-field">
          <span className="rein-visually-hidden">Record status</span>
          <select aria-label="Record status" value={recordStatus} onChange={(event) => setRecordStatus(event.target.value)}>
            <option value="">All statuses</option>
            {statuses.map((value) => <option value={value} key={value}>{value}</option>)}
          </select>
        </label>
        <label className="select-field">
          <span className="rein-visually-hidden">Consumer evidence</span>
          <select aria-label="Consumer evidence" value={consumerFilter} onChange={(event) => setConsumerFilter(event.target.value)}>
            <option value="">All consumer evidence</option>
            <option value="observed">Observed consumer</option>
            <option value="potential">Potential consumer</option>
            <option value="none">No observed or potential</option>
            <option value="unmapped">Consumer map unavailable</option>
          </select>
        </label>
        <span className="toolbar-count">{filtered.length} of {items.length}</span>
      </div>

      {filtered.length === 0 ? (
        <EmptyState title="No matching records" description="Adjust the kind, repository, status, or search filter." />
      ) : (
        <>
          <div className="table-wrap rein-table-wrap">
            <table className="data-table rein-record-table">
              <thead>
                <tr>
                  <th scope="col">Record</th>
                  <th scope="col">Repository</th>
                  <th scope="col">Consumer evidence</th>
                  <th scope="col">Classification</th>
                  <th scope="col">Integration gap / evidence</th>
                  <th scope="col">Status</th>
                  <th scope="col">Proposal refs</th>
                  <th scope="col"><span className="rein-visually-hidden">Actions</span></th>
                </tr>
              </thead>
              <tbody>
                {visible.map((item) => (
                  <tr key={`${item.kind}:${item.id}`}>
                    <td>
                      <strong>{item.title}</strong>
                      <span className="table-note"><code>{item.kind}:{item.id}</code></span>
                    </td>
                    <td>{item.repository || "Not recorded"}<span className="table-note">{item.revision || "revision not recorded"}</span></td>
                    <td>
                      {item.consumer_map?.available ? (
                        <>
                          <span className="table-note">
                            {item.consumer_map.observed_consumers?.length ?? 0} observed ·{" "}
                            {item.consumer_map.potential_consumers?.length ?? 0} potential
                          </span>
                          <span className="table-note">
                            {item.consumer_map.utilisation_status || "utilisation not recorded"}
                          </span>
                        </>
                      ) : (
                        <span className="table-note">Not in consumer map</span>
                      )}
                    </td>
                    <td><Tag>{item.category}</Tag>{item.underutilised ? <span className="table-note">underutilised</span> : null}</td>
                    <td className="rein-detail-cell">{item.integration_gap || "No gap text recorded."}</td>
                    <td>
                      <Tag tone={item.stale ? "accent" : "default"}>{item.status}</Tag>
                      {item.stale ? <span className="table-note">stale source</span> : null}
                    </td>
                    <td>
                      {item.proposal_refs.length ? (
                        <span className="rein-ref-list">
                          {item.proposal_refs.map((ref) => <code key={ref.proposal_key}>{ref.proposal_key} ({ref.status})</code>)}
                        </span>
                      ) : (
                        <span className="table-note">None matched</span>
                      )}
                    </td>
                    <td className="table-actions">
                      <button type="button" className="button button-ghost button-small" onClick={() => onOpenRecord(item)}>
                        Inspect
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          {filtered.length > visible.length ? (
            <button type="button" className="text-link rein-text-button rein-show-all" onClick={() => setLimit((value) => value + 100)}>
              Show more ({visible.length} of {filtered.length}) <ChevronRight size={13} />
            </button>
          ) : null}
        </>
      )}

      <div className="rein-overview-grid rein-overview-grid-secondary">
        <Section
          title="Derived workflow leads"
          description="Derived from recorded workflow statuses; not a substitute for the individual Inspect records above."
          className="rein-section"
          actions={<TextButton onClick={() => navigate("workflows")}>Open workflows</TextButton>}
        >
          {operations.data?.available ? (
            operations.data.workflows?.length ? (
              <div className="rein-mini-list">
                {operations.data.workflows
                  .filter((workflow) => workflowMeta(workflow.status).classification !== "Live verified")
                  .slice(0, 6)
                  .map((workflow) => {
                    const meta = workflowMeta(workflow.status);
                    return (
                      <button type="button" className="rein-mini-main rein-mini-main-block" key={workflow.id} onClick={() => navigate("workflows")}>
                        <span className="rein-mini-title">{workflow.name}</span>
                        <span className="rein-mini-meta">{workflow.id} · <StatePill label={meta.label} tone={meta.tone} raw={workflow.status} /></span>
                        <span className="rein-mini-note">{workflow.blocker || "Recorded status is not live-verified."}</span>
                      </button>
                    );
                  })}
              </div>
            ) : <EmptyState title="No derived workflow leads" description="No non-live-verified workflow records are present." />
          ) : (
            <UnavailableNote label="Derived workflow leads unavailable" reason={operations.error?.message ?? operations.data?.reason} />
          )}
        </Section>
        <Section
          title="Derived portfolio leads"
          description="Non-inventoried portfolio verdicts that are eligible for a scoped prompt."
          className="rein-section"
          actions={<TextButton onClick={() => navigate("investigations")}>Open investigations</TextButton>}
        >
          {portfolio.data?.available ? (
            portfolio.data.items?.filter(isEligiblePortfolio).length ? (
              <div className="rein-mini-list">
                {portfolio.data.items.filter(isEligiblePortfolio).slice(0, 6).map((item) => {
                  const meta = verdictMeta(item.verdict);
                  return (
                    <button type="button" className="rein-mini-main rein-mini-main-block" key={item.repo} onClick={() => onOpenPortfolio(item.repo)}>
                      <span className="rein-mini-title">{item.repo} <code>{item.head}</code></span>
                      <span className="rein-mini-meta"><StatePill label={meta.label} tone={meta.tone} raw={item.verdict} /> · {item.depth}</span>
                      <span className="rein-mini-note">{item.detail}</span>
                    </button>
                  );
                })}
              </div>
            ) : <EmptyState title="No derived portfolio leads" description="No non-inventoried verdicts are present." />
          ) : (
            <UnavailableNote label="Derived portfolio leads unavailable" reason={portfolio.error?.message ?? portfolio.data?.reason} />
          )}
        </Section>
      </div>
    </>
  );
}

function ResearchView({
  status,
  operations,
  navigate,
  research,
  onOpenRecord,
  onOpenDiscovery,
}: {
  status: ApiQuery<ReinEnvelope<never>>;
  operations: ApiQuery<ReinEnvelope<ReinAttention>>;
  navigate: (view: ReinView, extra?: Record<string, string>) => void;
  research: ApiQuery<ReinResearchResponse>;
  onOpenRecord: (record: ReinResearchRecord) => void;
  onOpenDiscovery: (record: ReinDiscoveryRecord) => void;
}) {
  const [disposition, setDisposition] = useState("");
  const [discoveryState, setDiscoveryState] = useState("");
  if (status.loading && !status.data) return <LoadingBlock label="Loading research aggregates" />;
  if (status.error && !status.data?.available) return <ErrorState message={status.error.message} onRetry={status.reload} />;
  if (!status.data) return <LoadingBlock label="Loading research aggregates" />;
  if (!status.data.available) {
    return (
      <ErrorState
        message={envelopeError(status.data, "Research aggregates unavailable") ?? "Research aggregates unavailable"}
        onRetry={status.reload}
      />
    );
  }

  const counts = status.data.counts;
  const researchData = research.data;
  const records = researchData?.available ? researchData.items ?? [] : [];
  const discoveries = researchData?.available ? researchData.discoveries ?? [] : [];
  const discoveryStates = [...new Set(discoveries.map((item) => item.discovery_state))].sort();
  const filteredDiscoveries = discoveries.filter((item) => !discoveryState || item.discovery_state === discoveryState);
  const dispositions = [...new Set(records.map((item) => item.disposition))].sort();
  const filteredRecords = records.filter((item) => !disposition || item.disposition === disposition);
  const attention = operations.data?.available ? (operations.data.items ?? []) : null;
  const researchAttention = attention
    ? attention.filter(
        (item) =>
          /^(DISC|REPORT|RET|BENCH|REVIEW|EVID|HARNESS|W2|C10Q)/i.test(item.id) ||
          /research|experiment|benchmark|oracle|retrieval/i.test(item.note),
      )
    : null;
  const workflows = operations.data?.available ? (operations.data.workflows ?? []) : null;
  const researchWorkflows = workflows
    ? workflows.filter((workflow) => /research|discovery|experiment|benchmark|oracle|calibration/i.test(`${workflow.name} ${workflow.id}`))
    : null;

  return (
    <>
      <ViewHeading
        eyebrow="Research"
        title="Individual discoveries and research outcomes"
        description="Nine individual discovery rows and 15 outcome rows come from the actual research-outcomes.jsonl. No discovery is manufactured from the snapshot aggregate."
        meta={
          <>
            <span><strong>{discoveries.length}</strong> discovery records</span>
            <span><strong>{records.length}</strong> outcome records</span>
            <span><strong>{formatCount(
              typeof researchData?.counts?.with_independent_verification_blocked === "number"
                ? researchData.counts.with_independent_verification_blocked
                : undefined,
              true,
            )}</strong> verification-blocked</span>
          </>
        }
      />

      <div className="rein-aggregate-grid rein-aggregate-grid-large">
        <AggregateStat label="Individual discoveries" value={discoveries.length} />
        <AggregateStat label="Individual outcomes" value={records.length} />
        <AggregateStat label="Snapshot aggregate discoveries" value={formatCount(countValue(counts, "research_discoveries"), true)} />
        <AggregateStat label="W2 experiments" value={formatCount(countValue(counts, "w2_experiments"), true)} />
      </div>

      <div className="rein-limitation">
        <FileText size={16} aria-hidden="true" />
        <div>
          <strong>Discovery and outcome rows are both actual JSONL records.</strong>
          <span>
            Seven discovery ids are `discovery-arxiv:*`; two are `DISC-C09-*`. The remaining outcome
            rows are experiment/benchmark outcomes. No row is derived from the snapshot aggregate.
          </span>
        </div>
      </div>

      <Section
        title="Individual research discoveries"
        description="Actual discovery rows with source, applicability, evidence level, assessment status and recommended disposition. Presence is not independent assessment."
        className="rein-section"
        actions={<Tag>{discoveries.length} discoveries</Tag>}
      >
        {research.error ? <ErrorState message={research.error.message} onRetry={research.reload} /> : null}
        {researchData && !researchData.available ? (
          <UnavailableNote label="Discovery records unavailable" reason={researchData.reason} />
        ) : null}
        {researchData?.available ? (
          <>
            <div className="rein-toolbar">
              <label className="select-field">
                <span className="rein-visually-hidden">Discovery state</span>
                <select aria-label="Discovery state" value={discoveryState} onChange={(event) => setDiscoveryState(event.target.value)}>
                  <option value="">All discovery states</option>
                  {discoveryStates.map((value) => <option value={value} key={value}>{titleCase(value)}</option>)}
                </select>
              </label>
              <span className="toolbar-count">{filteredDiscoveries.length} of {discoveries.length}</span>
            </div>
            {filteredDiscoveries.length === 0 ? (
              <EmptyState title="No matching discoveries" description="Adjust the discovery-state filter." />
            ) : (
              <div className="rein-research-list">
                {filteredDiscoveries.map((discovery) => (
                  <article className="rein-research-row" key={discovery.id}>
                    <div className="rein-research-main">
                      <div className="rein-queue-head">
                        <h3>{discovery.id}</h3>
                        <div className="rein-queue-badges">
                          <Tag tone={discovery.discovery_state === "rejected_or_deferred" ? "accent" : "default"}>
                            {titleCase(discovery.discovery_state)}
                          </Tag>
                          <Tag>{discovery.assessment_status}</Tag>
                          <Tag>{discovery.evidence_level}</Tag>
                        </div>
                      </div>
                      <div className="rein-queue-meta">
                        <code>{discovery.source || "source not recorded"}</code>
                        <span>{discovery.consumer || "consumer not recorded"}</span>
                        <span>{discovery.observed_at || "observed date not recorded"}</span>
                      </div>
                      <p className="rein-queue-why">{truncateNote(discovery.title, 280)}</p>
                      <p className="rein-mini-meta">
                        Recommended: {discovery.recommended_disposition}
                        {discovery.project_applicability.books.length
                          ? ` · books: ${discovery.project_applicability.books.map((book) => book.book_id || "no target").join(", ")}`
                          : ""}
                      </p>
                    </div>
                    <button type="button" className="button button-ghost button-small" onClick={() => onOpenDiscovery(discovery)}>
                      Inspect
                    </button>
                  </article>
                ))}
              </div>
            )}
          </>
        ) : null}
      </Section>

      <Section
        title="Individual research outcome records"
        description="Actual JSONL records written by the research campaigns. Negative dispositions are preserved exactly."
        className="rein-section"
        actions={
          research.loading && !research.data ? (
            <span className="rein-refresh-note">Loading individual outcomes…</span>
          ) : (
            <Tag>{records.length} records</Tag>
          )
        }
      >
        {research.error ? <ErrorState message={research.error.message} onRetry={research.reload} /> : null}
        {researchData && !researchData.available ? (
          <UnavailableNote label="Individual research records unavailable" reason={researchData.reason} />
        ) : null}
        {researchData?.available ? (
          <>
            <div className="rein-toolbar">
              <label className="select-field">
                <span className="rein-visually-hidden">Research disposition</span>
                <select aria-label="Research disposition" value={disposition} onChange={(event) => setDisposition(event.target.value)}>
                  <option value="">All dispositions</option>
                  {dispositions.map((value) => <option value={value} key={value}>{value}</option>)}
                </select>
              </label>
              <span className="toolbar-count">{filteredRecords.length} of {records.length}</span>
            </div>
            {filteredRecords.length === 0 ? (
              <EmptyState title="No matching research outcomes" description="Adjust the disposition filter." />
            ) : (
              <div className="rein-research-list">
                {filteredRecords.map((record) => (
                  <article className="rein-research-row" key={record.outcome_id}>
                    <div className="rein-research-main">
                      <div className="rein-queue-head">
                        <h3>{record.outcome_id}</h3>
                        <div className="rein-queue-badges">
                          <Tag tone={record.disposition === "REGRESSION" || record.disposition === "NO_BENEFIT" ? "accent" : "default"}>
                            {record.disposition}
                          </Tag>
                          <Tag>{record.consumer || "consumer not recorded"}</Tag>
                          {record.independent_verification.status === "blocked" ? <Tag tone="accent">Verification blocked</Tag> : null}
                        </div>
                      </div>
                      <div className="rein-queue-meta">
                        <code>{record.research_id || "research id not recorded"}</code>
                        <span>{record.observed_at || "observed date not recorded"}</span>
                        <span>{record.experiment.model || "model not recorded"}</span>
                      </div>
                      <p className="rein-queue-why">{truncateNote(record.hypothesis, 280)}</p>
                    </div>
                    <button type="button" className="button button-ghost button-small" onClick={() => onOpenRecord(record)}>
                      Inspect
                    </button>
                  </article>
                ))}
              </div>
            )}
          </>
        ) : null}
      </Section>

      <div className="rein-overview-grid">
        <Section
          title="Derived research attention"
          description="Attention records with research, benchmark, discovery, or report ids/notes. Showing up to 8; open Attention for all records."
          className="rein-section"
          actions={<TextButton onClick={() => navigate("attention")}>Open attention</TextButton>}
        >
          {researchAttention ? (
            researchAttention.length ? (
              <div className="rein-mini-list">
                {researchAttention.slice(0, 8).map((item) => (
                  <button
                    type="button"
                    className="rein-mini-main rein-mini-main-block"
                    key={item.id}
                    onClick={() => navigate("attention", { aq: item.id })}
                  >
                    <span className="rein-mini-title">{findingLabel(item.id)}</span>
                    <span className="rein-mini-meta">
                      <StatePill label={stateLabel(item.state)} tone={stateTone(item.state)} raw={item.state} /> · {attentionGroup(item.state)}
                    </span>
                    <span className="rein-mini-note">{truncateNote(item.note, 170)}</span>
                  </button>
                ))}
              </div>
            ) : (
              <EmptyState title="No derived research attention" description="No research-related attention records are present." />
            )
          ) : operations.loading ? (
            <LoadingBlock compact label="Loading research attention" />
          ) : (
            <UnavailableNote label="Derived research attention unavailable" reason={operations.error?.message ?? operations.data?.reason} />
          )}
        </Section>

        <Section
          title="Derived research workflows"
          description="Workflow names containing research, discovery, experiment, benchmark, oracle, or calibration. Showing up to 8; open Workflows for all records."
          className="rein-section"
          actions={<TextButton onClick={() => navigate("workflows")}>Open workflows</TextButton>}
        >
          {researchWorkflows ? (
            researchWorkflows.length ? (
              <div className="rein-mini-list">
                {researchWorkflows.slice(0, 8).map((workflow) => {
                  const meta = workflowMeta(workflow.status);
                  return (
                    <button
                      type="button"
                      className="rein-mini-main rein-mini-main-block"
                      key={workflow.id}
                      onClick={() => navigate("workflows")}
                    >
                      <span className="rein-mini-title">{workflow.name}</span>
                      <span className="rein-mini-meta">
                        {workflow.id} · <StatePill label={meta.label} tone={meta.tone} raw={workflow.status} />
                      </span>
                      <span className="rein-mini-note">{workflow.blocker || "No blocker recorded."}</span>
                    </button>
                  );
                })}
              </div>
            ) : (
              <EmptyState title="No derived research workflows" description="No research-related workflow records are present." />
            )
          ) : operations.loading ? (
            <LoadingBlock compact label="Loading research workflows" />
          ) : (
            <UnavailableNote label="Derived research workflows unavailable" reason={operations.error?.message ?? operations.data?.reason} />
          )}
        </Section>
      </div>
    </>
  );
}

function ActionsView({
  operations,
  portfolio,
  attentionItems,
  portfolioItems,
  onPrompt,
  queue,
  actions,
  dispatch,
  refreshStatus,
  onSelectQueue,
  onQueuePrompt,
  onReload,
}: {
  operations: ApiQuery<ReinEnvelope<ReinAttention>>;
  portfolio: ApiQuery<ReinEnvelope<ReinProfile>>;
  attentionItems: ReinAttention[];
  portfolioItems: ReinProfile[];
  onPrompt: (spec: string) => void;
  queue: ApiQuery<ReinQueueResponse>;
  actions: ApiQuery<ReinActionsResponse>;
  dispatch: ApiQuery<ReinDispatchStatus>;
  refreshStatus: ReinRefreshStatus | null;
  onSelectQueue: (item: ReinQueueItem) => void;
  onQueuePrompt: (item: ReinQueueItem) => void;
  onReload: () => void;
}) {
  const [query, setQuery] = useState("");
  const [bucket, setBucket] = useState("");
  const [source, setSource] = useState("");
  const [hidePending, setHidePending] = useState(false);
  const [staleOnly, setStaleOnly] = useState(false);
  const [defectOnly, setDefectOnly] = useState(false);
  const [showAll, setShowAll] = useState(false);
  const [selectedAction, setSelectedAction] = useState<ReinActionProposal | null>(null);
  const [dispatchOpen, setDispatchOpen] = useState(false);
  const [copiedAction, setCopiedAction] = useState<string | null>(null);

  const loading =
    (queue.loading && !queue.data) ||
    (actions.loading && !actions.data) ||
    (operations.loading && !operations.data);
  if (loading) return <LoadingBlock label="Loading daily action queue" />;
  if (queue.error || actions.error) {
    return (
      <ErrorState
        message={queue.error?.message ?? actions.error?.message ?? "Action queue unavailable"}
        onRetry={() => {
          queue.reload();
          actions.reload();
        }}
      />
    );
  }
  if (queue.data && !queue.data.available) {
    return <ErrorState message={queue.data.reason || "Daily action queue unavailable"} onRetry={queue.reload} />;
  }

  const queueItems = queue.data?.items ?? [];
  const saved = actions.data?.items ?? [];
  const normalizedQuery = query.trim().toLowerCase();
  const filtered = queueItems.filter((item) => {
    if (bucket && item.bucket !== bucket) return false;
    if (source && item.source_kind !== source) return false;
    if (hidePending && item.pending_action_id) return false;
    if (staleOnly && !item.stale) return false;
    if (defectOnly && !item.defect) return false;
    if (!normalizedQuery) return true;
    return `${item.title} ${item.source_finding_id} ${item.source_state} ${item.summary} ${item.repository} ${item.bucket_label}`
      .toLowerCase()
      .includes(normalizedQuery);
  });
  const visible = showAll ? filtered : filtered.slice(0, 30);
  const buckets = queue.data?.counts.buckets ?? {};
  const staleCount = saved.filter((item) => item.stale).length;
  const pendingCount = saved.filter((item) => item.status === "pending").length;

  async function copySavedPrompt(item: ReinActionProposal) {
    try {
      if (!navigator.clipboard?.writeText) throw new Error("Clipboard API unavailable");
      await navigator.clipboard.writeText(item.engineering_prompt);
      setCopiedAction(item.id);
      window.setTimeout(() => setCopiedAction(null), 2000);
    } catch {
      setCopiedAction("error");
    }
  }

  return (
    <>
      <ViewHeading
        eyebrow="Actions"
        title="Daily action queue and pending proposals"
        description="Deterministic current findings are prioritised below. Generating or saving an action is not approval; the pending store cannot execute or dispatch."
        meta={
          <>
            <span><strong>{queue.data?.total ?? queueItems.length}</strong> current findings</span>
            <span><strong>{pendingCount}</strong> pending</span>
            <span><strong>{staleCount}</strong> stale</span>
          </>
        }
      />

      <div className="rein-contract-grid">
        <div className="rein-contract-card">
          <span>Deterministic action generator</span>
          <strong className="rein-contract-good"><Check size={15} /> Available locally</strong>
          <p>Builds an editable engineering prompt from the selected finding. No model call.</p>
        </div>
        <div className="rein-contract-card">
          <span>Pending retention</span>
          <strong className="rein-contract-good"><Check size={15} /> Available</strong>
          <p>Versioned pending-only store. Persists across restart; pending is not approval.</p>
        </div>
        <div className="rein-contract-card">
          <span>Dispatch / execution</span>
          <strong className="rein-contract-blocked"><Lock size={15} /> BLOCKED</strong>
          <p>{dispatch.data?.reason_text ?? "No governed REIN action dispatch contract exists."}</p>
        </div>
      </div>

      <div className="rein-contract-status" role="note">
        Pending retention: <strong>AVAILABLE</strong>. Approval and dispatch: <strong>BLOCKED</strong>.{" "}
        {refreshStatus?.latest_success
          ? `Last read-only observation ${refreshStatus.latest_success.observed_at}; assessment remains ${refreshStatus.assessment?.observed_at ?? "historical"}.`
          : "No read-only observation recorded; assessment remains historical."}
      </div>

      <Section
        title="Daily action queue"
        description="Current findings only. Historical/completed records and NO_CHANGE research outcomes are excluded; negative results are retained and never mapped to repair."
        className="rein-section"
        actions={
          <div className="button-row">
            <Tag tone="accent">{queue.data?.counts.negative_results ?? 0} negative retained</Tag>
            <Tag>{queue.data?.counts.coverage_gaps ?? 0} coverage gaps</Tag>
            <Tag>{queue.data?.counts.capability_integration_items ?? 0} capability integrations</Tag>
            <Tag>{queue.data?.counts.stale ?? 0} stale source</Tag>
          </div>
        }
      >
        <div className="rein-summary-strip rein-queue-summary">
          {Object.entries(buckets).map(([key, value]) => (
            <AggregateStat key={key} label={titleCase(key)} value={value} />
          ))}
        </div>
        <div className="rein-toolbar">
          <label className="search-field">
            <Search size={15} aria-hidden="true" />
            <span className="rein-visually-hidden">Search daily queue</span>
            <input
              aria-label="Search daily queue"
              placeholder="Search finding, repository, state or evidence"
              value={query}
              onChange={(event) => setQuery(event.target.value)}
            />
          </label>
          <label className="select-field">
            <span className="rein-visually-hidden">Queue category</span>
            <select aria-label="Queue category" value={bucket} onChange={(event) => setBucket(event.target.value)}>
              <option value="">All categories</option>
              {Object.keys(buckets).map((key) => (
                <option value={key} key={key}>{titleCase(key)}</option>
              ))}
            </select>
          </label>
          <label className="select-field">
            <span className="rein-visually-hidden">Queue source</span>
            <select aria-label="Queue source" value={source} onChange={(event) => setSource(event.target.value)}>
              <option value="">All sources</option>
              <option value="attention">Attention</option>
              <option value="portfolio">Portfolio / coverage</option>
              <option value="opportunity">Inspect opportunity</option>
              <option value="capability">Capability integration</option>
              <option value="research">Research outcome</option>
            </select>
          </label>
          <label className="rein-checkbox">
            <input type="checkbox" checked={hidePending} onChange={(event) => setHidePending(event.target.checked)} />
            Hide already pending
          </label>
          <label className="rein-checkbox">
            <input type="checkbox" checked={staleOnly} onChange={(event) => setStaleOnly(event.target.checked)} />
            Stale only
          </label>
          <label className="rein-checkbox">
            <input type="checkbox" checked={defectOnly} onChange={(event) => setDefectOnly(event.target.checked)} />
            Confirmed defects only
          </label>
          <span className="toolbar-count">{filtered.length} of {queueItems.length}</span>
        </div>

        {queueItems.length === 0 ? (
          <EmptyState title="No current findings" description="The queue is available but contains no current actionable records." />
        ) : filtered.length === 0 ? (
          <EmptyState title="No matching queue items" description="Adjust the search, category, or source filter." />
        ) : (
          <div className="rein-queue-list">
            {visible.map((item) => (
              <article className={`rein-queue-row ${item.pending_action_id ? "rein-queue-row-pending" : ""}`} key={item.id}>
                <div className="rein-queue-rank" aria-label={`Priority ${item.rank}`}>{item.rank}</div>
                <div className="rein-queue-main">
                  <div className="rein-queue-head">
                    <h3>{item.title}</h3>
                    <div className="rein-queue-badges">
                      <Tag tone="accent">{item.bucket_label}</Tag>
                      <Tag>{item.action_category}</Tag>
                      {item.negative_result ? <Tag tone="default">Negative retained</Tag> : null}
                      {item.defect ? <Tag tone="accent">Confirmed defect</Tag> : null}
                      {item.coverage_blocker ? <Tag tone="accent">Coverage: {item.coverage_blocker}</Tag> : null}
                      {item.workflow_blocked ? <Tag tone="accent">Blocked workflow</Tag> : null}
                      {item.discovery_state ? <Tag>{titleCase(item.discovery_state)}</Tag> : null}
                      {item.pending_action_id ? <Tag tone="accent">Pending · {item.pending_status}</Tag> : null}
                      {item.stale ? <Tag tone="accent">Stale source</Tag> : null}
                    </div>
                  </div>
                  <div className="rein-queue-meta">
                    <code>{item.source_kind}:{item.source_finding_id}</code>
                    {item.repository ? <span>{item.repository}{item.revision ? ` @ ${item.revision}` : ""}</span> : null}
                    <span>state <code>{item.source_state}</code></span>
                  </div>
                  <p className="rein-queue-why">{truncateNote(item.why, 260)}</p>
                  {item.stale_reason ? <p className="rein-inline-warning"><AlertTriangle size={13} /> {item.stale_reason}</p> : null}
                </div>
                <div className="rein-queue-actions">
                  <button type="button" className="button button-ghost button-small" onClick={() => onSelectQueue(item)}>
                    Inspect
                  </button>
                  <button type="button" className="button button-secondary button-small" onClick={() => onQueuePrompt(item)}>
                    Generate action
                  </button>
                </div>
              </article>
            ))}
          </div>
        )}
        {filtered.length > 30 ? (
          <button type="button" className="text-link rein-text-button rein-show-all" onClick={() => setShowAll((value) => !value)}>
            {showAll ? "Show top 30" : `Show all ${filtered.length}`} <ChevronRight size={13} />
          </button>
        ) : null}
      </Section>

      <Section
        title="Pending action proposals"
        description="Persisted pending records bound to the assessment snapshot shown above. Newer read-only observations and revision changes are flagged as stale; pending is not approval and the lifecycle never executes work."
        className="rein-section"
        actions={<TextButton onClick={() => { actions.reload(); dispatch.reload(); }}>Reload pending</TextButton>}
      >
        {actions.data && !actions.data.available ? (
          <UnavailableNote label="Pending store unavailable" reason={actions.data.reason} />
        ) : saved.length === 0 ? (
          <EmptyState
            title="No pending actions"
            description="Generate an action from the queue, review the prompt, and save it as pending. Nothing is executed."
          />
        ) : (
          <div className="rein-pending-list">
            {saved.map((item) => (
              <article className={`rein-pending-row ${item.stale ? "rein-pending-stale" : ""}`} key={item.id}>
                <div className="rein-pending-main">
                  <div className="rein-queue-head">
                    <h3>{item.title}</h3>
                    <div className="rein-queue-badges">
                      <StatePill label={stateLabel(item.status)} tone={actionStatusTone(item.status)} raw={item.status} />
                      <Tag>{item.category}</Tag>
                      {item.stale ? <Tag tone="accent">Stale evidence</Tag> : null}
                    </div>
                  </div>
                  <div className="rein-queue-meta">
                    <code>{item.source_kind}:{item.source_finding_id}</code>
                    <span>created {new Date(item.created_at).toLocaleString()}</span>
                    <span>assessment {item.source_snapshot_observed_at || "date not recorded"} · snapshot <code>{item.source_snapshot_digest}</code></span>
                    {item.repository ? <span>{item.repository}{item.revision ? ` @ ${item.revision}` : ""}</span> : null}
                  </div>
                  {item.stale ? (
                    <p className="rein-inline-warning"><AlertTriangle size={13} /> {item.reasons.join(" ")}</p>
                  ) : null}
                  <p className="rein-queue-why">{truncateNote(item.description, 220)}</p>
                  <p className="rein-pending-approval"><Lock size={12} /> Not approved. No dispatch or execution route.</p>
                </div>
                <div className="rein-queue-actions">
                  <button type="button" className="button button-ghost button-small" onClick={() => setSelectedAction(item)}>
                    Reopen
                  </button>
                  <button type="button" className="button button-secondary button-small" onClick={() => void copySavedPrompt(item)}>
                    <Copy size={13} /> {copiedAction === item.id ? "Copied" : "Copy prompt"}
                  </button>
                  <button type="button" className="button button-ghost button-small" onClick={() => setDispatchOpen(true)}>
                    Dispatch preview
                  </button>
                </div>
              </article>
            ))}
          </div>
        )}
      </Section>

      <DispatchPanel dispatch={dispatch} onOpen={() => setDispatchOpen(true)} />

      <details className="rein-contract-details">
        <summary>Existing contracts inspected (and why none owns a REIN finding)</summary>
        <dl className="key-values">
          <div>
            <dt>/api/praxis/proposals</dt>
            <dd>Capability-bound governed proposals. REIN attention/portfolio findings do not carry a capability step or accepted criterion contract; importing one would invent a binding.</dd>
          </div>
          <div>
            <dt>/api/inspect/opportunities/{"{id}"}/proposal-draft</dt>
            <dd>Reads only the Inspect consumer snapshot and requires a capability/acceptance draft. It can own Inspect opportunities but not REIN attention/portfolio findings.</dd>
          </div>
          <div>
            <dt>/api/work-envelopes and wo_proposals</dt>
            <dd>Require an existing Work episode/objective and WoFinding binding. REIN findings have no such episode binding; registering one would invent it.</dd>
          </div>
        </dl>
        <p className="rein-details-limitation">
          The smallest legitimate owner is a separate versioned pending-only REIN action store.
          It stores proposal data only and has no execution or approval state.
        </p>
      </details>

      <Section
        title="Open attention findings"
        description="Preserved direct prompt entry point. Historical records are not offered."
        className="rein-section"
      >
        {!operations.data?.available ? (
          <UnavailableNote label="Attention findings unavailable" reason={operations.data?.reason} />
        ) : attentionItems.length ? (
          <div className="rein-action-list">
            {attentionItems.map((item) => (
              <div className="rein-action-row" key={item.id}>
                <div>
                  <strong>{findingLabel(item.id)}</strong>
                  <span className="rein-action-meta">
                    <code>{item.id}</code> · exact state <code>{item.state}</code> · derived {promptCategory("attention", item.state)}
                  </span>
                  <span className="rein-action-note">{truncateNote(item.note, 190)}</span>
                </div>
                <button type="button" className="button button-secondary button-small" onClick={() => onPrompt(`attention:${item.id}`)}>
                  Draft engineering prompt
                </button>
              </div>
            ))}
          </div>
        ) : (
          <EmptyState title="No eligible attention findings" description="No open/actionable attention records are present." />
        )}
      </Section>

      <Section
        title="Portfolio findings"
        description="Preserved direct prompt entry point. Inventoried-only and confirmed-clean records are not offered."
        className="rein-section"
      >
        {!portfolio.data?.available ? (
          <UnavailableNote label="Portfolio findings unavailable" reason={portfolio.data?.reason} />
        ) : portfolioItems.length ? (
          <div className="rein-action-list">
            {portfolioItems.map((item) => (
              <div className="rein-action-row" key={item.repo}>
                <div>
                  <strong>{item.repo}</strong>
                  <span className="rein-action-meta">
                    <code>{item.head}</code> · {verdictMeta(item.verdict).label} · derived {promptCategory("portfolio", item.verdict)}
                  </span>
                  <span className="rein-action-note">{item.detail}</span>
                </div>
                <button type="button" className="button button-secondary button-small" onClick={() => onPrompt(`portfolio:${item.repo}`)}>
                  Draft engineering prompt
                </button>
              </div>
            ))}
          </div>
        ) : (
          <EmptyState title="No eligible portfolio findings" description="No non-inventoried portfolio verdicts are present." />
        )}
      </Section>

      {selectedAction ? (
        <ActionDrawer
          action={selectedAction}
          onClose={() => setSelectedAction(null)}
          onReload={() => {
            actions.reload();
            queue.reload();
            onReload();
          }}
        />
      ) : null}
      {dispatchOpen ? <DispatchDrawer dispatch={dispatch.data} onClose={() => setDispatchOpen(false)} /> : null}
    </>
  );
}

function DispatchPanel({
  dispatch,
  onOpen,
}: {
  dispatch: ApiQuery<ReinDispatchStatus>;
  onOpen: () => void;
}) {
  const status = dispatch.data;
  return (
    <Section
      title="Dispatch preview"
      description="No automatic dispatch. This is a route-eligibility preview, not execution."
      className="rein-section"
      actions={<TextButton onClick={onOpen}>Open full preview</TextButton>}
    >
      {dispatch.loading && !status ? <LoadingBlock compact label="Checking dispatch contracts" /> : null}
      {dispatch.error ? <ErrorState message={dispatch.error.message} onRetry={dispatch.reload} /> : null}
      {status ? (
        <div className={`rein-dispatch-status ${status.dispatch_available ? "rein-dispatch-ok" : "rein-dispatch-blocked"}`}>
          <div>
            <strong>{status.dispatch_available ? "QUALIFIED" : "BLOCKED"}</strong>
            <span>{status.reason_text}</span>
          </div>
          <div className="rein-dispatch-route">
            <span>Route</span>
            <code>{status.route ?? "none"}</code>
            <span>Approval</span>
            <strong>Not requested · pending is not approval</strong>
          </div>
        </div>
      ) : null}
    </Section>
  );
}

function OperationsView({
  operations,
  context,
  age,
}: {
  operations: ApiQuery<ReinEnvelope<ReinAttention>>;
  context: ReinPromptContext;
  age: string;
}) {
  if (operations.loading && !operations.data) return <LoadingBlock label="Loading operations" />;
  if (operations.error && !operations.data?.available) return <ErrorState message={operations.error.message} onRetry={operations.reload} />;
  if (!operations.data) return <LoadingBlock label="Loading operations" />;
  if (!operations.data.available) {
    return (
      <ErrorState
        message={envelopeError(operations.data, "Operations unavailable") ?? "Operations unavailable"}
        onRetry={operations.reload}
      />
    );
  }

  const lanes = Object.entries(operations.data.lanes ?? {});
  const workflows = operations.data.workflows ?? [];
  const blockedLanes = lanes.filter(([, state]) => state === "blocked");
  const blockers = workflows.filter((workflow) => workflow.blocker);

  return (
    <>
      <ViewHeading
        eyebrow="Operations"
        title="Activation lanes and execution restrictions"
        description="Lane states come from the snapshot. This page does not probe live service health or infer health from lane labels."
        meta={
          <>
            <span><strong>{lanes.length}</strong> lanes</span>
            <span><strong>{blockedLanes.length}</strong> blocked</span>
            <span><strong>{blockers.length}</strong> workflow blockers</span>
          </>
        }
      />

      <Section title="Activation matrix" description="Recorded lane states, preserved exactly." className="rein-section">
        {lanes.length ? (
          <div className="rein-lane-grid">
            {lanes.map(([lane, state]) => (
              <div className="rein-lane-card" key={lane}>
                <div>
                  <strong>{LANE_LABELS[lane] ?? titleCase(lane)}</strong>
                  <span>{LANE_DESCRIPTIONS[lane] ?? "Lane description not recorded."}</span>
                </div>
                <StatePill label={stateLabel(state)} tone={laneTone(state)} raw={state} />
                <code>{state}</code>
              </div>
            ))}
          </div>
        ) : (
          <EmptyState title="No lane state" description="The operations endpoint returned no activation lanes." />
        )}
      </Section>

      <div className="rein-overview-grid">
        <Section title="Snapshot and read-only status" description="Provenance as exposed by the API; no live health claim." className="rein-section">
          <dl className="key-values">
            <div><dt>Snapshot source</dt><dd>{context.source}</dd></div>
            <div><dt>Observed</dt><dd>{context.observedAt}</dd></div>
            <div><dt>Snapshot age</dt><dd>{age}</dd></div>
            <div><dt>Digest</dt><dd><code>{context.digest}</code></dd></div>
            <div><dt>Envelope</dt><dd>Available from the read-only operations endpoint.</dd></div>
            <div><dt>Health</dt><dd>Not probed. Lane state is not service health.</dd></div>
          </dl>
          <div className="rein-boundary-note">
            <Lock size={14} aria-hidden="true" />
            <span>No write, execute, approve, purchase, or dispatch capability is present on this page.</span>
          </div>
        </Section>

        <Section title="Recorded blockers" description="Workflow blockers exposed by the snapshot." className="rein-section">
          {blockers.length ? (
            <ul className="rein-blocker-list">
              {blockers.slice(0, 8).map((workflow) => {
                const meta = workflowMeta(workflow.status);
                return (
                  <li key={workflow.id}>
                    <div className="rein-blocker-list-head">
                      <strong>{workflow.name}</strong>
                      <StatePill label={meta.label} tone={meta.tone} raw={workflow.status} />
                    </div>
                    <span>{workflow.blocker}</span>
                  </li>
                );
              })}
            </ul>
          ) : (
            <EmptyState title="No workflow blockers" description="No blockers are recorded in this snapshot." />
          )}
        </Section>
      </div>
    </>
  );
}

function AttentionDrawer({
  item,
  repositories,
  context,
  onClose,
  onPrompt,
}: {
  item: ReinAttention;
  repositories: string[];
  context: ReinPromptContext;
  onClose: () => void;
  onPrompt: () => void;
}) {
  const affected = deriveAffectedProjects(item.id, item.note, repositories);
  const category = promptCategory("attention", item.state);
  const eligible = isEligibleAttention(item);
  return (
    <Drawer title={findingLabel(item.id)} eyebrow="Attention finding" onClose={onClose}>
      <div className="rein-drawer-badges">
        <StatePill label={stateLabel(item.state)} tone={stateTone(item.state)} raw={item.state} />
        <Tag tone="accent">Derived: {category}</Tag>
        <Tag>{attentionGroup(item.state) === "open" ? "Open / action needed" : "Historical / resolved"}</Tag>
      </div>
      <dl className="key-values">
        <div><dt>Finding id</dt><dd><code>{item.id}</code></dd></div>
        <div><dt>Exact state</dt><dd><code>{item.state}</code></dd></div>
        <div><dt>Affected project</dt><dd>{affected.length ? `${affected.join(", ")} (inferred)` : "Not inferable from the snapshot"}</dd></div>
        <div><dt>Snapshot</dt><dd>{context.observedAt} · source {context.source} · digest <code>{context.digest}</code></dd></div>
      </dl>
      <h3 className="rein-drawer-subhead">Recorded evidence / next action</h3>
      <p className="rein-drawer-note">{item.note}</p>
      <div className="rein-drawer-actions">
        {eligible ? (
          <button type="button" className="button button-primary" onClick={onPrompt}>
            Draft engineering prompt
          </button>
        ) : (
          <p className="rein-drawer-disabled">
            Prompt drafting is unavailable for this record because its state is historical/closed.
          </p>
        )}
        <button type="button" className="button button-secondary" onClick={onClose}>Close</button>
      </div>
    </Drawer>
  );
}

function PortfolioDrawer({
  item,
  context,
  onClose,
  onPrompt,
}: {
  item: ReinProfile;
  context: ReinPromptContext;
  onClose: () => void;
  onPrompt: () => void;
}) {
  const meta = verdictMeta(item.verdict);
  const eligible = isEligiblePortfolio(item);
  return (
    <Drawer title={item.repo} eyebrow="Portfolio repository" onClose={onClose}>
      <div className="rein-drawer-badges">
        <VerdictPill meta={meta} verdict={item.verdict} />
        <Tag>{item.depth}</Tag>
        <Tag>{item.verdict === "inventoried" ? "Inventory only — not verified" : "Recorded finding"}</Tag>
      </div>
      <dl className="key-values">
        <div><dt>Repository</dt><dd>{item.repo}</dd></div>
        <div><dt>Revision</dt><dd><code>{item.head}</code></dd></div>
        <div><dt>Exact verdict</dt><dd><code>{item.verdict}</code></dd></div>
        <div><dt>Coverage / depth</dt><dd>{item.depth}</dd></div>
        <div><dt>Inventory evidence</dt><dd>{item.detail}</dd></div>
        <div><dt>Interpretation</dt><dd>{meta.description}</dd></div>
        <div><dt>Snapshot</dt><dd>{context.observedAt} · source {context.source} · digest <code>{context.digest}</code></dd></div>
      </dl>
      <div className="rein-drawer-actions">
        {eligible ? (
          <button type="button" className="button button-primary" onClick={onPrompt}>
            Draft engineering prompt
          </button>
        ) : (
          <p className="rein-drawer-disabled">
            {item.verdict === "inventoried"
              ? "Inventory-only records are not eligible for an engineering action prompt."
              : "This clean/historical verdict is not eligible for an engineering action prompt."}
          </p>
        )}
        <button type="button" className="button button-secondary" onClick={onClose}>Close</button>
      </div>
    </Drawer>
  );
}

function PromptDrawer({
  title,
  eyebrow,
  intro,
  generated,
  makeDraft,
  onClose,
  onSaved,
}: {
  title: string;
  eyebrow: string;
  intro: string;
  generated: string;
  makeDraft: (text: string) => ReinActionDraft;
  onClose: () => void;
  onSaved?: () => void;
}) {
  const [text, setText] = useState(generated);
  const [copyState, setCopyState] = useState<"idle" | "copied" | "error">("idle");
  const [copyMessage, setCopyMessage] = useState("");
  const [saveState, setSaveState] = useState<"idle" | "saving" | "saved" | "duplicate" | "error">("idle");
  const [saveMessage, setSaveMessage] = useState("");
  const draft = makeDraft(text);

  useEffect(() => {
    setText(generated);
    setCopyState("idle");
    setCopyMessage("");
    setSaveState("idle");
    setSaveMessage("");
  }, [generated]);

  async function copyPrompt() {
    try {
      if (!navigator.clipboard?.writeText) throw new Error("Clipboard API unavailable");
      await navigator.clipboard.writeText(text);
      setCopyState("copied");
      setCopyMessage("Copied to clipboard.");
    } catch (caught) {
      setCopyState("error");
      setCopyMessage(caught instanceof Error ? caught.message : "Clipboard write failed.");
    }
  }

  async function savePending() {
    setSaveState("saving");
    setSaveMessage("");
    try {
      const result = await api.post<{ status: string; action_id?: string; error?: string }>(
        "/api/rein/actions",
        makeDraft(text),
      );
      if (result.status === "duplicate") {
        setSaveState("duplicate");
        setSaveMessage(`Already saved as pending: ${result.action_id ?? "existing action"}.`);
      } else {
        setSaveState("saved");
        setSaveMessage(`Saved as pending ${result.action_id ?? ""}. Not approved; no execution.`);
        onSaved?.();
      }
    } catch (caught) {
      setSaveState("error");
      setSaveMessage(caught instanceof Error ? caught.message : "Pending save failed.");
    }
  }

  return (
    <Drawer title={title} eyebrow={eyebrow} onClose={onClose} wide>
      <div className="rein-drawer-badges">
        <Tag tone="accent">{draft.category}</Tag>
        <StatePill label={stateLabel(draft.source_state)} tone={stateTone(draft.source_state)} raw={draft.source_state} />
        <Tag>{draft.source_kind} finding</Tag>
        {draft.repository ? <Tag>{draft.repository}{draft.revision ? ` @ ${draft.revision}` : ""}</Tag> : null}
      </div>
      <p className="rein-prompt-intro">
        <Lock size={13} /> {intro} The prompt is editable; saving retains a pending record only.
      </p>
      <label className="rein-prompt-label" htmlFor="rein-prompt-text">Engineering prompt preview</label>
      <textarea
        id="rein-prompt-text"
        className="rein-prompt-textarea"
        value={text}
        onChange={(event) => {
          setText(event.target.value);
          setCopyState("idle");
          setCopyMessage("");
          setSaveState("idle");
          setSaveMessage("");
        }}
        rows={20}
        spellCheck={false}
      />
      <div className="rein-prompt-actions">
        <button type="button" className="button button-primary" onClick={() => void savePending()} disabled={saveState === "saving"}>
          {saveState === "saving" ? <RefreshCw size={15} className="rein-spin" /> : <Send size={15} />}
          {saveState === "saving" ? "Saving…" : "Save pending action"}
        </button>
        <button type="button" className="button button-secondary" onClick={() => void copyPrompt()}>
          {copyState === "copied" ? <Check size={15} /> : <Copy size={15} />}
          {copyState === "copied" ? "Copied" : "Copy prompt"}
        </button>
        <button
          type="button"
          className="button button-secondary"
          onClick={() => {
            setText(generated);
            setCopyState("idle");
            setCopyMessage("");
            setSaveState("idle");
            setSaveMessage("");
          }}
        >
          Reset to generated
        </button>
        <button type="button" className="button button-ghost" onClick={onClose}>Close</button>
      </div>
      {copyState !== "idle" ? (
        <p className={`rein-copy-status rein-copy-${copyState}`} role="status">{copyMessage}</p>
      ) : null}
      {saveState !== "idle" ? (
        <p className={`rein-copy-status rein-copy-${saveState === "error" ? "error" : "copied"}`} role="status">
          {saveMessage}
        </p>
      ) : (
        <p className="rein-copy-hint">Clipboard permission may be required by the browser.</p>
      )}
      <div className="rein-retention-block rein-retention-available">
        <Lock size={15} aria-hidden="true" />
        <div>
          <strong>Pending retention is available; it is not approval.</strong>
          <span>
            Saving writes a versioned pending action to Mission Control. It does not modify a repository,
            execute a command, call a model, or activate dispatch.
          </span>
        </div>
      </div>
    </Drawer>
  );
}

function QueueDrawer({
  item,
  context,
  onClose,
  onPrompt,
}: {
  item: ReinQueueItem;
  context: ReinPromptContext;
  onClose: () => void;
  onPrompt: () => void;
}) {
  return (
    <Drawer title={item.title} eyebrow={`${item.bucket_label} · ${item.action_category}`} onClose={onClose} wide>
      <div className="rein-drawer-badges">
        <Tag tone="accent">{item.bucket_label}</Tag>
        <Tag>{item.source_kind}:{item.source_finding_id}</Tag>
        <Tag tone={item.negative_result ? "accent" : "default"}>{item.negative_result ? "Negative result retained" : "Current finding"}</Tag>
        {item.stale ? <Tag tone="accent">Stale source</Tag> : null}
        {item.pending_action_id ? <Tag tone="accent">Pending · {item.pending_status}</Tag> : null}
      </div>
      <dl className="key-values">
        <div><dt>Priority</dt><dd>#{item.rank} · score {item.priority} · {item.bucket_label}</dd></div>
        <div><dt>Source state</dt><dd><code>{item.source_state}</code></dd></div>
        <div><dt>Repository</dt><dd>{item.repository || "Not recorded"}{item.revision ? ` @ ${item.revision}` : ""}</dd></div>
        <div><dt>Observed snapshot</dt><dd>{item.source_observed_at} · digest <code>{item.source_snapshot_digest}</code></dd></div>
        {item.coverage_blocker ? <div><dt>Coverage blocker</dt><dd>{item.coverage_blocker}</dd></div> : null}
        {item.discovery_state ? <div><dt>Discovery state</dt><dd>{item.discovery_state}</dd></div> : null}
        {item.recommended_disposition ? <div><dt>Recommended disposition</dt><dd>{item.recommended_disposition}</dd></div> : null}
        {item.workflow ? <div><dt>Workflow</dt><dd>{item.workflow.id} · {item.workflow.status}{item.workflow.blocker ? ` · ${item.workflow.blocker}` : ""}</dd></div> : null}
        <div><dt>Eligibility</dt><dd>{item.eligibility}</dd></div>
      </dl>
      <h3 className="rein-drawer-subhead">Why this matters</h3>
      <p className="rein-drawer-note">{item.why}</p>
      <h3 className="rein-drawer-subhead">Evidence</h3>
      <ul className="rein-evidence-list">
        {item.evidence.map((line, index) => <li key={`${item.id}-evidence-${index}`}>{line}</li>)}
      </ul>
      {item.blockers.length ? (
        <>
          <h3 className="rein-drawer-subhead">Blockers</h3>
          <ul className="rein-evidence-list rein-evidence-warn">
            {item.blockers.map((line, index) => <li key={`${item.id}-blocker-${index}`}>{line}</li>)}
          </ul>
        </>
      ) : null}
      <h3 className="rein-drawer-subhead">Closure / acceptance</h3>
      <p className="rein-drawer-note">{item.closure}</p>
      <h3 className="rein-drawer-subhead">Required permissions</h3>
      <ul className="rein-evidence-list">
        {item.required_permissions.map((line) => <li key={line}>{line}</li>)}
      </ul>
      {item.stale_reason ? <p className="rein-inline-warning"><AlertTriangle size={14} /> {item.stale_reason}</p> : null}
      <div className="rein-drawer-actions">
        <button type="button" className="button button-primary" onClick={onPrompt}>
          Generate pending action
        </button>
        <button type="button" className="button button-secondary" onClick={onClose}>Close</button>
      </div>
      <p className="rein-drawer-limitation">Source context: {context.source} · observed {context.observedAt} · digest {context.digest}. Generation is local and does not execute.</p>
    </Drawer>
  );
}

function CatalogueDrawer({
  record,
  context,
  onClose,
  onPrompt,
}: {
  record: ReinCatalogueRecord;
  context: ReinPromptContext;
  onClose: () => void;
  onPrompt: () => void;
}) {
  return (
    <Drawer title={record.title} eyebrow={`${record.kind} · ${record.repository || "repository not recorded"}`} onClose={onClose} wide>
      <div className="rein-drawer-badges">
        <Tag tone="accent">{record.category}</Tag>
        <Tag>{record.status}</Tag>
        {record.underutilised ? <Tag tone="accent">Tested-not-demonstrated</Tag> : null}
        {record.stale ? <Tag tone="accent">Stale source</Tag> : null}
      </div>
      <dl className="key-values">
        <div><dt>Record id</dt><dd><code>{record.kind}:{record.id}</code></dd></div>
        <div><dt>Repository / revision</dt><dd>{record.repository || "Not recorded"} · <code>{record.revision || "revision not recorded"}</code></dd></div>
        <div><dt>Current consumer</dt><dd>{record.current_consumer ?? "Not recorded by the Inspect source"}<span className="table-note">{record.current_consumer_note}</span></dd></div>
        <div><dt>Potential consumer</dt><dd>{record.potential_consumer ?? "Not recorded"}</dd></div>
        <div><dt>Integration gap</dt><dd>{record.integration_gap || "No gap recorded."}</dd></div>
        <div><dt>Status</dt><dd><code>{record.status}</code>{record.maturity ? ` · maturity ${record.maturity}` : ""}{record.confidence ? ` · confidence ${record.confidence}` : ""}</dd></div>
        <div><dt>Expected outcome</dt><dd>{record.expected_outcome || "Not recorded."}</dd></div>
        <div><dt>Provenance</dt><dd>{context.observedAt} assessment snapshot; individual record source is separate from the displayed snapshot. Revision/staleness come from the Mission consumer manifest when available.</dd></div>
      </dl>
      <h3 className="rein-drawer-subhead">Consumer mapping</h3>
      {record.consumer_map?.available ? (
        <>
          <dl className="key-values">
            <div><dt>Utilisation</dt><dd>{record.consumer_map.utilisation_status || "Not recorded"}</dd></div>
            <div><dt>Observed consumers</dt><dd>{record.consumer_map.observed_consumers?.length ?? 0}</dd></div>
            <div><dt>Potential consumers</dt><dd>{record.consumer_map.potential_consumers?.length ?? 0}</dd></div>
            <div><dt>Actual-use evidence</dt><dd>{record.consumer_map.actual_use?.usage_record ? `${record.consumer_map.actual_use.invocation_status}; ${record.consumer_map.actual_use.verification_status}; ${record.consumer_map.actual_use.validated_examples} validated example(s)` : "No usage record."}</dd></div>
          </dl>
          {record.consumer_map.observed_consumers?.length ? (
            <ul className="rein-evidence-list">
              {record.consumer_map.observed_consumers.map((consumer, index) => (
                <li key={`${record.id}-consumer-${index}`}>
                  <strong>{consumer.repository}</strong> via <code>{consumer.consumer_capability_id}</code> ({consumer.relationship}, {consumer.confidence})
                  {consumer.evidence.map((evidence) => (
                    <p key={evidence.path}>{evidence.path}: {evidence.detail}</p>
                  ))}
                  {consumer.limitation ? <p>{consumer.limitation}</p> : null}
                </li>
              ))}
            </ul>
          ) : <p className="rein-drawer-note">No observed cross-repository consumer is recorded. Absence is not proof that none exists.</p>}
          {record.consumer_map.potential_consumers?.length ? (
            <>
              <h4 className="rein-drawer-subhead">Potential consumers (not observed)</h4>
              <ul className="rein-evidence-list">
                {record.consumer_map.potential_consumers.map((consumer) => (
                  <li key={`${consumer.repository}-${consumer.opportunity_ref}`}>
                    <strong>{consumer.repository}</strong> � {consumer.reason} ({consumer.opportunity_ref}, {consumer.confidence})
                  </li>
                ))}
              </ul>
            </>
          ) : null}
        </>
      ) : (
        <p className="rein-drawer-note">{record.consumer_map?.reason || "This record is not present in the consumer-map projection."}</p>
      )}
      <h3 className="rein-drawer-subhead">Evidence</h3>
      {record.evidence.length ? (
        <ul className="rein-evidence-list">
          {record.evidence.map((item, index) => (
            <li key={`${record.kind}-${record.id}-evidence-${index}`}>
              <strong>{item.kind || "reference"}</strong> {item.path ? <code>{item.path}</code> : null}
              {item.symbols.length ? <span> · {item.symbols.join(", ")}</span> : null}
              {item.detail ? <p>{item.detail}</p> : null}
            </li>
          ))}
        </ul>
      ) : <p className="rein-drawer-note">No evidence references are recorded for this row.</p>}
      <h3 className="rein-drawer-subhead">Dependencies</h3>
      <ul className="rein-evidence-list">
        {record.dependencies.length ? record.dependencies.map((line) => <li key={line}>{line}</li>) : <li>None recorded by the source.</li>}
      </ul>
      <h3 className="rein-drawer-subhead">Blockers / unknowns</h3>
      <ul className="rein-evidence-list">
        {record.blockers.length ? record.blockers.map((line) => <li key={line}>{line}</li>) : <li>None recorded; absence is not verification.</li>}
      </ul>
      <h3 className="rein-drawer-subhead">Existing proposal refs</h3>
      {record.proposal_refs.length ? (
        <ul className="rein-evidence-list">
          {record.proposal_refs.map((ref) => <li key={ref.proposal_key}><code>{ref.proposal_key}</code> · {ref.status} · v{ref.version}</li>)}
        </ul>
      ) : <p className="rein-drawer-note">No governed proposal reference matched this record. No binding is inferred.</p>}
      {record.stale_reason ? <p className="rein-inline-warning"><AlertTriangle size={14} /> {record.stale_reason}</p> : null}
      <div className="rein-drawer-actions">
        <button type="button" className="button button-primary" onClick={onPrompt}>Generate pending action</button>
        <button type="button" className="button button-secondary" onClick={onClose}>Close</button>
      </div>
      <p className="rein-drawer-limitation">This row is read-only source data. Generating an action only builds a local prompt; saving is pending-only.</p>
    </Drawer>
  );
}

function ResearchDrawer({
  record,
  context,
  onClose,
  onPrompt,
}: {
  record: ReinResearchRecord;
  context: ReinPromptContext;
  onClose: () => void;
  onPrompt: () => void;
}) {
  return (
    <Drawer title={record.outcome_id} eyebrow={`research outcome · ${record.disposition}`} onClose={onClose} wide>
      <div className="rein-drawer-badges">
        <Tag tone="accent">{record.disposition}</Tag>
        <Tag>{record.consumer || "consumer not recorded"}</Tag>
        <Tag>{record.independent_verification.status === "blocked" ? "Verification blocked" : "Verification recorded"}</Tag>
      </div>
      <dl className="key-values">
        <div><dt>Outcome id</dt><dd><code>{record.outcome_id}</code></dd></div>
        <div><dt>Research id</dt><dd>{record.research_id || "Not recorded"}</dd></div>
        <div><dt>Contract</dt><dd><code>{record.contract || "Not recorded"}</code></dd></div>
        <div><dt>Observed</dt><dd>{record.observed_at || "Not recorded"} · JSONL line {record.line}</dd></div>
        <div><dt>Workflow / model</dt><dd>{record.experiment.workflow_id || "Not recorded"} · {record.experiment.model || "model not recorded"}</dd></div>
        <div><dt>Independent verification</dt><dd>{record.independent_verification.required ? "Required" : "Not required"} · {record.independent_verification.status}</dd></div>
      </dl>
      <h3 className="rein-drawer-subhead">Hypothesis</h3>
      <p className="rein-drawer-note">{record.hypothesis || "Not recorded."}</p>
      <h3 className="rein-drawer-subhead">Recorded result</h3>
      {Object.keys(record.actual_results).length ? (
        <dl className="key-values">
          {Object.entries(record.actual_results).map(([arm, result]) => (
            <div key={arm}><dt>{arm}</dt><dd>{result.success ?? "?"}/{result.total ?? "?"} success{result.regression_rate !== undefined ? ` · regression ${result.regression_rate}` : ""}</dd></div>
          ))}
        </dl>
      ) : <p className="rein-drawer-note">No per-arm numeric summary is recorded in this outcome.</p>}
      <h3 className="rein-drawer-subhead">Limitations</h3>
      <ul className="rein-evidence-list">
        {record.limitations.length ? record.limitations.map((line) => <li key={line}>{line}</li>) : <li>No limitations recorded.</li>}
      </ul>
      <div className="rein-drawer-actions">
        <button type="button" className="button button-primary" onClick={onPrompt}>Generate pending action</button>
        <button type="button" className="button button-secondary" onClick={onClose}>Close</button>
      </div>
      <p className="rein-drawer-limitation">Negative dispositions are retained. The source assessment is {context.observedAt}; no automatic experiment, model call, or execution is performed.</p>
    </Drawer>
  );
}

function IntegrationDrawer({
  opportunity,
  onClose,
  onPrompt,
}: {
  opportunity: ReinIntegrationOpportunity;
  onClose: () => void;
  onPrompt: () => void;
}) {
  return (
    <Drawer title={opportunity.title} eyebrow={`integration opportunity � ${opportunity.owner_repository}`} onClose={onClose} wide>
      <div className="rein-drawer-badges">
        <Tag tone="accent">Proposed</Tag>
        <Tag>{opportunity.confidence} confidence</Tag>
        <Tag>{opportunity.capability_status || "capability status not recorded"}</Tag>
      </div>
      <dl className="key-values">
        <div><dt>Capability</dt><dd><code>{opportunity.owner_repository}:{opportunity.capability_id}</code> � {opportunity.capability_title}</dd></div>
        <div><dt>Potential consumer</dt><dd>{opportunity.potential_consumer} (not observed)</dd></div>
        <div><dt>Observed consumers</dt><dd>{opportunity.observed_consumers}</dd></div>
        <div><dt>Evidence level</dt><dd>{opportunity.evidence_level}</dd></div>
        <div><dt>Implementation status</dt><dd>{opportunity.implementation_status}</dd></div>
        <div><dt>Capability revision</dt><dd><code>{opportunity.capability_revision || "not recorded"}</code></dd></div>
      </dl>
      <h3 className="rein-drawer-subhead">Gap</h3>
      <p className="rein-drawer-note">{opportunity.gap}</p>
      <h3 className="rein-drawer-subhead">Expected benefit</h3>
      <p className="rein-drawer-note">{opportunity.expected_benefit}</p>
      <h3 className="rein-drawer-subhead">Evidence</h3>
      <ul className="rein-evidence-list">
        {opportunity.evidence.map((item) => (
          <li key={item.path}><code>{item.path}</code><p>{item.detail}</p></li>
        ))}
      </ul>
      <h3 className="rein-drawer-subhead">Required implementation (not executed)</h3>
      <ul className="rein-evidence-list">{opportunity.required_implementation.map((line) => <li key={line}>{line}</li>)}</ul>
      <h3 className="rein-drawer-subhead">Dependencies</h3>
      <ul className="rein-evidence-list">{opportunity.dependencies.map((line) => <li key={line}>{line}</li>)}</ul>
      <h3 className="rein-drawer-subhead">Limitations</h3>
      <ul className="rein-evidence-list">{opportunity.limitations.map((line) => <li key={line}>{line}</li>)}</ul>
      <h3 className="rein-drawer-subhead">Acceptance criteria</h3>
      <ul className="rein-evidence-list">{opportunity.acceptance_criteria.map((line) => <li key={line}>{line}</li>)}</ul>
      <div className="rein-drawer-actions">
        <button type="button" className="button button-primary" onClick={onPrompt}>Generate pending action</button>
        <button type="button" className="button button-secondary" onClick={onClose}>Close</button>
      </div>
      <p className="rein-drawer-limitation">This is a proposed integration. No producer, consumer, or repository was changed; saving an action is pending-only.</p>
    </Drawer>
  );
}

function DiscoveryDrawer({
  discovery,
  onClose,
}: {
  discovery: ReinDiscoveryRecord;
  onClose: () => void;
}) {
  return (
    <Drawer title={discovery.id} eyebrow={`research discovery � ${discovery.discovery_state}`} onClose={onClose} wide>
      <div className="rein-drawer-badges">
        <Tag tone="accent">{discovery.assessment_status}</Tag>
        <Tag>{discovery.evidence_level}</Tag>
        <Tag>{discovery.independent_verification.status}</Tag>
      </div>
      <dl className="key-values">
        <div><dt>Discovery id</dt><dd><code>{discovery.discovery_id}</code></dd></div>
        <div><dt>Source</dt><dd>{discovery.source || "Not recorded"}</dd></div>
        <div><dt>Consumer / applicability</dt><dd>{discovery.consumer || "Not recorded"}</dd></div>
        <div><dt>Observed</dt><dd>{discovery.observed_at || "Not recorded"} � JSONL line {discovery.line}</dd></div>
        <div><dt>Recommended disposition</dt><dd>{discovery.recommended_disposition}</dd></div>
        <div><dt>Experiment / proposal refs</dt><dd>{Object.entries(discovery.experiment_proposal_refs).filter(([, value]) => value).map(([key, value]) => `${key}: ${value}`).join("; ") || "None recorded"}</dd></div>
      </dl>
      <h3 className="rein-drawer-subhead">Title</h3>
      <p className="rein-drawer-note">{discovery.title || "Not recorded."}</p>
      <h3 className="rein-drawer-subhead">Hypothesis</h3>
      <p className="rein-drawer-note">{discovery.hypothesis || "Not recorded."}</p>
      <h3 className="rein-drawer-subhead">Project applicability</h3>
      {discovery.project_applicability.books.length ? (
        <ul className="rein-evidence-list">
          {discovery.project_applicability.books.map((book, index) => (
            <li key={`${book.book_id || "none"}-${index}`}>
              <strong>{book.book_id || "No book target"}</strong>{book.chapter ? ` / ${book.chapter}` : ""} � {book.potential_action || "action not recorded"}
              {book.knowledge_delta ? <p>{book.knowledge_delta}</p> : null}
            </li>
          ))}
        </ul>
      ) : <p className="rein-drawer-note">No book applicability recorded.</p>}
      {Object.keys(discovery.project_applicability.stephanie).length ? (
        <p className="rein-drawer-note">
          Stephanie: {String(discovery.project_applicability.stephanie.classification || "classification not recorded")} � {String(discovery.project_applicability.stephanie.next_action || "next action not recorded")}
        </p>
      ) : null}
      <h3 className="rein-drawer-subhead">Limitations</h3>
      <ul className="rein-evidence-list">{discovery.limitations.length ? discovery.limitations.map((line) => <li key={line}>{line}</li>) : <li>No limitations recorded.</li>}</ul>
      <div className="rein-drawer-actions">
        <button type="button" className="button button-secondary" onClick={onClose}>Close</button>
      </div>
      <p className="rein-drawer-limitation">Discovery presence is not assessment. This row is read-only source data and is not converted into a repair or approval.</p>
    </Drawer>
  );
}

function ActionDrawer({
  action,
  onClose,
  onReload,
}: {
  action: ReinActionProposal;
  onClose: () => void;
  onReload: () => void;
}) {
  const [actor, setActor] = useState("local-operator");
  const [reason, setReason] = useState("");
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");

  async function transition(status: string) {
    setBusy(true);
    setMessage("");
    try {
      await api.patch(`/api/rein/actions/${action.id}`, { status, actor, reason });
      setMessage(`Recorded ${status}. No execution was performed.`);
      onReload();
    } catch (caught) {
      setMessage(caught instanceof Error ? caught.message : "Lifecycle update failed.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <Drawer title={action.title} eyebrow={`pending action · ${action.category}`} onClose={onClose} wide>
      <div className="rein-drawer-badges">
        <StatePill label={stateLabel(action.status)} tone={actionStatusTone(action.status)} raw={action.status} />
        <Tag>{action.source_kind}:{action.source_finding_id}</Tag>
        {action.stale ? <Tag tone="accent">Stale evidence</Tag> : null}
        <Tag>Not approved</Tag>
      </div>
      <dl className="key-values">
        <div><dt>Action id</dt><dd><code>{action.id}</code></dd></div>
        <div><dt>Source state</dt><dd><code>{action.source_state}</code></dd></div>
        <div><dt>Repository / revision</dt><dd>{action.repository || "Not recorded"} {action.revision ? `@ ${action.revision}` : ""}</dd></div>
        <div><dt>Source snapshot</dt><dd>{action.source_snapshot_observed_at} · digest <code>{action.source_snapshot_digest}</code></dd></div>
        <div><dt>Created</dt><dd>{new Date(action.created_at).toLocaleString()} by {action.created_by}</dd></div>
        <div><dt>Current digest</dt><dd><code>{action.current_digest || "Not reported"}</code></dd></div>
        <div><dt>Approval</dt><dd>{action.approval.note}</dd></div>
      </dl>
      {action.stale ? (
        <div className="rein-retention-block rein-retention-stale">
          <AlertTriangle size={15} />
          <div>
            <strong>Stale source evidence</strong>
            <span>{action.reasons.join(" ")}</span>
          </div>
        </div>
      ) : null}
      <h3 className="rein-drawer-subhead">Why this matters</h3>
      <p className="rein-drawer-note">{action.description}</p>
      <h3 className="rein-drawer-subhead">Evidence</h3>
      <ul className="rein-evidence-list">{action.evidence.map((line, index) => <li key={`${action.id}-ev-${index}`}>{line}</li>)}</ul>
      <h3 className="rein-drawer-subhead">Closure / acceptance</h3>
      <ul className="rein-evidence-list">{action.acceptance_criteria.map((line) => <li key={line}>{line}</li>)}</ul>
      <h3 className="rein-drawer-subhead">Engineering prompt</h3>
      <textarea className="rein-prompt-textarea rein-prompt-readonly" value={action.engineering_prompt} readOnly rows={12} spellCheck={false} />
      <h3 className="rein-drawer-subhead">Authorised local lifecycle</h3>
      <p className="rein-drawer-note">Reject/defer is a pending-store decision, not approval and not execution. A human actor is required.</p>
      <div className="rein-lifecycle-form">
        <label>actor<input value={actor} onChange={(event) => setActor(event.target.value)} /></label>
        <label>reason<input value={reason} onChange={(event) => setReason(event.target.value)} placeholder="Required for rejection" /></label>
      </div>
      <div className="rein-drawer-actions">
        {action.status === "pending" ? (
          <button type="button" className="button button-secondary" disabled={busy} onClick={() => void transition("deferred")}><Pause size={14} /> Defer</button>
        ) : null}
        {action.status === "deferred" ? (
          <button type="button" className="button button-secondary" disabled={busy} onClick={() => void transition("pending")}><Play size={14} /> Reopen pending</button>
        ) : null}
        {action.status !== "rejected" ? (
          <button type="button" className="button button-ghost" disabled={busy} onClick={() => void transition("rejected")}><Ban size={14} /> Reject</button>
        ) : null}
        <button type="button" className="button button-ghost" onClick={onClose}>Close</button>
      </div>
      {message ? <p className="rein-copy-status rein-copy-copied" role="status">{message}</p> : null}
      <p className="rein-drawer-limitation">There is no approved state, no execution button, and no dispatch call in this store. The only safe handoff is copying the prompt outside Mission Control.</p>
    </Drawer>
  );
}

function DispatchDrawer({ dispatch, onClose }: { dispatch: ReinDispatchStatus | null; onClose: () => void }) {
  return (
    <Drawer title="Dispatch preview" eyebrow="route eligibility · no execution" onClose={onClose} wide>
      {!dispatch ? (
        <EmptyState title="Dispatch status unavailable" description="The dispatch eligibility endpoint did not return data." />
      ) : (
        <>
          <div className={`rein-dispatch-status ${dispatch.dispatch_available ? "rein-dispatch-ok" : "rein-dispatch-blocked"}`}>
            <div>
              <strong>{dispatch.dispatch_available ? "QUALIFIED" : "BLOCKED"}</strong>
              <span>{dispatch.reason_text}</span>
            </div>
          </div>
          <dl className="key-values">
            <div><dt>Target</dt><dd>{dispatch.preview.target ?? "None qualified"}</dd></div>
            <div><dt>Route</dt><dd>{dispatch.route ?? "None"}</dd></div>
            <div><dt>Prompt source</dt><dd>{dispatch.preview.prompt_source}</dd></div>
            <div><dt>Resource estimate</dt><dd>{dispatch.preview.resource_estimate}</dd></div>
            <div><dt>Approval</dt><dd>{dispatch.preview.approval}</dd></div>
            <div><dt>Freshness</dt><dd>{dispatch.preview.freshness}</dd></div>
          </dl>
          <h3 className="rein-drawer-subhead">Inspected routes</h3>
          <div className="rein-route-list">
            {dispatch.inspected_routes.map((route) => (
              <div className="rein-route-row" key={route.route}>
                <div>
                  <strong>{route.route}</strong>
                  <span>{route.note || route.missing || "No qualification recorded."}</span>
                </div>
                <Tag tone={route.qualified ? "default" : "accent"}>{route.qualified ? (route.is_dispatch === false ? "Handoff only" : "Qualified") : "Blocked"}</Tag>
              </div>
            ))}
          </div>
          <h3 className="rein-drawer-subhead">Restrictions</h3>
          <ul className="rein-evidence-list">{dispatch.preview.restrictions.map((line) => <li key={line}>{line}</li>)}</ul>
          <div className="rein-retention-block">
            <Lock size={15} />
            <div>
              <strong>No dispatch is possible from this page.</strong>
              <span>{dispatch.safe_handoff.note}</span>
            </div>
          </div>
          <div className="rein-drawer-actions">
            <button type="button" className="button button-secondary" onClick={onClose}>Close</button>
          </div>
        </>
      )}
    </Drawer>
  );
}

function Drawer({
  title,
  eyebrow,
  onClose,
  children,
  wide = false,
}: {
  title: string;
  eyebrow: string;
  onClose: () => void;
  children: ReactNode;
  wide?: boolean;
}) {
  useEffect(() => {
    function handleKey(event: KeyboardEvent) {
      if (event.key === "Escape") onClose();
    }
    window.addEventListener("keydown", handleKey);
    return () => window.removeEventListener("keydown", handleKey);
  }, [onClose]);

  return (
    <div
      className="rein-drawer-backdrop"
      onMouseDown={(event) => {
        if (event.target === event.currentTarget) onClose();
      }}
    >
      <aside className={`rein-drawer ${wide ? "rein-drawer-wide" : ""}`} role="dialog" aria-modal="true" aria-labelledby="rein-drawer-title">
        <header className="rein-drawer-header">
          <div>
            <span className="eyebrow">{eyebrow}</span>
            <h2 id="rein-drawer-title">{title}</h2>
          </div>
          <button type="button" className="icon-button" onClick={onClose} aria-label="Close details">
            <X size={17} />
          </button>
        </header>
        <div className="rein-drawer-body">{children}</div>
      </aside>
    </div>
  );
}

export default ReinPage;
