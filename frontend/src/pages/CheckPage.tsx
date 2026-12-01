import { useMemo, useState } from "react";
import { api, apiPath, errorMessage } from "../api/client";
import { useApi } from "../api/useApi";
import {
  EmptyState,
  ErrorState,
  InlineError,
  LoadingBlock,
  PageHeader,
  Section,
  SimpleStatusBadge,
  Stat,
  Tag,
} from "../components/ui";
import type {
  CheckFinding,
  CheckOverview,
  CheckRepair,
  CheckRepo,
  CheckRun,
  CheckStatus,
} from "../types/check";

type Tab = "overview" | "repositories" | "findings" | "repairs" | "history" | "settings";

const TABS: Array<{ id: Tab; label: string }> = [
  { id: "overview", label: "Overview" },
  { id: "repositories", label: "Repositories" },
  { id: "findings", label: "Findings" },
  { id: "repairs", label: "Repairs" },
  { id: "history", label: "History" },
  { id: "settings", label: "Settings" },
];

function fmtTime(ts: unknown): string {
  if (typeof ts !== "number" || !ts) return "—";
  try {
    return new Date(ts * 1000).toLocaleString();
  } catch {
    return "—";
  }
}

function fmtCost(value: unknown): string {
  if (typeof value === "number") return `$${value.toFixed(4)}`;
  if (typeof value === "string") {
    const m = value.match(/^[\d.]+/);
    if (m) return `$${parseFloat(m[0]).toFixed(4)}`;
    return value;
  }
  return "unknown";
}

const rowStyle: React.CSSProperties = { display: "flex", gap: "0.5rem", flexWrap: "wrap", alignItems: "center", margin: "0.5rem 0" };
const hintStyle: React.CSSProperties = { opacity: 0.75, fontSize: "0.85em" };

export function CheckPage() {
  const [tab, setTab] = useState<Tab>("overview");
  const status = useApi<CheckStatus>(apiPath("/api/check/status"), { pollMs: 60000 });
  return (
    <div className="page">
      <PageHeader
        title="Check"
        description="Daily engineering review: what changed, what was fixed, what remains."
      />
      <div role="tablist" aria-label="Check sections" style={rowStyle}>
        {TABS.map((t) => (
          <button
            key={t.id}
            role="tab"
            aria-selected={tab === t.id}
            className="link-button"
            style={tab === t.id ? { fontWeight: 700, textDecoration: "underline" } : undefined}
            onClick={() => setTab(t.id)}
          >
            {t.label}
          </button>
        ))}
      </div>
      {tab === "overview" && <OverviewTab status={status.data} reload={status.reload} />}
      {tab === "repositories" && <RepositoriesTab />}
      {tab === "findings" && <FindingsTab />}
      {tab === "repairs" && <RepairsTab />}
      {tab === "history" && <HistoryTab />}
      {tab === "settings" && <SettingsTab status={status.data} />}
      {status.error && tab === "overview" && (
        <ErrorState message={errorMessage(status.error)} onRetry={status.reload} />
      )}
    </div>
  );
}

function OverviewTab({ status, reload }: { status: CheckStatus | null; reload: () => void }) {
  const overview = useApi<CheckOverview>(apiPath("/api/check/overview"));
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
        />
      </Section>
    );
  }
  const latest = (data.latest_run ?? {}) as Record<string, unknown>;
  const counts = data.counts ?? { by_status: {}, by_severity: {} };
  const repairs = (data.repairs ?? {}) as Record<string, number>;
  return (
    <>
      <Section title="Latest execution">
        <div className="stat-grid">
          <Stat label="Status" value={String(latest.status ?? "—")} />
          <Stat label="Repositories reviewed" value={String(latest.repos_reviewed ?? "—")} />
          <Stat label="Findings" value={String(latest.findings ?? "—")} />
          <Stat
            label="Cost"
            value={fmtCost(latest.ai_cost_usd)}
            detail={`${String(latest.ai_calls ?? "?")} AI calls`}
          />
          <Stat label="Finished" value={fmtTime(latest.finished_at)} />
          <Stat label="Active run" value={status?.active_run ? "yes" : "no"} />
        </div>
      </Section>
      <Section title="Findings ledger">
        <div className="stat-grid">
          <Stat label="Unresolved" value={String((counts.by_status["OPEN"] as number) ?? 0)} />
          <Stat label="Verified, pending" value={String(repairs.pending ?? 0)} />
          <Stat label="Applied" value={String(repairs.applied ?? 0)} />
          <Stat label="Blocked" value={String(repairs.blocked ?? 0)} />
        </div>
      </Section>
      {(data.attention ?? []).length > 0 && (
        <Section title="Needs attention">
          <ul>
            {(data.attention ?? []).map((a, i) => (
              <li key={i}>
                <Tag>{a.kind}</Tag> {a.text}
              </li>
            ))}
          </ul>
        </Section>
      )}
      <Section title="Recent findings">
        <FindingsTable compact limit={5} />
      </Section>
      <p style={hintStyle}>
        <button className="link-button" onClick={reload}>Refresh status</button>
      </p>
    </>
  );
}

function useRunAction() {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [done, setDone] = useState<string | null>(null);
  async function act(path: string, body?: unknown) {
    setBusy(true);
    setError(null);
    setDone(null);
    try {
      await api.post(path, body);
      setDone("Request accepted. Watch status for the new run.");
    } catch (e) {
      setError(errorMessage(e));
    } finally {
      setBusy(false);
    }
  }
  return { busy, error, done, act };
}

function RunControls({ onDone }: { onDone: () => void }) {
  const run = useRunAction();
  const [repos, setRepos] = useState("");
  async function start(reviewOnly: boolean) {
    const list = repos.split(",").map((s) => s.trim()).filter(Boolean);
    await run.act(apiPath("/api/check/runs"), { repos: list, review_only: reviewOnly });
    onDone();
  }
  return (
    <div>
      <div style={rowStyle}>
        <input
          aria-label="Repositories (comma-separated, blank for all configured)"
          placeholder="Repositories (blank = all configured)"
          value={repos}
          onChange={(e) => setRepos(e.target.value)}
        />
        <button disabled={run.busy} onClick={() => void start(true)}>
          Run review-only
        </button>
        <button disabled={run.busy} onClick={() => void start(false)}>
          Run with repair
        </button>
      </div>
      {run.error && <InlineError message={run.error} />}
      {run.done && <p style={hintStyle}>{run.done}</p>}
      <p style={hintStyle}>
        Repairs land as verified candidates on isolated branches. Nothing is applied automatically.
      </p>
    </div>
  );
}

function FindingsTable({ compact = false, limit = 50 }: { compact?: boolean; limit?: number }) {
  const [severity, setSeverity] = useState("");
  const [status, setStatus] = useState("");
  const [q, setQ] = useState("");
  const path = useMemo(
    () =>
      apiPath("/api/check/findings", {
        ...(severity ? { severity } : {}),
        ...(status ? { status } : {}),
        ...(q ? { q } : {}),
        limit,
      }),
    [severity, status, q, limit],
  );
  const res = useApi<{ items: CheckFinding[]; total: number }>(path);
  if (res.loading && !res.data) return <LoadingBlock label="Loading findings" />;
  if (res.error) return <ErrorState message={errorMessage(res.error)} onRetry={res.reload} />;
  const items = res.data?.items ?? [];
  if (!items.length) return <EmptyState title="No findings" description="Nothing matches these filters." />;
  return (
    <div>
      {!compact && (
        <div style={rowStyle}>
          <select aria-label="Severity" value={severity} onChange={(e) => setSeverity(e.target.value)}>
            <option value="">All severities</option>
            {["CRITICAL", "HIGH", "MEDIUM", "LOW"].map((s) => (
              <option key={s} value={s}>{s}</option>
            ))}
          </select>
          <select aria-label="Status" value={status} onChange={(e) => setStatus(e.target.value)}>
            <option value="">All statuses</option>
            {["OPEN", "PENDING_APPLICATION", "FIXED_VERIFIED", "FIXED_UNVERIFIED", "BLOCKED"].map((s) => (
              <option key={s} value={s}>{s}</option>
            ))}
          </select>
          <input aria-label="Search" placeholder="Search path or title" value={q} onChange={(e) => setQ(e.target.value)} />
        </div>
      )}
      <table>
        <thead>
          <tr>
            <th>ID</th>
            <th>Repository</th>
            <th>Title</th>
            <th>Severity</th>
            <th>Status</th>
          </tr>
        </thead>
        <tbody>
          {items.map((f) => (
            <tr key={f.id}>
              <td><code>{f.id}</code></td>
              <td>{f.repo}</td>
              <td>{f.title}</td>
              <td><SimpleStatusBadge state={f.severity} label={f.severity} /></td>
              <td>{f.status}</td>
            </tr>
          ))}
        </tbody>
      </table>
      {!compact && <p style={hintStyle}>Showing {items.length} of {res.data?.total ?? 0}.</p>}
    </div>
  );
}

function RepositoriesTab() {
  const [mode, setMode] = useState("");
  const path = useMemo(() => apiPath("/api/check/repositories", { ...(mode ? { mode } : {}), limit: 200 }), [mode]);
  const res = useApi<{ items: CheckRepo[]; total: number }>(path);
  if (res.loading && !res.data) return <LoadingBlock label="Loading repositories" />;
  if (res.error) return <ErrorState message={errorMessage(res.error)} onRetry={res.reload} />;
  const items = res.data?.items ?? [];
  if (!items.length) return <EmptyState title="No repositories" description="Check has no configured repositories." />;
  return (
    <div>
      <div style={rowStyle}>
        <select aria-label="Mode" value={mode} onChange={(e) => setMode(e.target.value)}>
          <option value="">All modes</option>
          <option value="repair-pending">Repair-pending</option>
          <option value="review-only">Review-only</option>
        </select>
      </div>
      <table>
        <thead>
          <tr>
            <th>Repository</th>
            <th>Branch</th>
            <th>Open</th>
            <th>Pending</th>
            <th>Last seen</th>
          </tr>
        </thead>
        <tbody>
          {items.map((r) => (
            <tr key={r.name}>
              <td>
                <strong>{r.name}</strong>
                <div className="muted">{r.path}</div>
              </td>
              <td><code>{r.branch ?? "—"}</code></td>
              <td>{r.open_findings}</td>
              <td>{r.pending_repairs}</td>
              <td>{fmtTime(r.last_seen)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function FindingsTab() {
  return (
    <Section title="Findings">
      <FindingsTable />
    </Section>
  );
}

function RepairsTab() {
  const [state, setState] = useState("");
  const path = useMemo(
    () => apiPath("/api/check/repairs", { ...(state ? { state } : {}), limit: 100 }),
    [state],
  );
  const res = useApi<{ items: CheckRepair[]; total: number }>(path);
  if (res.loading && !res.data) return <LoadingBlock label="Loading repairs" />;
  if (res.error) return <ErrorState message={errorMessage(res.error)} onRetry={res.reload} />;
  const items = res.data?.items ?? [];
  return (
    <div>
      <div style={rowStyle}>
        <select aria-label="State" value={state} onChange={(e) => setState(e.target.value)}>
          <option value="">All states</option>
          {["verified", "applied", "pending", "failed", "blocked"].map((s) => (
            <option key={s} value={s}>{s}</option>
          ))}
        </select>
      </div>
      {!items.length ? (
        <EmptyState title="No repairs" description="No verified repair candidates yet. Repairs appear here after independent verification." />
      ) : (
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Repository</th>
              <th>Title</th>
              <th>State</th>
              <th>Verification</th>
            </tr>
          </thead>
          <tbody>
            {items.map((r) => (
              <tr key={r.id}>
                <td><code>{r.id}</code></td>
                <td>{r.repo}</td>
                <td>{r.title}</td>
                <td><SimpleStatusBadge state={r.state} label={r.state} /></td>
                <td>{(r.verification || "").slice(0, 160)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
      <p style={hintStyle}>
        Applying a verified repair is not offered here — that requires explicit author authorization outside Mission Control.
      </p>
    </div>
  );
}

function HistoryTab() {
  const [status, setStatus] = useState("");
  const path = useMemo(
    () => apiPath("/api/check/history", { ...(status ? { status } : {}), limit: 50 }),
    [status],
  );
  const res = useApi<{ items: CheckRun[]; total: number }>(path);
  if (res.loading && !res.data) return <LoadingBlock label="Loading history" />;
  if (res.error) return <ErrorState message={errorMessage(res.error)} onRetry={res.reload} />;
  const items = res.data?.items ?? [];
  if (!items.length) return <EmptyState title="No runs" description="No Check executions recorded yet." />;
  return (
    <div>
      <div style={rowStyle}>
        <select aria-label="Status" value={status} onChange={(e) => setStatus(e.target.value)}>
          <option value="">All statuses</option>
          {["completed", "interrupted", "running", "failed"].map((s) => (
            <option key={s} value={s}>{s}</option>
          ))}
        </select>
      </div>
      <table>
        <thead>
          <tr>
            <th>Run</th>
            <th>Status</th>
            <th>Reviewed</th>
            <th>Findings</th>
            <th>Cost</th>
            <th>Started</th>
          </tr>
        </thead>
        <tbody>
          {items.map((r) => (
            <tr key={r.id}>
              <td><code>{r.id}</code></td>
              <td>{r.status}</td>
              <td>{r.repos_reviewed}</td>
              <td>{r.findings}</td>
              <td>{fmtCost(r.ai_cost_usd)}</td>
              <td>{fmtTime(r.started_at)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function SettingsTab({ status }: { status: CheckStatus | null }) {
  const res = useApi<Record<string, unknown>>(apiPath("/api/check/config"));
  if (res.loading && !res.data) return <LoadingBlock label="Loading Check configuration" />;
  if (res.error) return <ErrorState message={errorMessage(res.error)} onRetry={res.reload} />;
  const cfg = (res.data ?? {}) as Record<string, unknown>;
  const schedule = (status?.schedule ?? {}) as Record<string, unknown>;
  return (
    <>
      <Section title="Operating mode">
        <p>
          Current mode: <strong>{String((cfg.mode as string) ?? "unknown")}</strong>. Change modes by editing{" "}
          <code>ops/daily.toml</code> — Mission Control does not rewrite Check&apos;s configuration.
        </p>
      </Section>
      <Section title="Schedule">
        <p>
          Task: <code>Check daily engineering review</code> —{" "}
          {String(schedule.registered ? "registered" : schedule.detail ?? "unknown")}. Next run:{" "}
          {String(schedule.next_run ?? "—")}.
        </p>
        <ScheduleControls onDone={() => window.location.reload()} />
      </Section>
      <Section title="Budgets and model">
        <pre>{JSON.stringify({ budgets: cfg.budgets, model: cfg.model, hours: cfg.window_hours }, null, 2)}</pre>
      </Section>
      <Section title="Run a check now">
        <RunControls onDone={() => window.location.reload()} />
      </Section>
    </>
  );
}

function ScheduleControls({ onDone }: { onDone: () => void }) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  async function toggle(enable: boolean) {
    setBusy(true);
    setError(null);
    try {
      await api.post(`/api/check/schedule/${enable ? "enable" : "pause"}`, {});
      onDone();
    } catch (e) {
      setError(errorMessage(e));
    } finally {
      setBusy(false);
    }
  }
  return (
    <div style={rowStyle}>
      <button disabled={busy} onClick={() => void toggle(true)}>Enable daily task</button>
      <button disabled={busy} onClick={() => void toggle(false)}>Pause daily task</button>
      {error && <InlineError message={error} />}
    </div>
  );
}
