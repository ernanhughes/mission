import { titleCase, truncate } from "../../lib/format";

export type ReinEnvelope<T> = {
  available: boolean;
  reason: string;
  error?: string | null;
  source?: string;
  digest?: string;
  observed_at?: string;
  counts?: Record<string, number>;
  items?: T[];
  total?: number;
  lanes?: Record<string, string>;
  workflows?: ReinWorkflow[];
};

export type ReinProfile = {
  repo: string;
  head: string;
  verdict: string;
  detail: string;
  depth: string;
};

export type ReinAttention = {
  id: string;
  state: string;
  note: string;
};

export type ReinWorkflowStep = {
  system: string;
  state: string;
  evidence: string;
};

export type ReinWorkflow = {
  id: string;
  name: string;
  status: string;
  workflow_id?: string;
  steps: ReinWorkflowStep[];
  blocker?: string;
};

export type ReinView =
  | "overview"
  | "attention"
  | "portfolio"
  | "investigations"
  | "workflows"
  | "opportunities"
  | "research"
  | "actions"
  | "operations";

export const REIN_VIEWS: ReadonlyArray<{ id: ReinView; label: string }> = [
  { id: "overview", label: "Overview" },
  { id: "attention", label: "Attention" },
  { id: "portfolio", label: "Portfolio" },
  { id: "investigations", label: "Investigations" },
  { id: "workflows", label: "Workflows" },
  { id: "opportunities", label: "Opportunities" },
  { id: "research", label: "Research" },
  { id: "actions", label: "Actions" },
  { id: "operations", label: "Operations" },
];

const VIEW_IDS = new Set<string>(REIN_VIEWS.map((view) => view.id));

export function parseReinView(value: string | null): ReinView {
  return value && VIEW_IDS.has(value) ? (value as ReinView) : "overview";
}

export type ReinActionCategory =
  | "INVESTIGATE"
  | "REPAIR"
  | "VERIFY"
  | "REASSESS"
  | "REVIEW"
  | "REPRODUCE"
  | "INTEGRATE"
  | "EXPERIMENT"
  | "IMPROVE"
  | "REQUEST_APPROVAL"
  | "DEFER"
  | "NO_ACTION";

export type ReinPromptContext = {
  source: string;
  observedAt: string;
  digest: string;
};

export type ReinPromptFinding = {
  kind: "attention" | "portfolio";
  id: string;
  repo: string | null;
  revision: string | null;
  affectedProjects: string[];
  state: string;
  detail: string;
  depth: string | null;
  category: ReinActionCategory;
};

export type ReinTone = "good" | "warn" | "bad" | "info" | "neutral";

const HISTORICAL_ATTENTION_STATES = new Set([
  "7_admitted",
  "8_and_9_admitted",
  "8_and_9_admitted_repeatable",
  "applicable_contract_verified",
  "append_only_records",
  "confirmed_clean",
  "corrected",
  "corrected_retained",
  "fixed",
  "fixed_and_requalified",
  "implemented",
  "implemented_qualified",
  "published_read_only",
  "qualified",
  "qualified_opt_in",
  "reconciled",
  "repaired_verified_adversarially",
  "reproduced_and_improved",
  "resolved",
  "resolved_oracle_qualified",
  "retained",
  "structurally_validated",
  "test_qualified_real_candidate",
  "qualified_oracle_confirmed",
]);

export function attentionGroup(state: string): "open" | "historical" {
  return HISTORICAL_ATTENTION_STATES.has(state) ? "historical" : "open";
}

const OPEN_STATE_PRIORITY: Record<string, number> = {
  blocked: 100,
  approval_pending: 92,
  test_qualified_pending_production_approval: 90,
  pending_capability_approval: 90,
  regression: 84,
  experiment_completed_regression: 82,
  no_benefit_ceiling: 74,
  benefit_marginal_ceiling: 72,
  candidate_generator_only: 66,
  hypothesis_retained: 62,
  qualified_awaiting_independent_review: 60,
  manual_target_required: 58,
  partial: 56,
  test_only_runtime_qualified: 54,
};

export function attentionPriority(item: ReinAttention): number {
  return OPEN_STATE_PRIORITY[item.state] ?? 40;
}

export function sortAttention(items: ReinAttention[]): ReinAttention[] {
  return [...items].sort(
    (left, right) =>
      attentionPriority(right) - attentionPriority(left) ||
      left.id.localeCompare(right.id),
  );
}

export function stateLabel(state: string): string {
  return titleCase(state);
}

export function findingLabel(id: string): string {
  return titleCase(id);
}

export function stateTone(state: string): ReinTone {
  if (state === "blocked" || state.includes("regression") || state === "failed") return "bad";
  if (
    state.includes("approval") ||
    state.includes("pending") ||
    state === "partial" ||
    state.includes("ceiling") ||
    state.includes("candidate") ||
    state.includes("hypothesis") ||
    state === "manual_target_required" ||
    state.includes("test_only")
  ) {
    return "warn";
  }
  if (
    state === "resolved" ||
    state === "fixed" ||
    state === "fixed_and_requalified" ||
    state === "implemented" ||
    state === "implemented_qualified" ||
    state === "reconciled" ||
    state === "confirmed_clean"
  ) {
    return "good";
  }
  if (
    state.includes("qualified") ||
    state.includes("verified") ||
    state.includes("repaired") ||
    state.includes("structurally_validated")
  ) {
    return "info";
  }
  return "neutral";
}

export type VerdictMeta = {
  label: string;
  tone: ReinTone;
  description: string;
  verified: boolean;
};

export function verdictMeta(verdict: string): VerdictMeta {
  switch (verdict) {
    case "inventoried":
      return {
        label: "Inventoried",
        tone: "neutral",
        description: "Inventory/profile only — not verified.",
        verified: false,
      };
    case "confirmed_clean":
      return {
        label: "Confirmed clean",
        tone: "good",
        description: "Recorded clean verdict with zero claims.",
        verified: true,
      };
    case "confirmed_defect":
      return {
        label: "Confirmed defect",
        tone: "bad",
        description: "A defect is recorded; it is not a clean verdict.",
        verified: true,
      };
    case "methodological_defect":
      return {
        label: "Methodological defect",
        tone: "bad",
        description: "A methodological defect is recorded.",
        verified: true,
      };
    case "unresolved":
      return {
        label: "Unresolved",
        tone: "warn",
        description: "Assessment remains unresolved.",
        verified: true,
      };
    case "unresolved+gap":
      return {
        label: "Unresolved + gap",
        tone: "warn",
        description: "Unresolved assessment with an evidence gap.",
        verified: true,
      };
    case "original_justified-caveated":
      return {
        label: "Justified — caveated",
        tone: "info",
        description: "Original result justified, with recorded caveats.",
        verified: true,
      };
    case "original_justified+blocked":
      return {
        label: "Justified — blocked",
        tone: "bad",
        description: "Original result justified, but a blocker remains.",
        verified: true,
      };
    case "remediated":
      return {
        label: "Remediated",
        tone: "good",
        description: "Remediation is recorded; verify its evidence.",
        verified: true,
      };
    default:
      return {
        label: stateLabel(verdict),
        tone: stateTone(verdict),
        description: "Verdict preserved exactly as recorded in the snapshot.",
        verified: verdict !== "inventoried",
      };
  }
}

export function isEligibleAttention(item: ReinAttention): boolean {
  return attentionGroup(item.state) === "open" && promptCategory("attention", item.state) !== "NO_ACTION";
}

export function isEligiblePortfolio(item: ReinProfile): boolean {
  return (
    item.verdict !== "inventoried" &&
    item.verdict !== "confirmed_clean" &&
    promptCategory("portfolio", item.verdict) !== "NO_ACTION"
  );
}

export function promptCategory(kind: "attention" | "portfolio", state: string): ReinActionCategory {
  const value = state.toLowerCase();
  if (kind === "portfolio") {
    if (value.includes("defect")) return "REPAIR";
    if (value.includes("blocked")) return "REVIEW";
    if (value.includes("unresolved") || value.includes("gap")) return "INVESTIGATE";
    if (value.includes("caveat")) return "VERIFY";
    if (value.includes("remediated")) return "VERIFY";
    if (value.includes("clean")) return "NO_ACTION";
    if (value.includes("inventoried")) return "INVESTIGATE";
    return "INVESTIGATE";
  }
  if (value.includes("blocked")) return "REVIEW";
  if (value.includes("approval") || value.includes("pending_capability")) return "REQUEST_APPROVAL";
  if (value.includes("regression") || value.includes("ceiling")) return "REASSESS";
  if (value.includes("candidate") || value.includes("hypothesis") || value.includes("experiment")) {
    return "EXPERIMENT";
  }
  if (value.includes("qualified") || value.includes("test_only") || value.includes("partial")) {
    return "VERIFY";
  }
  if (value.includes("manual") || value.includes("unresolved") || value.includes("gap")) {
    return "INVESTIGATE";
  }
  if (value.includes("reproduced")) return "REPRODUCE";
  if (value.includes("implemented") || value.includes("fixed")) return "IMPROVE";
  if (
    value.includes("resolved") ||
    value.includes("reconciled") ||
    value.includes("retained") ||
    value.includes("published")
  ) {
    return "NO_ACTION";
  }
  return "REVIEW";
}

export function deriveAffectedProjects(
  id: string,
  note: string,
  repositories: string[],
): string[] {
  const haystack = `${id} ${note}`.toLowerCase();
  const idTokens = new Set(
    id
      .toLowerCase()
      .split(/[^a-z0-9]+/)
      .filter(Boolean),
  );
  const matches: string[] = [];
  for (const repo of repositories) {
    const normalized = repo.toLowerCase();
    if (normalized.length < 3) continue;
    if (idTokens.has(normalized)) {
      matches.push(repo);
      continue;
    }
    const boundary = new RegExp(
      `(^|[^a-z0-9-])${normalized.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}([^a-z0-9-]|$)`,
    );
    if (boundary.test(haystack)) matches.push(repo);
  }
  return [...new Set(matches)].slice(0, 4);
}

export function workflowMeta(status: string): {
  label: string;
  classification: string;
  tone: ReinTone;
} {
  if (status === "production_complete" || status === "live_verified") {
    return { label: stateLabel(status), classification: "Live verified", tone: "good" };
  }
  if (status.includes("blocked") || status.includes("failed")) {
    return { label: stateLabel(status), classification: "Failed / blocked", tone: "bad" };
  }
  if (status.includes("approval")) {
    return { label: stateLabel(status), classification: "Approval pending", tone: "warn" };
  }
  if (status.includes("regression")) {
    return { label: stateLabel(status), classification: "Failed / regression", tone: "bad" };
  }
  if (status.includes("ceiling")) {
    return { label: stateLabel(status), classification: "Inconclusive / ceiling", tone: "warn" };
  }
  if (status.includes("admitted")) {
    return { label: stateLabel(status), classification: "Research executed", tone: "info" };
  }
  if (status.includes("oracle_qualified")) {
    return { label: stateLabel(status), classification: "Oracle-qualified", tone: "info" };
  }
  if (status.includes("test_qualified") || status.includes("qualified_discriminating")) {
    return { label: stateLabel(status), classification: "Test-qualified", tone: "info" };
  }
  if (status.includes("test_only")) {
    return { label: stateLabel(status), classification: "Test-only", tone: "warn" };
  }
  if (status === "not_executed") {
    return { label: stateLabel(status), classification: "Not executed", tone: "neutral" };
  }
  return { label: stateLabel(status), classification: "Recorded", tone: "neutral" };
}

export function stepTone(state: string): ReinTone {
  const value = state.toLowerCase();
  if (value.includes("failed") || value.includes("blocked") || value.includes("regression")) {
    return "bad";
  }
  if (value.includes("not_invoked") || value.includes("not_executed")) return "neutral";
  if (value.includes("proposal_only") || value.includes("test_only")) return "warn";
  if (value.includes("executed") || value.includes("completed")) return "info";
  if (value === "recorded") return "good";
  return "neutral";
}

export function snapshotAgeLabel(observedAt: string | null | undefined, now = Date.now()): string {
  if (!observedAt) return "Age unknown";
  const observed = new Date(`${observedAt.slice(0, 10)}T00:00:00Z`);
  if (Number.isNaN(observed.getTime())) return "Age unknown";
  const nowDate = new Date(now);
  const today = Date.UTC(
    nowDate.getUTCFullYear(),
    nowDate.getUTCMonth(),
    nowDate.getUTCDate(),
  );
  const days = Math.floor((today - observed.getTime()) / 86_400_000);
  if (days < 0) return "Dated in the future";
  if (days === 0) return "Same day";
  if (days === 1) return "1 day old";
  return `${days} days old`;
}

export function countValue(
  counts: Record<string, number> | undefined,
  key: string,
): number | undefined {
  const value = counts?.[key];
  return typeof value === "number" && Number.isFinite(value) ? value : undefined;
}

function reasonFor(category: ReinActionCategory, state: string, kind: "attention" | "portfolio"): string {
  const recorded = kind === "attention" ? "attention state" : "portfolio verdict";
  switch (category) {
    case "REPAIR":
      return `The recorded ${recorded} "${state}" identifies a defect that requires a scoped repair and regression evidence.`;
    case "VERIFY":
      return `The recorded ${recorded} "${state}" claims qualification or assessment coverage, but the claim must be independently reproduced before it is treated as verified.`;
    case "REASSESS":
      return `The recorded ${recorded} "${state}" is a negative or inconclusive result. Preserve it and reassess whether a further bounded experiment is justified.`;
    case "REVIEW":
      return `The recorded ${recorded} "${state}" indicates a review, approval, or independent-verification gap remains.`;
    case "REQUEST_APPROVAL":
      return `The recorded ${recorded} "${state}" indicates the work is qualified enough to need an explicit approval decision, but production authority is not recorded.`;
    case "INVESTIGATE":
      return `The recorded ${recorded} "${state}" is unresolved or inventory-only. Investigate before drawing a completion or verification conclusion.`;
    case "EXPERIMENT":
      return `The recorded ${recorded} "${state}" is exploratory or hypothesis-stage. Any next step must be a bounded experiment, not a production change.`;
    case "REPRODUCE":
      return `The recorded ${recorded} "${state}" reports a reproduced result. Reproduce the evidence independently before relying on it.`;
    case "INTEGRATE":
      return `The recorded ${recorded} "${state}" requires integration work that must be verified in the target environment.`;
    case "IMPROVE":
      return `The recorded ${recorded} "${state}" leaves an improvement opportunity that must be demonstrated against a baseline.`;
    case "DEFER":
      return `The recorded ${recorded} "${state}" is not eligible for immediate work. Record the deferral reason and retain the evidence.`;
    case "NO_ACTION":
      return `The recorded ${recorded} "${state}" is historical or closed. No engineering action is proposed by REIN.`;
  }
}

function testsFor(category: ReinActionCategory): string[] {
  switch (category) {
    case "REPAIR":
      return [
        "Add or identify a regression test that fails on the recorded defect and passes after the repair.",
        "Record the affected revision before and after the change, plus the exact test command and result.",
        "Attach the evidence note or artifact that supports the repaired state.",
      ];
    case "VERIFY":
      return [
        "Re-run the qualification or verification checks in a clean environment at the named revision.",
        "Record commands, environment, dependency versions, and raw results.",
        "Distinguish test-only, staging, and production verification; do not infer live verification from a profile.",
      ];
    case "REASSESS":
      return [
        "Preserve the negative result and the original experiment inputs.",
        "Compare baseline and treatment results, including any ceiling or regression analysis.",
        "State explicitly whether a further bounded experiment is justified; do not promote the result.",
      ];
    case "REVIEW":
      return [
        "Record the reviewer identity, independence, and scope of review.",
        "Attach the review packet inspected and the exact decision or unresolved objection.",
        "Do not substitute self-review, a model call, or an inferred approval.",
      ];
    case "REQUEST_APPROVAL":
      return [
        "Record the approval authority, explicit decision, conditions, and timestamp.",
        "Attach the production preflight evidence that the approver relied on.",
        "No approval may be inferred from a test qualification or a pending state.",
      ];
    case "INVESTIGATE":
      return [
        "Reproduce the current state at the recorded revision.",
        "Record the commands or artifacts inspected and the evidence gap.",
        "Produce enough evidence to choose a next category (repair, verify, approve, or close); do not claim completion.",
      ];
    case "EXPERIMENT":
      return [
        "Define a bounded experiment with budget, stop conditions, and a control.",
        "Record success, failure, and inconclusive criteria before running it.",
        "Attach raw results and make no production change from this prompt.",
      ];
    case "REPRODUCE":
      return [
        "Re-run the reported reproduction from clean inputs.",
        "Record the exact revision, commands, seeds, and raw output.",
        "Compare with the recorded result and report any divergence.",
      ];
    case "INTEGRATE":
      return [
        "Verify the integration boundary and contract in the target environment.",
        "Record successful and failing cases, including rollback or undo evidence.",
        "Keep the integration read-only unless a separate approval explicitly authorises execution.",
      ];
    case "IMPROVE":
      return [
        "Measure a baseline before the change.",
        "Demonstrate the improvement with reproducible before/after evidence.",
        "Retain the evidence even if the improvement is marginal or unsuccessful.",
      ];
    case "DEFER":
      return [
        "Record the reason for deferral and the trigger that would reopen the finding.",
        "Retain the existing evidence without altering the recorded state.",
      ];
    case "NO_ACTION":
      return ["Retain the historical record and evidence unchanged."];
  }
}

function completionFor(category: ReinActionCategory, kind: "attention" | "portfolio"): string[] {
  const base =
    kind === "attention"
      ? [
          "The attention finding is updated only after the required evidence is recorded and independently reviewable.",
          "The REIN snapshot is refreshed from actual operational records; it is not hand-edited.",
        ]
      : [
          "The repository verdict is supported by reproduced evidence at the named revision.",
          "The REIN snapshot is refreshed from actual operational records; it is not hand-edited.",
        ];
  switch (category) {
    case "NO_ACTION":
      return ["The historical record remains unchanged and accessible."];
    case "REQUEST_APPROVAL":
      return [
        "An explicit approval decision is recorded with authority and conditions, or the request is explicitly rejected.",
        ...base,
      ];
    case "REPAIR":
      return [
        "The defect is fixed, the regression test passes, and the evidence is attached.",
        ...base,
      ];
    case "REVIEW":
      return [
        "An independent review outcome is recorded with evidence, or the blocker remains explicit.",
        ...base,
      ];
    case "REASSESS":
      return [
        "The negative result is retained and a reviewed next-step decision is recorded.",
        ...base,
      ];
    default:
      return [
        "The requested evidence is attached, and the next state is chosen by a human reviewer.",
        ...base,
      ];
  }
}

function promptTitle(finding: ReinPromptFinding): string {
  if (finding.kind === "portfolio") {
    return `${finding.repo ?? finding.id} — ${verdictMeta(finding.state).label}`;
  }
  return `${findingLabel(finding.id)} — ${stateLabel(finding.state)}`;
}

export function buildEngineeringPrompt(
  finding: ReinPromptFinding,
  context: ReinPromptContext,
): string {
  const affected =
    finding.kind === "portfolio"
      ? finding.repo ?? "Repository not recorded"
      : finding.affectedProjects.length
        ? `${finding.affectedProjects.join(", ")} (inferred from the finding id/note)`
        : "Not inferable from the snapshot id/note";
  const evidence =
    finding.detail.trim() || "No evidence note is exposed by the snapshot for this finding.";
  const scope =
    finding.kind === "portfolio"
      ? `Repository ${finding.repo ?? finding.id} at revision ${finding.revision ?? "not recorded"}. Review only the recorded verdict, detail, and coverage depth; any repair must be separately scoped.`
      : `Finding ${finding.id} and the affected system(s): ${affected}. Work from the recorded evidence and the named snapshot; do not broaden the scope without a new finding.`;
  const title = promptTitle(finding);
  return [
    "# REIN engineering action prompt",
    "",
    `**Source finding:** ${finding.kind === "attention" ? "attention" : "portfolio"} \`${finding.id}\``,
    `**Project / repository:** ${affected}`,
    `**Observed snapshot:** ${context.observedAt}; source: ${context.source}; digest: \`${context.digest}\``,
    `**Recorded state:** \`${finding.state}\``,
    `**Derived category:** \`${finding.category}\``,
    "",
    "## Reason",
    reasonFor(finding.category, finding.state, finding.kind),
    "",
    "## Evidence note",
    evidence,
    "",
    "## Scope",
    scope,
    "",
    "## Restrictions",
    "- REIN is read-only: do not execute, deploy, purchase, approve, or write back to REIN or Mission Control from this prompt.",
    "- Do not call a model automatically, create a competing proposal store, or invent records.",
    "- Do not treat inventory/profile presence as verification; preserve negative and incomplete findings.",
    "- Keep changes limited to the named repository/finding and preserve unrelated uncommitted work.",
    "- Treat the snapshot as historical; verify current repository state before acting.",
    "",
    "## Required tests and evidence",
    ...testsFor(finding.category).map((line) => `- ${line}`),
    "",
    "## Completion criteria",
    ...completionFor(finding.category, finding.kind).map((line) => `- ${line}`),
    "",
    "## Retention status",
    "Save as a pending REIN action proposal when explicitly requested. Pending is not approval and has no dispatch route.",
    "This preview is local until retained; retention does not execute anything.",
    "",
    `<!-- ${title} -->`,
  ].join("\n");
}

export function attentionPromptFinding(
  item: ReinAttention,
  repositories: string[],
): ReinPromptFinding {
  return {
    kind: "attention",
    id: item.id,
    repo: null,
    revision: null,
    affectedProjects: deriveAffectedProjects(item.id, item.note, repositories),
    state: item.state,
    detail: item.note,
    depth: null,
    category: promptCategory("attention", item.state),
  };
}

export function portfolioPromptFinding(item: ReinProfile): ReinPromptFinding {
  return {
    kind: "portfolio",
    id: item.repo,
    repo: item.repo,
    revision: item.head,
    affectedProjects: [item.repo],
    state: item.verdict,
    detail: item.detail,
    depth: item.depth,
    category: promptCategory("portfolio", item.verdict),
  };
}

export function truncateNote(note: string, length = 260): string {
  return truncate(note, length);
}

export function formatCount(value: number | undefined, available: boolean): string {
  if (!available) return "Unavailable";
  return value === undefined ? "Not reported" : String(value);
}

// ---------------------------------------------------------------- operational

export type ReinRefreshRepo = {
  repo: string;
  head: string;
  previous_head: string;
  head_changed: boolean | null;
  status: string;
  error: string;
};

export type ReinRefreshReceipt = {
  contract: string;
  status: "completed" | "failed";
  refresh_id?: string;
  observed_at: string;
  recorded_at?: string;
  started_at?: string;
  finished_at?: string;
  source?: string;
  digest?: string;
  assessment?: {
    available: boolean;
    status: string;
    digest?: string;
    observed_at?: string;
    age?: string;
    coverage?: Record<string, number | undefined>;
    refreshed_by_this_operation?: boolean;
  };
  coverage?: {
    campaign?: string;
    requested?: number;
    succeeded?: number;
    failed?: number;
    repo_total_in_snapshot?: number;
    assessment_performed?: boolean;
    inventory_refreshed?: boolean;
    models_invoked?: boolean;
    investigations_executed?: boolean;
    repairs_executed?: boolean;
  };
  repos?: ReinRefreshRepo[];
  errors?: string[];
  last_error?: string;
  previous_success_unchanged?: boolean;
  preserved_snapshot?: { digest?: string; observed_at?: string };
};

export type ReinRefreshStatus = {
  available: boolean;
  reason: string;
  contract?: string;
  assessment?: ReinRefreshReceipt["assessment"];
  latest_success?: ReinRefreshReceipt | null;
  last_attempt?: ReinRefreshReceipt | null;
  attempt?: ReinRefreshReceipt | null;
  previous?: ReinRefreshReceipt | null;
  age?: string;
  displayed_assessment_age?: string;
  status_text?: string;
  last_attempt_failed?: boolean;
  old_evidence_presented_as_current?: boolean;
  can_refresh?: boolean;
  cannot_refresh_reason?: string | null;
  restrictions?: Record<string, unknown>;
  source?: Record<string, string>;
};

export type ReinCatalogueEvidence = {
  kind: string;
  path: string;
  symbols: string[];
  detail: string;
};

export type ReinProposalRef = {
  proposal_key: string;
  status: string;
  version: string;
  approved: boolean;
};

export type ReinCatalogueRecord = {
  kind: "capability" | "opportunity";
  id: string;
  source_finding_id?: string;
  repository: string;
  title: string;
  category: string;
  status: string;
  description: string;
  current_consumer: string | null;
  current_consumer_note: string;
  potential_consumer: string | null;
  integration_gap: string;
  evidence: ReinCatalogueEvidence[];
  dependencies: string[];
  blockers: string[];
  expected_outcome: string;
  revision: string;
  stale: boolean | null;
  stale_reason: string;
  proposal_refs: ReinProposalRef[];
  underutilised?: boolean;
  operational_status?: string;
  maturity?: string;
  confidence?: string;
  desired_outcome?: string;
  suggested_action?: string;
  outcome?: string;
  underutilised_rule?: string;
  underutilised_confidence?: string;
  consumer_map?: ReinConsumerMapping;
};

export type ReinObservedConsumer = {
  repository: string;
  consumer_capability_id: string;
  relationship: string;
  confidence: string;
  runtime_observed: boolean;
  evidence: Array<{ path: string; detail: string }>;
  limitation: string;
};

export type ReinPotentialConsumer = {
  repository: string;
  opportunity_ref: string;
  reason: string;
  confidence: string;
  observed: false;
};

export type ReinConsumerMapping = {
  available: boolean;
  reason?: string;
  observed_consumers?: ReinObservedConsumer[];
  potential_consumers?: ReinPotentialConsumer[];
  actual_use?: {
    usage_record: boolean;
    invocation_status: string;
    verification_status: string;
    invocations: number;
    validated_examples: number;
    evidence_refs: number;
    note: string;
  };
  utilisation_status?: string;
  confidence?: string;
  limitations?: string[];
  interface?: { invocation?: string; accessibility?: string[]; inputs?: string[]; outputs?: string[] };
  implementation?: { path?: string; symbols?: string[]; evidence?: ReinCatalogueEvidence[] };
};

export type ReinIntegrationOpportunity = {
  id: string;
  capability_id: string;
  capability_title: string;
  capability_status: string;
  capability_maturity: string;
  capability_revision?: string;
  capability_stale?: boolean;
  capability_stale_reason?: string;
  owner_repository: string;
  potential_consumer: string;
  title: string;
  gap: string;
  evidence: Array<{ path: string; detail: string }>;
  expected_benefit: string;
  required_implementation: string[];
  dependencies: string[];
  limitations: string[];
  acceptance_criteria: string[];
  confidence: string;
  status: string;
  evidence_level: string;
  implementation_status: string;
  observed_consumers: number;
  potential_consumers: number;
};

export type ReinCatalogueResponse = {
  available: boolean;
  reason: string;
  contract?: string;
  items: ReinCatalogueRecord[];
  total: number;
  all_total?: number;
  counts: Record<string, number>;
  source?: {
    capabilities?: { file?: string; generated_at?: string; schema_version?: string };
    opportunities?: {
      file?: string;
      generated_at?: string;
      schema_version?: string;
      truncated_underutilized?: number;
    };
    revisions?: { file?: string; available?: boolean };
  };
  consumer_map?: {
    available: boolean;
    contract?: string;
    counts?: Record<string, number>;
    annotated_capabilities?: number;
    integration_opportunities?: ReinIntegrationOpportunity[];
    opportunity_counts?: Record<string, number>;
    source?: Record<string, unknown>;
    limitations?: string[];
  };
  integration_opportunities?: ReinIntegrationOpportunity[];
  limitations?: string[];
};

export type ReinCoverageCounts = {
  repos_total: number;
  inventoried: number;
  profiled: number;
  observed: number;
  assessed: number;
  assessed_at_current_revision: number;
  independently_verified: number;
  survey_only: number;
  stale_assessment: number;
  observation_blocker_implementation_defect: number;
  coverage_pct: Record<string, number>;
};

export type ReinCoverageRow = {
  repo: string;
  current_head: string;
  snapshot_head: string;
  verdict: string;
  depth: string;
  coverage_level: string;
  primary_blocker: string;
  blocker_label: string;
  blocker_detail: string;
  assessment_blocker: string;
  assessment_blocker_detail: string;
  observation_blocker: string;
  observation_blocker_detail: string;
  observed: boolean;
  revision_changed: boolean;
  assessed: boolean;
  assessed_at_current_revision: boolean;
  independently_verified: boolean;
  survey: { eval_files: number | null; claim_docs: number | null; recorded: boolean };
  gates: Record<string, boolean>;
};

export type ReinCoverageResponse = {
  available: boolean;
  reason: string;
  contract?: string;
  counts: ReinCoverageCounts;
  blockers: Record<string, number>;
  assessment_blockers: Record<string, number>;
  observation_blockers: Record<string, number>;
  before?: {
    counts: ReinCoverageCounts;
    blockers: Record<string, number>;
    assessment_blockers: Record<string, number>;
    observation_blockers: Record<string, number>;
    receipt_observed_at: string;
    receipt_campaign: string;
  };
  after?: {
    counts: ReinCoverageCounts;
    blockers: Record<string, number>;
    assessment_blockers: Record<string, number>;
    observation_blockers: Record<string, number>;
    receipt_observed_at: string;
    receipt_campaign: string;
  };
  rows: ReinCoverageRow[];
  matrix: ReinCoverageRow[];
  limitations?: string[];
  source?: Record<string, unknown>;
};

export type ReinDiscoveryRecord = {
  kind: "discovery";
  id: string;
  discovery_id: string;
  source: string;
  title: string;
  hypothesis: string;
  consumer: string;
  project_applicability: {
    books: Array<{ book_id: string; chapter: string; potential_action: string; knowledge_delta: string; section: string }>;
    stephanie: Record<string, unknown>;
    consumer: string;
  };
  evidence_level: string;
  assessment_status: string;
  disposition: string;
  independent_verification: { required: boolean; status: string };
  experiment_proposal_refs: { opportunity_id: string; proposal_id: string; workflow_id: string };
  recommended_disposition: string;
  discovery_state: string;
  adoption: string;
  observed_at: string;
  reason: string;
  limitations: string[];
  line: number;
};

export type ReinResearchRecord = {
  kind: "research";
  id: string;
  outcome_id: string;
  research_id: string;
  contract: string;
  disposition: string;
  consumer: string;
  hypothesis: string;
  reason: string;
  observed_at: string;
  experiment: {
    workflow_id: string;
    arms: string[];
    model: string;
    tasks?: number;
    arm_c_status: string;
  };
  actual_results: Record<string, { success?: number; total?: number; cost_usd?: number; regression_rate?: number }>;
  limitations: string[];
  independent_verification: { required: boolean; status: string };
  adoption: string;
  opportunity_id: string;
  proposal_id: string;
  recommended_disposition?: string;
  discovery_state?: string;
  line: number;
};

export type ReinResearchResponse = {
  available: boolean;
  reason: string;
  contract?: string;
  items: ReinResearchRecord[];
  discoveries?: ReinDiscoveryRecord[];
  total: number;
  discovery_total?: number;
  counts: Record<string, unknown>;
  source?: { file?: string; format?: string; line_count?: number; discovery_line_count?: number };
  limitations?: string[];
};

export type ReinQueueItem = {
  id: string;
  rank: number;
  source_kind: "attention" | "portfolio" | "opportunity" | "capability" | "research";
  source_finding_id: string;
  source_state: string;
  repository: string;
  revision: string;
  action_category: ReinActionCategory;
  bucket: string;
  bucket_label: string;
  priority: number;
  title: string;
  summary: string;
  why: string;
  eligibility: string;
  evidence: string[];
  blockers: string[];
  closure: string;
  required_permissions: string[];
  expected_outcome: string;
  negative_result: boolean;
  stale: boolean;
  stale_reason: string;
  pending_action_id: string | null;
  pending_status: string | null;
  pending_stale: boolean;
  coverage_blocker?: string;
  defect?: boolean;
  workflow_blocked?: boolean;
  workflow?: ReinWorkflow | null;
  discovery_state?: string;
  recommended_disposition?: string;
  source_snapshot_digest: string;
  source_observed_at: string;
  source: string;
};

export type ReinQueueResponse = {
  available: boolean;
  reason: string;
  contract?: string;
  items: ReinQueueItem[];
  total: number;
  limit?: number;
  counts: {
    total?: number;
    buckets?: Record<string, number>;
    with_pending_action?: number;
    stale?: number;
    negative_results?: number;
    confirmed_defects?: number;
    coverage_gaps?: number;
    blocked_workflows?: number;
    capability_integration_items?: number;
    unresolved_research?: number;
    excluded_historical?: Record<string, number>;
  };
  source?: Record<string, unknown>;
  rules?: string[];
};

export type ReinActionProposal = ReinActionDraft & {
  id: string;
  schema_version: string;
  status: "pending" | "deferred" | "rejected";
  status_actor: string;
  status_reason: string;
  status_changed_at: string;
  created_by: string;
  created_at: string;
  updated_at: string;
  stale: boolean;
  reasons: string[];
  current_digest: string;
  current_revision: string;
  latest_refresh_observed_at: string;
  approval: { approved: boolean; dispatchable: boolean; note: string };
  events?: Array<{ from: string; to: string; actor: string; reason: string; at: string }>;
};

export type ReinActionsResponse = {
  available: boolean;
  reason: string;
  contract?: string;
  items: ReinActionProposal[];
  total: number;
  counts: Record<string, number>;
  restrictions: Record<string, unknown>;
  current_digest?: string;
  current_observed_at?: string;
};

export type ReinDispatchStatus = {
  available: boolean;
  reason: string;
  contract?: string;
  status: "blocked" | "qualified";
  route: string | null;
  dispatch_available: boolean;
  approval_required: boolean;
  checks_at: string;
  reason_text: string;
  inspected_routes: Array<{
    route: string;
    qualified: boolean;
    missing?: string | null;
    note?: string;
    is_dispatch?: boolean;
  }>;
  preview: {
    target: string | null;
    route: string | null;
    prompt_source: string;
    resource_estimate: string;
    approval: string;
    freshness: string;
    restrictions: string[];
  };
  safe_handoff: { available: boolean; route: string; is_dispatch: boolean; note: string };
};

export type ReinActionDraft = {
  source_kind: "attention" | "portfolio" | "opportunity" | "capability" | "research";
  source_finding_id: string;
  source_snapshot_digest: string;
  source_snapshot_observed_at: string;
  source_snapshot_source: string;
  repository: string;
  revision: string;
  source_state: string;
  category: ReinActionCategory;
  title: string;
  description: string;
  evidence: string[];
  engineering_prompt: string;
  dependencies: string[];
  blockers: string[];
  required_permissions: string[];
  expected_outcome: string;
  acceptance_criteria: string[];
  created_by: string;
};

export type ReinGenericSeed = {
  sourceKind: ReinActionDraft["source_kind"];
  sourceId: string;
  title: string;
  repository: string;
  revision: string;
  sourceState: string;
  category: ReinActionCategory;
  description: string;
  evidence: string[];
  dependencies: string[];
  blockers: string[];
  requiredPermissions: string[];
  expectedOutcome: string;
  acceptanceCriteria: string[];
};

function permissionsFor(category: ReinActionCategory): string[] {
  switch (category) {
    case "REQUEST_APPROVAL":
      return ["Named human approval authority", "No approval inferred from qualification or a pending action"];
    case "REPAIR":
      return ["Human review before any repository change", "No write during pending retention"];
    case "VERIFY":
    case "REPRODUCE":
      return ["Read-only reproduction first", "Human review of the evidence before closure"];
    case "EXPERIMENT":
      return ["Bounded, separately authorised experiment", "No paid inference without approval"];
    default:
      return ["Human review before any action", "No write, execute, dispatch, or model call during pending retention"];
  }
}

function dependenciesFor(category: ReinActionCategory): string[] {
  switch (category) {
    case "REPAIR":
      return ["Derived: failing regression test and affected revision"];
    case "VERIFY":
    case "REPRODUCE":
      return ["Derived: clean environment, named revision, raw command output"];
    case "REQUEST_APPROVAL":
      return ["Derived: named approval authority and production preflight evidence"];
    case "EXPERIMENT":
      return ["Derived: bounded protocol, budget, stop conditions, control"];
    case "INTEGRATE":
      return ["Derived: target integration boundary and rollback evidence"];
    default:
      return ["Derived: the recorded evidence and a human next-state decision"];
  }
}

export function actionDraftFromFinding(
  finding: ReinPromptFinding,
  context: ReinPromptContext,
  prompt: string,
): ReinActionDraft {
  const affected =
    finding.kind === "portfolio"
      ? finding.repo ?? "Repository not recorded"
      : finding.affectedProjects.length
        ? `${finding.affectedProjects.join(", ")} (inferred)`
        : "Not inferable from the snapshot id/note";
  const completion = completionFor(finding.category, finding.kind);
  return {
    source_kind: finding.kind,
    source_finding_id: finding.id,
    source_snapshot_digest: context.digest,
    source_snapshot_observed_at: context.observedAt,
    source_snapshot_source: context.source,
    repository: finding.repo ?? (finding.affectedProjects[0] ?? ""),
    revision: finding.revision ?? "",
    source_state: finding.state,
    category: finding.category,
    title: promptTitle(finding),
    description: `${reasonFor(finding.category, finding.state, finding.kind)}\n\nRecorded evidence: ${
      finding.detail.trim() || "No evidence note is exposed by the snapshot."
    }`,
    evidence: [
      finding.detail.trim() || "No evidence note is exposed by the snapshot.",
      `Recorded state: ${finding.state}`,
      `Affected project: ${affected}`,
    ],
    engineering_prompt: prompt,
    dependencies: dependenciesFor(finding.category),
    blockers:
      finding.category === "REQUEST_APPROVAL"
        ? ["Approval is not recorded; a pending action is not approval."]
        : finding.category === "REVIEW"
          ? ["Independent review or approval gap remains recorded."]
          : [],
    required_permissions: permissionsFor(finding.category),
    expected_outcome: completion[0] ?? "The requested evidence is attached and a human chooses the next state.",
    acceptance_criteria: [...completion, ...testsFor(finding.category)],
    created_by: "local-operator",
  };
}

export function actionCategoryForCatalogue(record: ReinCatalogueRecord): ReinActionCategory {
  const value = `${record.category} ${record.status}`.toLowerCase();
  if (record.kind === "capability") return "INTEGRATE";
  if (value.includes("missing-integration") || value.includes("underutilized") || value.includes("duplicate")) {
    return "INTEGRATE";
  }
  if (value.includes("composition")) return "EXPERIMENT";
  if (value.includes("evaluation-gap")) return "VERIFY";
  if (value.includes("broken") || value.includes("docs") || value.includes("undocumented")) return "IMPROVE";
  return "INVESTIGATE";
}

export function actionCategoryForResearch(record: ReinResearchRecord): ReinActionCategory {
  const value = record.disposition.toUpperCase();  if (value === "REGRESSION" || value === "NO_BENEFIT") return "REASSESS";
  if (value === "BENEFIT_DEMONSTRATED_IN_PILOT") return "VERIFY";
  if (value === "PENDING_ASSESSMENT" || value === "INVESTIGATE_AS_EXPERIMENT" || value === "EXPERIMENT_OPPORTUNITY") {
    return "EXPERIMENT";
  }
  return "INVESTIGATE";
}

export function buildGenericEngineeringPrompt(seed: ReinGenericSeed, context: ReinPromptContext): string {
  return [
    "# REIN engineering action prompt",
    "",
    `**Source finding:** ${seed.sourceKind} \`${seed.sourceId}\``,
    `**Project / repository:** ${seed.repository || "Not recorded"}`,
    `**Revision:** ${seed.revision || "Not recorded"}`,
    `**Observed snapshot:** ${context.observedAt}; source: ${context.source}; digest: \`${context.digest}\``,
    `**Recorded state:** \`${seed.sourceState}\``,
    `**Derived category:** \`${seed.category}\``,
    "",
    "## Why this matters",
    seed.description || "No description is recorded for this finding.",
    "",
    "## Evidence",
    ...(seed.evidence.length ? seed.evidence.map((line) => `- ${line}`) : ["- No evidence detail is recorded."]),
    "",
    "## Scope",
    `Work only from source ${seed.sourceKind} \`${seed.sourceId}\` and the named snapshot. Do not broaden the scope without a new finding.`,
    "",
    "## Dependencies",
    ...(seed.dependencies.length ? seed.dependencies.map((line) => `- ${line}`) : ["- None recorded; verify before acting."]),
    "",
    "## Blockers",
    ...(seed.blockers.length ? seed.blockers.map((line) => `- ${line}`) : ["- None recorded; absence of a blocker is not verification."]),
    "",
    "## Restrictions",
    "- REIN is read-only: do not execute, deploy, purchase, approve, or write back to REIN or Mission Control from this prompt.",
    "- Do not call a model automatically, create a competing proposal store, or invent records.",
    "- Do not treat inventory/profile/plan presence as verification; preserve negative and incomplete findings.",
    "- Treat the snapshot as historical; verify current repository state before acting.",
    "",
    "## Required permissions",
    ...seed.requiredPermissions.map((line) => `- ${line}`),
    "",
    "## Completion criteria",
    ...seed.acceptanceCriteria.map((line) => `- ${line}`),
    "",
    "## Retention status",
    "Save as a pending REIN action proposal. Pending is not approval and has no dispatch route.",
    "This preview is local only. Nothing is executed by generating or retaining it.",
    "",
    `<!-- ${seed.title} -->`,
  ].join("\n");
}

export function actionDraftFromGeneric(
  seed: ReinGenericSeed,
  context: ReinPromptContext,
  prompt: string,
): ReinActionDraft {
  return {
    source_kind: seed.sourceKind,
    source_finding_id: seed.sourceId,
    source_snapshot_digest: context.digest,
    source_snapshot_observed_at: context.observedAt,
    source_snapshot_source: context.source,
    repository: seed.repository,
    revision: seed.revision,
    source_state: seed.sourceState,
    category: seed.category,
    title: seed.title,
    description: seed.description,
    evidence: seed.evidence,
    engineering_prompt: prompt,
    dependencies: seed.dependencies,
    blockers: seed.blockers,
    required_permissions: seed.requiredPermissions,
    expected_outcome: seed.expectedOutcome,
    acceptance_criteria: seed.acceptanceCriteria,
    created_by: "local-operator",
  };
}

export function catalogueSeed(record: ReinCatalogueRecord): ReinGenericSeed {
  const category = actionCategoryForCatalogue(record);
  return {
    sourceKind: record.kind,
    sourceId: record.source_finding_id || record.id,
    title: record.title,
    repository: record.repository,
    revision: record.revision,
    sourceState: record.status,
    category,
    description: `${record.integration_gap}\n\n${record.description}`.trim(),
    evidence: [
      ...record.evidence.map((item) =>
        [item.kind, item.path, item.symbols.length ? `symbols: ${item.symbols.join(", ")}` : "", item.detail]
          .filter(Boolean)
          .join(" — "),
      ),
      `Provenance: ${record.kind} ${record.id} from the Inspect source; revision ${record.revision || "not recorded"}.`,
    ],
    dependencies: record.dependencies,
    blockers: record.blockers,
    requiredPermissions: permissionsFor(category),
    expectedOutcome:
      record.expected_outcome || "A bounded evidence-backed decision on the recorded integration gap.",
    acceptanceCriteria: [
      "The recorded gap is reproduced or explicitly rejected with evidence.",
      "Any integration is demonstrated in the target environment or remains explicitly unimplemented.",
      "The source record and revision are preserved; no aggregate count is treated as a record.",
    ],
  };
}

export function integrationSeed(opportunity: ReinIntegrationOpportunity): ReinGenericSeed {
  return {
    sourceKind: "capability",
    sourceId: `${opportunity.owner_repository}:${opportunity.capability_id}`,
    title: opportunity.title,
    repository: opportunity.owner_repository,
    revision: opportunity.capability_revision || "",
    sourceState: opportunity.capability_status || "recorded",
    category: "INTEGRATE",
    description: `${opportunity.gap}\n\nPotential consumer: ${opportunity.potential_consumer}. ${opportunity.expected_benefit}`,
    evidence: opportunity.evidence.map((item) => `${item.path}: ${item.detail}`),
    dependencies: opportunity.dependencies,
    blockers: opportunity.limitations,
    requiredPermissions: permissionsFor("INTEGRATE"),
    expectedOutcome: opportunity.expected_benefit,
    acceptanceCriteria: opportunity.acceptance_criteria,
  };
}

export function researchSeed(record: ReinResearchRecord): ReinGenericSeed {
  const category = actionCategoryForResearch(record);
  const negative = record.disposition === "REGRESSION" || record.disposition === "NO_BENEFIT";
  return {
    sourceKind: "research",
    sourceId: record.outcome_id,
    title: record.hypothesis || record.outcome_id,
    repository: record.consumer || "",
    revision: record.research_id,
    sourceState: record.disposition,
    category,
    description: `${record.hypothesis}\n\nDisposition: ${record.disposition}. ${record.reason}`.trim(),
    evidence: [
      ...record.limitations,
      `Independent verification: ${record.independent_verification.status}.`,
      `Recorded at ${record.observed_at}.`,
    ],
    dependencies: ["Derived: independent verification and a bounded protocol before any new experiment."],
    blockers: record.independent_verification.status === "blocked" ? ["Independent verification is blocked."] : [],
    requiredPermissions: permissionsFor(category),
    expectedOutcome: negative
      ? "The negative result is retained and an explicit next-experiment or closure decision is recorded."
      : "A bounded assessment or experiment records a positive, negative, or inconclusive result.",
    acceptanceCriteria: [
      "The existing outcome is retained unchanged; negative results are not repaired.",
      "Any next step is bounded with a control, budget, and stop conditions.",
      "Independent verification is recorded or remains explicitly blocked.",
    ],
  };
}

export function queueSeed(item: ReinQueueItem): ReinGenericSeed {
  return {
    sourceKind: item.source_kind,
    sourceId: item.source_finding_id,
    title: item.title,
    repository: item.repository,
    revision: item.revision,
    sourceState: item.source_state,
    category: item.action_category,
    description: item.why,
    evidence: item.evidence,
    dependencies: ["Derived: the recorded evidence and a human next-state decision."],
    blockers: item.blockers,
    requiredPermissions: item.required_permissions,
    expectedOutcome: item.expected_outcome,
    acceptanceCriteria: [item.closure],
  };
}

export function actionStatusTone(status: string): ReinTone {
  if (status === "rejected") return "bad";
  if (status === "deferred") return "warn";
  if (status === "pending") return "info";
  return "neutral";
}

export function refreshReceiptCoverage(receipt: ReinRefreshReceipt | null | undefined): string {
  if (!receipt) return "No successful observation recorded.";
  const coverage = receipt.coverage ?? {};
  return `${coverage.succeeded ?? 0}/${coverage.requested ?? 0} campaign repos observed; ${
    coverage.repo_total_in_snapshot ?? "unknown"
  } in the assessment snapshot; assessment not re-run.`;
}
