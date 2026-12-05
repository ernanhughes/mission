export type CacDimension = {
  status: string;
  declared_status: string;
  stale: boolean;
  summary: string;
  source: string;
  observed_at: string | null;
  revision: string | null;
  expires_at: string | null;
  qualification: string;
  evidence: Array<Record<string, unknown>>;
};

export type CacCapability = {
  id: string;
  qualified_id: string;
  name: string;
  description: string;
  side_effects: string;
  read_only: boolean;
  requires_approval: boolean;
  risk: string;
  maturity: string;
  operational_status: string;
  accessibility: string[];
  evidence: Array<Record<string, unknown>>;
  limitations: Record<string, unknown>;
};

export type CacSummaryItem = {
  app_id: string;
  name: string;
  kind: string;
  category: string;
  purpose: string;
  manifest_path: string;
  repo_path: string;
  declared_participation: number | null;
  participation_basis: string | null;
  independent_qualification: number | null;
  qualification_basis: string | null;
  readiness: string;
  any_stale: boolean;
  dimensions: Record<string, string>;
  capability_count: number;
  has_error: boolean;
  error: string | null;
};

export type CacInventory = {
  available: boolean;
  inventoried: number;
  applications_registered: number;
};

export type CacCatalogue = {
  available: boolean;
  items: CacSummaryItem[];
  total: number;
  duplicate_app_ids: string[];
  inventory: CacInventory;
  note: string;
};

export type CacSummary = {
  available: boolean;
  inventoried: number;
  cac_participants: number;
  coverage_pct: number | null;
  applications_registered: number;
  manifest_roots: string[];
  note: string;
};

export type CacDetail = {
  available: boolean;
  app_id: string;
  summary: CacSummaryItem;
  views: {
    overview: { application: Record<string, unknown>; purpose: string | null; category: string | null; kind: string | null };
    capabilities: CacCapability[];
    health: { readiness: string; dimensions: Record<string, CacDimension>; stale: boolean; problems: Array<Record<string, unknown>> };
    activity: Record<string, unknown>;
    quality: Record<string, unknown>;
    problems: Array<Record<string, unknown>>;
    dependencies: Array<Record<string, unknown>>;
    evidence: { declared: Array<Record<string, unknown>>; qualification: Record<string, unknown>; source: Record<string, unknown> };
    cultivation: Record<string, unknown>;
  };
  representations: Record<string, unknown>;
  source_observation?: {
    available: boolean;
    is_git: boolean;
    revision: string | null;
    branch: string | null;
    dirty: boolean | null;
    dirty_files: string[];
    observed_at: string;
    error: string | null;
    manifest_revision?: string | null;
    revision_matches_manifest?: boolean;
    stale_manifest_evidence?: boolean;
  } | null;
  unsupported_views: string[];
  note: string;
};

export type CacCapabilityRow = CacCapability & { app_id: string; app_name: string };

export type CacObservationResult = {
  status: string;
  http_status: number | null;
  latency_ms: number | null;
  observed_at: string | null;
  payload: unknown;
  reason: string | null;
  surface?: string;
  source?: string;
  declared_in_catalogue?: boolean;
};

export type CacObservations = {
  available: boolean;
  observed_at: string;
  observed: Record<string, CacObservationResult>;
  declared: Record<string, { readiness: string; any_stale: boolean; source: string; manifest_path: string }>;
  note: string;
};

export type CacDependencies = {
  available: boolean;
  nodes: Array<{ app_id: string; name: string; category: string }>;
  edges: Array<{
    from: string;
    to: string;
    kind: string;
    required: boolean;
    status: string;
    provenance: string;
    verified: boolean;
    notes: string | null;
  }>;
  declared: number;
  verified: number;
  cycles: string[][];
  missing_required: Array<Record<string, unknown>>;
  note: string;
};
