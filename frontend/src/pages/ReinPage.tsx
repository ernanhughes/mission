import type { ReactNode } from "react";
import { apiPath } from "../api/client";
import { useApi } from "../api/useApi";
import {
  EmptyState,
  ErrorState,
  LoadingBlock,
  PageHeader,
  Section,
  Stat,
} from "../components/ui";

type Envelope<T> = {
  available: boolean;
  reason: string;
  error?: string | null;
  digest?: string;
  observed_at?: string;
  counts?: Record<string, number>;
  items?: T[];
  total?: number;
  lanes?: Record<string, string>;
  workflows?: Workflow[];
};

const LANE_LABELS: Record<string, string> = {
  historical_deterministic: "Historical deterministic",
  read_only_scheduling: "Read-only scheduling",
  protected_execution: "Protected execution",
  hosted_investigation: "Hosted investigation",
  v3_promotion: "v3 promotion",
};

function laneText(lanes: Record<string, string> | undefined, key: string): string {
  const value = lanes?.[key];
  if (!value) return "unknown";
  return value;
}

type Profile = {
  repo: string;
  head: string;
  verdict: string;
  detail: string;
  depth: string;
};

type Attention = { id: string; state: string; note: string };

type WorkflowStep = { system: string; state: string; evidence: string };
type Workflow = {
  id: string;
  name: string;
  status: string;
  steps: WorkflowStep[];
  blocker?: string;
};

function Block({ title, children }: { title: string; children: ReactNode }) {
  return (
    <Section title={title}>
      <>{children}</>
    </Section>
  );
}

export function ReinPage() {
  const status = useApi<Envelope<never>>("/api/rein/status");
  const portfolio = useApi<Envelope<Profile>>("/api/rein/portfolio");
  const investigations = useApi<Envelope<Profile>>("/api/rein/investigations");
  const operations = useApi<Envelope<Attention>>("/api/rein/operations");

  return (
    <div>
      <PageHeader
        title="REIN — Integrity Operations"
        description="Read-only portfolio integrity. Unassessed repositories are not verified."
      />
      {status.loading && <LoadingBlock />}
      {status.error && <ErrorState message={status.error.message} />}
      {status.data && !status.data.available && (
        <ErrorState message={status.data.reason} />
      )}
      {status.data?.available && (
        <Block title="Overview">
          <div style={{ display: "flex", gap: 16, flexWrap: "wrap" }}>
            {Object.entries(status.data.counts ?? {}).map(([k, v]) => (
              <Stat key={k} label={k.replace(/_/g, " ")} value={String(v)} />
            ))}
          </div>
          <p style={{ opacity: 0.7 }}>
            Snapshot {status.data.digest} observed {status.data.observed_at}.
          </p>
        </Block>
      )}
      <Block title="Attention queue">
        {operations.loading && <LoadingBlock />}
        {operations.error && <ErrorState message={operations.error.message} />}
        {operations.data && !operations.data.available && (
          <ErrorState message={operations.data.reason} />
        )}
        {operations.data?.available &&
          (operations.data.items ?? []).map((a) => (
            <p key={a.id}>
              <strong>{a.id}</strong> [{a.state}] — {a.note}
            </p>
          ))}
      </Block>
      <Block title="Workflow executions">
        {operations.data?.available &&
          (operations.data.workflows ?? []).map((w) => (
            <div key={w.id}>
              <p>
                <strong>{w.id} — {w.name}</strong> [{w.status}]
              </p>
              {w.steps.map((s) => (
                <p key={s.system}>
                  &nbsp;&nbsp;{s.system} — {s.state}: {s.evidence}
                </p>
              ))}
              {w.blocker && <p><em>Blocker: {w.blocker}</em></p>}
            </div>
          ))}
        {operations.data?.available && (operations.data.workflows ?? []).length === 0 && (
          <p>No workflow executions recorded.</p>
        )}
      </Block>
      <Block title="Investigations (verified findings)">
        {investigations.loading && <LoadingBlock />}
        {investigations.error && (
          <ErrorState message={investigations.error.message} />
        )}
        {investigations.data?.available &&
          (investigations.data.items ?? []).map((p) => (
            <p key={p.repo}>
              <strong>{p.repo}@{p.head}</strong> [{p.verdict}] — {p.detail}
            </p>
          ))}
      </Block>
      <Block title="Portfolio (43 repositories)">
        {portfolio.loading && <LoadingBlock />}
        {portfolio.error && <ErrorState message={portfolio.error.message} />}
        {portfolio.data?.available && (portfolio.data.items ?? []).length === 0 && (
          <EmptyState title="No profiles" description="No repository profiles in this snapshot." />
        )}
        {portfolio.data?.available &&
          (portfolio.data.items ?? []).map((p) => (
            <p key={p.repo}>
              <strong>{p.repo}@{p.head}</strong> [{p.verdict}] — {p.detail}
            </p>
          ))}
      </Block>
      <Block title="Operations">
        {operations.data && !operations.data.available && (
          <ErrorState message={`Operational lane state unavailable: ${operations.data.reason}`} />
        )}
        {operations.data?.available && (
          <>
            {Object.entries(LANE_LABELS).map(([key, label]) => (
              <p key={key}>
                <strong>{label}</strong> — {laneText(operations.data?.lanes, key)}
              </p>
            ))}
            {(operations.data?.lanes && Object.keys(operations.data.lanes).length > 0) ? null : (
              <p><strong>Lane state</strong> — unknown (API returned no lane data)</p>
            )}
            <p style={{ opacity: 0.7 }}>See the REIN activation matrix.</p>
          </>
        )}
      </Block>
    </div>
  );
}

export default ReinPage;
