export type CheckStatus = {
  available: boolean;
  detail: string;
  error?: string | null;
  active_run: { held: boolean; pid?: number | null; alive?: boolean | null } | boolean | null;
  latest_run?: Record<string, unknown> | null;
  configuration?: Record<string, unknown>;
  schedule?: Record<string, unknown>;
  attention?: Array<{ kind: string; text: string }>;
};

export type CheckCounts = {
  by_status: Record<string, number>;
  by_severity: Record<string, number>;
};

export type CheckOverview = {
  available: boolean;
  detail?: string;
  error?: string | null;
  latest_run?: Record<string, unknown> | null;
  counts?: CheckCounts;
  repairs?: Record<string, number>;
  cost?: { total_measured: number; runs_measured: number; note: string };
  attention?: Array<{ kind: string; text: string }>;
};

export type CheckRepo = {
  name: string;
  path: string;
  branch: string | null;
  head: string | null;
  mode: string;
  configured: boolean;
  open_findings: number;
  pending_repairs: number;
  last_seen: number | null;
  reachable: boolean;
};

export type CheckFinding = {
  id: string;
  repo: string;
  rev: string;
  severity: string;
  confidence?: string;
  design_question?: number;
  status: string;
  path: string;
  check_key?: string;
  title: string;
  lens?: string;
  first_seen?: number;
  last_seen?: number;
  attempts?: number;
  detail?: string;
  reproduction?: string;
  repair_commit?: string | null;
  repair_note?: string | null;
  verify_note?: string | null;
};

export type CheckRepair = {
  id: string;
  repo: string;
  title: string;
  severity: string;
  state: "verified" | "applied" | "pending" | "failed" | "blocked" | "unverified";
  applied: boolean;
  run_id: string;
  target: string;
  commit: string | null;
  summary: string;
  verification: string;
};

export type CheckRun = {
  id: string;
  started_at: number | null;
  finished_at: number | null;
  status: string;
  hours: number;
  repos_discovered: number;
  repos_reviewed: number;
  findings: number;
  fixed_verified: number;
  pending: number;
  unresolved: number;
  tests_passed: number;
  tests_failed: number;
  ai_calls: number;
  ai_cost_usd: string;
};
