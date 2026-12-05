export type CheckCost = {
  raw: string | null;
  usd: number | null;
  measured: boolean;
  agent_steps: number | null;
};

export type CheckRun = {
  id: string;
  started_at: number | null;
  finished_at: number | null;
  duration_s: number | null;
  status: string;
  hours: number | null;
  repos_discovered: number | null;
  repos_reviewed: number | null;
  findings: number | null;
  fixed_verified: number | null;
  pending: number | null;
  unresolved: number | null;
  tests_passed: number | null;
  tests_failed: number | null;
  tests_notrun: number | null;
  ai_calls: number | null;
  ai_cost_usd: string | null;
  cost?: CheckCost;
  coverage?: CheckCoverage | null;
  commits_reviewed?: number | null;
  files_reviewed?: number | null;
  repos_with_changes?: number | null;
  partial?: boolean;
  partial_repos?: string[];
  report_available?: boolean;
  report_reason?: string | null;
  trigger?: string | null;
};

export type CheckCoverage = {
  branch: string | null;
  head: string | null;
  commits: number | null;
  packages: number | null;
  files: number | null;
  lenses: string[];
  partial: boolean;
  findings: number;
  tests: { passed: number; failed: number; not_run: number } | null;
};

export type CheckCounts = {
  total: number;
  open: number;
  blocked: number;
  pending: number;
  applied: number;
  stale?: number;
  high_confidence_open: number;
  design_questions: number;
  low_confidence_open: number;
  by_status: Record<string, number>;
  by_severity: Record<string, number>;
  available: boolean;
};

export type CheckRepairCounts = {
  verified: number | null;
  applied: number | null;
  pending: number | null;
  unverified: number | null;
  failed: number | null;
  blocked: number | null;
  available: boolean;
};

export type CheckAttentionAction = {
  id: string;
  label: string;
  available: boolean;
  reason: string | null;
  primary?: boolean;
};

export type CheckAttention = {
  severity: string;
  kind: string;
  text: string;
  tab?: string;
  filter?: Record<string, string>;
  finding_id?: string;
  repo?: string;
  title?: string;
  actions?: CheckAttentionAction[];
};

export type CheckSchedule = {
  supported: boolean;
  registered?: boolean | null;
  task?: string;
  task_path?: string;
  enabled?: boolean;
  state?: string | null;
  status?: string | null;
  next_run?: string | null;
  last_run?: string | null;
  last_result?: string | null;
  last_result_ok?: boolean | null;
  logon_mode?: string | null;
  run_as?: string | null;
  task_to_run?: string | null;
  start_in?: string | null;
  detail?: string | null;
  reason?: string;
};

export type CheckConfiguration = {
  hours?: number;
  mode?: string;
  repair_auto?: boolean;
  apply_to?: string[];
  model?: string;
  backend?: string;
  configured_repositories?: number;
  budgets?: Record<string, number>;
  scan_roots?: string[];
  config_path?: string;
};

export type CheckStatus = {
  available: boolean;
  detail: string;
  error?: string | null;
  active_run: { held: boolean; pid?: number | null; alive?: boolean | null; age_s?: number } | null;
  dispatch_pending?: boolean;
  stale_lock?: { path: string; age_s: number | null } | null;
  latest_run?: CheckRun | null;
  progress?: {
    available: boolean;
    checkpoints_done?: number;
    repos_done?: string[];
    note?: string;
  } | null;
  configuration?: CheckConfiguration;
  schedule?: CheckSchedule;
  attention?: CheckAttention[];
};

export type CheckTotals = {
  repositories_discovered: number | null;
  repositories_with_changes: number | null;
  repositories_reviewed: number | null;
  repositories_partial: number;
  commits_reviewed: number | null;
  files_reviewed: number | null;
  findings_discovered: number | null;
  tests_passed: number | null;
  tests_failed: number | null;
  tests_not_run: number | null;
  ai_calls: number | null;
  duration_s: number | null;
  confirmed_defects: number;
  design_questions: number;
  unresolved: number;
  verified_repairs: number | null;
  pending_applications: number | null;
  applied_repairs: number | null;
  blocked_repairs: number | null;
  failed_repairs: number | null;
};

export type CheckOverview = {
  available: boolean;
  detail?: string;
  error?: string | null;
  latest_run?: CheckRun | null;
  latest_finished_run?: CheckRun | null;
  latest_run_is_active?: boolean;
  report?: {
    available: boolean;
    reason?: string | null;
    partial_repos?: string[];
    incomplete?: string[];
    files?: string[];
  };
  counts: CheckCounts;
  repairs: CheckRepairCounts;
  totals: CheckTotals;
  cost: {
    latest: CheckCost | null;
    today: { measured_usd: number; unknown_runs: number };
    total: { measured_usd: number; unknown_runs: number; runs: number };
    note: string;
  };
  recent_findings: CheckFinding[];
  recent_repairs: CheckRepair[];
  attention: CheckAttention[];
  schedule: CheckSchedule;
};

export type CheckRepo = {
  name: string;
  path: string | null;
  branch: string | null;
  head: string | null;
  head_full?: string | null;
  dirty?: boolean | null;
  reachable: boolean;
  enabled: boolean;
  configured: boolean;
  included: boolean;
  mode: string;
  priority: number | null;
  priority_note?: string;
  last_review: number | null;
  last_review_run: string | null;
  last_review_status: string | null;
  last_successful_review: number | null;
  review_status: string;
  coverage: CheckCoverage | null;
  recent_activity?: { last_commit_at: number | null; last_commit_subject: string | null };
  open_findings: number;
  pending_repairs: number;
  applied_repairs: number;
  failed_repairs: number;
  blocked_repairs: number;
  last_seen: number | null;
  latest_execution_cost: number | null;
  latest_execution_cost_note?: string;
  operational_status: string;
};

export type CheckFinding = {
  id: string;
  repo: string;
  rev: string;
  severity: string;
  confidence?: string;
  design_question?: number | boolean;
  status: string;
  path: string;
  check_key?: string;
  title: string;
  lens?: string;
  first_seen?: number | null;
  last_seen?: number | null;
  attempts?: number;
  detail?: string;
  reproduction?: string;
  repair_commit?: string | null;
  repair_note?: string | null;
  verify_note?: string | null;
  run_id?: string;
  repair_state: string;
  repair_verified: boolean;
  repair_applied: boolean;
  is_design_question: boolean;
  is_high_confidence: boolean;
  is_low_confidence: boolean;
  status_history_available: boolean;
  actions?: CheckAttentionAction[];
};

export type CheckWorkflowPhase = {
  id: string;
  label: string;
  state: string;
  detail: string;
  started_at: number | null;
  finished_at: number | null;
};

export type CheckWorkflow = {
  version?: number;
  finding_id: string;
  operation: string;
  state: string;
  current_phase?: string;
  phases: CheckWorkflowPhase[];
  started_at?: number;
  updated_at?: number;
  finished_at?: number;
  model?: string | null;
  status?: string;
  detail?: string;
  error?: string | null;
  result?: Record<string, unknown>;
};

export type CheckSolution = {
  attempted: boolean;
  repair_state: string;
  status: string;
  root_cause: string;
  proposed_solution: string;
  repair_commit: string | null;
  candidate_branch: string | null;
  files_changed: string[];
  diff: string;
  git_available: boolean;
  git_reason: string | null;
  tests: string;
  verification: string;
  cost: { raw: string; usd: number | null; measured: boolean; note: string };
  application: {
    supported: boolean;
    status: string;
    reason?: string;
    authorised_repository: boolean;
    blockers: string[];
    endpoint: string;
    requirements: string[];
  };
  remaining_risks: string;
  next_action: string;
  workflow: CheckWorkflow | null;
};

export type CheckFixPlan = {
  model: string;
  verify_model: string;
  budgets: Record<string, number | boolean>;
  scope: {
    repository: string;
    repository_path: string | null;
    affected_file: string;
    finding_id: string;
    expands_to_repository_wide_repair: boolean;
  };
  phases: string[];
  application_approval_separate: boolean;
  note: string;
};

export type CheckPromptResult = {
  available: boolean;
  kind: string;
  finding_id: string;
  markdown: string;
  json_payload: Record<string, unknown>;
};

export type CheckWorkflowResponse = {
  available: boolean;
  finding_id: string;
  state: string;
  current_phase?: string;
  reason?: string;
  workflow?: CheckWorkflow;
  log?: { available: boolean; path?: string; tail?: string; reason?: string; truncated?: boolean };
};

export type CheckRepair = CheckFinding & {
  state: string;
  verified: boolean;
  applied: boolean;
  candidate_branch: string | null;
  baseline_revision: string | null;
  repair_revision: string | null;
  summary: string;
  verification: string;
};

export type CheckRepoDetail = {
  available: boolean;
  repository: CheckRepo;
  recent_commits: Array<{
    sha: string;
    timestamp: number | null;
    author: string;
    subject: string;
  }>;
  findings: CheckFinding[];
  repairs: CheckRepair[];
  outstanding: CheckFinding[];
  execution_history: Array<{ run: CheckRun; coverage: CheckCoverage | null; partial: boolean }>;
  reports: Array<{ run_id: string; report: string }>;
  configuration: Record<string, unknown>;
  actions: { can_run: boolean; blockers: string[]; run_endpoint: string; run_repos: string[] };
  limitations: string[];
};

export type CheckFindingDetail = {
  available: boolean;
  finding: CheckFinding;
  run: CheckRun | null;
  repository: {
    name: string;
    path: string | null;
    branch?: string | null;
    current_revision?: string | null;
    current_revision_short?: string | null;
    dirty?: boolean | null;
    report: string;
  };
  repair: CheckRepair | null;
  evidence: {
    description: string | null;
    reproduction: string | null;
    source_path: string | null;
    source_available: boolean;
    check_key: string | null;
    revision: string | null;
    current_revision?: string | null;
    report_coverage: CheckCoverage | null;
    expected_behaviour?: string;
    affected_functions?: Array<Record<string, unknown>>;
    line_reference?: string;
  };
  report: { run_id: string | null; endpoint: string | null };
  history: unknown[];
  history_note: string;
  dispositions: { supported: boolean; note: string };
  actions?: CheckAttentionAction[];
  fix_plan?: CheckFixPlan;
  solution?: CheckSolution;
  workflow?: CheckWorkflow | null;
  workflow_endpoint?: string;
  log?: { available: boolean; path?: string; tail?: string; reason?: string; truncated?: boolean };
  qualification: CheckQualification;
};

export type CheckRepairDetail = {
  available: boolean;
  repair: CheckRepair;
  finding: CheckFinding;
  run: CheckRun | null;
  repository: { name: string; path: string | null; report: string };
  evidence: {
    before: { revision: string | null; description: string | null; reproduction: string | null };
    after: { summary: string | null; verification: string | null; commit: string | null };
    report: string | null;
    report_available: boolean;
    test_output: string | null;
    test_output_note: string;
  };
  git: {
    available: boolean;
    reason: string | null;
    branch_exists: boolean | null;
    candidate_branch?: string | null;
    changed_files: string[];
    diff: string;
    target_head: string | null;
    target_branch: string | null;
    target_dirty: boolean | null;
    blockers: string[];
  };
  application: {
    supported: boolean;
    reason: string;
    status?: string;
    blockers?: string[];
    endpoint?: string;
    requirements_if_applied_by_check: string[];
  };
  actions?: CheckAttentionAction[];
  solution?: CheckSolution;
  workflow?: CheckWorkflow | null;
  warning: string;
};

export type CheckHistoryAnalytics = {
  available: boolean;
  days: number;
  series: Array<{
    date: string;
    runs: number;
    cost_measured_usd: number;
    cost_unknown_runs: number;
    findings: number;
    verified_repairs: number;
    applied_repairs: number;
    outstanding: number;
    repos_discovered: number;
    repos_reviewed: number;
    duration_s: number;
    review_coverage_pct: number | null;
  }>;
  sufficient: boolean;
  note: string;
};

export type CheckReport = {
  available: boolean;
  run_id: string;
  summary: Record<string, unknown>;
  repos?: Record<string, CheckCoverage>;
  partial_repos?: string[];
  incomplete?: string[];
  files: string[];
  reason?: string | null;
};

export type CheckConfig = {
  available: boolean;
  source?: string;
  mode?: string;
  window?: { hours?: number; max_package_chars?: number };
  ai?: Record<string, unknown>;
  budgets?: Record<string, number | boolean>;
  repair?: Record<string, unknown>;
  scan?: Record<string, unknown>;
  run?: Record<string, unknown>;
  store?: Record<string, unknown>;
  editable?: { supported: boolean; fields: string[]; note: string };
  applies?: string;
  restart_required?: boolean;
  detail?: string;
};

export type CheckQualification = {
  available: boolean;
  precision: { value: number; scope: string; note: string };
  recall_corpus: { value: number; scope: string; note: string };
  recall_heldout: { value: number; scope: string; note: string };
  known_weakness?: string;
  known_limitation?: string;
  caveat: string;
};

export type CheckCostsSummary = {
  available: boolean;
  days: number;
  total_measured: number;
  runs_measured: number;
  runs_unknown: number;
  runs: number;
  by_day: Array<{ date: string; measured_usd: number; unknown_runs: number; runs: number }>;
  findings_observed: number;
  verified_repairs_observed: number;
  cost_per_finding_usd: number | null;
  cost_per_verified_repair_usd: number | null;
  by_repository: null;
  by_model: null;
  attribution_note: string;
  note: string;
};
