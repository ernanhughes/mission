import { useCallback, useEffect, useMemo, useState } from "react";
import { useSearchParams } from "react-router-dom";
import {
  AlertTriangle,
  ChevronLeft,
  ChevronRight,
  Copy,
  ExternalLink,
  Play,
  RefreshCw,
  ShieldCheck,
  Wrench,
} from "lucide-react";
import { api, apiPath, errorMessage } from "../api/client";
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
import { useToast } from "../components/Toast";
import { copyText } from "../lib/clipboard";
import type {
  CheckAttention,
  CheckConfig,
  CheckCost,
  CheckCostsSummary,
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
  CheckRepairCounts,
  CheckRun,
  CheckSchedule,
  CheckStatus,
} from "../types/check";
import "../features/check/check.css";

type Tab = "overview" | "repositories" | "findings" | "repairs" | "history" | "settings";

const TABS: Array<{ id: Tab; label: string; hint: string }> = [
  { id: "overview", label: "Overview", hint: "Overnight outcome and controls" },
  { id: "repositories", label: "Repositories", hint: "Coverage and per-repository checks" },
  { id: "findings", label: "Findings", hint: "The authoritative findings ledger" },
  { id: "repairs", label: "Repairs", hint: "Candidates, verification and application state" },
  { id: "history", label: "History", hint: "Executions, coverage and cost over time" },
  { id: "settings", label: "Settings", hint: "Schedule and bounded execution settings" },
];

const FINDING_STATUS_LABELS: Record<string, string> = {
  OPEN: "Open",
  PENDING_APPLICATION: "Pending application",
  FIXED_UNVERIFIED: "Fixed, unverified",
  FIXED_VERIFIED: "Applied",
  BLOCKED: "Blocked",
  STALE: "Stale (not reproduced)",
};

const REPAIR_STATE_LABELS: Record<string, string> = {
  pending: "Pending application",
  applied: "Applied",
  verified: "Verified",
  unverified: "Unverified",
  failed: "Attempt failed",
  blocked: "Blocked",
  none: "No repair",
};

const REVIEW_STATUS_LABELS: Record<string, string> = {
  reviewed: "Reviewed",
  partial: "Partial",
  not_reviewed: "Not reviewed",
  disabled: "Disabled",
};

function asTab(value: string | null): Tab {
  return TABS.some((tab) => tab.id === value) ? (value as Tab) : "overview";
}

export function CheckPage() {
  const [params, setParams] = useSearchParams();
  const tab = asTab(params.get("tab"));
  const status = useApi<CheckStatus>(apiPath("/api/check/status"), { pollMs: 15000 });
  const seed = useMemo(() => {
    const out: Record<string, string> = {};
    params.forEach((value, key) => {
      if (key !== "tab" && value) out[key] = value;
    });
    return out;
  }, [params]);
  const seedKey = params.toString();

  const go = useCallback(
    (nextTab: Tab, filters?: Record<string, string | undefined>) => {
      const next = new URLSearchParams();
      next.set("tab", nextTab);
      for (const [key, value] of Object.entries(filters ?? {})) {
        if (value) next.set(key, value);
      }
      setParams(next);
    },
    [setParams],
  );

  return (
    <div className="page">
      <PageHeader
        eyebrow="Engineering maintenance"
        title="Check"
        description="What Check discovered in recent engineering work, what it repaired, what remains, and what needs a decision."
        actions={
          <button className="button button-secondary button-small" onClick={status.reload}>
            <RefreshCw size={14} /> Refresh status
          </button>
        }
      />
      <CheckStatusBar status={status.data} error={status.error} onRetry={status.reload} />
      <div className="check-tabs" role="tablist" aria-label="Check sections">
        {TABS.map((item) => (
          <button
            key={item.id}
            type="button"
            role="tab"
            className="check-tab"
            aria-selected={tab === item.id}
            aria-controls={`check-panel-${item.id}`}
            title={item.hint}
            onClick={() => go(item.id)}
          >
            {item.label}
          </button>
        ))}
      </div>
      <div id={`check-panel-${tab}`} role="tabpanel">
        {tab === "overview" ? (
          <OverviewTab key={`overview:${seedKey}`} status={status.data} go={go} onRefreshStatus={status.reload} />
        ) : null}
        {tab === "repositories" ? (
          <RepositoriesTab
            key={`repositories:${seedKey}`}
            seed={seed}
            active={Boolean(status.data?.active_run) || Boolean(status.data?.dispatch_pending)}
            onRefreshStatus={status.reload}
          />
        ) : null}
        {tab === "findings" ? (
          <FindingsTab key={`findings:${seedKey}`} seed={seed} go={go} />
        ) : null}
        {tab === "repairs" ? (
          <RepairsTab key={`repairs:${seedKey}`} seed={seed} go={go} />
        ) : null}
        {tab === "history" ? <HistoryTab key={`history:${seedKey}`} seed={seed} /> : null}
        {tab === "settings" ? (
          <SettingsTab key={`settings:${seedKey}`} status={status.data} onRefreshStatus={status.reload} go={go} />
        ) : null}
      </div>
    </div>
  );
}

// ------------------------------------------------------------------ formatting

function fmtTime(value: unknown): string {
  if (typeof value !== "number" || !value) return "—";
  try {
    return new Date(value * 1000).toLocaleString();
  } catch {
    return "—";
  }
}

function fmtShortTime(value: unknown): string {
  if (typeof value !== "number" || !value) return "—";
  try {
    return new Date(value * 1000).toLocaleString(undefined, {
      day: "numeric",
      month: "short",
      hour: "2-digit",
      minute: "2-digit",
    });
  } catch {
    return "—";
  }
}

function fmtDate(value: unknown): string {
  if (typeof value !== "number" || !value) return "—";
  try {
    return new Date(value * 1000).toLocaleDateString();
  } catch {
    return "—";
  }
}

function fmtNumber(value: unknown): string {
  if (value === null || value === undefined || value === "") return "—";
  const number = Number(value);
  return Number.isFinite(number) ? number.toLocaleString() : String(value);
}

function fmtDuration(value: unknown): string {
  if (typeof value !== "number" || !Number.isFinite(value)) return "—";
  if (value < 90) return `${Math.round(value)}s`;
  if (value < 3600) return `${Math.round(value / 60)}m`;
  const hours = Math.floor(value / 3600);
  const minutes = Math.round((value % 3600) / 60);
  return minutes ? `${hours}h ${minutes}m` : `${hours}h`;
}

function fmtCost(cost: CheckCost | null | undefined): string {
  if (!cost || !cost.measured || cost.usd === null) return "unknown";
  return `$${Number(cost.usd).toFixed(4)}`;
}

function fmtCostNumber(value: unknown): string {
  if (value === null || value === undefined || value === "") return "—";
  const number = Number(value);
  if (!Number.isFinite(number)) return "—";
  return `$${number.toFixed(4)}`;
}

function fmtRawCost(value: unknown): string {
  if (value === null || value === undefined || value === "") return "unknown";
  const text = String(value);
  if (/^unknown$/i.test(text)) return "unknown";
  return text;
}

function statusState(status: string): string {
  const key = (status || "").toLowerCase();
  if (["completed", "complete", "reviewed", "applied", "fixed_verified"].includes(key)) return "complete";
  if (["interrupted", "partial", "pending_application", "pending", "unverified", "fixed_unverified"].includes(key)) return "pending";
  if (["failed", "blocked", "unavailable", "misconfigured"].includes(key)) return "blocked";
  if (["running", "active"].includes(key)) return "running";
  if (["review-only", "review_only"].includes(key)) return "open";
  if (["repair-pending", "repair_pending"].includes(key)) return "pending";
  if (["auto-apply", "auto_apply"].includes(key)) return "blocked";
  return "unknown";
}

function modeLabel(mode: string): string {
  if (mode === "review-only") return "Review-only";
  if (mode === "repair-pending") return "Repair-pending";
  if (mode === "auto-apply") return "Auto-apply";
  return mode || "Unknown";
}

function findingStatusLabel(status: string): string {
  return FINDING_STATUS_LABELS[status] ?? status;
}

function repairStateLabel(state: string): string {
  return REPAIR_STATE_LABELS[state] ?? state;
}

function reviewStatusLabel(status: string): string {
  return REVIEW_STATUS_LABELS[status] ?? status;
}

function severityClass(severity: string): string {
  const key = (severity || "").toLowerCase();
  return `check-severity is-${key || "low"}`;
}

function ModeBadge({ mode }: { mode: string }) {
  return <span className={`check-mode is-${mode || "unknown"}`}>{modeLabel(mode)}</span>;
}

function RepairBadge({ state }: { state: string }) {
  return (
    <SimpleStatusBadge
      state={statusState(state)}
      label={repairStateLabel(state)}
    />
  );
}

function CheckStatusBar({
  status,
  error,
  onRetry,
}: {
  status: CheckStatus | null;
  error: Error | null;
  onRetry: () => void;
}) {
  if (error && !status) {
    return (
      <div className="check-status-bar is-unavailable">
        <span className="check-status-item">
          <span className="status-dot" />
          <strong>Check unavailable</strong>
        </span>
        <span className="check-status-item">{errorMessage(error)}</span>
        <button className="button button-secondary button-small" onClick={onRetry}>
          Retry
        </button>
      </div>
    );
  }
  if (!status) {
    return (
      <div className="check-status-bar">
        <span className="check-status-item">
          <span className="status-dot status-pending" />
          Connecting to Check…
        </span>
      </div>
    );
  }
  if (!status.available) {
    return (
      <div className="check-status-bar is-unavailable">
        <span className="check-status-item">
          <span className="status-dot" />
          <strong>Check unavailable</strong>
        </span>
        <span className="check-status-item">{status.detail}</span>
        <button className="button button-secondary button-small" onClick={onRetry}>
          Retry
        </button>
      </div>
    );
  }
  const run = status.latest_run;
  const schedule = status.schedule;
  const active = status.active_run;
  return (
    <div className="check-status-bar">
      <span className="check-status-item">
        <span className={`status-dot ${active ? "status-running" : "status-complete"}`} />
        <strong>{active ? `Run active${active.pid ? ` · pid ${active.pid}` : ""}` : "Check connected"}</strong>
      </span>
      <span className="check-status-sep" />
      <span className="check-status-item">
        Mode <ModeBadge mode={String(status.configuration?.mode ?? "unknown")} />
      </span>
      <span className="check-status-sep" />
      <span className="check-status-item">
        Latest <strong>{run ? run.status : "no runs"}</strong>
        {run ? ` · ${fmtShortTime(run.started_at)}` : ""}
      </span>
      <span className="check-status-sep" />
      <span className="check-status-item">
        Next scheduled <strong>{schedule?.registered === false ? "not registered" : schedule?.next_run || "unknown"}</strong>
      </span>
      {status.dispatch_pending ? (
        <>
          <span className="check-status-sep" />
          <span className="check-status-item">
            <Tag tone="accent">dispatch submitted</Tag> waiting for Check&apos;s lock
          </span>
        </>
      ) : null}
    </div>
  );
}

function CheckFindingActions({
  item,
  go,
  onRefresh,
}: {
  item: CheckAttention;
  go: (tab: Tab, filters?: Record<string, string>) => void;
  onRefresh: () => void;
}) {
  const findingId = item.finding_id;
  const [busy, setBusy] = useState<Record<string, boolean>>({});
  const toast = useToast();
  if (!findingId || !item.actions?.length) return null;
  const fid: string = findingId;

  const isBusy = (id: string) => Boolean(busy[id]);

  async function runAction(actionId: string) {
    const action = item.actions?.find((a) => a.id === actionId);
    if (!action || !action.available || isBusy(actionId)) return;
    setBusy((b) => ({ ...b, [actionId]: true }));
    try {
      if (actionId === "inspect") {
        go("findings", { finding: fid });
        return;
      }
      if (actionId === "view_previous_attempts") {
        go("repairs", { repair: fid });
        return;
      }
      if (actionId === "copy_finding") {
        const data = await api.get<{ finding: CheckFinding }>(
          apiPath(`/api/check/findings/${encodeURIComponent(fid)}`),
        );
        await copyText(JSON.stringify(data.finding, null, 2));
        toast.push("success", "Finding copied", "The full finding record is on the clipboard.");
        return;
      }
      if (actionId.startsWith("copy_")) {
        const kind = actionId.replace("copy_", "");
        const data = await api.get<{ markdown: string; json_payload: unknown }>(
          apiPath(`/api/check/findings/${encodeURIComponent(fid)}/prompts/${kind}`),
        );
        await copyText(data.markdown || JSON.stringify(data.json_payload, null, 2));
        toast.push("success", "Prompt copied", `${kind} prompt is on the clipboard.`);
        return;
      }
      if (actionId === "recheck") {
        await api.post(apiPath(`/api/check/findings/${encodeURIComponent(fid)}/recheck`), {});
        toast.push("success", "Recheck dispatched", "Check is re-reviewing this finding under its own lock.");
        onRefresh();
        return;
      }
      if (actionId === "repair") {
        const authorized = window.confirm(
          `Authorise Check to attempt an isolated repair of ${fid}? The repair will be prepared and ` +
          "independently verified in a worktree; it will not be applied unless you explicitly approve it.",
        );
        if (!authorized) return;
        await api.post(apiPath(`/api/check/findings/${encodeURIComponent(fid)}/repair`), {
          authorize_apply: false,
        });
        toast.push("success", "Repair dispatched", "Check will prepare and verify the repair in isolation.");
        onRefresh();
        return;
      }
    } catch (caught) {
      toast.push("error", "Action failed", errorMessage(caught));
    } finally {
      setBusy((b) => ({ ...b, [actionId]: false }));
    }
  }

  const unavailable = item.actions.filter((a) => !a.available);

  return (
    <div className="check-finding-actions">
      {item.actions.map((action) => (
        <button
          key={action.id}
          type="button"
          className={`button button-ghost button-small check-attention-action ${isBusy(action.id) ? "is-busy" : ""}`}
          disabled={!action.available || isBusy(action.id)}
          title={action.available ? action.label : action.reason || "unavailable"}
          onClick={() => void runAction(action.id)}
        >
          {isBusy(action.id) ? "…" : action.label}
        </button>
      ))}
      {unavailable.length ? (
        <p className="check-inline-note" style={{ marginTop: 4, fontSize: 12 }}>
          {unavailable.map((a) => `${a.label}: ${a.reason || "blocked"}`).join(" · ")}
        </p>
      ) : null}
    </div>
  );
}

function AttentionList({
  items,
  onOpen,
  onRefresh,
}: {
  items: CheckAttention[];
  onOpen: (tab: Tab, filters: Record<string, string>) => void;
  onRefresh: () => void;
}) {
  if (!items.length) {
    return (
      <div className="check-callout">
        No immediate attention items were reported. Unresolved findings can still exist without requiring action today.
      </div>
    );
  }
  return (
    <ul className="check-attention-list">
      {items.map((item, index) => {
        const target = asTab(item.tab ?? null);
        return (
          <li key={`${item.kind}-${index}`} className={`check-attention-item is-${item.severity}`}>
            <Tag tone={item.severity === "critical" ? "accent" : undefined}>{item.kind.replaceAll("_", " ")}</Tag>
            <span>{item.text}</span>
            {item.tab ? (
              <button
                className="button button-ghost button-small check-attention-action"
                onClick={() => onOpen(target, item.filter ?? {})}
              >
                Open
              </button>
            ) : null}
            {item.finding_id ? (
              <CheckFindingActions
                item={item}
                go={(tab, filters) => onOpen(tab, filters ?? {})}
                onRefresh={onRefresh}
              />
            ) : null}
          </li>
        );
      })}
    </ul>
  );
}

function Pagination({
  page,
  limit,
  total,
  onPage,
}: {
  page: number;
  limit: number;
  total: number;
  onPage: (page: number) => void;
}) {
  const pages = Math.max(1, Math.ceil(total / limit));
  const first = total === 0 ? 0 : page * limit + 1;
  const last = Math.min(total, (page + 1) * limit);
  return (
    <div className="check-pagination">
      <span>
        {total === 0 ? "No records" : `Showing ${first}–${last} of ${total.toLocaleString()}`}
      </span>
      <div className="check-pagination-actions">
        <button
          className="button button-secondary button-small"
          disabled={page <= 0}
          onClick={() => onPage(page - 1)}
        >
          <ChevronLeft size={14} /> Previous
        </button>
        <span>Page {page + 1} / {pages}</span>
        <button
          className="button button-secondary button-small"
          disabled={page + 1 >= pages}
          onClick={() => onPage(page + 1)}
        >
          Next <ChevronRight size={14} />
        </button>
      </div>
    </div>
  );
}

function Kpi({
  label,
  value,
  detail,
  tone,
  onClick,
}: {
  label: string;
  value: string;
  detail?: string;
  tone?: "good" | "warning" | "bad" | "accent";
  onClick?: () => void;
}) {
  const className = `check-kpi${tone ? ` is-${tone}` : ""}`;
  const content = (
    <>
      <span className="check-kpi-label">{label}</span>
      <strong className="check-kpi-value">{value}</strong>
      {detail ? <span className="check-kpi-detail">{detail}</span> : null}
    </>
  );
  if (onClick) {
    return (
      <button type="button" className={className} onClick={onClick}>
        {content}
      </button>
    );
  }
  return <div className={className}>{content}</div>;
}

function QualificationPanel({ qualification }: { qualification: CheckQualification | null }) {
  if (!qualification) return null;
  return (
    <Section
      title="Qualification and known limits"
      description="Historical measurements, not live defect rates. A clean report does not prove a repository is defect-free."
    >
      <div className="check-qual-grid">
        <div className="check-qual">
          <strong>{Math.round(qualification.precision.value * 100)}%</strong>
          <span>Precision · {qualification.precision.scope}</span>
          <p>{qualification.precision.note}</p>
        </div>
        <div className="check-qual">
          <strong>{Math.round(qualification.recall_corpus.value * 100)}%</strong>
          <span>Corpus recall · {qualification.recall_corpus.scope}</span>
          <p>{qualification.recall_corpus.note}</p>
        </div>
        <div className="check-qual">
          <strong>{Math.round(qualification.recall_heldout.value * 100)}%</strong>
          <span>Held-out recall · {qualification.recall_heldout.scope}</span>
          <p>{qualification.recall_heldout.note}</p>
        </div>
      </div>
      <p className="check-inline-note">
        {qualification.caveat}
        {qualification.known_weakness ? ` Known weakness: ${qualification.known_weakness}.` : ""}
        {qualification.known_limitation ? ` Known limitation: ${qualification.known_limitation}.` : ""}
      </p>
    </Section>
  );
}

// --------------------------------------------------------------------- overview

function OverviewTab({
  status,
  go,
  onRefreshStatus,
}: {
  status: CheckStatus | null;
  go: (tab: Tab, filters?: Record<string, string>) => void;
  onRefreshStatus: () => void;
}) {
  const overview = useApi<CheckOverview>(apiPath("/api/check/overview"));
  const qualification = useApi<CheckQualification>(apiPath("/api/check/qualifications"));
  const repositories = useApi<{ items: CheckRepo[] }>(apiPath("/api/check/repositories", { limit: 200, enabled: "true" }));
  const [reportRun, setReportRun] = useState<string | null>(null);

  if (overview.loading && !overview.data) return <LoadingBlock label="Loading Check overview" />;
  if (overview.error) return <ErrorState message={errorMessage(overview.error)} onRetry={overview.reload} />;
  const data = overview.data;
  if (!data) return <EmptyState title="No data" description="Check has not reported yet." />;
  if (!data.available) {
    return (
      <Section title="Status">
        <EmptyState
          title="Check is unavailable"
          description={data.detail || "The Check ledger could not be read."}
          action={<button className="button button-secondary" onClick={overview.reload}>Retry</button>}
        />
      </Section>
    );
  }

  const latest = data.latest_finished_run ?? data.latest_run;
  const latestIsActive = Boolean(data.latest_run_is_active);
  const totals = data.totals;
  const active = status?.active_run ?? null;
  const schedule = status?.schedule ?? data.schedule;

  return (
    <>
      {active ? (
        <div className="check-callout is-warning" style={{ marginBottom: 14 }}>
          <strong>Check is running now</strong>
          {active.pid ? ` · pid ${active.pid}` : ""}
          {active.age_s !== undefined ? ` · lock age ${fmtDuration(active.age_s)}` : ""}
          {status?.progress?.available
            ? ` · ${status.progress.checkpoints_done ?? 0} repository checkpoint(s) recorded`
            : ""}
          . {status?.progress?.note || "Check writes a repository checkpoint after each completed review."}
          <span className="check-inline-actions" style={{ marginTop: 8 }}>
            <button className="button button-ghost button-small" onClick={() => go("history", { status: "running" })}>
              View history
            </button>
          </span>
        </div>
      ) : null}

      <div className="check-kpi-grid">
        <Kpi
          label="Repositories checked"
          value={`${fmtNumber(totals.repositories_reviewed)} / ${fmtNumber(totals.repositories_discovered)}`}
          detail={`${fmtNumber(totals.repositories_with_changes)} with recent changes · ${fmtNumber(totals.repositories_partial)} partial`}
          onClick={() => go("repositories")}
        />
        <Kpi
          label="Open findings"
          value={fmtNumber(data.totals.unresolved)}
          detail={`${fmtNumber(data.counts.blocked)} blocked · ${fmtNumber(data.counts.open)} open`}
          tone={data.totals.unresolved ? "warning" : "good"}
          onClick={() => go("findings", { status: "OPEN" })}
        />
        <Kpi
          label="High-confidence defects"
          value={fmtNumber(totals.confirmed_defects)}
          detail={`${fmtNumber(totals.design_questions)} design question(s) excluded`}
          tone={totals.confirmed_defects ? "bad" : "good"}
          onClick={() => go("findings", { type: "high_confidence" })}
        />
        <Kpi
          label="Verified repairs"
          value={fmtNumber(totals.verified_repairs)}
          detail={`${fmtNumber(totals.pending_applications)} pending · ${fmtNumber(totals.applied_repairs)} applied`}
          tone={totals.verified_repairs ? "good" : undefined}
          onClick={() => go("repairs", { state: "verified" })}
        />
        <Kpi
          label="Pending application"
          value={fmtNumber(totals.pending_applications)}
          detail={totals.blocked_repairs ? `${fmtNumber(totals.blocked_repairs)} blocked repair(s)` : "Awaiting an authorised application path"}
          tone={totals.pending_applications ? "accent" : undefined}
          onClick={() => go("repairs", { state: "pending" })}
        />
        <Kpi
          label="Daily AI cost"
          value={
            data.cost.today.unknown_runs && data.cost.today.measured_usd === 0
              ? "unknown"
              : fmtCostNumber(data.cost.today.measured_usd)
          }
          detail={
            data.cost.today.unknown_runs
              ? `${data.cost.today.unknown_runs} unknown-cost run(s) today`
              : `Latest ${fmtCost(data.cost.latest)}`
          }
          onClick={() => go("history")}
        />
      </div>

      <Section
        title={latestIsActive ? "Latest completed execution" : "Latest execution"}
        description="Actual Check ledger values, augmented only with that run's retained report."
        actions={
          latest ? (
            <button className="button button-secondary button-small" onClick={() => setReportRun(latest.id)}>
              View latest report
            </button>
          ) : undefined
        }
      >
        {!latest ? (
          <EmptyState title="No Check execution recorded" description="Run a review to create the first ledger entry." />
        ) : (
          <>
            <div className="check-detail-grid">
              <div className="check-detail">
                <dt>Status</dt>
                <dd><SimpleStatusBadge state={statusState(latest.status)} label={latest.status} /></dd>
              </div>
              <div className="check-detail">
                <dt>Started / finished</dt>
                <dd>{fmtTime(latest.started_at)}<br />→ {fmtTime(latest.finished_at)}</dd>
              </div>
              <div className="check-detail">
                <dt>Duration</dt>
                <dd>{fmtDuration(totals.duration_s)}</dd>
              </div>
              <div className="check-detail">
                <dt>Review window</dt>
                <dd>{fmtNumber(latest.hours)} hours</dd>
              </div>
              <div className="check-detail">
                <dt>Execution mode</dt>
                <dd><ModeBadge mode={String(status?.configuration?.mode ?? "unknown")} /></dd>
              </div>
              <div className="check-detail">
                <dt>Next scheduled</dt>
                <dd>{schedule?.registered === false ? "Task not registered" : schedule?.next_run || "—"}</dd>
              </div>
              <div className="check-detail">
                <dt>Commits / files reviewed</dt>
                <dd>{fmtNumber(totals.commits_reviewed)} / {fmtNumber(totals.files_reviewed)}</dd>
              </div>
              <div className="check-detail">
                <dt>Tests executed</dt>
                <dd>
                  {fmtNumber(totals.tests_passed)} passed · {fmtNumber(totals.tests_failed)} failed ·{" "}
                  {fmtNumber(totals.tests_not_run)} not run
                </dd>
              </div>
              <div className="check-detail">
                <dt>AI calls</dt>
                <dd>{fmtNumber(totals.ai_calls)}</dd>
              </div>
              <div className="check-detail">
                <dt>Latest cost</dt>
                <dd>{fmtCost(data.cost.latest)}</dd>
              </div>
              <div className="check-detail">
                <dt>Execution cost source</dt>
                <dd>{fmtRawCost(latest.ai_cost_usd)}</dd>
              </div>
              <div className="check-detail">
                <dt>Repair ledger</dt>
                <dd>
                  {fmtNumber(totals.failed_repairs)} failed · {fmtNumber(totals.blocked_repairs)} blocked
                  <span className="check-sub">Current ledger, all executions</span>
                </dd>
              </div>
              <div className="check-detail">
                <dt>Report</dt>
                <dd>
                  {data.report?.available
                    ? `${data.report.files?.length ?? 0} retained file(s)`
                    : data.report?.reason || "Not available"}
                </dd>
              </div>
            </div>
            {data.report?.incomplete?.length ? (
              <div className="check-callout is-warning" style={{ marginTop: 12 }}>
                <strong>Incomplete coverage in this execution</strong>
                <ul className="check-list" style={{ marginTop: 6 }}>
                  {data.report.incomplete.slice(0, 6).map((item, index) => (
                    <li key={index}>{item}</li>
                  ))}
                </ul>
                {data.report.incomplete.length > 6 ? (
                  <p className="check-inline-note">And {data.report.incomplete.length - 6} more recorded limitation(s).</p>
                ) : null}
              </div>
            ) : null}
          </>
        )}
      </Section>

      <Section
        title="Needs attention"
        description="Derived only from actual open findings, pending repairs, execution state and the registered task. Each finding is an actionable engineering work item."
      >
        <AttentionList
          items={data.attention ?? []}
          onOpen={(target, filters) => go(target, filters)}
          onRefresh={onRefreshStatus}
        />
      </Section>

      <div className="overview-grid">
        <Section
          title="Recent engineering findings"
          description="Findings are ordered by severity and latest observation."
          actions={
            <button className="button button-ghost button-small" onClick={() => go("findings")}>
              All findings
            </button>
          }
        >
          {data.recent_findings.length ? (
            <FindingsTable
              items={data.recent_findings}
              compact
              onOpen={(finding) => go("findings", { finding: finding.id })}
            />
          ) : (
            <EmptyState title="No findings" description="Check has not recorded any findings in its ledger." />
          )}
        </Section>

        <Section
          title="Recent repairs"
          description="Prepared, verified and applied candidates are distinct states."
          actions={
            <button className="button button-ghost button-small" onClick={() => go("repairs")}>
              All repairs
            </button>
          }
        >
          {data.recent_repairs.length ? (
            <RepairsTable
              items={data.recent_repairs}
              compact
              onOpen={(repair) => go("repairs", { repair: repair.id })}
            />
          ) : (
            <EmptyState
              title="No repair candidates"
              description="Repairs appear after Check prepares and independently verifies a candidate."
            />
          )}
        </Section>
      </div>

      <Section
        title="Run now"
        description="Dispatch Check's own CLI. Check remains the execution engine and holds the single-run lock."
      >
        <RunNowPanel
          repositories={repositories.data?.items ?? []}
          configuredMode={String(status?.configuration?.mode ?? "repair-pending")}
          applyTo={status?.configuration?.apply_to ?? []}
          disabled={Boolean(status?.active_run) || Boolean(status?.dispatch_pending)}
          onDispatched={onRefreshStatus}
        />
      </Section>

      {latest?.status === "interrupted" && !active ? (
        <Section
          title="Interrupted execution"
          description="Check can resume its latest interrupted run from its own progress checkpoints."
        >
          <ResumeRunButton onDone={onRefreshStatus} />
        </Section>
      ) : null}

      <QualificationPanel qualification={qualification.data} />

      {reportRun ? <ReportModal runId={reportRun} onClose={() => setReportRun(null)} /> : null}
    </>
  );
}

// ------------------------------------------------------------------- run controls

function ResumeRunButton({ onDone }: { onDone: () => void }) {
  const toast = useToast();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  async function resume() {
    if (!window.confirm("Resume Check's latest interrupted run? Check will use its existing checkpoints.")) return;
    setBusy(true);
    setError(null);
    try {
      const result = await api.post<{ accepted: boolean; run_id: string }>(apiPath("/api/check/runs/resume"), {});
      toast.push("success", "Check run resumed", `Run ${result.run_id} is continuing under Check's lock.`);
      onDone();
    } catch (caught) {
      setError(errorMessage(caught));
    } finally {
      setBusy(false);
    }
  }
  return (
    <>
      <div className="check-form-actions">
        <button className="button button-primary" disabled={busy} onClick={() => void resume()}>
          <Play size={14} /> {busy ? "Resuming…" : "Resume interrupted run"}
        </button>
        <span className="check-inline-note">Only the latest interrupted Check run can be resumed.</span>
      </div>
      {error ? <InlineError message={error} /> : null}
    </>
  );
}

function RunNowPanel({
  repositories,
  configuredMode,
  applyTo,
  disabled,
  initialRepos,
  onDispatched,
}: {
  repositories: CheckRepo[];
  configuredMode: string;
  applyTo: string[];
  disabled?: boolean;
  initialRepos?: string[];
  onDispatched?: () => void;
}) {
  const toast = useToast();
  const enabledRepos = repositories.filter((repo) => repo.enabled);
  const [selected, setSelected] = useState<string[]>(initialRepos ?? []);
  const [hours, setHours] = useState("");
  const [mode, setMode] = useState<"review-only" | "configured">("review-only");
  const [authorizeApply, setAuthorizeApply] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [dispatchId, setDispatchId] = useState<string | null>(null);

  function toggle(name: string) {
    setSelected((current) =>
      current.includes(name) ? current.filter((item) => item !== name) : [...current, name],
    );
  }

  async function submit() {
    setBusy(true);
    setError(null);
    setDispatchId(null);
    try {
      const body: Record<string, unknown> = {
        repos: selected,
        review_only: mode === "review-only",
        allow_apply: mode === "configured" ? authorizeApply : false,
      };
      if (hours.trim()) body.hours = Number(hours);
      const result = await api.post<{ dispatch_id: string; accepted: boolean; note: string }>(
        apiPath("/api/check/runs"),
        body,
      );
      setDispatchId(result.dispatch_id);
      toast.push("success", "Check run dispatched", "Check will create the ledger entry under its own lock.");
      onDispatched?.();
    } catch (caught) {
      setError(errorMessage(caught));
    } finally {
      setBusy(false);
    }
  }

  return (
    <>
      <div className="check-run-grid">
        <label className="check-field check-field-grow">
          <span>Repositories (blank = all configured)</span>
          <input
            aria-label="Repositories"
            placeholder="Select chips below or leave blank for all configured"
            value={selected.join(", ")}
            onChange={(event) => setSelected(event.target.value.split(",").map((item) => item.trim()).filter(Boolean))}
          />
          <span className="check-repo-chips">
            {enabledRepos.map((repo) => (
              <button
                key={repo.name}
                type="button"
                className="check-repo-chip"
                aria-pressed={selected.includes(repo.name)}
                onClick={() => toggle(repo.name)}
              >
                {repo.name}
              </button>
            ))}
          </span>
        </label>
        <label className="check-field">
          <span>Review window (hours)</span>
          <input
            aria-label="Review window hours"
            type="number"
            min={1}
            max={720}
            placeholder="Use configured"
            value={hours}
            onChange={(event) => setHours(event.target.value)}
          />
        </label>
        <label className="check-field">
          <span>Mode</span>
          <select value={mode} onChange={(event) => setMode(event.target.value as "review-only" | "configured")}>
            <option value="review-only">Review-only</option>
            <option value="configured">Use configured posture ({modeLabel(configuredMode)})</option>
          </select>
        </label>
      </div>
      {mode === "configured" && configuredMode === "auto-apply" && applyTo.length ? (
        <div className="check-callout is-danger" style={{ marginBottom: 10 }}>
          <strong>Configured auto-apply is authorised for: {applyTo.join(", ")}</strong>
          <p className="check-inline-note">
            A configured run may merge locally into those targets if Check's own gates pass. This is not
            inferred from enabling review. Tick the explicit authorization below to continue.
          </p>
          <label className="check-check">
            <input
              type="checkbox"
              checked={authorizeApply}
              onChange={(event) => setAuthorizeApply(event.target.checked)}
            />
            I authorise this run to use Check&apos;s configured application targets.
          </label>
        </div>
      ) : null}
      {mode === "configured" && configuredMode === "repair-pending" ? (
        <p className="check-inline-note">
          Configured posture is repair-pending: Check may prepare and independently verify repairs, but does
          not apply them to target branches.
        </p>
      ) : null}
      {mode === "configured" && configuredMode === "review-only" ? (
        <p className="check-inline-note">Configured posture is review-only: no repair worktrees are created.</p>
      ) : null}
      <div className="check-form-actions">
        <button
          className="button button-primary"
          disabled={busy || disabled}
          onClick={() => void submit()}
        >
          <Play size={14} /> {busy ? "Dispatching…" : "Run now"}
        </button>
        <span className="check-inline-note">
          Budgets come from Check&apos;s configuration; a manual budget override is not supported by its CLI.
        </span>
      </div>
      {disabled ? (
        <p className="check-inline-note">A Check run or dispatch is already active; duplicate execution is prevented.</p>
      ) : null}
      {error ? <InlineError message={error} /> : null}
      {dispatchId ? (
        <div className="check-callout" style={{ marginTop: 10 }}>
          Dispatch <code>{dispatchId}</code> accepted. Check owns the run identifier and lock; progress will
          appear in History when the runner writes its first checkpoint.
        </div>
      ) : null}
    </>
  );
}

// --------------------------------------------------------------------- tables

function FindingsTable({
  items,
  compact = false,
  onOpen,
}: {
  items: CheckFinding[];
  compact?: boolean;
  onOpen: (finding: CheckFinding) => void;
}) {
  return (
    <div className="check-table-wrap">
      <table className={`check-table${compact ? " compact" : ""}`}>
        <thead>
          <tr>
            <th>ID</th>
            {!compact ? <th>Repository</th> : null}
            <th>Finding</th>
            <th>Severity</th>
            <th>Confidence</th>
            <th>Status</th>
            <th>Repair</th>
            {!compact ? <th>Last observed</th> : null}
          </tr>
        </thead>
        <tbody>
          {items.map((finding) => (
            <tr
              key={finding.id}
              className="is-clickable"
              tabIndex={0}
              onClick={() => onOpen(finding)}
              onKeyDown={(event) => {
                if (event.key === "Enter" || event.key === " ") {
                  event.preventDefault();
                  onOpen(finding);
                }
              }}
            >
              <td><code>{finding.id}</code></td>
              {!compact ? <td>{finding.repo}</td> : null}
              <td>
                <strong>{finding.title}</strong>
                <span className="check-sub">{finding.path}{finding.is_design_question ? " · design question" : ""}</span>
              </td>
              <td><span className={severityClass(finding.severity)}>{finding.severity}</span></td>
              <td>{finding.confidence ?? "—"}</td>
              <td>
                <SimpleStatusBadge
                  state={statusState(finding.status)}
                  label={findingStatusLabel(finding.status)}
                />
              </td>
              <td>
                {finding.repair_state === "none" ? (
                  <span className="muted">None</span>
                ) : (
                  <RepairBadge state={finding.repair_state} />
                )}
              </td>
              {!compact ? <td className="nowrap">{fmtTime(finding.last_seen)}</td> : null}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function RepairsTable({
  items,
  compact = false,
  onOpen,
}: {
  items: CheckRepair[];
  compact?: boolean;
  onOpen: (repair: CheckRepair) => void;
}) {
  return (
    <div className="check-table-wrap">
      <table className={`check-table${compact ? " compact" : ""}`}>
        <thead>
          <tr>
            <th>Repository</th>
            <th>Finding</th>
            <th>State</th>
            {!compact ? <th>Candidate</th> : null}
            <th>Verified</th>
            <th>Observed</th>
          </tr>
        </thead>
        <tbody>
          {items.map((repair) => (
            <tr
              key={repair.id}
              className="is-clickable"
              tabIndex={0}
              onClick={() => onOpen(repair)}
              onKeyDown={(event) => {
                if (event.key === "Enter" || event.key === " ") {
                  event.preventDefault();
                  onOpen(repair);
                }
              }}
            >
              <td><strong>{repair.repo}</strong><code className="check-sub">{repair.id}</code></td>
              <td>
                <strong>{repair.title}</strong>
                <span className="check-sub check-clamp" title={repair.summary || undefined}>{repair.summary || "No repair summary recorded"}</span>
              </td>
              <td><RepairBadge state={repair.state} /></td>
              {!compact ? <td><code>{repair.candidate_branch || repair.repair_revision || "—"}</code></td> : null}
              <td>{repair.verified ? "Yes" : "No"}{repair.applied ? " · applied" : ""}</td>
              <td className="nowrap">{fmtTime(repair.last_seen)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function RunStatusCell({ run }: { run: CheckRun }) {
  return <SimpleStatusBadge state={statusState(run.status)} label={run.status} />;
}

// ----------------------------------------------------------------- repositories

function RepositoriesTab({
  seed,
  active,
  onRefreshStatus,
}: {
  seed: Record<string, string>;
  active: boolean;
  onRefreshStatus: () => void;
}) {
  const toast = useToast();
  const [q, setQ] = useState(seed.q ?? "");
  const [mode, setMode] = useState(seed.mode ?? "");
  const [reviewStatus, setReviewStatus] = useState(seed.review_status ?? "");
  const [unresolved, setUnresolved] = useState(seed.unresolved === "true");
  const [includeDisabled, setIncludeDisabled] = useState(false);
  const [sort, setSort] = useState("name");
  const [direction, setDirection] = useState("asc");
  const [page, setPage] = useState(0);
  const [selected, setSelected] = useState<string | null>(seed.repo ?? null);
  const [reportRun, setReportRun] = useState<string | null>(null);
  const [busyRepo, setBusyRepo] = useState<string | null>(null);
  const limit = 50;
  const path = useMemo(
    () =>
      apiPath("/api/check/repositories", {
        q,
        mode,
        review_status: reviewStatus,
        has_unresolved: unresolved ? "true" : undefined,
        include_disabled: includeDisabled ? "true" : undefined,
        sort,
        direction,
        limit,
        offset: page * limit,
      }),
    [q, mode, reviewStatus, unresolved, includeDisabled, sort, direction, page],
  );
  const res = useApi<{ items: CheckRepo[]; total: number; note: string; available?: boolean; detail?: string }>(path);

  async function reviewRepository(name: string) {
    if (!window.confirm(`Run a review-only Check for ${name}? Check will use its configured AI budget.`)) return;
    setBusyRepo(name);
    try {
      await api.post(apiPath("/api/check/runs"), { repos: [name], review_only: true });
      toast.push("success", `Review dispatched for ${name}`, "Check will create the ledger entry under its own lock.");
      onRefreshStatus();
    } catch (caught) {
      toast.push("error", "Review dispatch failed", errorMessage(caught));
    } finally {
      setBusyRepo(null);
    }
  }

  if (res.loading && !res.data) return <LoadingBlock label="Loading repositories" />;
  if (res.error) return <ErrorState message={errorMessage(res.error)} onRetry={res.reload} />;
  if (res.data && !res.data.available) {
    return <EmptyState title="Repositories unavailable" description={res.data.note || "Check configuration could not be read."} />;
  }
  const items = res.data?.items ?? [];
  const total = res.data?.total ?? 0;

  return (
    <>
      <Section
        title="Repositories known to Check"
        description="Configuration comes from Check's own TOML and live Git state. Priority is not a Check field."
      >
        <div className="check-filters">
          <label className="check-field check-field-grow">
            <span>Search</span>
            <input value={q} placeholder="Repository name…" onChange={(event) => { setQ(event.target.value); setPage(0); }} />
          </label>
          <label className="check-field">
            <span>Mode</span>
            <select value={mode} onChange={(event) => { setMode(event.target.value); setPage(0); }}>
              <option value="">All modes</option>
              <option value="review-only">Review-only</option>
              <option value="repair-pending">Repair-pending</option>
              <option value="auto-apply">Auto-apply</option>
            </select>
          </label>
          <label className="check-field">
            <span>Review status</span>
            <select value={reviewStatus} onChange={(event) => {
              setReviewStatus(event.target.value);
              if (event.target.value === "disabled") setIncludeDisabled(true);
              setPage(0);
            }}>
              <option value="">All statuses</option>
              <option value="reviewed">Reviewed</option>
              <option value="partial">Partial</option>
              <option value="not_reviewed">Not reviewed</option>
              <option value="disabled">Disabled</option>
            </select>
          </label>
          <label className="check-field">
            <span>Sort</span>
            <select value={sort} onChange={(event) => setSort(event.target.value)}>
              <option value="name">Name</option>
              <option value="open_findings">Open findings</option>
              <option value="pending_repairs">Pending repairs</option>
              <option value="last_review">Last review</option>
              <option value="review_status">Review status</option>
              <option value="mode">Mode</option>
            </select>
          </label>
          <label className="check-check">
            <input type="checkbox" checked={direction === "desc"} onChange={(event) => setDirection(event.target.checked ? "desc" : "asc")} />
            Descending
          </label>
          <label className="check-check">
            <input type="checkbox" checked={unresolved} onChange={(event) => { setUnresolved(event.target.checked); setPage(0); }} />
            Has unresolved findings
          </label>
          <label className="check-check">
            <input type="checkbox" checked={includeDisabled} onChange={(event) => { setIncludeDisabled(event.target.checked); setPage(0); }} />
            Include excluded repositories
          </label>
        </div>

        {!items.length ? (
          <EmptyState title="No repositories match" description="Change the filters or check Check's scan configuration." />
        ) : (
          <div className="check-table-wrap">
            <table className="check-table">
              <thead>
                <tr>
                  <th>Repository</th>
                  <th>State</th>
                  <th>Mode</th>
                  <th>Last review</th>
                  <th>Coverage</th>
                  <th className="num">Open</th>
                  <th className="num">Pending</th>
                  <th className="num">Applied</th>
                  <th>Cost</th>
                  <th />
                </tr>
              </thead>
              <tbody>
                {items.map((repo) => (
                  <tr
                    key={repo.name}
                    className="is-clickable"
                    tabIndex={0}
                    onClick={() => setSelected(repo.name)}
                    onKeyDown={(event) => {
                      if (event.key === "Enter" || event.key === " ") {
                        event.preventDefault();
                        setSelected(repo.name);
                      }
                    }}
                  >
                    <td>
                      <strong>{repo.name}</strong>
                      <span className="check-sub">{repo.path || "path unavailable"}</span>
                      <span className="check-sub">{repo.branch ? `${repo.branch} · ${repo.head}` : "branch unavailable"}</span>
                    </td>
                    <td>
                      <SimpleStatusBadge state={statusState(repo.review_status)} label={reviewStatusLabel(repo.review_status)} />
                      {!repo.enabled ? <span className="check-sub">Excluded from configured set</span> : null}
                    </td>
                    <td><ModeBadge mode={repo.mode} /></td>
                    <td className="nowrap">
                      {repo.last_review ? fmtTime(repo.last_review) : "Never"}
                      {repo.last_review_run ? <span className="check-sub">{repo.last_review_run}</span> : null}
                    </td>
                    <td>
                      {repo.coverage ? (
                        <>
                          <span>{fmtNumber(repo.coverage.packages)} pkg · {fmtNumber(repo.coverage.files)} files</span>
                          <span className="check-sub">{fmtNumber(repo.coverage.commits)} commits</span>
                        </>
                      ) : "—"}
                    </td>
                    <td className="num">{fmtNumber(repo.open_findings)}</td>
                    <td className="num">{fmtNumber(repo.pending_repairs)}</td>
                    <td className="num">{fmtNumber(repo.applied_repairs)}</td>
                    <td title={repo.latest_execution_cost_note}>—</td>
                    <td className="actions">
                      <button
                        className="button button-ghost button-small"
                        disabled={!repo.enabled || active || busyRepo === repo.name}
                        title={
                          active
                            ? "A Check run or dispatch is already active"
                            : repo.enabled
                              ? "Run a review-only Check for this repository"
                              : "Repository is not in the configured set"
                        }
                        onClick={(event) => {
                          event.stopPropagation();
                          void reviewRepository(repo.name);
                        }}
                      >
                        {busyRepo === repo.name ? "Dispatching…" : "Review only"}
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
        <Pagination page={page} limit={limit} total={total} onPage={setPage} />
        {res.data?.note ? <p className="check-inline-note">{res.data.note}</p> : null}
      </Section>
      {selected ? (
        <RepositoryModal
          name={selected}
          onClose={() => setSelected(null)}
          onReview={reviewRepository}
          onOpenReport={(runId) => {
            setSelected(null);
            setReportRun(runId);
          }}
        />
      ) : null}
      {reportRun ? <ReportModal runId={reportRun} onClose={() => setReportRun(null)} /> : null}
    </>
  );
}

function RepositoryModal({
  name,
  onClose,
  onReview,
  onOpenReport,
}: {
  name: string;
  onClose: () => void;
  onReview: (name: string) => void;
  onOpenReport: (runId: string) => void;
}) {
  const detail = useApi<CheckRepoDetail>(apiPath(`/api/check/repositories/${encodeURIComponent(name)}`));
  const data = detail.data;
  return (
    <Modal title={name} eyebrow="Check repository" wide onClose={onClose}>
      {detail.loading && !data ? <LoadingBlock label="Loading repository" /> : null}
      {detail.error ? <ErrorState message={errorMessage(detail.error)} onRetry={detail.reload} /> : null}
      {data && !data.available ? <EmptyState title="Repository unavailable" description="Check could not read this repository." /> : null}
      {data?.available ? (
        <>
          <div className="check-detail-head">
            <div>
              <h3>{data.repository.name}</h3>
              <p><code>{data.repository.path || "path unavailable"}</code></p>
              <div className="check-detail-tags">
                <SimpleStatusBadge state={statusState(data.repository.review_status)} label={reviewStatusLabel(data.repository.review_status)} />
                <ModeBadge mode={data.repository.mode} />
                {!data.repository.enabled ? <Tag>excluded</Tag> : null}
                {data.repository.dirty ? <Tag tone="accent">working tree dirty</Tag> : null}
                {data.repository.branch ? <Tag>{data.repository.branch}</Tag> : null}
                {data.repository.head ? <Tag>{data.repository.head}</Tag> : null}
              </div>
            </div>
            <div className="check-inline-actions">
              <button
                className="button button-primary button-small"
                disabled={!data.actions.can_run}
                title={data.actions.can_run ? "Run a review-only Check" : data.actions.blockers.join("; ")}
                onClick={() => onReview(name)}
              >
                <Play size={14} /> Review only
              </button>
            </div>
          </div>
          {data.actions.blockers.length ? (
            <div className="check-callout is-warning">
              {data.actions.blockers.join(" ")}
            </div>
          ) : null}

          <div className="check-detail-grid check-modal-section">
            <div className="check-detail"><dt>Last review</dt><dd>{data.repository.last_review ? fmtTime(data.repository.last_review) : "Never"}</dd></div>
            <div className="check-detail"><dt>Last successful review</dt><dd>{fmtTime(data.repository.last_successful_review)}</dd></div>
            <div className="check-detail"><dt>Last commit</dt><dd>{fmtTime(data.repository.recent_activity?.last_commit_at)}</dd></div>
            <div className="check-detail"><dt>Last commit subject</dt><dd>{data.repository.recent_activity?.last_commit_subject || "—"}</dd></div>
            <div className="check-detail"><dt>Priority</dt><dd>{data.repository.priority ?? "Not configured"}<span className="check-sub">{data.repository.priority_note}</span></dd></div>
            <div className="check-detail"><dt>Latest execution cost</dt><dd title={data.repository.latest_execution_cost_note}>—<span className="check-sub">Per-repository cost is not recorded</span></dd></div>
            <div className="check-detail"><dt>Open / pending / applied</dt><dd>{fmtNumber(data.repository.open_findings)} / {fmtNumber(data.repository.pending_repairs)} / {fmtNumber(data.repository.applied_repairs)}</dd></div>
            <div className="check-detail"><dt>Review coverage</dt><dd>{data.repository.coverage ? `${fmtNumber(data.repository.coverage.files)} files · ${fmtNumber(data.repository.coverage.packages)} packages` : "—"}</dd></div>
          </div>

          <div className="check-modal-section">
            <h3>Recent commits</h3>
            {data.recent_commits.length ? (
              <ul className="check-commit-list">
                {data.recent_commits.map((commit) => (
                  <li key={commit.sha} className="check-commit">
                    <code>{commit.sha}</code>
                    <span>{fmtShortTime(commit.timestamp)}</span>
                    <p>{commit.subject}</p>
                  </li>
                ))}
              </ul>
            ) : <p className="check-inline-note">No commits read from this repository.</p>}
          </div>

          <div className="check-modal-section">
            <h3>Outstanding findings</h3>
            {data.outstanding.length ? (
              <FindingsTable items={data.outstanding} compact onOpen={() => onClose()} />
            ) : <p className="check-inline-note">No open or blocked findings for this repository.</p>}
          </div>

          <div className="check-modal-section">
            <h3>Repair history</h3>
            {data.repairs.length ? (
              <RepairsTable items={data.repairs} compact onOpen={() => onClose()} />
            ) : <p className="check-inline-note">No repair attempts recorded for this repository.</p>}
          </div>

          <div className="check-modal-section">
            <h3>Execution history</h3>
            {data.execution_history.length ? (
              <div className="check-table-wrap">
                <table className="check-table compact">
                  <thead><tr><th>Run</th><th>Status</th><th>Started</th><th>Coverage</th><th /></tr></thead>
                  <tbody>
                    {data.execution_history.map((entry) => (
                      <tr key={entry.run.id}>
                        <td><code>{entry.run.id}</code></td>
                        <td><RunStatusCell run={entry.run} /></td>
                        <td>{fmtTime(entry.run.started_at)}</td>
                        <td>{entry.coverage ? `${fmtNumber(entry.coverage.files)} files · ${fmtNumber(entry.coverage.commits)} commits${entry.partial ? " · partial" : ""}` : entry.partial ? "Partial" : "—"}</td>
                        <td className="actions">
                          <button className="button button-ghost button-small" onClick={() => onOpenReport(entry.run.id)}>
                            Report
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : <p className="check-inline-note">No execution report contains this repository yet.</p>}
          </div>

          <div className="check-modal-section">
            <h3>Configuration</h3>
            <dl className="key-values">
              <KeyValue label="Included in configured set">{String(data.configuration.included ?? "—")}</KeyValue>
              <KeyValue label="Operating mode">{modeLabel(String(data.configuration.mode ?? "—"))}</KeyValue>
              <KeyValue label="Review window">{String(data.configuration.review_window_hours ?? "—")} hours</KeyValue>
              <KeyValue label="Authorised application targets">
                {Array.isArray(data.configuration.apply_to) && data.configuration.apply_to.length
                  ? (data.configuration.apply_to as string[]).join(", ")
                  : "None"}
              </KeyValue>
            </dl>
          </div>

          <div className="check-modal-section">
            <h3>Limitations</h3>
            <ul className="check-list">
              {data.limitations.map((item) => <li key={item}>{item}</li>)}
            </ul>
          </div>
        </>
      ) : null}
    </Modal>
  );
}

// ---------------------------------------------------------------------- findings

function FindingsTab({
  seed,
  go,
}: {
  seed: Record<string, string>;
  go: (tab: Tab, filters?: Record<string, string>) => void;
}) {
  const [repo, setRepo] = useState(seed.repo ?? "");
  const [severity, setSeverity] = useState(seed.severity ?? "");
  const [status, setStatus] = useState(seed.status ?? "");
  const [confidence, setConfidence] = useState(seed.confidence ?? "");
  const [findingType, setFindingType] = useState(seed.type ?? "");
  const [repair, setRepair] = useState(seed.repair ?? "");
  const [q, setQ] = useState(seed.q ?? "");
  const [dateField, setDateField] = useState(seed.date_field ?? "last_seen");
  const [dateFrom, setDateFrom] = useState(seed.date_from ?? "");
  const [dateTo, setDateTo] = useState(seed.date_to ?? "");
  const [page, setPage] = useState(0);
  const [selected, setSelected] = useState<string | null>(seed.finding ?? null);
  const [reportRun, setReportRun] = useState<string | null>(null);
  const limit = 25;
  const repositories = useApi<{ items: CheckRepo[] }>(apiPath("/api/check/repositories", { limit: 200, enabled: "true" }));
  const path = useMemo(
    () =>
      apiPath("/api/check/findings", {
        repo,
        severity,
        status,
        confidence,
        finding_type: findingType,
        repair,
        q,
        date_field: dateField,
        date_from: dateFrom,
        date_to: dateTo,
        limit,
        offset: page * limit,
      }),
    [repo, severity, status, confidence, findingType, repair, q, dateField, dateFrom, dateTo, page],
  );
  const res = useApi<{ items: CheckFinding[]; total: number; available: boolean; detail?: string; note?: string }>(path);

  const resetPage = () => setPage(0);
  if (res.loading && !res.data) return <LoadingBlock label="Loading findings" />;
  if (res.error) return <ErrorState message={errorMessage(res.error)} onRetry={res.reload} />;
  if (res.data && res.data.available === false) {
    return <EmptyState title="Findings unavailable" description={res.data.detail || "Check's ledger could not be read."} />;
  }
  const items = res.data?.items ?? [];

  return (
    <>
      <Section
        title="Findings ledger"
        description="Check's authoritative finding identity, status and evidence. Mission Control does not edit finding states."
      >
        <div className="check-filters">
          <label className="check-field">
            <span>Repository</span>
            <select value={repo} onChange={(event) => { setRepo(event.target.value); resetPage(); }}>
              <option value="">All repositories</option>
              {(repositories.data?.items ?? []).map((item) => <option key={item.name} value={item.name}>{item.name}</option>)}
            </select>
          </label>
          <label className="check-field">
            <span>Severity</span>
            <select value={severity} onChange={(event) => { setSeverity(event.target.value); resetPage(); }}>
              <option value="">All</option>
              {["CRITICAL", "HIGH", "MEDIUM", "LOW"].map((item) => <option key={item} value={item}>{item}</option>)}
            </select>
          </label>
          <label className="check-field">
            <span>Status</span>
            <select value={status} onChange={(event) => { setStatus(event.target.value); resetPage(); }}>
              <option value="">All</option>
              {Object.entries(FINDING_STATUS_LABELS).map(([value, label]) => <option key={value} value={value}>{label}</option>)}
            </select>
          </label>
          <label className="check-field">
            <span>Confidence</span>
            <select value={confidence} onChange={(event) => { setConfidence(event.target.value); resetPage(); }}>
              <option value="">All</option>
              {["high", "medium", "low"].map((item) => <option key={item} value={item}>{item}</option>)}
            </select>
          </label>
          <label className="check-field">
            <span>Finding type</span>
            <select value={findingType} onChange={(event) => { setFindingType(event.target.value); resetPage(); }}>
              <option value="">All types</option>
              <option value="defect">Implementation defect</option>
              <option value="high_confidence">High confidence, non-design</option>
              <option value="design_question">Design question</option>
              <option value="low_confidence">Low confidence</option>
            </select>
          </label>
          <label className="check-field">
            <span>Repair</span>
            <select value={repair} onChange={(event) => { setRepair(event.target.value); resetPage(); }}>
              <option value="">Any repair state</option>
              <option value="pending">Pending application</option>
              <option value="applied">Applied</option>
              <option value="available">Any repair attempt</option>
              <option value="failed">Attempt failed</option>
              <option value="none">No repair attempt</option>
            </select>
          </label>
          <label className="check-field">
            <span>Date field</span>
            <select value={dateField} onChange={(event) => { setDateField(event.target.value); resetPage(); }}>
              <option value="last_seen">Last observed</option>
              <option value="first_seen">First seen</option>
            </select>
          </label>
          <label className="check-field">
            <span>From</span>
            <input type="date" value={dateFrom} onChange={(event) => { setDateFrom(event.target.value); resetPage(); }} />
          </label>
          <label className="check-field">
            <span>To</span>
            <input type="date" value={dateTo} onChange={(event) => { setDateTo(event.target.value); resetPage(); }} />
          </label>
          <label className="check-field check-field-grow">
            <span>Search</span>
            <input value={q} placeholder="Title, path or check key…" onChange={(event) => { setQ(event.target.value); resetPage(); }} />
          </label>
        </div>
        {!items.length ? (
          <EmptyState title="No findings match" description="Change the filters or widen the date range." />
        ) : (
          <FindingsTable items={items} onOpen={(finding) => setSelected(finding.id)} />
        )}
        <Pagination page={page} limit={limit} total={res.data?.total ?? 0} onPage={setPage} />
        <p className="check-inline-note">
          “High-confidence defect” means Check recorded a non-design finding at high confidence. It is not a
          human adjudication. Check does not store recurring-versus-new history, so that filter is not offered.
        </p>
      </Section>
      {selected ? (
        <FindingModal
          findingId={selected}
          onClose={() => setSelected(null)}
          onViewRepo={(name) => {
            setSelected(null);
            go("repositories", { repo: name });
          }}
          onViewRepair={(id) => {
            setSelected(null);
            go("repairs", { repair: id });
          }}
          onOpenReport={(runId) => {
            setSelected(null);
            setReportRun(runId);
          }}
        />
      ) : null}
      {reportRun ? <ReportModal runId={reportRun} onClose={() => setReportRun(null)} /> : null}
    </>
  );
}

function FindingModal({
  findingId,
  onClose,
  onViewRepo,
  onViewRepair,
  onOpenReport,
}: {
  findingId: string;
  onClose: () => void;
  onViewRepo: (name: string) => void;
  onViewRepair: (id: string) => void;
  onOpenReport: (runId: string) => void;
}) {
  const detail = useApi<CheckFindingDetail>(apiPath(`/api/check/findings/${encodeURIComponent(findingId)}`));
  const data = detail.data;
  return (
    <Modal title={data?.finding.title || findingId} eyebrow="Check finding" wide onClose={onClose}>
      {detail.loading && !data ? <LoadingBlock label="Loading finding" /> : null}
      {detail.error ? <ErrorState message={errorMessage(detail.error)} onRetry={detail.reload} /> : null}
      {data?.available ? (
        <>
          <div className="check-detail-head">
            <div>
              <div className="check-detail-tags">
                <span className={severityClass(data.finding.severity)}>{data.finding.severity}</span>
                <SimpleStatusBadge state={statusState(data.finding.status)} label={findingStatusLabel(data.finding.status)} />
                <Tag>{data.finding.confidence ?? "unknown"} confidence</Tag>
                <Tag>{data.finding.repo}</Tag>
                {data.finding.is_design_question ? <Tag tone="accent">design question</Tag> : null}
              </div>
              <p><code>{data.finding.id}</code> · first seen {fmtTime(data.finding.first_seen)} · last observed {fmtTime(data.finding.last_seen)}</p>
            </div>
            <div className="check-inline-actions">
              <button className="button button-secondary button-small" onClick={() => onViewRepo(data.finding.repo)}>
                Repository
              </button>
              {data.report.endpoint && data.report.run_id ? (
                <button className="button button-secondary button-small" onClick={() => onOpenReport(data.report.run_id as string)}>
                  Run report
                </button>
              ) : null}
              {data.repair ? (
                <button className="button button-ghost button-small" onClick={() => onViewRepair(data.finding.id)}>
                  <Wrench size={14} /> Repair
                </button>
              ) : null}
            </div>
          </div>

          <div className="check-text-block check-modal-section">
            <strong>Description</strong>
            <p>{data.evidence.description || "No description recorded."}</p>
          </div>
          <div className="check-text-block check-modal-section">
            <strong>Expected behaviour</strong>
            <p className="muted">Not a separate field in Check&apos;s finding schema.</p>
          </div>
          <div className="check-text-block check-modal-section">
            <strong>Observed behaviour / reproduction</strong>
            <p>{data.evidence.reproduction || "No reproduction procedure recorded."}</p>
          </div>

          <dl className="key-values check-modal-section">
            <KeyValue label="Source location"><code>{data.evidence.source_path || "—"}</code></KeyValue>
            <KeyValue label="Check key"><code>{data.evidence.check_key || "—"}</code></KeyValue>
            <KeyValue label="Revision"><code>{data.evidence.revision || "—"}</code></KeyValue>
            <KeyValue label="Lens">{data.finding.lens || "—"}</KeyValue>
            <KeyValue label="Occurrence count">Not recorded by Check</KeyValue>
            <KeyValue label="Repair attempts">{fmtNumber(data.finding.attempts)}</KeyValue>
            <KeyValue label="Source currently present">{data.evidence.source_available ? "Yes" : "No / unavailable"}</KeyValue>
            <KeyValue label="Associated execution">{data.run ? <code>{data.run.id}</code> : data.finding.run_id || "—"}</KeyValue>
          </dl>

          {data.repair ? (
            <div className="check-modal-section">
              <h3>Repair</h3>
              <div className="check-detail-tags">
                <RepairBadge state={data.repair.state} />
                {data.repair.candidate_branch ? <Tag>{data.repair.candidate_branch}</Tag> : null}
                {data.repair.repair_revision ? <Tag>{data.repair.repair_revision}</Tag> : null}
              </div>
              <div className="check-text-block" style={{ marginTop: 8 }}>
                <strong>Summary</strong>
                <p>{data.repair.summary || "No repair summary recorded."}</p>
                <strong>Independent verification</strong>
                <p>{data.repair.verification || "No verification note recorded."}</p>
              </div>
            </div>
          ) : null}

          <div className="check-callout check-modal-section">
            {data.history_note}
          </div>
          <p className="check-inline-note">{data.dispositions.note}</p>
          <p className="check-inline-note">{data.qualification.caveat}</p>
        </>
      ) : null}
    </Modal>
  );
}

// ----------------------------------------------------------------------- repairs

function RepairsTab({
  seed,
  go,
}: {
  seed: Record<string, string>;
  go: (tab: Tab, filters?: Record<string, string>) => void;
}) {
  const [state, setState] = useState(seed.state ?? "");
  const [repo, setRepo] = useState(seed.repo ?? "");
  const [q, setQ] = useState(seed.q ?? "");
  const [page, setPage] = useState(0);
  const [selected, setSelected] = useState<string | null>(seed.repair ?? null);
  const [reportRun, setReportRun] = useState<string | null>(null);
  const limit = 25;
  const repositories = useApi<{ items: CheckRepo[] }>(apiPath("/api/check/repositories", { limit: 200, enabled: "true" }));
  const path = useMemo(
    () => apiPath("/api/check/repairs", { state, repo, q, limit, offset: page * limit }),
    [state, repo, q, page],
  );
  const res = useApi<{
    items: CheckRepair[];
    total: number;
    available: boolean;
    detail?: string;
    note?: string;
    application?: { supported: boolean; reason: string };
  }>(path);

  if (res.loading && !res.data) return <LoadingBlock label="Loading repairs" />;
  if (res.error) return <ErrorState message={errorMessage(res.error)} onRetry={res.reload} />;
  if (res.data && res.data.available === false) {
    return <EmptyState title="Repairs unavailable" description={res.data.detail || "Check's ledger could not be read."} />;
  }
  const items = res.data?.items ?? [];

  return (
    <>
      <Section
        title="Repair candidates"
        description="Prepared, independently verified, pending application and actually applied are separate states."
      >
        <div className="check-filters">
          <label className="check-field">
            <span>State</span>
            <select value={state} onChange={(event) => { setState(event.target.value); setPage(0); }}>
              <option value="">All states</option>
              <option value="pending">Pending application</option>
              <option value="applied">Applied</option>
              <option value="verified">Verified (pending or applied)</option>
              <option value="unverified">Prepared, not verified</option>
              <option value="failed">Attempt failed</option>
              <option value="blocked">Blocked</option>
            </select>
          </label>
          <label className="check-field">
            <span>Repository</span>
            <select value={repo} onChange={(event) => { setRepo(event.target.value); setPage(0); }}>
              <option value="">All repositories</option>
              {(repositories.data?.items ?? []).map((item) => <option key={item.name} value={item.name}>{item.name}</option>)}
            </select>
          </label>
          <label className="check-field check-field-grow">
            <span>Search</span>
            <input value={q} placeholder="Finding, summary or verification…" onChange={(event) => { setQ(event.target.value); setPage(0); }} />
          </label>
        </div>
        {!items.length ? (
          <EmptyState
            title="No repair candidates"
            description="No repair attempt matches. Check has no separate rejected/deferred state, so that filter is not offered."
          />
        ) : (
          <RepairsTable items={items} onOpen={(repair) => setSelected(repair.id)} />
        )}
        <Pagination page={page} limit={limit} total={res.data?.total ?? 0} onPage={setPage} />
        <div className="check-callout is-warning" style={{ marginTop: 10 }}>
          <strong>Application is not exposed here.</strong> {res.data?.application?.reason}
        </div>
      </Section>
      {selected ? (
        <RepairModal
          repairId={selected}
          onClose={() => setSelected(null)}
          onViewFinding={(id) => {
            setSelected(null);
            go("findings", { finding: id });
          }}
          onViewRepo={(name) => {
            setSelected(null);
            go("repositories", { repo: name });
          }}
          onOpenReport={(runId) => {
            setSelected(null);
            setReportRun(runId);
          }}
        />
      ) : null}
      {reportRun ? <ReportModal runId={reportRun} onClose={() => setReportRun(null)} /> : null}
    </>
  );
}

function repairToText(data: CheckRepairDetail): string {
  const repair = data.repair;
  const git = data.git;
  const lines = [
    `Check repair — ${repair.repo} — ${repair.id}`,
    `Title: ${repair.title}`,
    `State: ${repairStateLabel(repair.state)}${repair.applied ? " (applied)" : " (not applied)"}`,
    `Severity: ${repair.severity}`,
    `Repository: ${repair.repo}`,
    `Observed: ${fmtTime(repair.last_seen)}`,
    `Baseline revision: ${repair.baseline_revision || "—"}`,
    `Repair revision: ${repair.repair_revision || "—"}`,
    `Candidate branch: ${repair.candidate_branch || "—"}`,
    `Target: ${git.target_branch || "—"} @ ${git.target_head || "—"} (${git.target_dirty ? "dirty" : "clean"})`,
    `Run report: ${data.evidence.report || "—"}`,
    "",
    "Original defect:",
    data.evidence.before.description || "—",
    "",
    "Reproduction:",
    data.evidence.before.reproduction || "—",
    "",
    `Repair summary: ${repair.summary || "—"}`,
    `Verification: ${repair.verification || "—"}`,
    "",
    "Application state:",
    data.application.reason,
    "Revalidation requirements:",
    ...data.application.requirements_if_applied_by_check.map((item) => `- ${item}`),
    "Blockers:",
    ...(git.blockers.length ? git.blockers.map((item) => `- ${item}`) : ["- None recorded."]),
    "",
    "Changed files:",
    ...(git.changed_files.length ? git.changed_files.map((item) => `- ${item}`) : ["- None recorded."]),
    "",
    "Git diff:",
    git.diff || "None recorded.",
    "",
    `Tests and verification evidence: ${data.evidence.test_output_note}`,
  ];
  return lines.join("\n");
}

function RepairModal({
  repairId,
  onClose,
  onViewFinding,
  onViewRepo,
  onOpenReport,
}: {
  repairId: string;
  onClose: () => void;
  onViewFinding: (id: string) => void;
  onViewRepo: (name: string) => void;
  onOpenReport: (runId: string) => void;
}) {
  const detail = useApi<CheckRepairDetail>(apiPath(`/api/check/repairs/${encodeURIComponent(repairId)}`));
  const data = detail.data;
  const toast = useToast();
  const [copied, setCopied] = useState(false);

  async function copyRepair() {
    if (!data) return;
    try {
      await copyText(repairToText(data));
      setCopied(true);
      toast.push("success", "Repair copied", "The full repair detail is on the clipboard.");
    } catch (caught) {
      toast.push("error", "Could not copy repair", errorMessage(caught));
    }
  }

  return (
    <Modal title={data?.repair.title || repairId} eyebrow="Check repair" wide onClose={onClose}>
      {detail.loading && !data ? <LoadingBlock label="Loading repair" /> : null}
      {detail.error ? <ErrorState message={errorMessage(detail.error)} onRetry={detail.reload} /> : null}
      {data?.available ? (
        <>
          <div className="check-detail-head">
            <div>
              <div className="check-detail-tags">
                <RepairBadge state={data.repair.state} />
                <span className={severityClass(data.repair.severity)}>{data.repair.severity}</span>
                <Tag>{data.repair.repo}</Tag>
                {data.repair.candidate_branch ? <Tag>{data.repair.candidate_branch}</Tag> : null}
              </div>
              <p><code>{data.repair.id}</code> · repair observed {fmtTime(data.repair.last_seen)}</p>
            </div>
            <div className="check-inline-actions">
              <button className="button button-secondary button-small" onClick={() => void copyRepair()}>
                <Copy size={14} /> {copied ? "Copied" : "Copy full repair"}
              </button>
              <button className="button button-secondary button-small" onClick={() => onViewFinding(data.repair.id)}>
                View finding
              </button>
              <button className="button button-secondary button-small" onClick={() => onViewRepo(data.repair.repo)}>
                Repository
              </button>
              {data.evidence.report ? (
                <button
                  className="button button-secondary button-small"
                  disabled={!data.evidence.report_available}
                  title={data.evidence.report_available ? "Open the retained run report" : "The repair run has no retained report yet"}
                  onClick={() => data.run && onOpenReport(data.run.id)}
                >
                  Run report
                </button>
              ) : null}
            </div>
          </div>

          <div className="check-callout is-warning check-modal-section">
            {data.warning}
          </div>

          <div className="check-text-block check-modal-section">
            <strong>Original defect</strong>
            <p>{data.evidence.before.description || "No description recorded."}</p>
            <strong>Reproduction</strong>
            <p>{data.evidence.before.reproduction || "No reproduction recorded."}</p>
          </div>

          <dl className="key-values check-modal-section">
            <KeyValue label="Baseline revision"><code>{data.repair.baseline_revision || "—"}</code></KeyValue>
            <KeyValue label="Repair revision"><code>{data.repair.repair_revision || "—"}</code></KeyValue>
            <KeyValue label="Candidate branch"><code>{data.repair.candidate_branch || "—"}</code></KeyValue>
            <KeyValue label="Target branch / HEAD"><code>{data.git.target_branch || "—"} / {data.git.target_head || "—"}</code></KeyValue>
            <KeyValue label="Target working tree">{data.git.target_dirty === null ? "Unknown" : data.git.target_dirty ? "Dirty" : "Clean"}</KeyValue>
            <KeyValue label="Candidate present">{data.git.branch_exists === null ? "Unknown" : data.git.branch_exists ? "Yes" : "No"}</KeyValue>
            <KeyValue label="Verification"><span>{data.repair.verification || "No verification note recorded."}</span></KeyValue>
            <KeyValue label="Repair summary"><span>{data.repair.summary || "No summary recorded."}</span></KeyValue>
          </dl>

          <div className="check-modal-section">
            <h3>Application state</h3>
            <div className="check-detail-tags">
              <RepairBadge state={data.repair.state} />
              <Tag>{data.repair.applied ? "applied" : "not applied"}</Tag>
            </div>
            <p className="check-inline-note">{data.application.reason}</p>
            <ul className="check-list" style={{ marginTop: 6 }}>
              {data.application.requirements_if_applied_by_check.map((item) => <li key={item}>{item}</li>)}
            </ul>
            {data.git.blockers.length ? (
              <div className="check-callout is-danger" style={{ marginTop: 8 }}>
                <strong>Recorded blockers</strong>
                <ul className="check-list" style={{ marginTop: 6 }}>
                  {data.git.blockers.map((item) => <li key={item}>{item}</li>)}
                </ul>
              </div>
            ) : null}
          </div>

          <div className="check-modal-section">
            <h3>Changed files</h3>
            {data.git.changed_files.length ? (
              <ul className="check-list">
                {data.git.changed_files.map((file) => <li key={file}><code>{file}</code></li>)}
              </ul>
            ) : (
              <p className="check-inline-note">
                {data.git.available ? "No changed files read from the candidate commit." : data.git.reason}
              </p>
            )}
          </div>

          <div className="check-modal-section">
            <h3>Git diff</h3>
            {data.git.diff ? (
              <pre className="check-pre is-diff">{data.git.diff}</pre>
            ) : (
              <p className="check-inline-note">{data.git.available ? "No diff content recorded." : data.git.reason}</p>
            )}
          </div>

          <div className="check-modal-section">
            <h3>Regression tests and verification evidence</h3>
            <p className="check-inline-note">{data.evidence.test_output_note}</p>
            <p className="check-inline-note">Report available: {data.evidence.report_available ? "Yes" : "No"}.</p>
          </div>
        </>
      ) : null}
    </Modal>
  );
}

// ------------------------------------------------------------------------ history

function HistoryTab({ seed }: { seed: Record<string, string> }) {
  const [status, setStatus] = useState(seed.status ?? "");
  const [repo, setRepo] = useState(seed.repo ?? "");
  const [dateFrom, setDateFrom] = useState(seed.date_from ?? "");
  const [dateTo, setDateTo] = useState(seed.date_to ?? "");
  const [page, setPage] = useState(0);
  const [reportRun, setReportRun] = useState<string | null>(null);
  const limit = 25;
  const repositories = useApi<{ items: CheckRepo[] }>(apiPath("/api/check/repositories", { limit: 200, enabled: "true" }));
  const analytics = useApi<CheckHistoryAnalytics>(apiPath("/api/check/history/analytics", { days: 30 }));
  const costs = useApi<CheckCostsSummary>(apiPath("/api/check/costs/summary", { days: 30 }));
  const path = useMemo(
    () => apiPath("/api/check/history", { status, repo, date_from: dateFrom, date_to: dateTo, limit, offset: page * limit }),
    [status, repo, dateFrom, dateTo, page],
  );
  const res = useApi<{ items: CheckRun[]; total: number; available: boolean; detail?: string; note?: string }>(path);

  if (res.loading && !res.data) return <LoadingBlock label="Loading history" />;
  if (res.error) return <ErrorState message={errorMessage(res.error)} onRetry={res.reload} />;
  if (res.data && res.data.available === false) {
    return <EmptyState title="History unavailable" description={res.data.detail || "Check's ledger could not be read."} />;
  }
  const items = res.data?.items ?? [];
  const series = analytics.data?.series ?? [];

  return (
    <>
      <Section
        title="Execution history"
        description="Every row is a real Check run. Trigger and per-repository cost are not recorded by Check and are not guessed."
      >
        <div className="check-filters">
          <label className="check-field">
            <span>Status</span>
            <select value={status} onChange={(event) => { setStatus(event.target.value); setPage(0); }}>
              <option value="">All statuses</option>
              <option value="completed">Completed</option>
              <option value="interrupted">Interrupted</option>
              <option value="running">Running</option>
              <option value="failed">Failed</option>
            </select>
          </label>
          <label className="check-field">
            <span>Repository</span>
            <select value={repo} onChange={(event) => { setRepo(event.target.value); setPage(0); }}>
              <option value="">All repositories</option>
              {(repositories.data?.items ?? []).map((item) => <option key={item.name} value={item.name}>{item.name}</option>)}
            </select>
          </label>
          <label className="check-field">
            <span>From</span>
            <input type="date" value={dateFrom} onChange={(event) => { setDateFrom(event.target.value); setPage(0); }} />
          </label>
          <label className="check-field">
            <span>To</span>
            <input type="date" value={dateTo} onChange={(event) => { setDateTo(event.target.value); setPage(0); }} />
          </label>
        </div>
        {!items.length ? (
          <EmptyState title="No executions match" description="No Check runs match these filters." />
        ) : (
          <div className="check-table-wrap">
            <table className="check-table">
              <thead>
                <tr>
                  <th>Run</th>
                  <th>Status</th>
                  <th>Started</th>
                  <th>Duration</th>
                  <th>Window</th>
                  <th>Repos</th>
                  <th>Commits</th>
                  <th>Files</th>
                  <th>Findings</th>
                  <th>Verified</th>
                  <th>Applied</th>
                  <th>Outstanding</th>
                  <th>Tests</th>
                  <th>Calls</th>
                  <th>Cost</th>
                  <th>Report</th>
                </tr>
              </thead>
              <tbody>
                {items.map((run) => (
                  <tr key={run.id}>
                    <td><code>{run.id}</code><span className="check-sub">trigger: not recorded</span></td>
                    <td><RunStatusCell run={run} />{run.partial ? <span className="check-sub">partial coverage</span> : null}</td>
                    <td className="nowrap">{fmtTime(run.started_at)}</td>
                    <td className="nowrap">{fmtDuration(run.duration_s)}</td>
                    <td className="nowrap">{fmtNumber(run.hours)}h</td>
                    <td className="nowrap">{fmtNumber(run.repos_reviewed)} / {fmtNumber(run.repos_discovered)}</td>
                    <td className="nowrap">{fmtNumber(run.commits_reviewed)}</td>
                    <td className="nowrap">{fmtNumber(run.files_reviewed)}</td>
                    <td className="num">{fmtNumber(run.findings)}</td>
                    <td className="num">{fmtNumber((run.pending ?? 0) + (run.fixed_verified ?? 0))}</td>
                    <td className="num">{fmtNumber(run.fixed_verified)}</td>
                    <td className="num">{fmtNumber(run.unresolved)}</td>
                    <td className="nowrap">{fmtNumber(run.tests_passed)}p / {fmtNumber(run.tests_failed)}f</td>
                    <td className="num">{fmtNumber(run.ai_calls)}</td>
                    <td className="nowrap">{fmtCost(run.cost)}</td>
                    <td className="actions">
                      <button
                        className="button button-ghost button-small"
                        disabled={run.report_available === false}
                        title={run.report_reason || "View retained report"}
                        onClick={() => setReportRun(run.id)}
                      >
                        Report
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
        <Pagination page={page} limit={limit} total={res.data?.total ?? 0} onPage={setPage} />
        {res.data?.note ? <p className="check-inline-note">{res.data.note}</p> : null}
        <p className="check-inline-note">
          Per-run repair counts come from Check's run summary. The Repairs tab and Overview use the
          authoritative finding ledger; a repair of a finding first seen in an earlier run can remain
          attributed to that earlier run in Check's history.
        </p>
      </Section>

      <Section
        title="Cost and usage"
        description="Check records AI cost per execution. Repository and model attribution are not recorded and are not estimated."
      >
        {costs.loading && !costs.data ? <LoadingBlock label="Loading cost summary" compact /> : null}
        {costs.error ? <InlineError message={errorMessage(costs.error)} /> : null}
        {costs.data && !costs.data.available ? (
          <p className="check-inline-note">Cost summary unavailable.</p>
        ) : null}
        {costs.data?.available ? (
          <>
            <div className="stat-strip">
              <Stat label="Measured cost · 30 days" value={fmtCostNumber(costs.data.total_measured)} detail={`${costs.data.runs_measured} measured · ${costs.data.runs_unknown} unknown · ${costs.data.runs} runs`} />
              <Stat label="Cost per finding observed" value={fmtCostNumber(costs.data.cost_per_finding_usd)} detail={`${fmtNumber(costs.data.findings_observed)} findings across runs`} />
              <Stat label="Cost per verified repair" value={fmtCostNumber(costs.data.cost_per_verified_repair_usd)} detail={`${fmtNumber(costs.data.verified_repairs_observed)} verified across runs`} />
            </div>
            <p className="check-inline-note">{costs.data.attribution_note}</p>
            <p className="check-inline-note">{costs.data.note}</p>
          </>
        ) : null}
      </Section>

      <Section
        title="History charts"
        description="Actual runs in the last 30 days. Unknown cost is not shown as zero; no historical data is fabricated."
      >
        {analytics.loading && !analytics.data ? <LoadingBlock label="Loading history analytics" compact /> : null}
        {analytics.error ? <InlineError message={errorMessage(analytics.error)} /> : null}
        {analytics.data && !analytics.data.available ? <p className="check-inline-note">{analytics.data.note}</p> : null}
        {series.length ? (
          <>
            {!analytics.data?.sufficient ? (
              <p className="check-inline-note">
                Limited history: fewer than two executions in this period, so trends are not meaningful yet.
              </p>
            ) : null}
            <div className="check-chart-grid">
              <BarChart title="Daily AI cost" subtitle="measured USD" values={series.map((row) => row.cost_measured_usd)} labels={series.map((row) => row.date)} format={fmtCostNumber} tone="is-cost" />
              <BarChart title="New findings" subtitle="reported per run" values={series.map((row) => row.findings)} labels={series.map((row) => row.date)} format={fmtNumber} tone="is-findings" />
              <BarChart title="Verified repairs" subtitle="pending + applied" values={series.map((row) => row.verified_repairs)} labels={series.map((row) => row.date)} format={fmtNumber} tone="is-repairs" />
              <BarChart title="Applied repairs" subtitle="actually applied" values={series.map((row) => row.applied_repairs)} labels={series.map((row) => row.date)} format={fmtNumber} tone="is-repairs" />
              <BarChart title="Outstanding findings" subtitle="latest run value that day" values={series.map((row) => row.outstanding)} labels={series.map((row) => row.date)} format={fmtNumber} tone="is-unresolved" />
              <BarChart title="Review coverage" subtitle="repos reviewed / discovered" values={series.map((row) => row.review_coverage_pct ?? 0)} labels={series.map((row) => row.date)} format={(value) => `${Number(value).toFixed(1)}%`} tone="is-duration" />
              <BarChart title="Execution duration" subtitle="seconds" values={series.map((row) => row.duration_s)} labels={series.map((row) => row.date)} format={fmtDuration} tone="is-duration" />
            </div>
            <p className="check-inline-note">{analytics.data?.note}</p>
          </>
        ) : (
          <EmptyState title="No analytics yet" description="Charts appear when Check has recorded executions." />
        )}
      </Section>

      {reportRun ? <ReportModal runId={reportRun} onClose={() => setReportRun(null)} /> : null}
    </>
  );
}

function BarChart({
  title,
  subtitle,
  values,
  labels,
  format,
  tone,
}: {
  title: string;
  subtitle: string;
  values: number[];
  labels: string[];
  format: (value: number) => string;
  tone: string;
}) {
  const max = Math.max(0, ...values);
  return (
    <div className="check-chart">
      <div className="check-chart-head">
        <strong>{title}</strong>
        <span>{subtitle}</span>
      </div>
      <div className="check-bars" role="img" aria-label={title}>
        {values.map((value, index) => {
          const height = max > 0 ? Math.max(2, Math.round((value / max) * 100)) : 2;
          return (
            <div
              key={`${labels[index]}-${index}`}
              className={`check-bar ${tone}${value === 0 ? " is-zero" : ""}`}
              style={{ height: `${height}%` }}
              title={`${labels[index]}: ${format(value)}`}
            />
          );
        })}
      </div>
      <div className="check-chart-axis">
        <span>{labels[0] ?? "—"}</span>
        <span>{labels[labels.length - 1] ?? "—"}</span>
      </div>
    </div>
  );
}

// ----------------------------------------------------------------------- reports

function ReportModal({ runId, onClose }: { runId: string; onClose: () => void }) {
  const report = useApi<CheckReport>(apiPath(`/api/check/reports/${encodeURIComponent(runId)}`));
  const [file, setFile] = useState<string>("SUMMARY.md");
  const [content, setContent] = useState<string | null>(null);
  const [fileError, setFileError] = useState<string | null>(null);
  const data = report.data;
  const summary = (data?.summary ?? {}) as Record<string, unknown>;
  const summaryFields: Array<[string, string]> = [
    ["Run", String(summary.run_id ?? runId)],
    ["Status", String(summary.status ?? "—")],
    ["Review window", summary.hours !== undefined ? `${summary.hours} hours` : "—"],
    ["Elapsed", fmtDuration(summary.elapsed_s)],
    ["Repositories reviewed", `${fmtNumber(summary.repos_reviewed)} / ${fmtNumber(summary.repos_discovered)}`],
    ["Commits / files", `${fmtNumber(summary.commits_reviewed)} / ${fmtNumber(summary.files_reviewed)}`],
    ["Findings", fmtNumber(summary.findings)],
    ["Verified / pending", `${fmtNumber(summary.fixed_verified)} / ${fmtNumber(summary.pending)}`],
    ["Unresolved", fmtNumber(summary.unresolved)],
    ["Tests passed / failed", `${fmtNumber(summary.tests_passed)} / ${fmtNumber(summary.tests_failed)}`],
    ["AI calls", fmtNumber(summary.ai_calls)],
    ["AI cost", summary.ai_cost_usd === undefined ? "unknown" : String(summary.ai_cost_usd)],
  ];

  useEffect(() => {
    setContent(null);
    setFileError(null);
  }, [runId]);

  useEffect(() => {
    const files = data?.files ?? [];
    if (files.length && !files.includes(file)) setFile(files[0]);
  }, [data?.files, file]);

  useEffect(() => {
    if (!data?.available) return;
    let active = true;
    setContent(null);
    setFileError(null);
    api
      .get<{ content: string; truncated: boolean }>(
        apiPath(`/api/check/reports/${encodeURIComponent(runId)}/file`, { name: file }),
      )
      .then((result) => {
        if (active) setContent(result.content + (result.truncated ? "\n\n[truncated by Mission Control]" : ""));
      })
      .catch((caught) => {
        if (active) setFileError(errorMessage(caught));
      });
    return () => {
      active = false;
    };
  }, [data?.available, file, runId]);

  return (
    <Modal title={`Report ${runId}`} eyebrow="Check execution report" wide onClose={onClose}>
      {report.loading && !data ? <LoadingBlock label="Loading report" /> : null}
      {report.error ? <ErrorState message={errorMessage(report.error)} onRetry={report.reload} /> : null}
      {data && !data.available ? (
        <EmptyState title="Report unavailable" description={data.reason || "No retained report exists for this run."} />
      ) : null}
      {data?.available ? (
        <>
          <div className="check-detail-grid">
            {summaryFields.map(([label, value]) => (
              <div className="check-detail" key={label}>
                <dt>{label}</dt>
                <dd>{value || "—"}</dd>
              </div>
            ))}
          </div>
          {data.incomplete?.length ? (
            <div className="check-callout is-warning check-modal-section">
              <strong>Incomplete coverage</strong>
              <ul className="check-list" style={{ marginTop: 6 }}>
                {data.incomplete.map((item, index) => <li key={index}>{item}</li>)}
              </ul>
            </div>
          ) : null}
          {data.repos && Object.keys(data.repos).length ? (
            <div className="check-modal-section">
              <h3>Repository coverage</h3>
              <div className="check-table-wrap">
                <table className="check-table compact">
                  <thead><tr><th>Repository</th><th>Branch / HEAD</th><th>Commits</th><th>Packages</th><th>Files</th><th>Partial</th></tr></thead>
                  <tbody>
                    {Object.entries(data.repos).map(([name, coverage]) => (
                      <tr key={name}>
                        <td><strong>{name}</strong></td>
                        <td><code>{coverage.branch || "—"} / {coverage.head?.slice(0, 12) || "—"}</code></td>
                        <td>{fmtNumber(coverage.commits)}</td>
                        <td>{fmtNumber(coverage.packages)}</td>
                        <td>{fmtNumber(coverage.files)}</td>
                        <td>{coverage.partial || data.partial_repos?.includes(name) ? "Yes" : "No"}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          ) : null}
          <div className="check-report-layout check-modal-section">
            <div className="check-report-files">
              {data.files.map((name) => (
                <button key={name} className={file === name ? "is-selected" : ""} onClick={() => setFile(name)}>
                  {name}
                </button>
              ))}
            </div>
            <div className="check-report-content">
              {fileError ? <InlineError message={fileError} /> : null}
              {content === null && !fileError ? <LoadingBlock label="Loading report file" compact /> : null}
              {content !== null ? <pre className="check-pre">{content}</pre> : null}
            </div>
          </div>
        </>
      ) : null}
    </Modal>
  );
}

// ---------------------------------------------------------------------- settings

const EDITABLE_FIELDS: Array<{
  path: string;
  label: string;
  kind: "int" | "number";
  get: (config: CheckConfig) => number | undefined;
  group: string;
}> = [
  { path: "window.hours", label: "Review window (hours)", kind: "int", group: "Window", get: (c) => c.window?.hours },
  { path: "window.max_package_chars", label: "Maximum package characters", kind: "int", group: "Window", get: (c) => c.window?.max_package_chars },
  { path: "ai.max_calls", label: "Maximum total AI calls", kind: "int", group: "AI and execution", get: (c) => Number(c.ai?.max_calls) },
  { path: "ai.timeout", label: "AI call timeout (seconds)", kind: "int", group: "AI and execution", get: (c) => Number(c.ai?.timeout) },
  { path: "run.timeout", label: "Run timeout (seconds)", kind: "int", group: "AI and execution", get: (c) => Number(c.run?.timeout) },
  { path: "budgets.max_review_calls", label: "Review budget (calls)", kind: "int", group: "Budgets", get: (c) => Number(c.budgets?.max_review_calls) },
  { path: "budgets.max_repair_calls", label: "Repair budget (calls)", kind: "int", group: "Budgets", get: (c) => Number(c.budgets?.max_repair_calls) },
  { path: "budgets.max_verify_calls", label: "Verification budget (calls)", kind: "int", group: "Budgets", get: (c) => Number(c.budgets?.max_verify_calls) },
  { path: "budgets.max_calls_per_repo", label: "Per-repository call cap", kind: "int", group: "Budgets", get: (c) => Number(c.budgets?.max_calls_per_repo) },
  { path: "budgets.max_spend_usd", label: "Measured spend limit (USD)", kind: "number", group: "Budgets", get: (c) => Number(c.budgets?.max_spend_usd) },
  { path: "repair.max_attempts", label: "Maximum repair attempts", kind: "int", group: "Repair", get: (c) => Number(c.repair?.max_attempts) },
];

function SettingsTab({
  status,
  onRefreshStatus,
  go,
}: {
  status: CheckStatus | null;
  onRefreshStatus: () => void;
  go: (tab: Tab, filters?: Record<string, string>) => void;
}) {
  const toast = useToast();
  const config = useApi<CheckConfig>(apiPath("/api/check/config"));
  const qualification = useApi<CheckQualification>(apiPath("/api/check/qualifications"));
  const repositories = useApi<{ items: CheckRepo[] }>(apiPath("/api/check/repositories", { limit: 200, enabled: "true" }));
  const [values, setValues] = useState<Record<string, string>>({});
  const [original, setOriginal] = useState<Record<string, string>>({});
  const [saving, setSaving] = useState(false);
  const [scheduleBusy, setScheduleBusy] = useState(false);
  const [scheduleError, setScheduleError] = useState<string | null>(null);
  const cfg = config.data;

  useEffect(() => {
    if (!cfg?.available) return;
    const next: Record<string, string> = {};
    for (const field of EDITABLE_FIELDS) {
      const value = field.get(cfg);
      if (value !== undefined && Number.isFinite(value)) next[field.path] = String(value);
    }
    setValues(next);
    setOriginal(next);
  }, [cfg]);

  async function saveSettings() {
    if (!cfg?.available) return;
    const payload: Record<string, number> = {};
    for (const field of EDITABLE_FIELDS) {
      const raw = values[field.path];
      if (raw === undefined || raw === "") continue;
      const parsed = field.kind === "int" ? Number.parseInt(raw, 10) : Number(raw);
      if (!Number.isFinite(parsed)) {
        toast.push("error", "Invalid setting", `${field.label} must be a number.`);
        return;
      }
      if (raw !== original[field.path]) payload[field.path] = parsed;
    }
    if (!Object.keys(payload).length) {
      toast.push("info", "No changes", "The editable execution settings are unchanged.");
      return;
    }
    setSaving(true);
    try {
      await api.post(apiPath("/api/check/config"), { values: payload });
      toast.push("success", "Check settings saved", "Check validated and wrote the configuration atomically; it applies to the next execution.");
      config.reload();
      onRefreshStatus();
    } catch (caught) {
      toast.push("error", "Check rejected the change", errorMessage(caught));
    } finally {
      setSaving(false);
    }
  }

  async function toggleSchedule(enable: boolean) {
    if (!window.confirm(
      enable
        ? "Enable the registered Check daily task? This only changes the existing Windows task."
        : "Pause the registered Check daily task? This only changes the existing Windows task.",
    )) return;
    setScheduleBusy(true);
    setScheduleError(null);
    try {
      await api.post(apiPath(`/api/check/schedule/${enable ? "enable" : "pause"}`), {});
      toast.push("success", enable ? "Check schedule enabled" : "Check schedule paused");
      onRefreshStatus();
    } catch (caught) {
      const message = errorMessage(caught);
      setScheduleError(message);
      toast.push("error", "Schedule change failed", message);
    } finally {
      setScheduleBusy(false);
    }
  }

  if (config.loading && !cfg) return <LoadingBlock label="Loading Check configuration" />;
  if (config.error) return <ErrorState message={errorMessage(config.error)} onRetry={config.reload} />;
  if (cfg && !cfg.available) {
    return <EmptyState title="Configuration unavailable" description={cfg.detail || "Check's configuration could not be read."} />;
  }
  const schedule = status?.schedule;
  const repair = cfg?.repair ?? {};
  const applyTo = Array.isArray(repair.apply_to) ? (repair.apply_to as string[]) : [];

  return (
    <>
      <Section
        title="Operating posture"
        description="Check owns the mode. Mission Control displays it and does not grant repair application authority."
      >
        <div className="check-detail-grid">
          <div className="check-detail"><dt>Current mode</dt><dd><ModeBadge mode={cfg?.mode ?? "unknown"} /></dd></div>
          <div className="check-detail"><dt>Repair preparation</dt><dd>{repair.auto ? "Enabled" : "Disabled"}</dd></div>
          <div className="check-detail"><dt>Authorised application targets</dt><dd>{applyTo.length ? applyTo.join(", ") : "None"}</dd></div>
          <div className="check-detail"><dt>Push</dt><dd>{repair.push ? "Enabled" : "Never automatic"}</dd></div>
        </div>
        <div className="check-callout" style={{ marginTop: 12 }}>
          <strong>Why application controls are read-only here.</strong> Check's CLI has no post-hoc apply
          command, and Mission Control must not merge branches or bypass target/verification gates. Changing
          <code> repair.apply_to</code> remains an explicit out-of-band authorisation.
        </div>
      </Section>

      <Section
        title="Windows schedule"
        description="The existing registered task is reused exactly; Mission Control does not create a second scheduler."
      >
        {schedule ? (
          <div className="check-detail-grid">
            <div className="check-detail"><dt>Task</dt><dd>{schedule.task || "Check daily engineering review"}</dd></div>
            <div className="check-detail"><dt>Registered</dt><dd>{schedule.registered === false ? "No" : schedule.registered === null ? "Unknown" : "Yes"}</dd></div>
            <div className="check-detail"><dt>Enabled</dt><dd>{schedule.enabled ? "Yes" : schedule.state || "Unknown"}</dd></div>
            <div className="check-detail"><dt>Current schedule</dt><dd>{schedule.next_run || schedule.detail || "Unknown"}</dd></div>
            <div className="check-detail"><dt>Last run</dt><dd>{schedule.last_run || "—"}</dd></div>
            <div className="check-detail"><dt>Last result</dt><dd>{schedule.last_result || "—"}{schedule.last_result_ok === false ? " · failed" : schedule.last_result_ok ? " · ok" : ""}</dd></div>
            <div className="check-detail"><dt>Run as</dt><dd>{schedule.run_as || "—"}</dd></div>
            <div className="check-detail"><dt>Task action</dt><dd><code>{schedule.task_to_run || "—"}</code></dd></div>
          </div>
        ) : <p className="check-inline-note">Schedule state is unavailable.</p>}
        <div className="check-form-actions" style={{ marginTop: 12 }}>
          <button className="button button-secondary" disabled={scheduleBusy || !schedule?.registered} onClick={() => void toggleSchedule(true)}>
            Enable daily task
          </button>
          <button className="button button-secondary" disabled={scheduleBusy || !schedule?.registered} onClick={() => void toggleSchedule(false)}>
            Pause daily task
          </button>
          <span className="check-inline-note">This changes only the named Check task; no other Windows task is addressed.</span>
        </div>
        {scheduleError ? <InlineError message={scheduleError} /> : null}
      </Section>

      <Section
        title="Bounded execution settings"
        description="Check validates and writes these atomically. Changes apply to the next execution; no restart is required."
      >
        <div className="check-form-grid">
          {EDITABLE_FIELDS.map((field) => (
            <label className="check-form-field" key={field.path}>
              <span>{field.label} <code>{field.path}</code></span>
              <input
                type="number"
                step={field.kind === "number" ? "0.01" : "1"}
                value={values[field.path] ?? ""}
                onChange={(event) => setValues((current) => ({ ...current, [field.path]: event.target.value }))}
              />
            </label>
          ))}
        </div>
        <div className="check-form-actions">
          <button className="button button-primary" disabled={saving} onClick={() => void saveSettings()}>
            {saving ? "Saving…" : "Save execution settings"}
          </button>
          <button className="button button-ghost" onClick={() => setValues(original)}>Reset changes</button>
          <span className="check-inline-note">{cfg?.editable?.note}</span>
        </div>
      </Section>

      <Section
        title="Read-only configuration"
        description="Discovery scope, AI route, storage and repair authority are deliberately not editable here."
      >
        <dl className="key-values">
          <KeyValue label="Configuration source"><code>{cfg?.source || "—"}</code></KeyValue>
          <KeyValue label="AI backend / model">{String(cfg?.ai?.backend ?? "—")} / {String(cfg?.ai?.model ?? "—")}</KeyValue>
          <KeyValue label="Verify model">{String(cfg?.ai?.verify_model ?? "—")}</KeyValue>
          <KeyValue label="Scan roots">{JSON.stringify(cfg?.scan?.roots ?? [])}</KeyValue>
          <KeyValue label="Included repositories">{JSON.stringify(cfg?.scan?.include ?? [])}</KeyValue>
          <KeyValue label="Excluded / inactive">{JSON.stringify([...(Array.isArray(cfg?.scan?.exclude) ? cfg?.scan?.exclude as string[] : []), ...(Array.isArray(cfg?.scan?.inactive) ? cfg?.scan?.inactive as string[] : [])])}</KeyValue>
          <KeyValue label="Run directory"><code>{String(cfg?.run?.dir ?? "—")}</code></KeyValue>
          <KeyValue label="Store backend / DSN environment">{String(cfg?.store?.backend ?? "—")} / {String(cfg?.store?.dsn_env ?? "—")}</KeyValue>
          <KeyValue label="Push">{repair.push ? "Enabled" : "Disabled"}</KeyValue>
        </dl>
        <p className="check-inline-note">{String(cfg?.store?.note ?? "")}</p>
        <p className="check-inline-note">Connection strings and AI credentials are never returned by this interface.</p>
      </Section>

      <Section
        title="Run now"
        description="Manual dispatch through Check's CLI. The UI never executes review code itself."
      >
        <RunNowPanel
          repositories={repositories.data?.items ?? []}
          configuredMode={status?.configuration?.mode ?? cfg?.mode ?? "repair-pending"}
          applyTo={status?.configuration?.apply_to ?? applyTo}
          disabled={Boolean(status?.active_run) || Boolean(status?.dispatch_pending)}
          onDispatched={onRefreshStatus}
        />
      </Section>

      <QualificationPanel qualification={qualification.data} />

      <Section title="Operational limitations" description="Controls that are not presented as functional.">
        <ul className="check-list">
          <li>Repair application is not exposed; Check has no post-hoc apply CLI and its gates remain authoritative.</li>
          <li>Retry verification and reject/defer candidate actions are not supported by Check&apos;s current interface.</li>
          <li>Cancellation is not offered because Check does not implement safe cancellation.</li>
          <li>Repository priority and per-repository cost are not stored by Check and are shown as unavailable.</li>
          <li>Finding status transitions and new-versus-recurring classification are not stored in Check&apos;s schema.</li>
          <li>Manual execution budget override is not supported; configured budgets apply.</li>
          <li>The daily trigger time and task principal are read-only; pause/enable operate on the existing registered task without changing its action or principal.</li>
          <li>Repository include/exclude, review scope and per-repository auto-apply authority remain Check configuration-file decisions and are displayed read-only.</li>
        </ul>
        <div className="check-inline-actions" style={{ marginTop: 10 }}>
          <button className="button button-ghost button-small" onClick={() => go("history")}>View execution history</button>
          <button className="button button-ghost button-small" onClick={() => go("findings")}>View findings</button>
        </div>
      </Section>
    </>
  );
}

// Avoid an unused import warning while keeping the type visible to readers.
export type { CheckRepairCounts, CheckSchedule, CheckCostsSummary };
