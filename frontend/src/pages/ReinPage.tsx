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
};

type Profile = {
  repo: string;
  head: string;
  verdict: string;
  detail: string;
  depth: string;
};

type Attention = { id: string; state: string; note: string };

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
        <p>
          Lanes: historical deterministic active; read-only scheduling active;
          protected execution disabled; hosted investigation blocked; v3
          promotion blocked. See REIN activation matrix.
        </p>
      </Block>
    </div>
  );
}

export default ReinPage;
