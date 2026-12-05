"""Pydantic contracts for the local REST API."""

from __future__ import annotations

import re
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from mission_control.core.paths import (
    normalize_absolute_path,
    validate_arguments,
    validate_env_names,
    validate_executable,
    validate_url,
)

ApplicationCategory = Literal[
    "research", "quality", "commercial", "writing", "publishing", "execution", "supporting", "other"
]
LaunchType = Literal["none", "command", "server", "url", "editor"]
HealthType = Literal["none", "http", "tcp", "process"]
ProjectKind = Literal["book", "project", "application", "research", "outcome", "supporting"]
ProjectStatus = Literal["active", "paused", "waiting", "complete", "archived"]
BookStatus = Literal[
    "planned", "drafting", "editorial_review", "verification", "production", "published"
]
TaskStatus = Literal["open", "in_progress", "done", "blocked", "cancelled"]
ReviewState = Literal["pending", "accepted", "deferred", "rejected"]
ApplicationState = Literal[
    "running", "stopped", "misconfigured", "not_checked", "stale", "launch_failed", "unavailable"
]

_ID = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")


class RawModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


def _clean_path(value: str | None) -> str | None:
    if value is None or not str(value).strip():
        return None
    return normalize_absolute_path(str(value))


class LaunchDefinitionInput(RawModel):
    id: str | None = None
    name: str = Field(min_length=1, max_length=120)
    launch_type: LaunchType = "none"
    executable: str | None = None
    arguments: list[str] = Field(default_factory=list)
    working_directory: str | None = None
    env_names: list[str] = Field(default_factory=list)
    browser_url: str | None = None
    health_type: HealthType = "none"
    health_url: str | None = None
    expected_port: int | None = Field(default=None, ge=1, le=65535)
    is_primary: bool = False
    enabled: bool = False
    verified: bool = False
    verification_note: str = ""
    shutdown_behavior: Literal["terminate", "wait"] = "terminate"

    @field_validator("id")
    @classmethod
    def validate_id(cls, value: str | None) -> str | None:
        if value is not None and not _ID.match(value):
            raise ValueError("Launch definition id must be lowercase letters, numbers and hyphens")
        return value

    @field_validator("executable")
    @classmethod
    def check_executable(cls, value: str | None) -> str | None:
        return validate_executable(value)

    @field_validator("arguments")
    @classmethod
    def check_arguments(cls, value: list[str]) -> list[str]:
        return validate_arguments(value)

    @field_validator("env_names")
    @classmethod
    def check_env(cls, value: list[str]) -> list[str]:
        return validate_env_names(value)

    @field_validator("working_directory")
    @classmethod
    def check_working_directory(cls, value: str | None) -> str | None:
        return _clean_path(value)

    @field_validator("browser_url")
    @classmethod
    def check_browser_url(cls, value: str | None) -> str | None:
        return validate_url(value, field="browser_url")

    @field_validator("health_url")
    @classmethod
    def check_health_url(cls, value: str | None) -> str | None:
        return validate_url(value, field="health_url")

    @model_validator(mode="after")
    def check_required_fields(self) -> "LaunchDefinitionInput":
        if self.launch_type in {"command", "server"} and not self.executable:
            raise ValueError("An executable is required for command and server launches")
        if self.launch_type == "url" and not self.browser_url:
            raise ValueError("A browser_url is required for URL launches")
        if (
            self.health_type == "http"
            and self.health_url
            and not self.health_url.startswith(("http://", "https://"))
        ):
            raise ValueError("HTTP health checks require an http(s) URL")
        return self


class ControlPolicy(RawModel):
    allow_launch: bool = True
    confirmation_required: bool = False


class ApplicationCreate(RawModel):
    id: str | None = None
    name: str = Field(min_length=1, max_length=120)
    description: str = ""
    category: ApplicationCategory = "supporting"
    icon: str = Field(default="", max_length=4)
    tags: list[str] = Field(default_factory=list)
    enabled: bool = True
    pinned: bool = False
    display_order: int = 100
    repository_path: str | None = None
    additional_paths: list[str] = Field(default_factory=list)
    working_directory: str | None = None
    documentation_paths: list[str] = Field(default_factory=list)
    output_paths: list[str] = Field(default_factory=list)
    integration_adapter: str | None = None
    adapter_enabled: bool = False
    adapter_config: dict[str, Any] = Field(default_factory=dict)
    related_projects: list[str] = Field(default_factory=list)
    related_books: list[str] = Field(default_factory=list)
    outcomes: list[str] = Field(default_factory=list)
    dependencies: list[str] = Field(default_factory=list)
    control_policy: ControlPolicy = Field(default_factory=ControlPolicy)
    notes: str = ""
    launch_definitions: list[LaunchDefinitionInput] = Field(default_factory=list)

    @field_validator("id")
    @classmethod
    def check_id(cls, value: str | None) -> str | None:
        if value is not None and not _ID.match(value):
            raise ValueError("Application id must be lowercase letters, numbers and hyphens")
        return value

    @field_validator("repository_path", "working_directory")
    @classmethod
    def check_path(cls, value: str | None) -> str | None:
        return _clean_path(value)

    @field_validator("additional_paths", "documentation_paths", "output_paths")
    @classmethod
    def check_paths(cls, value: list[str]) -> list[str]:
        return [_clean_path(item) for item in value if item and str(item).strip()]  # type: ignore[misc]


class ApplicationUpdate(RawModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    description: str | None = None
    category: ApplicationCategory | None = None
    icon: str | None = Field(default=None, max_length=4)
    tags: list[str] | None = None
    enabled: bool | None = None
    pinned: bool | None = None
    display_order: int | None = None
    repository_path: str | None = None
    additional_paths: list[str] | None = None
    working_directory: str | None = None
    documentation_paths: list[str] | None = None
    output_paths: list[str] | None = None
    integration_adapter: str | None = None
    adapter_enabled: bool | None = None
    adapter_config: dict[str, Any] | None = None
    related_projects: list[str] | None = None
    related_books: list[str] | None = None
    outcomes: list[str] | None = None
    dependencies: list[str] | None = None
    control_policy: ControlPolicy | None = None
    notes: str | None = None
    archived: bool | None = None
    launch_definitions: list[LaunchDefinitionInput] | None = None

    @field_validator("repository_path", "working_directory")
    @classmethod
    def check_path(cls, value: str | None) -> str | None:
        return _clean_path(value)

    @field_validator("additional_paths", "documentation_paths", "output_paths")
    @classmethod
    def check_paths(cls, value: list[str] | None) -> list[str] | None:
        if value is None:
            return None
        return [_clean_path(item) for item in value if item and str(item).strip()]  # type: ignore[misc]


class ActionState(BaseModel):
    enabled: bool
    reason: str | None = None


class ApplicationActions(BaseModel):
    launch: ActionState
    stop: ActionState
    restart: ActionState
    open_repository: ActionState
    open_documentation: ActionState
    open_url: ActionState
    logs: ActionState
    check_health: ActionState


class ApplicationStatus(BaseModel):
    state: ApplicationState
    label: str
    detail: str = ""
    ownership: Literal["managed", "external", "none", "unknown"] = "none"
    observed_at: str | None = None
    stale: bool = False
    health_state: str | None = None
    process_id: str | None = None


class LaunchDefinitionRead(BaseModel):
    id: str
    application_id: str
    name: str
    launch_type: LaunchType
    executable: str | None
    arguments: list[str]
    working_directory: str | None
    env_names: list[str]
    browser_url: str | None
    health_type: HealthType
    health_url: str | None
    expected_port: int | None
    is_primary: bool
    enabled: bool
    verified: bool
    verification_note: str
    shutdown_behavior: str


class LaunchRequest(RawModel):
    launch_id: str | None = None
    confirm: bool = False


class ApplicationRead(BaseModel):
    id: str
    name: str
    description: str
    category: ApplicationCategory
    icon: str
    tags: list[str]
    enabled: bool
    archived: bool
    pinned: bool
    display_order: int
    repository_path: str | None
    additional_paths: list[str]
    working_directory: str | None
    documentation_paths: list[str]
    output_paths: list[str]
    integration_adapter: str | None
    adapter_enabled: bool
    adapter_config: dict[str, Any]
    related_projects: list[str]
    related_books: list[str]
    outcomes: list[str]
    dependencies: list[str]
    control_policy: ControlPolicy
    source: str
    notes: str
    launch_definitions: list[LaunchDefinitionRead]
    status: ApplicationStatus
    actions: ApplicationActions
    last_launch_success_at: str | None
    last_launch_failure_at: str | None
    last_failure_detail: str | None
    created_at: str
    updated_at: str


class ProcessRead(BaseModel):
    id: str
    application_id: str
    application_name: str | None = None
    launch_definition_id: str | None
    pid: int | None
    status: str
    started_at: str
    ended_at: str | None
    exit_code: int | None
    log_available: bool
    working_directory: str | None
    command_preview: str | None
    owned: bool
    reattached: bool
    error: str | None


class CoreLifecycleActionRead(BaseModel):
    application_id: str
    action: Literal["start", "stop", "restart"]
    status: str
    ownership: str
    pid: int | None
    health: str
    readiness: str
    endpoint: str
    detail: str


class LogRead(BaseModel):
    process_id: str
    lines: list[str]
    truncated: bool
    path: str | None


class RepositoryRead(BaseModel):
    id: str
    name: str
    path: str
    classification: str
    confidence: float
    evidence: list[str]
    role: str | None = None
    source_root: str
    repo_uid: str = ""
    is_git: bool
    branch: str | None
    commit_hash: str | None
    last_commit_at: str | None
    dirty: bool | None
    accessible: bool
    candidate: bool
    last_observed_at: str | None
    notes: str


class BookRead(BaseModel):
    id: str
    project_id: str
    project_name: str | None = None
    title: str
    status: BookStatus
    current_milestone: str
    next_action: str
    manuscript_paths: list[str]
    implementation_paths: list[str]
    published_url: str | None
    local_url: str | None
    quality_review_state: str
    last_activity_at: str | None
    priority: int | None = None
    pinned: bool = False
    latest_checkpoint: "CheckpointRead | None" = None
    repository_action: ActionState | None = None


class BookDetectionRead(BaseModel):
    created: list[str]
    count: int


class WebsiteRead(BaseModel):
    id: str
    name: str
    path: str
    is_hugo: bool
    site_type: str
    evidence: list[str] = []
    hugo_config: str | None = None
    content_section: str | None = None
    title: str | None = None
    available: bool = True
    launch_supported: bool = False
    hugo_available: bool = False
    running: bool = False
    preview_url: str | None = None
    port: int | None = None
    process_id: str | None = None


class WebsiteLaunchRead(BaseModel):
    id: str
    name: str
    path: str
    url: str
    port: int
    process_id: str | None = None
    reused: bool = False
    detail: str | None = None


class WebsitePostEvaluationSummary(BaseModel):
    evaluation_id: str | None = None
    overall: float | None = None
    status: str | None = None
    freshness: str = "never"
    evaluated_at: str | None = None
    stale: bool = False
    rubric_id: str | None = None
    rubric_version: int | None = None


class WebsitePostRead(BaseModel):
    website_id: str
    identity: str
    title: str
    relpath: str
    date: str | None = None
    post_status: str = "unknown"
    word_count: int = 0
    evaluation: WebsitePostEvaluationSummary = WebsitePostEvaluationSummary()


class WebsitePostListRead(BaseModel):
    items: list[WebsitePostRead] = []
    total: int = 0
    limit: int = 50
    offset: int = 0
    published: int = 0
    drafts: int = 0
    scheduled: int = 0
    unknown: int = 0


class WebsitePostDimensionRead(BaseModel):
    id: str
    label: str
    score: int | None = None
    max_points: int = 0
    explanation: str = ""


class WebsitePostImprovementRead(BaseModel):
    finding_id: str = ""
    rank: int = 0
    title: str = ""
    problem: str = ""
    why_it_matters: str = ""
    suggestion: str = ""
    source_heading: str | None = None
    source_quote: str | None = None
    quote_anchored: bool = False


class WebsitePostFindingRead(BaseModel):
    finding_id: str = ""
    kind: str = "observation"
    title: str = ""
    detail: str = ""
    source_heading: str | None = None
    source_quote: str | None = None
    quote_anchored: bool = False


class WebsitePostEvaluationRead(BaseModel):
    id: str
    website_id: str
    article_identity: str
    relpath: str
    content_sha256: str
    rubric_id: str
    rubric_version: int
    prompt_version: str
    requested_model: str | None = None
    actual_model: str | None = None
    status: str
    overall: float | None = None
    aggregation_method: str
    dimensions: list[WebsitePostDimensionRead] = []
    assessment: str = ""
    strengths: list[str] = []
    weaknesses: list[str] = []
    improvements: list[WebsitePostImprovementRead] = []
    findings: list[WebsitePostFindingRead] = []
    uncertainty: str = ""
    limitations: list[str] = []
    execution: dict[str, Any] = {}
    previous_evaluation_id: str | None = None
    freshness: str = "current"
    stale: bool = False
    created_at: str


class WebsitePostDetailRead(BaseModel):
    post: WebsitePostRead
    content: str = ""
    content_truncated: bool = False
    content_sha256: str = ""
    evaluations: list[WebsitePostEvaluationRead] = []
    current: WebsitePostEvaluationRead | None = None


class WebsitePostReviewCreate(RawModel):
    evaluation_id: str | None = None
    finding_id: str = Field(min_length=1, max_length=200)
    decision: str = "ACCEPT"
    reason: str = ""
    reviewer: str = ""


class WebsitePostEvaluateRequest(RawModel):
    model: str | None = None
    force: bool = False


class WebsitePostReviewRead(BaseModel):
    id: str
    evaluation_id: str | None = None
    finding_id: str
    decision: str
    reason: str = ""
    reviewer: str = ""
    source_digest: str = ""
    created_at: str


class WebsitePostsSummaryRead(BaseModel):
    website_id: str
    discovered: int = 0
    published: int = 0
    evaluated_current: int = 0
    evaluated_stale: int = 0
    unevaluated: int = 0
    average_score: float | None = None
    average_denominator: int = 0
    rubric_id: str = "blog-editorial-v1"
    rubric_version: int = 1
    coverage_percent: float | None = None


class BookUpdate(RawModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    status: BookStatus | None = None
    current_milestone: str | None = None
    next_action: str | None = None
    manuscript_paths: list[str] | None = None
    implementation_paths: list[str] | None = None
    published_url: str | None = None
    local_url: str | None = None
    quality_review_state: str | None = None

    @field_validator("manuscript_paths", "implementation_paths")
    @classmethod
    def check_paths(cls, value: list[str] | None) -> list[str] | None:
        if value is None:
            return None
        return [_clean_path(item) for item in value if item and str(item).strip()]  # type: ignore[misc]

    @field_validator("published_url", "local_url")
    @classmethod
    def check_urls(cls, value: str | None) -> str | None:
        return validate_url(value)


class ProjectCreate(RawModel):
    id: str | None = None
    name: str = Field(min_length=1, max_length=120)
    description: str = ""
    kind: ProjectKind = "project"
    status: ProjectStatus = "active"
    pinned: bool = False
    display_order: int = 100
    current_milestone: str = ""
    next_action: str = ""
    notes: str = ""
    book_title: str | None = Field(default=None, max_length=200)
    repository_path: str | None = None

    @field_validator("repository_path")
    @classmethod
    def check_repository_path(cls, value: str | None) -> str | None:
        return _clean_path(value)


class BookCreate(RawModel):
    project_id: str
    title: str = Field(min_length=1, max_length=200)
    status: BookStatus = "planned"
    current_milestone: str = ""
    next_action: str = ""
    manuscript_paths: list[str] = Field(default_factory=list)
    implementation_paths: list[str] = Field(default_factory=list)
    published_url: str | None = None
    local_url: str | None = None
    quality_review_state: str = "not_reviewed"

    @field_validator("manuscript_paths", "implementation_paths")
    @classmethod
    def check_paths(cls, value: list[str]) -> list[str]:
        return [_clean_path(item) for item in value if item and str(item).strip()]  # type: ignore[misc]

    @field_validator("published_url", "local_url")
    @classmethod
    def check_urls(cls, value: str | None) -> str | None:
        return validate_url(value)


class ProjectUpdate(RawModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    description: str | None = None
    kind: ProjectKind | None = None
    status: ProjectStatus | None = None
    pinned: bool | None = None
    display_order: int | None = None
    priority: int | None = None
    current_milestone: str | None = None
    next_action: str | None = None
    notes: str | None = None
    archived: bool | None = None


class CheckpointCreate(RawModel):
    project_id: str
    summary: str = Field(min_length=1, max_length=8000)
    last_completed: str = Field(default="", max_length=4000)
    next_action: str = Field(default="", max_length=4000)
    blockers: str = Field(default="", max_length=4000)
    evidence_refs: list[str] = Field(default_factory=list)
    milestone: str = Field(default="", max_length=500)


class CheckpointRead(BaseModel):
    id: str
    project_id: str
    project_name: str | None = None
    summary: str
    last_completed: str
    next_action: str
    blockers: str
    evidence_refs: list[str]
    milestone: str
    source: str
    created_at: str


class TaskCreate(RawModel):
    project_id: str | None = None
    title: str = Field(min_length=1, max_length=300)
    description: str = ""
    status: TaskStatus = "open"
    priority: int = 100
    due_at: str | None = None


class TaskUpdate(RawModel):
    title: str | None = Field(default=None, min_length=1, max_length=300)
    description: str | None = None
    status: TaskStatus | None = None
    priority: int | None = None
    due_at: str | None = None


class TaskRead(BaseModel):
    id: str
    project_id: str | None
    project_name: str | None = None
    title: str
    description: str
    status: TaskStatus
    priority: int
    source: str
    due_at: str | None
    created_at: str
    updated_at: str


class RecommendationRead(BaseModel):
    id: str
    project_id: str | None
    project_name: str | None = None
    title: str
    rationale: str
    evidence: list[str]
    source_application: str | None
    source_ref: str | None
    external_id: str | None
    provenance: str
    review_state: ReviewState
    created_at: str
    updated_at: str


class ReviewUpdate(RawModel):
    review_state: ReviewState
    note: str = ""


class DecisionCreate(RawModel):
    project_id: str | None = None
    title: str = Field(min_length=1, max_length=300)
    rationale: str = ""
    status: Literal["accepted", "rejected", "deferred", "revised"] = "accepted"


class DecisionRead(BaseModel):
    id: str
    project_id: str | None
    project_name: str | None = None
    title: str
    rationale: str
    status: str
    source: str
    decided_at: str
    created_at: str


class ActivityRead(BaseModel):
    id: str
    type: str
    title: str
    detail: str
    project_id: str | None
    project_name: str | None = None
    application_id: str | None
    application_name: str | None = None
    process_id: str | None
    source: str
    source_id: str | None
    evidence_ref: str | None
    provenance: str
    occurred_at: str
    observed_at: str
    metadata: dict[str, Any]


class ActivityNoteCreate(RawModel):
    project_id: str | None = None
    title: str = Field(min_length=1, max_length=300)
    detail: str = Field(default="", max_length=8000)
    evidence_ref: str | None = None


class QualityDimensionRead(BaseModel):
    dimension: str
    score: int
    evidence: str = ""
    evidence_validated: bool = False


class QualityEvaluationRead(BaseModel):
    id: str
    project_id: str | None
    book_id: str = ""
    chapter_id: str
    chapter_title: str | None = None
    source_path: str = ""
    chapter_revision: str
    rubric_id: str
    rubric_version: int
    prompt_version: str
    requested_model: str | None
    actual_model: str | None
    status: str
    derived_state: str = ""
    overall: float | None = None
    aggregation_method: str
    dimensions: dict[str, QualityDimensionRead]
    findings: list[dict[str, Any]]
    uncertainty: str = ""
    limitations: list[str]
    execution: dict[str, Any]
    previous_evaluation_id: str | None
    supersedes: str | None
    workbench_url: str | None
    workbench_link: str | None = None
    section_id: str | None = None
    section_title: str | None = None
    char_span: list[Any] = Field(default_factory=list)
    section_sha: str | None = None
    campaign_id: str | None = None
    compatible_basis: str = ""
    strategy: str = "direct"
    created_at: str


class QualityChapterSummary(BaseModel):
    chapter_id: str
    chapter_title: str | None = None
    evaluations: list[QualityEvaluationRead]
    sections: list[QualityEvaluationRead] = Field(default_factory=list)
    current: QualityEvaluationRead | None = None


class QualityWorkspaceRead(BaseModel):
    project_id: str
    book_id: str = ""
    chapters_total: int = 0
    chapters_evaluated: int = 0
    chapters_current: int = 0
    chapters: list[QualityChapterSummary]
    limitations: list[str] = Field(default_factory=list)


class QualityChapterDiscovery(BaseModel):
    chapter_id: str
    title: str | None = None
    source_path: str = ""
    revision: str
    has_current: bool = False
    current_model: str | None = None
    current_id: str | None = None
    compatible: bool = False
    eligibility: str = "missing"


class QualityCampaignCreate(RawModel):
    project_id: str | None = None
    book_id: str = ""
    book_root: str = ""
    mode: str = "missing"
    chapters: list[str] = Field(default_factory=list)
    model: str | None = None
    strategy: str = "direct"
    max_cost_usd: float = 0.0
    assessment_type: str = "prose"


class QualityCampaignRead(BaseModel):
    id: str
    project_id: str | None
    book_id: str
    book_root: str
    mode: str
    chapter_selection: list[str]
    fingerprints: dict[str, str]
    rubric_id: str
    rubric_version: int
    prompt_version: str
    model: str | None
    strategy: str = "direct"
    max_cost_usd: float = 0.0
    assessment_type: str = "prose"
    status: str
    total: int
    completed: int
    skipped: int
    failed: int
    remaining: int
    usage: dict[str, Any]
    costs_unknown: bool
    current_chapter: str | None
    error: str | None
    heartbeat_at: str | None
    created_at: str
    updated_at: str
    completed_at: str | None


class TechnicalClaimCreate(RawModel):
    project_id: str | None = None
    book_id: str = ""
    chapter_id: str = Field(min_length=1)
    source_path: str = ""
    source_revision: str = Field(min_length=1)
    source_start_line: int | None = None
    source_end_line: int | None = None
    anchor_method: str = "none"
    source_char_start: int | None = None
    source_char_end: int | None = None
    source_excerpt: str = ""
    claim_text: str = Field(min_length=1)
    normalized_assertion: str = ""
    claim_type: str
    epistemic_role: str
    assumptions: list[str] = Field(default_factory=list)
    qualifications: list[str] = Field(default_factory=list)
    extraction_method: str = "llm_extract_v1"
    model_id: str | None = None
    prompt_version: str = "1"
    quote_validated: bool = False
    campaign_id: str | None = None
    extraction_run_id: str | None = None


class TechnicalClaimRead(BaseModel):
    id: str
    project_id: str | None
    book_id: str
    chapter_id: str
    source_path: str
    source_revision: str
    source_start_line: int | None
    source_end_line: int | None
    source_excerpt: str
    claim_text: str
    normalized_assertion: str
    claim_type: str
    epistemic_role: str
    assumptions: list[str]
    qualifications: list[str]
    extraction_method: str
    model_id: str | None
    prompt_version: str
    extraction_status: str
    quote_validated: bool
    anchor_method: str = "none"
    source_char_start: int | None = None
    source_char_end: int | None = None
    campaign_id: str | None
    extraction_run_id: str | None = None
    derived_state: str = ""
    created_at: str


class TechnicalExtractionRunCreate(RawModel):
    campaign_id: str | None = None
    strategy: str = "whole_continuation"
    chapter_id: str = Field(min_length=1)
    region_ids: list[str] = Field(default_factory=list)
    requested_limit: int = 40
    returned_count: int = 0
    accepted_count: int = 0
    status: str = "NOT_RUN"
    input_tokens: int = 0
    output_tokens: int = 0
    model_id: str | None = None
    prompt_version: str = "1"
    source_revision: str = ""
    manifest_hash: str = ""
    error: str = ""
    duration_ms: int | None = None
    transport: str = ""


class TechnicalExtractionRunRead(BaseModel):
    id: str
    campaign_id: str | None
    strategy: str
    chapter_id: str
    region_ids: list = Field(default_factory=list)
    requested_limit: int
    returned_count: int
    accepted_count: int
    status: str
    input_tokens: int
    output_tokens: int
    model_id: str | None
    prompt_version: str
    source_revision: str
    manifest_hash: str
    error: str
    duration_ms: int | None = None
    transport: str = ""
    created_at: str


class TechnicalEvidenceCreate(RawModel):
    claim_id: str = Field(min_length=1)
    evidence_type: str = Field(min_length=1)
    source_location: str = Field(min_length=1)
    source_revision: str = ""
    source_span: str = ""
    evidence_excerpt: str = ""
    discovery_method: str = ""
    verification_method: str = ""
    verification_status: str = "NOT_RUN"
    limitations: str = ""


class TechnicalEvidenceRead(BaseModel):
    id: str
    claim_id: str
    evidence_type: str
    source_location: str
    source_revision: str
    source_span: str
    evidence_excerpt: str
    discovery_method: str
    verification_method: str
    verification_status: str
    limitations: str
    created_at: str


class TechnicalVerificationCreate(RawModel):
    claim_id: str = Field(min_length=1)
    evidence_id: str | None = None
    method: str
    status: str
    detail: str = ""
    spec_id: str = ""
    spec_version: int = 1
    model_id: str | None = None
    prompt_version: str = ""
    prompt_hash: str | None = None
    token_usage: str = "unknown"
    input_tokens: int | None = None
    output_tokens: int | None = None
    campaign_id: str | None = None


class TechnicalVerificationRead(BaseModel):
    id: str
    claim_id: str
    evidence_id: str | None
    method: str
    status: str
    detail: str
    spec_id: str
    spec_version: int
    model_id: str | None
    prompt_version: str
    prompt_hash: str | None
    token_usage: str
    input_tokens: int | None
    output_tokens: int | None
    campaign_id: str | None
    created_at: str


class TechnicalChapterAssessment(BaseModel):
    chapter_id: str
    title: str | None = None
    source_revision: str = ""
    claims_total: int = 0
    claims_source_verified: int = 0
    claims_unresolved: int = 0
    by_status: dict[str, int] = Field(default_factory=dict)
    by_method: dict[str, int] = Field(default_factory=dict)
    claims: list[TechnicalClaimRead] = Field(default_factory=list)


class TechnicalRegionRead(BaseModel):
    id: str
    chapter_id: str
    title: str
    source_path: str
    source_hash: str
    char_start: int
    char_end: int
    unit_hash: str
    parent_region_id: str | None
    depth: int
    source_kind: str


class TechnicalCoverageRead(BaseModel):
    id: str
    region_id: str
    campaign_id: str | None
    source_hash: str
    extractor_version: str
    model_id: str | None
    prompt_version: str
    requested_limit: int
    returned_count: int
    status: str
    limit_reached: bool
    truncated: bool
    error: str
    created_at: str


class TechnicalRequirementCreate(RawModel):
    claim_id: str = Field(min_length=1)
    requirement_key: str = Field(min_length=1)
    label: str = ""
    requirement_type: str = ""
    acceptance_rule: str = ""
    rationale: str = ""
    spec_version: int = 1
    applicability: str = "UNDETERMINED"
    applicability_reason: str = ""
    campaign_id: str | None = None


class TechnicalRequirementRead(BaseModel):
    id: str
    claim_id: str
    requirement_key: str
    label: str
    requirement_type: str
    acceptance_rule: str
    rationale: str
    spec_version: int
    applicability: str
    applicability_reason: str
    satisfaction: str
    satisfaction_detail: str
    waived_reason: str
    campaign_id: str | None
    created_at: str


class TechnicalRequirementLinkCreate(RawModel):
    requirement_id: str
    evidence_id: str | None = None
    relation: str = "satisfies"
    note: str = ""


class TechnicalClaimLinkCreate(RawModel):
    from_claim_id: str
    to_claim_id: str
    relation: str = "depends_on"
    note: str = ""


class TechnicalGapCreate(RawModel):
    project_id: str | None = None
    book_id: str = ""
    chapter_id: str = Field(min_length=1)
    claim_id: str | None = None
    requirement_id: str | None = None
    gap_type: str
    title: str = ""
    detail: str = ""
    searched_scope: str = ""
    priority_rationale: str = ""
    campaign_id: str | None = None


class TechnicalGapRead(BaseModel):
    id: str
    project_id: str | None
    book_id: str
    chapter_id: str
    claim_id: str | None
    requirement_id: str | None
    gap_type: str
    title: str
    detail: str
    searched_scope: str
    status: str
    priority_rationale: str
    campaign_id: str | None
    created_at: str


class TechnicalObjectiveCreate(RawModel):
    project_id: str | None = None
    book_id: str = ""
    chapter_id: str = Field(min_length=1)
    statement: str = Field(min_length=1)
    source: str = "inferred"
    status: str = "proposed"


class TechnicalObjectiveRead(BaseModel):
    id: str
    project_id: str | None
    book_id: str
    chapter_id: str
    statement: str
    source: str
    status: str
    created_at: str


class TechnicalObjectiveClaimCreate(RawModel):
    objective_id: str
    claim_id: str
    role: str = "supports"


class QualityEvaluationCreate(RawModel):
    project_id: str | None = None
    book_id: str = ""
    chapter_id: str = Field(min_length=1)
    source_path: str = ""
    chapter_revision: str = Field(min_length=1)
    rubric_id: str = "manuscript-prose-v1"
    rubric_version: int = 1
    prompt_version: str = "1"
    requested_model: str | None = None
    actual_model: str | None = None
    status: str = "CURRENT"
    overall: float | None = None
    aggregation_method: str = "mean_equal_weights_v1"
    dimensions: dict[str, QualityDimensionRead]
    findings: list[dict[str, Any]] = Field(default_factory=list)
    uncertainty: str = ""
    limitations: list[str] = Field(default_factory=list)
    execution: dict[str, Any] = Field(default_factory=dict)
    previous_evaluation_id: str | None = None
    supersedes: str | None = None
    workbench_url: str | None = None
    section_id: str | None = None
    section_title: str | None = None
    char_span: list[Any] = Field(default_factory=list)
    section_sha: str | None = None
    campaign_id: str | None = None
    strategy: str = "direct"


class QualityReviewCreate(RawModel):
    evaluation_id: str | None = None
    finding_id: str = Field(min_length=1)
    decision: str = "ACCEPT"
    reason: str = ""
    reviewer: str = ""
    source_digest: str = ""


class QualityReviewRead(BaseModel):
    id: str
    evaluation_id: str | None
    finding_id: str
    decision: str
    reason: str = ""
    reviewer: str = ""
    source_digest: str = ""
    source_status: str = "CURRENT"
    created_at: str


class ArtifactLoadFinding(RawModel):
    family: str = "EXPOSITORY_OVERLOAD"
    subtype: str = "EXPO_COMPRESSION"
    severity: str = "UNASSESSED"
    priority: str = "LOW"
    status: str = "MECHANICALLY_FLAGGED"
    chapter: str = ""
    section_id: str | None = None
    start_line: int = 0
    end_line: int = 0
    fingerprint: str = ""
    main_explanation: str = ""
    diagnosis: str = ""
    quote: str = ""
    proposed_strategy: str = "REORDER_EXPLANATION"
    detector_version: str = "expo-v1"
    model: str | None = None
    confidence: float | None = None


class ArtifactLoadCreate(RawModel):
    project_id: str | None = None
    book_id: str = ""
    chapter_id: str = Field(min_length=1)
    source_path: str = ""
    chapter_revision: str = Field(min_length=1)
    status: str = "CURRENT"
    eligible_words: int = Field(ge=0)
    evaluated_units: int = Field(ge=0)
    coverage_mechanical: float = Field(ge=0.0, le=1.0)
    coverage_semantic: float = Field(ge=0.0, le=1.0)
    findings: list[dict[str, Any]] = Field(default_factory=list)
    detector_version: str = "expo-v1"
    limitations: list[str] = Field(default_factory=list)
    execution: dict[str, Any] = Field(default_factory=dict)
    previous_observation_id: str | None = None
    supersedes: str | None = None
    workbench_url: str | None = None
    baseline_eligible_words: int = Field(ge=0, default=0)
    revised_eligible_words: int = Field(ge=0, default=0)


class ArtifactLoadRead(BaseModel):
    id: str
    project_id: str | None
    book_id: str = ""
    chapter_id: str
    source_path: str = ""
    chapter_revision: str
    aggregation_version: str
    detector_version: str
    status: str
    derived_state: str = ""
    assessment_state: str = ""
    assessment_policy: str = ""
    eligible_words: int
    evaluated_units: int
    total_candidates: int
    confirmed: int
    high: int
    medium: int
    low: int
    unreviewed: int
    invalid_evidence: int
    affected_regions: int
    findings_per_1k: float | None = None
    findings_per_100_units: float | None = None
    region_rate: float | None = None
    coverage_mechanical: float
    coverage_semantic: float
    weighted_load: float | None = None
    mechanical_pressure: float | None = None
    baseline_eligible_words: int
    revised_eligible_words: int
    findings: list[dict[str, Any]]
    regions: list[dict[str, Any]]
    limitations: list[str]
    execution: dict[str, Any]
    previous_observation_id: str | None
    supersedes: str | None
    workbench_url: str | None
    workbench_link: str | None = None
    compatible_basis: str = ""
    created_at: str


class ArtifactLoadChapterSummary(BaseModel):
    chapter_id: str
    observations: list[ArtifactLoadRead]
    current: ArtifactLoadRead | None = None


class ArtifactLoadWorkspaceRead(BaseModel):
    project_id: str
    book_id: str = ""
    chapters_total: int = 0
    chapters_observed: int = 0
    chapters_current: int = 0
    chapters: list[ArtifactLoadChapterSummary]
    limitations: list[str] = Field(default_factory=list)


class OutcomeRead(BaseModel):
    id: str
    name: str
    description: str
    status: str
    url: str | None
    notes: str


class ProjectRead(BaseModel):
    id: str
    name: str
    description: str
    kind: ProjectKind
    status: ProjectStatus
    priority: int
    pinned: bool
    archived: bool
    display_order: int
    current_milestone: str
    next_action: str
    notes: str
    last_activity_at: str | None
    created_at: str
    updated_at: str
    repositories: list[RepositoryRead] = Field(default_factory=list)
    book: BookRead | None = None
    outcomes: list[OutcomeRead] = Field(default_factory=list)
    applications: list[dict[str, str]] = Field(default_factory=list)
    latest_checkpoint: CheckpointRead | None = None
    open_task_count: int = 0
    pending_recommendation_count: int = 0
    origin: str = "curated"


class ProjectDetail(ProjectRead):
    repository_action: ActionState | None = None
    inspect_project_id: str | None = None
    checkpoints: list[CheckpointRead] = Field(default_factory=list)
    tasks: list[TaskRead] = Field(default_factory=list)
    decisions: list[DecisionRead] = Field(default_factory=list)
    recommendations: list[RecommendationRead] = Field(default_factory=list)
    activity: list[ActivityRead] = Field(default_factory=list)
    adapters: list["AdapterRead"] = Field(default_factory=list)


class AdapterRead(BaseModel):
    id: str
    adapter: str
    application_id: str | None
    application_name: str | None = None
    project_id: str | None = None
    project_name: str | None = None
    available: bool
    capabilities: list[str]
    detail: str
    error: str | None
    last_checked_at: str | None
    stale_after_seconds: int
    stale: bool = False


class BriefingItem(BaseModel):
    rank: int
    title: str
    project_id: str | None = None
    project_name: str | None = None
    rationale: str
    provenance: str
    evidence: list[str] = Field(default_factory=list)
    source: str | None = None


class BriefingRead(BaseModel):
    id: str
    created_at: str
    mode: str
    provider: str | None
    model: str | None
    status: str
    content: str
    items: list[BriefingItem]
    observations: list[dict[str, Any]]
    error: str | None


class BriefingRequest(RawModel):
    use_ai: bool = False


class SettingsPatch(RawModel):
    discovery: dict[str, Any] | None = None
    editor: dict[str, Any] | None = None
    browser: dict[str, Any] | None = None
    processes: dict[str, Any] | None = None
    adapters: dict[str, Any] | None = None
    retention: dict[str, Any] | None = None
    ai: dict[str, Any] | None = None
    startup: dict[str, Any] | None = None
    scripts: dict[str, Any] | None = None
    ui: dict[str, Any] | None = None


class SettingsRead(BaseModel):
    discovery: dict[str, Any]
    editor: dict[str, Any]
    browser: dict[str, Any]
    processes: dict[str, Any]
    adapters: dict[str, Any]
    retention: dict[str, Any]
    ai: dict[str, Any]
    startup: dict[str, Any]
    scripts: dict[str, Any]
    ui: dict[str, Any]
    discovery_roots: list[dict[str, Any]]
    ai_configured: bool
    ai_key_present: bool


class DiscoveryRootCreate(RawModel):
    path: str
    enabled: bool = True

    @field_validator("path")
    @classmethod
    def check_path(cls, value: str) -> str:
        return normalize_absolute_path(value, field="discovery root")


class DiscoveryRootRead(BaseModel):
    path: str
    enabled: bool
    added_at: str


class DiscoveryRootUpdate(RawModel):
    path: str
    enabled: bool = True

    @field_validator("path")
    @classmethod
    def check_path(cls, value: str) -> str:
        return normalize_absolute_path(value, field="discovery root")


class IntegrationActionRead(BaseModel):
    id: str
    title: str
    description: str
    risk: str
    capability: str
    approval_required: bool
    side_effect: str
    parameters_schema: dict[str, Any]
    enabled: bool
    unavailable_reason: str | None


class IntegrationRead(BaseModel):
    application_id: str
    name: str
    adapter: str
    protocol_version: str
    mode: str
    enabled: bool
    available: bool
    detail: str
    error: str | None
    capabilities: list[str]
    actions: list[IntegrationActionRead]
    last_checked_at: str | None
    resource_counts: dict[str, int]
    repository_path: str | None
    config: dict[str, Any] = Field(default_factory=dict)
    repositories: list[dict[str, str]] = Field(default_factory=list)


class IntegrationConfigUpdate(RawModel):
    adapter_config: dict[str, Any]
    adapter_enabled: bool | None = None


class IntegrationDecisionRead(BaseModel):
    id: str
    application_id: str
    resource_type: str
    external_id: str
    decision: str
    reason: str
    sync_state: str
    source_decision_id: str | None
    decided_at: str
    created_at: str


class IntegrationRecordRead(BaseModel):
    id: str
    application_id: str
    application_name: str | None
    resource_type: str
    external_id: str
    title: str
    summary: str
    state: str
    project_id: str | None
    project_name: str | None
    source_version: str | None
    source_timestamp: str | None
    observed_at: str
    stale_after_seconds: int
    stale: bool
    current: bool
    evidence: list[str]
    data: dict[str, Any]
    local_decision: IntegrationDecisionRead | None
    decision_options: list[str]


class IntegrationResourcePatch(RawModel):
    project_id: str | None = None


class IntegrationDecisionCreate(RawModel):
    decision: str = Field(min_length=1, max_length=40)
    reason: str = Field(default="", max_length=4000)


class IntegrationExecutionCreate(RawModel):
    parameters: dict[str, Any] = Field(default_factory=dict)
    confirm: bool = False


class IntegrationExecutionRead(BaseModel):
    id: str
    application_id: str
    application_name: str | None
    action_id: str
    parameters: dict[str, Any]
    status: str
    risk: str
    approval_required: bool
    approved_at: str | None
    started_at: str | None
    ended_at: str | None
    exit_code: int | None
    output: str
    error: str | None
    result: dict[str, Any]
    artifact_ref: str | None
    created_at: str


class InboxItemRead(BaseModel):
    id: str
    source_application: str
    source_name: str
    item_type: str
    title: str
    summary: str
    project_id: str | None
    project_name: str | None
    priority: int
    priority_label: str
    evidence: list[str]
    observed_at: str
    state: str
    actions: list[str]
    target_path: str
    resource_id: str | None
    decision_state: str


class SearchResultRead(BaseModel):
    id: str
    source: str
    source_id: str
    title: str
    subtitle: str
    project_id: str | None
    target_path: str
    observed_at: str | None


class HealthRead(BaseModel):
    status: str
    version: str
    database: str
    schema_version: int
    ai_enabled: bool
    monitor_enabled: bool


class ScanRead(BaseModel):
    scan_id: str | None = None
    status: str
    running: bool
    started_at: str | None = None
    finished_at: str | None = None
    roots: list[str] = Field(default_factory=list)
    counts: dict[str, int] = Field(default_factory=dict)
    errors: list[dict[str, str]] = Field(default_factory=list)
    truncated: bool = False
    cancelled: bool = False
    scanned_directories: int = 0
    elapsed_seconds: float | None = None
    candidate_count: int | None = None
    excluded_count: int | None = None
    skipped_links: list[str] = Field(default_factory=list)
    error: str | None = None
    repos_discovered: int | None = None
    repos_indexed: int | None = None
    commits_new: int | None = None
    backfill_pending: int | None = None
    repositories_missing: int | None = None
    total_repos: int | None = None
    total_commits: int | None = None


# ------------------------------------------------------- git activity (MC-ACTIVITY-01)
class GitRootCreate(RawModel):
    path: str
    name: str = Field(default="", max_length=120)
    category: str = Field(default="software", max_length=60)
    enabled: bool = True

    @field_validator("path")
    @classmethod
    def check_path(cls, value: str) -> str:
        return normalize_absolute_path(value, field="activity root")


class GitRootUpdate(RawModel):
    name: str | None = Field(default=None, max_length=120)
    category: str | None = Field(default=None, max_length=60)
    enabled: bool | None = None
    git_enabled: bool | None = None


class GitRootRead(BaseModel):
    path: str
    name: str
    category: str
    enabled: bool
    git_enabled: bool
    added_at: str | None = None
    last_git_sync_at: str | None = None
    last_git_error: str | None = None


class GitRepoRead(BaseModel):
    id: str
    root_path: str
    path: str
    name: str
    branch: str | None = None
    head_sha: str | None = None
    accessible: bool = True
    is_bare: bool = False
    is_shallow: bool = False
    last_indexed_at: str | None = None
    backfill_complete: bool = False
    total_commits: int = 0
    has_agents: bool = False
    has_description: bool = False
    context_status: str = "missing"
    error: str | None = None


class GitCommitRead(BaseModel):
    repo_id: str
    repo_name: str
    repo_path: str
    root_path: str
    sha: str
    short_sha: str
    subject: str
    author_name: str
    author_email: str
    author_ts: int = 0
    committer_ts: int = 0
    committer_tz: str = ""
    parents: list[str] = Field(default_factory=list)
    branches: list[str] = Field(default_factory=list)
    files_changed: int = 0
    insertions: int = 0
    deletions: int = 0
    is_merge: bool = False
    is_root: bool = False
    reachable: bool = True
    review_count: int = 0
    review_status: str = "awaiting"


class GitTimelineRead(BaseModel):
    items: list[GitCommitRead]
    total: int
    partial: bool
    limit: int
    offset: int


class GitSummaryRead(BaseModel):
    commits_today: int = 0
    projects_today: int = 0
    commits_week: int = 0
    commits_reviewed: int = 0
    commits_indexed: int = 0
    repos_indexed: int = 0
    backfill_pending: int = 0
    repositories_missing: int = 0
    latest_commit_ts: int = 0
    last_scan_finished_at: str | None = None
    complete: bool = True
    generated_at: str


class GitReviewCreate(RawModel):
    repo_id: str = Field(min_length=1, max_length=120)
    sha: str | None = Field(default=None, max_length=64)
    commit_shas: list[str] | None = None
    base_sha: str | None = Field(default=None, max_length=64)
    target_sha: str | None = Field(default=None, max_length=64)
    model: str = Field(default="", max_length=200)
    profile: str = Field(default="code", max_length=20)
    daily_date: str | None = Field(default=None, max_length=10)
    daily_timezone: str | None = Field(default=None, max_length=80)
    daily_mode: str | None = Field(default=None, max_length=20)

    @field_validator("daily_date")
    @classmethod
    def check_daily_date(cls, value: str | None) -> str | None:
        if value is None:
            return None
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", value.strip()):
            raise ValueError("daily_date must be ISO YYYY-MM-DD")
        return value.strip()

    @field_validator("daily_mode")
    @classmethod
    def check_daily_mode(cls, value: str | None) -> str | None:
        if value is None:
            return None
        normalized = value.strip().lower()
        if normalized == "explanation":
            normalized = "explain"
        if normalized not in {"explain", "review"}:
            raise ValueError("daily_mode must be explain or review")
        return normalized


class GitDailyPromptRequest(RawModel):
    repo_id: str = Field(min_length=1, max_length=120)
    date: str = Field(min_length=10, max_length=10)
    timezone: str = Field(default="Europe/Dublin", max_length=80)
    mode: str = Field(default="review", max_length=20)
    profile: str = Field(default="code", max_length=20)

    @field_validator("date")
    @classmethod
    def check_date(cls, value: str) -> str:
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", (value or "").strip()):
            raise ValueError("date must be ISO YYYY-MM-DD")
        return value.strip()

    @field_validator("mode")
    @classmethod
    def check_mode(cls, value: str) -> str:
        normalized = (value or "review").strip().lower()
        if normalized == "explanation":
            normalized = "explain"
        if normalized not in {"explain", "review"}:
            raise ValueError("mode must be explain or review")
        return normalized


class GitDailyReviewRequest(RawModel):
    repo_id: str = Field(min_length=1, max_length=120)
    date: str = Field(min_length=10, max_length=10)
    timezone: str = Field(default="Europe/Dublin", max_length=80)
    mode: str = Field(default="review", max_length=20)
    profile: str = Field(default="code", max_length=20)
    model: str = Field(default="", max_length=200)

    @field_validator("date")
    @classmethod
    def check_date(cls, value: str) -> str:
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", (value or "").strip()):
            raise ValueError("date must be ISO YYYY-MM-DD")
        return value.strip()

    @field_validator("mode")
    @classmethod
    def check_mode(cls, value: str) -> str:
        normalized = (value or "review").strip().lower()
        if normalized == "explanation":
            normalized = "explain"
        if normalized not in {"explain", "review"}:
            raise ValueError("mode must be explain or review")
        return normalized


class GitDailyProjectRead(BaseModel):
    repo_id: str
    repo_name: str
    date: str
    timezone: str
    start_ts: int
    end_ts: int
    commit_count: int
    insertions: int
    deletions: int
    files_changed: int
    files_changed_distinct: int | None = None
    files_changed_estimated: bool = True
    first_ts: int
    last_ts: int
    backfill_complete: bool
    index_complete: bool
    coverage_warning: str | None = None
    snapshot_fingerprint: str
    commit_shas: list[str] = Field(default_factory=list)
    review_status: str = "not_reviewed"
    review_id: str | None = None
    review_mode: str | None = None
    review_verdict: str | None = None
    review_completed_at: str | None = None
    review_stale: bool = False
    review_count: int = 0


class GitDailyProjectsRead(BaseModel):
    date: str
    timezone: str
    start_ts: int
    end_ts: int
    total_commits: int
    total_repos: int
    projects: list[GitDailyProjectRead]
    partial: bool
    backfill_pending: int


class GitReviewRead(BaseModel):
    id: str
    repo_id: str
    review_type: str
    commit_sha: str | None = None
    base_sha: str | None = None
    target_sha: str | None = None
    commit_shas: list[str] = Field(default_factory=list)
    reviewer_type: str
    requested_model: str
    observed_model: str | None = None
    model_route: str = ""
    profile: str = "code"
    status: str
    verdict: str | None = None
    findings: list[dict[str, Any]] = Field(default_factory=list)
    summary: str = ""
    tests: dict[str, Any] = Field(default_factory=dict)
    architecture: dict[str, Any] = Field(default_factory=dict)
    limitations: list[str] = Field(default_factory=list)
    prompt_hash: str = ""
    diff_hash: str = ""
    context_fingerprint: str = ""
    evidence_coverage: dict[str, Any] = Field(default_factory=dict)
    usage_info: dict[str, Any] = Field(default_factory=dict)
    error: str | None = None
    created_at: str
    completed_at: str | None = None
    feedback: list[dict[str, Any]] = Field(default_factory=list)


class GitReviewFeedbackCreate(RawModel):
    rating: str = Field(min_length=1, max_length=40)
    detail: str = Field(default="", max_length=4000)


# --------------------------------------------------- cultivation (MC-CULTIVATION-01)
CultivationMeasurementType = str
CultivationGoalState = str


class CultivationStageDef(BaseModel):
    id: str
    label: str
    color: str = "grey"


class CultivationRankDef(BaseModel):
    id: str
    name: str
    concept: str = ""
    requires: dict[str, Any] = Field(default_factory=dict)


class CultivationConfig(BaseModel):
    stages: list[CultivationStageDef] = Field(default_factory=list)
    ranks: list[CultivationRankDef] = Field(default_factory=list)


class CultivationGoalCreate(RawModel):
    id: str | None = None
    name: str = Field(min_length=1, max_length=120)
    description: str = ""
    category: str = Field(default="general", max_length=60)
    unit: str = Field(default="items", max_length=60)
    target_value: float = Field(default=100)
    measurement_type: str = Field(default="count", max_length=40)
    baseline_value: float | None = None
    baseline_note: str = ""
    baseline_provenance: str = Field(default="none", max_length=20)
    qualifying_stage: str = Field(default="published", max_length=60)
    window_days: int | None = Field(default=None, ge=1, le=3650)
    recurring_mode: str = Field(default="daily", max_length=20)
    priority: int = 100
    state: str = Field(default="active", max_length=20)
    pinned: bool = False
    pin_order: int = 100
    privacy: str = Field(default="standard", max_length=20)
    completion_criteria: str = ""
    milestones: list[float] | None = None
    dependencies: list[str] = Field(default_factory=list)
    evidence_source: str = Field(default="manual", max_length=60)
    skill_id: str | None = None


class CultivationGoalUpdate(RawModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    description: str | None = None
    category: str | None = Field(default=None, max_length=60)
    unit: str | None = Field(default=None, max_length=60)
    target_value: float | None = None
    measurement_type: str | None = Field(default=None, max_length=40)
    baseline_value: float | None = None
    baseline_note: str | None = None
    baseline_provenance: str | None = Field(default=None, max_length=20)
    qualifying_stage: str | None = Field(default=None, max_length=60)
    window_days: int | None = Field(default=None, ge=1, le=3650)
    recurring_mode: str | None = Field(default=None, max_length=20)
    priority: int | None = None
    state: str | None = Field(default=None, max_length=20)
    pinned: bool | None = None
    pin_order: int | None = None
    privacy: str | None = Field(default=None, max_length=20)
    completion_criteria: str | None = None
    milestones: list[float] | None = None
    dependencies: list[str] | None = None
    evidence_source: str | None = Field(default=None, max_length=60)
    skill_id: str | None = None


class CultivationProgress(BaseModel):
    current: float | None = None
    target: float
    unit: str
    percent: float | None = None
    unknown_reason: str | None = None
    achieved: bool = False
    estimate_label: str | None = None
    item_count: int = 0
    pipeline: dict[str, int] = Field(default_factory=dict)
    milestones_reached: list[float] = Field(default_factory=list)
    next_milestone: float | None = None
    live_observed: float | None = None
    live_sync_at: str | None = None
    live_stale: bool = False
    disagreement: str | None = None


class CultivationGoalRead(BaseModel):
    id: str
    name: str
    description: str
    category: str
    unit: str
    target_value: float
    measurement_type: str
    baseline_value: float | None
    baseline_note: str
    baseline_provenance: str
    qualifying_stage: str
    window_days: int | None
    recurring_mode: str = "daily"
    priority: int
    state: str
    pinned: bool
    pin_order: int
    privacy: str
    completion_criteria: str
    milestones: list[float]
    dependencies: list[str]
    evidence_source: str
    skill_id: str | None = None
    skill_name: str | None = None
    created_at: str
    updated_at: str
    progress: CultivationProgress


class CultivationItemCreate(RawModel):
    id: str | None = None
    title: str = Field(min_length=1, max_length=300)
    item_type: str = Field(default="work", max_length=60)
    notes: str = ""
    tags: list[str] = Field(default_factory=list)
    provenance: str = Field(default="unclassified", max_length=40)
    source_application: str | None = None
    source_project_id: str | None = None
    source_ref: str | None = None
    goal_ids: list[str] = Field(default_factory=list)
    stage: str = Field(default="idea", max_length=60)


class CultivationItemUpdate(RawModel):
    title: str | None = Field(default=None, min_length=1, max_length=300)
    item_type: str | None = Field(default=None, max_length=60)
    notes: str | None = None
    tags: list[str] | None = None
    provenance: str | None = Field(default=None, max_length=40)
    source_application: str | None = None
    source_project_id: str | None = None
    source_ref: str | None = None


class CultivationMembershipRead(BaseModel):
    item_id: str
    goal_id: str
    goal_name: str | None = None
    stage: str
    evidence_status: str
    quality_evidence: dict[str, Any] = Field(default_factory=dict)
    qualified: bool
    qualified_at: str | None
    completed_at: str | None
    created_at: str
    updated_at: str


class CultivationItemRead(BaseModel):
    id: str
    title: str
    item_type: str
    notes: str
    tags: list[str]
    provenance: str
    source_application: str | None
    source_project_id: str | None
    source_project_name: str | None = None
    source_ref: str | None
    created_at: str
    updated_at: str
    memberships: list[CultivationMembershipRead] = Field(default_factory=list)


class CultivationStageUpdate(RawModel):
    stage: str = Field(min_length=1, max_length=60)
    note: str = ""
    evidence_ref: str | None = None


class CultivationQualifyUpdate(RawModel):
    qualified: bool = True
    quality_evidence: dict[str, Any] = Field(default_factory=dict)
    note: str = ""


class CultivationMeasurementCreate(RawModel):
    value: float
    observed_at: str | None = None
    note: str = Field(default="", max_length=2000)
    source: str = Field(default="manual", max_length=60)


class CultivationMeasurementRead(BaseModel):
    id: str
    goal_id: str
    value: float
    observed_at: str
    note: str
    source: str
    created_at: str


class CultivationEventRead(BaseModel):
    id: str
    goal_id: str | None
    item_id: str | None
    item_title: str | None = None
    event_type: str
    from_value: str | None
    to_value: str | None
    note: str
    evidence_ref: str | None
    occurred_at: str | None
    created_at: str


class CultivationEvidenceCreate(RawModel):
    item_id: str | None = None
    kind: str = Field(default="reference", max_length=60)
    reference: str = Field(default="", max_length=2000)
    note: str = Field(default="", max_length=4000)
    verified: bool = False


class CultivationEvidenceRead(BaseModel):
    id: str
    goal_id: str | None
    item_id: str | None
    kind: str
    reference: str
    note: str
    verified: bool
    created_at: str


class CultivationRankStatus(BaseModel):
    id: str
    name: str
    concept: str
    qualified: bool
    requires: dict[str, Any]


class CultivationHudGoal(BaseModel):
    id: str
    name: str
    unit: str
    state: str
    privacy: str
    progress: CultivationProgress


class CultivationHudRead(BaseModel):
    primary: CultivationHudGoal | None
    pinned: list[CultivationHudGoal]
    rank: CultivationRankStatus | None
    recent_completions: list[CultivationEventRead]
    generated_at: str
    cycle: "CultivationCycleRead | None" = None
    pinned_skills: list["CultivationSkillRead"] = Field(default_factory=list)


class CultivationSkillCreate(RawModel):
    id: str | None = None
    name: str = Field(min_length=1, max_length=120)
    icon: str = Field(default="sprout", max_length=40)
    category: str = Field(default="general", max_length=60)
    description: str = ""
    pinned: bool = False
    pin_order: int = 100
    state: str = Field(default="active", max_length=20)


class CultivationSkillUpdate(RawModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    icon: str | None = Field(default=None, max_length=40)
    category: str | None = Field(default=None, max_length=60)
    description: str | None = None
    pinned: bool | None = None
    pin_order: int | None = None
    state: str | None = Field(default=None, max_length=20)


class CultivationSkillGoalRead(BaseModel):
    id: str
    name: str
    unit: str
    state: str
    progress: CultivationProgress


class CultivationSkillRead(BaseModel):
    id: str
    name: str
    icon: str
    category: str
    description: str
    pinned: bool
    pin_order: int
    state: str
    created_at: str
    updated_at: str
    goals_total: int = 0
    goals_achieved: int = 0
    item_completions: int = 0
    goals: list[CultivationSkillGoalRead] = Field(default_factory=list)


class CultivationProjectLinkRead(BaseModel):
    id: str
    name: str


class CultivationRepoStateRead(BaseModel):
    repo_id: str
    repo_uid: str
    name: str
    path: str | None = None
    root_path: str | None = None
    branch: str | None = None
    head_sha: str | None = None
    accessible: bool = True
    indexed: bool = False
    total_commits: int = 0
    first_commit_ts: int | None = None
    last_commit_ts: int | None = None
    backfill_complete: bool = False
    last_indexed_at: str | None = None
    has_agents: bool = False
    has_description: bool = False
    context_status: str = "missing"
    projects: list[CultivationProjectLinkRead] = Field(default_factory=list)
    qualification: str = "discovered"
    lifecycle_stage: str | None = None
    classification: str = "unclassified"
    rationale: str = ""
    evidence: dict[str, Any] = Field(default_factory=dict)
    decided_by: str = "undecided"
    decided_at: str | None = None
    last_seen_at: str | None = None
    created_at: str
    updated_at: str
    recent_commits: int = 0
    review_count: int = 0
    origin: str = "activity"
    url: str | None = None
    description: str | None = None
    visibility: str | None = None
    language: str | None = None
    private: bool = False
    fork: bool = False
    pushed_at: str | None = None
    missing: bool = False


class CultivationRepoClassify(RawModel):
    classification: str | None = Field(default=None, max_length=40)
    lifecycle_stage: str | None = Field(default=None, max_length=40)
    qualification: str | None = Field(default=None, max_length=40)
    rationale: str = Field(default="", max_length=2000)
    evidence: dict[str, Any] | None = None
    goal_id: str | None = None
    completed_at: str | None = None


class CultivationRepoBulk(RawModel):
    repo_ids: list[str] = Field(default_factory=list, max_length=500)
    qualification: str = Field(min_length=1, max_length=40)
    rationale: str = Field(min_length=1, max_length=2000)
    goal_id: str | None = None


class CultivationAppCreate(RawModel):
    id: str | None = None
    name: str = Field(min_length=1, max_length=200)
    description: str = ""
    lifecycle_stage: str = Field(default="idea", max_length=40)
    notes: str = ""
    repo_ids: list[str] = Field(default_factory=list, max_length=50)


class CultivationAppUpdate(RawModel):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    lifecycle_stage: str | None = Field(default=None, max_length=40)
    notes: str | None = None


class CultivationAppRepoRead(BaseModel):
    repo_id: str
    name: str
    path: str | None
    qualification: str
    accessible: bool


class CultivationAppMembershipRead(BaseModel):
    goal_id: str
    goal_name: str | None
    stage: str
    completed_at: str | None
    qualified: bool
    evidence_status: str


class CultivationAppRead(BaseModel):
    id: str
    name: str
    description: str
    lifecycle_stage: str
    release_evidence: dict[str, Any] = Field(default_factory=dict)
    completed_at: str | None
    notes: str
    created_at: str
    updated_at: str
    repos: list[CultivationAppRepoRead] = Field(default_factory=list)
    memberships: list[CultivationAppMembershipRead] = Field(default_factory=list)


class CultivationAppRepoAdd(RawModel):
    repo_id: str = Field(min_length=1, max_length=120)


class CultivationAppRelease(RawModel):
    lifecycle: str = Field(default="released", max_length=40)
    evidence: dict[str, Any] = Field(default_factory=dict)
    completed_at: str | None = None
    goal_id: str | None = None
    note: str = Field(default="", max_length=2000)


class CultivationAppUnrelease(RawModel):
    note: str = Field(default="", max_length=2000)


class CultivationSourceCreate(RawModel):
    id: str | None = None
    name: str = Field(min_length=1, max_length=120)
    kind: str = Field(default="hugo_blog", max_length=40)
    skill_id: str | None = None
    goal_id: str | None = None
    path: str | None = None
    config: dict[str, Any] = Field(default_factory=dict)


class CultivationSourceUpdate(RawModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    path: str | None = None
    skill_id: str | None = None
    goal_id: str | None = None
    config: dict[str, Any] | None = None


class CultivationSourceRead(BaseModel):
    id: str
    name: str
    kind: str
    skill_id: str | None
    goal_id: str | None
    path: str
    config: dict[str, Any]
    last_sync_at: str | None
    last_status: str
    last_error: str | None
    fingerprint: str
    observed: dict[str, Any]
    created_at: str
    updated_at: str


class CultivationSourceSyncRead(BaseModel):
    source_id: str
    status: str
    observed: dict[str, Any]
    stale: bool
    error: str | None = None
    goal_id: str | None = None
    current: float | None = None
    new_items: int = 0
    fingerprint_changed: bool = True


class CultivationCycleDayRead(BaseModel):
    day: int | None
    mode: str
    length_days: int
    past_length: bool = False
    label: str


class CultivationCycleFocusRead(BaseModel):
    goal_id: str
    goal_name: str
    completions_in_window: int | None
    started_in_window: int | None = None
    current: float | None


class CultivationCycleProgressRead(BaseModel):
    window: dict[str, str] | None
    focus: list[CultivationCycleFocusRead] = Field(default_factory=list)


class CultivationCycleCreate(RawModel):
    number: int | None = None
    name: str = Field(default="", max_length=120)
    length_days: int = Field(default=100, ge=1, le=3650)
    start_date: str | None = None
    snapshot_day: int | None = Field(default=None, ge=1)
    snapshot_note: str = ""
    state: str = Field(default="active", max_length=20)
    notes: str = ""
    focus_goal_ids: list[str] = Field(default_factory=list)


class CultivationCycleUpdate(RawModel):
    name: str | None = Field(default=None, max_length=120)
    length_days: int | None = Field(default=None, ge=1, le=3650)
    start_date: str | None = None
    snapshot_day: int | None = Field(default=None, ge=1)
    snapshot_note: str | None = None
    state: str | None = Field(default=None, max_length=20)
    notes: str | None = None


class CultivationCycleFocusUpdate(RawModel):
    goal_ids: list[str] = Field(default_factory=list, max_length=50)


class CultivationCycleRead(BaseModel):
    id: str
    number: int
    name: str
    length_days: int
    start_date: str | None
    snapshot_day: int | None
    snapshot_note: str
    state: str
    notes: str
    created_at: str
    updated_at: str
    day: CultivationCycleDayRead
    focus_goal_ids: list[str] = Field(default_factory=list)
    progress: CultivationCycleProgressRead


class CandidateRead(RepositoryRead):
    pass


class ScriptStatusUpdate(RawModel):
    status: str = Field(min_length=1, max_length=40)
    note: str = Field(default="", max_length=2000)
    completed_at: str | None = None


class ScriptArchiveUpdate(RawModel):
    archived: bool
    note: str = Field(default="", max_length=2000)


class ScriptBulkUpdate(RawModel):
    script_ids: list[str] = Field(min_length=1, max_length=200)
    status: str = Field(min_length=1, max_length=40)
    note: str = Field(default="", max_length=2000)
    completed_at: str | None = None
    as_historical: bool = False


class ScriptLibraryMigrate(RawModel):
    source_key: str = Field(min_length=1, max_length=1024)
    dest_key: str = Field(min_length=1, max_length=1024)
    dry_run: bool = True


class ScriptRelationshipConfirm(RawModel):
    source_id: str = Field(min_length=1, max_length=80)
    target_id: str = Field(min_length=1, max_length=80)
    kind: str = Field(min_length=1, max_length=40)
    confirmed: bool = True
    note: str = Field(default="", max_length=2000)


class ScriptMigrationApprove(RawModel):
    expected_hash: str = Field(min_length=1, max_length=128)


class ScriptMigrationApply(RawModel):
    expected_hash: str = Field(min_length=1, max_length=128)


class ScriptBatchCreate(RawModel):
    scope: str = Field(default="missing", min_length=1, max_length=20)
    script_ids: list[str] = Field(default_factory=list, max_length=2000)
    status: str | None = None
    model: str = Field(default="", max_length=200)
    force: bool = False


class ScriptBatchStep(RawModel):
    limit: int = Field(default=1, ge=1, le=5)


class ScriptTagSet(RawModel):
    tags: list[str] = Field(min_length=1, max_length=8)
    origin: str = "user"


class ScriptCandidateCreate(RawModel):
    title: str = Field(min_length=1, max_length=200)
    content: str = Field(min_length=1, max_length=60000)
    kind: str = Field(default="ascendance", min_length=1, max_length=40)
    version: str = Field(default="v1", min_length=1, max_length=40)
    source_manifest: dict[str, Any] = Field(default_factory=dict)
    provenance: dict[str, Any] = Field(default_factory=dict)


class ScriptCandidateRevise(RawModel):
    content: str = Field(min_length=1, max_length=60000)
    note: str = Field(default="", max_length=2000)
    version: str | None = None


class ScriptCandidateStatus(RawModel):
    status: str = Field(min_length=1, max_length=40)
    note: str = Field(default="", max_length=2000)


class ScriptCandidateRead(BaseModel):
    id: str
    library_key: str = ""
    title: str
    version: str
    kind: str
    status: str
    content: str
    word_count: int = 0
    est_seconds: int = 0
    validation: dict[str, Any] = Field(default_factory=dict)
    critique: dict[str, Any] = Field(default_factory=dict)
    source_manifest: dict[str, Any] = Field(default_factory=dict)
    provenance: dict[str, Any] = Field(default_factory=dict)
    parent_candidate_id: str | None = None
    promoted_script_id: str | None = None
    promoted_relpath: str | None = None
    created_at: str
    updated_at: str


class ScriptSynthesisCreate(RawModel):
    kind: str = Field(default="full", min_length=1, max_length=20)
    model: str = Field(default="", max_length=200)


class ScriptReviewCreate(RawModel):
    model: str = Field(default="", max_length=200)


class ScriptEffectivenessUpdate(RawModel):
    usage_count: int | None = None
    personal_rating: float | None = None
    personal_target: str | None = Field(default=None, max_length=200)
    personal_effect: str | None = Field(default=None, max_length=200)
    last_used_at: str | None = None


class ScriptReviewRead(BaseModel):
    id: str
    script_id: str
    content_sha256: str
    model: str
    route: str
    provider: str
    assessment: dict[str, Any]
    review_schema: str = "script-review-v1"
    freshness: str = "CURRENT"
    latency_ms: int = 0
    created_at: str


class ScriptRead(BaseModel):
    id: str
    library_key: str = ""
    current_relpath: str
    original_relpath: str
    script_number: int | None
    title: str
    content_sha256: str
    file_size: int
    mtime_ns: int
    status: str
    archived: bool
    missing: bool
    discovered_at: str
    last_seen_at: str | None
    completed_at: str | None
    review_status: str
    last_review_at: str | None
    legacy_item_id: str | None
    created_at: str
    updated_at: str
    duplicate_number_group: list[str] | None = None
    duplicate_content_group: list[str] | None = None
    usage_count: int = 0
    personal_rating: float | None = None
    personal_target: str = ""
    personal_effect: str = ""
    last_used_at: str | None = None
    latest_review: dict[str, Any] | None = None
    tags: list[dict[str, Any]] = Field(default_factory=list)
    events: list[dict[str, Any]] = Field(default_factory=list)
    links: list[dict[str, Any]] = Field(default_factory=list)


class ScriptContentRead(BaseModel):
    id: str
    relpath: str
    title: str
    content: str
    truncated: bool
    content_sha256: str
    stored_sha256: str
    matches_stored: bool


class ScriptStatusRead(BaseModel):
    root: str
    library_key: str = ""
    configured: bool
    exists: bool
    is_dir: bool
    readable: bool
    writable: bool
    status: str
    last_sync_at: str | None
    last_error: str | None
    fingerprint: str
    observed: dict[str, Any]
    counts: dict[str, Any]
    duplicate_numbers: dict[str, list[str]]
    duplicate_content: dict[str, list[str]]
    extensions: list[str]
    week: dict[str, str] = Field(default_factory=dict)
    libraries: list[str] = Field(default_factory=list)


class ResumeRead(BaseModel):
    project: ProjectRead | None
    checkpoint: CheckpointRead | None
    recent_projects: list[dict[str, Any]] = Field(default_factory=list)


class DashboardRead(BaseModel):
    generated_at: str
    date: str
    focus: ProjectRead | None
    checkpoint: CheckpointRead | None
    books: list[BookRead]
    applications: list[ApplicationRead]
    activity: list[ActivityRead]
    outcomes: list[OutcomeRead]
    tasks: list[TaskRead]
    recommendations: list[RecommendationRead]
    adapters: list[AdapterRead]
    briefing: BriefingRead | None
    stats: dict[str, int]


class ReorderRequest(RawModel):
    ids: list[str] = Field(min_length=1, max_length=100)


class StartupActivationEntry(BaseModel):
    application_id: str
    status: str
    process_id: str | None = None
    detail: str | None = None


class StartupActivationRead(BaseModel):
    activated: list[StartupActivationEntry]
    skipped: list[StartupActivationEntry]


class HealthCheckResponse(BaseModel):
    id: int
    application_id: str
    state: str
    detail: str
    source: str
    observed_at: str
    stale_after_seconds: int


class OpenUrlResponse(BaseModel):
    url: str
    application_id: str
    opened_externally: bool = False


class EnsureOpenResponse(BaseModel):
    url: str
    application_id: str
    state: str
    ownership: str
    process_id: str | None = None
    detail: str | None = None


class OkResponse(BaseModel):
    ok: bool = True
    detail: str | None = None


class AdapterRefreshResponse(BaseModel):
    adapters: list[AdapterRead]
    pending_recommendations: int = 0


class WorkflowEventRead(BaseModel):
    id: str
    workflow_id: str
    sequence: int
    event_type: str
    source: str
    summary: str
    payload: dict[str, Any]
    source_ref: str | None
    created_at: str


class LanguageObservationRead(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: str
    workflow_id: str
    schema_name: str = Field(alias="schema", serialization_alias="schema")
    template: str
    intention_ref: str
    subject: str
    properties: list[dict[str, Any]]
    measurement_method: str | None
    evidence: list[str]
    provenance: dict[str, Any]
    uncertainty: list[str]
    constraint_result: str
    evaluation_version: str
    created_at: str


class ExperimentWorkflowRead(BaseModel):
    id: str
    title: str
    template: str
    status: str
    next_record_id: str | None
    next_external_id: str
    next_title: str
    project_id: str | None
    project_name: str | None
    next_evidence: dict[str, Any]
    proposal: dict[str, Any]
    language_intention: dict[str, Any]
    repository_path: str
    baseline_commit: str
    approved_scope: list[str]
    approval_hash: str | None
    approved_at: str | None
    approved_by: str | None
    worker_request_id: str | None
    worker_status: str | None
    worker_result: dict[str, Any]
    worker_work_id: str | None = None
    worker_run_id: str | None = None
    worker_acceptance_id: str | None = None
    worker_acceptance_outcome: str | None = None
    patch: dict[str, Any]
    result_commit: str | None
    measurement: dict[str, Any]
    review_execution_id: str | None
    review_artifact_path: str | None
    review_summary: dict[str, Any]
    adverse_review: bool
    final_decision: str | None
    final_reason: str
    override_adverse: bool
    cancel_requested: bool
    cancelled_at: str | None
    failure: str | None
    created_at: str
    updated_at: str
    events: list[WorkflowEventRead] = Field(default_factory=list)
    language_observations: list[LanguageObservationRead] = Field(default_factory=list)


class ProjectEvidenceTimeline(BaseModel):
    project_id: str
    workflows: list[ExperimentWorkflowRead]
    observations: list[LanguageObservationRead]


class PublicationFollowupCreate(RawModel):
    project_id: str = Field(min_length=1, max_length=80)
    evidence_type: str = Field(min_length=1, max_length=120)
    source_reference: str = ""
    fingerprint: str = ""
    observed_at: str = ""
    target_type: str = "task"
    title: str = ""
    rationale: str = ""
    reviewer: str = ""


class PublicationFollowupRead(BaseModel):
    id: str
    project_id: str | None
    book_id: str
    evidence_type: str
    source_reference: str
    fingerprint: str
    observed_at: str
    target_type: str
    target_id: str | None
    title: str
    rationale: str
    status: str
    reviewer: str
    created_at: str
    updated_at: str


class WriterWorkspaceRead(BaseModel):
    available: bool
    detail: str
    error: str | None = None
    last_checked_at: str | None = None
    generated_at: str | None = None
    totals: dict[str, Any] = Field(default_factory=dict)
    review_queue: list[dict[str, Any]] = Field(default_factory=list)
    decision_queue: list[dict[str, Any]] = Field(default_factory=list)
    decision_totals: dict[str, Any] = Field(default_factory=dict)
    workbench: dict[str, Any] = Field(default_factory=dict)
    books: list[dict[str, Any]] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)
    self_repair: dict[str, Any] = Field(default_factory=dict)
    chapter_improvement: dict[str, Any] = Field(default_factory=dict)
    campaigns: dict[str, Any] = Field(default_factory=dict)
    intel: dict[str, Any] = Field(default_factory=dict)
    strategy_evolution: dict[str, Any] = Field(default_factory=dict)


class WriterAuditRequest(RawModel):
    profile: Literal["technical-nonfiction-v1"] = "technical-nonfiction-v1"


class WorkflowCreate(RawModel):
    record_id: str | None = Field(default=None, max_length=200)
    template: Literal[
        "trace_reduce_v1",
        "brightness_observation_v1",
        "writer_quantity_units_v1",
    ] = "trace_reduce_v1"
    project_id: str | None = None
    force_new: bool = False
    worker_backend: Literal["opencode-work", "direct", "opencode"] | None = None
    worker_model: str | None = Field(default=None, max_length=128)
    worker_policy: str | None = Field(default=None, max_length=128)
    worker_timeout_seconds: float | None = Field(default=None, ge=30, le=900)
    worker_success: list[dict[str, Any]] | None = Field(
        default=None, max_length=8
    )


class WorkflowApprove(RawModel):
    confirm: bool = False
    approved_by: str = Field(default="user", max_length=120)
    scope_acknowledged: bool = False


class WorkflowExecute(RawModel):
    confirm: bool = False


class WorkflowCancel(RawModel):
    reason: str = Field(default="", max_length=2000)


class WorkflowProjectUpdate(RawModel):
    project_id: str | None = None


class WorkflowDecision(RawModel):
    decision: Literal["accept", "reject", "investigate"]
    reason: str = Field(default="", max_length=4000)
    override_adverse: bool = False


class ResearchModelInfo(BaseModel):
    id: str
    label: str
    local: bool
    configured: bool
    available: bool


class ResearchModelCatalogue(BaseModel):
    provider: str
    route: str
    configured: bool
    local: bool
    available: bool
    endpoint: str | None
    selected: str | None
    models: list[ResearchModelInfo]
    detail: str
    error: str | None = None


class ResearchContextRead(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    schema_name: str = Field(alias="schema", serialization_alias="schema")
    fingerprint: str
    markdown: str
    context: dict[str, Any]


class ResearchChatSessionCreate(RawModel):
    model_id: str = Field(min_length=1, max_length=200)
    model_route: str = Field(default="configured-local-openai", max_length=120)


class ResearchChatMessageCreate(RawModel):
    content: str = Field(min_length=1, max_length=8000)
    request_key: str | None = Field(default=None, max_length=120)


class ResearchChatMessageRead(BaseModel):
    id: str
    session_id: str
    sequence: int
    role: str
    content: str
    status: str
    error: str | None
    provider: str | None
    model: str | None
    route: str | None
    metadata: dict[str, Any]
    created_at: str


class ResearchChatSessionRead(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: str
    application_id: str
    resource_type: str
    external_id: str
    record_id: str | None
    opportunity_title: str
    context_schema_name: str = Field(alias="context_schema", serialization_alias="context_schema")
    context_fingerprint: str
    context_observed_at: str | None
    model_route: str
    model_id: str
    model_local: bool
    provider: str
    endpoint: str | None
    created_at: str
    updated_at: str
    message_count: int
    messages: list[ResearchChatMessageRead]
    context_stale: bool
    current_fingerprint: str | None = None
    freshness_notice: str | None = None


class ResearchChatSessionSummary(BaseModel):
    id: str
    opportunity_title: str
    model_id: str
    model_local: bool
    provider: str
    created_at: str
    updated_at: str
    message_count: int
    last_message: str | None
    context_stale: bool


BookRead.model_rebuild()
ProjectDetail.model_rebuild()
CultivationHudRead.model_rebuild()


# -------------------------------------------------- MC-QUALITY-03D schemas


class PublicationAssessmentCreate(RawModel):
    project_id: str | None = None
    book_id: str = ""
    policy_version: str = "publication-readiness-v1"
    technical_scope: str = "pilot"


class PublicationGateRead(BaseModel):
    id: str
    gate_id: str
    gate_version: int
    gate_group: str
    result: str
    blocking: bool
    waivable: bool
    detail: str
    evidence_refs: list = Field(default_factory=list)
    limitations: str
    created_at: str


class PublicationIssueRead(BaseModel):
    id: str
    gate_id: str
    issue_type: str
    severity: str
    verification_method: str
    status: str
    waiver_eligibility: str
    author_review_status: str
    source_refs: list = Field(default_factory=list)
    evidence_refs: list = Field(default_factory=list)
    rationale: str
    created_at: str


class PublicationApprovalCreate(RawModel):
    assessment_id: str = Field(min_length=1)
    decision: str
    rationale: str = ""
    accepted_limitation_ids: list[str] = Field(default_factory=list)
    reviewer: str = ""


class PublicationApprovalRead(BaseModel):
    id: str
    assessment_id: str
    decision: str
    rationale: str
    manuscript_fingerprint: str
    input_manifest_fingerprint: str
    policy_version: str
    accepted_limitation_ids: list = Field(default_factory=list)
    freshness: str
    reviewer: str
    created_at: str


class PublicationAssessmentRead(BaseModel):
    id: str
    project_id: str | None
    book_id: str
    book_root: str
    policy_version: str
    technical_scope: str
    manuscript_fingerprint: str
    input_manifest_fingerprint: str
    chapter_count: int
    assessment_status: str
    freshness: str
    readiness_detail: str
    preflight_id: str | None
    gates: list[PublicationGateRead] = Field(default_factory=list)
    issues: list[PublicationIssueRead] = Field(default_factory=list)
    approvals: list[PublicationApprovalRead] = Field(default_factory=list)
    created_at: str


class PublicationCalibrationCreate(RawModel):
    requirement_id: str = Field(min_length=1)
    sample_version: int = 1
    sample_reason: str = ""
    claim_accurate: bool = False
    requirement_applicable: str = "UNDETERMINED"
    necessary: bool = False
    strictness_ok: bool = False
    satisfied_by_evidence: str = "unknown"
    gap_justified: bool = False
    priority_proportionate: bool = False
    would_block: bool = False
    qualification_sufficient: bool = False
    duplicate_of: str = ""
    verdict: str = ""
    correction: str = ""
    reviewer: str = ""


class PublicationCalibrationRead(BaseModel):
    id: str
    requirement_id: str | None
    sample_version: int
    sample_reason: str
    claim_accurate: bool
    requirement_applicable: str
    necessary: bool
    strictness_ok: bool
    satisfied_by_evidence: str
    gap_justified: bool
    priority_proportionate: bool
    would_block: bool
    qualification_sufficient: bool
    duplicate_of: str
    verdict: str
    correction: str
    reviewer: str
    created_at: str


# ------------------------------------------------- inspect snapshots (MC-INSPECT-01)
# Read-only passthrough of the Inspect consumer snapshot. Records are treated
# as untrusted data and carried as plain dicts; envelopes add availability and
# staleness so an empty/missing snapshot is a 200 empty state, never a 500.


class InspectSnapshotState(BaseModel):
    available: bool
    stale_refresh: bool = False
    snapshot_dir: str | None = None


class InspectManifestRead(InspectSnapshotState):
    contract_version: str | None = None
    generated_at: str | None = None
    inspect_version: dict[str, Any] = Field(default_factory=dict)
    sources: list[dict[str, Any]] = Field(default_factory=list)
    counts: dict[str, Any] = Field(default_factory=dict)
    validation: dict[str, Any] = Field(default_factory=dict)


class InspectProjectRead(BaseModel):
    id: str
    mission_application_id: str
    mapped: bool = False
    record: dict[str, Any] = Field(default_factory=dict)


class InspectProjectListRead(InspectSnapshotState):
    total: int = 0
    projects: list[InspectProjectRead] = Field(default_factory=list)


class InspectCapabilityListRead(InspectSnapshotState):
    total: int = 0
    capabilities: list[dict[str, Any]] = Field(default_factory=list)


class InspectUsageRead(InspectSnapshotState):
    capability_id: str = ""
    total: int = 0
    usages: list[dict[str, Any]] = Field(default_factory=list)


class InspectOpportunityListRead(InspectSnapshotState):
    total: int = 0
    opportunities: list[dict[str, Any]] = Field(default_factory=list)


class InspectCoverageRead(InspectSnapshotState):
    project_id: str = ""
    mission_application_id: str | None = None
    mapped: bool = False
    record: dict[str, Any] = Field(default_factory=dict)


class InspectCompositionListRead(InspectSnapshotState):
    total: int = 0
    compositions: list[dict[str, Any]] = Field(default_factory=list)


# --------------------------------------------- inspect operations (MC-INSPECT-04)
# Operational control panel over Inspect: durable job rows, all-project
# inventory (registry + consumer snapshot + job state), and explicit actions.
# Repository ids are lookup keys validated against known inventory; no
# user-supplied filesystem paths ever reach an executor.


class InspectRunRead(BaseModel):
    run_id: str
    repository_id: str = ""
    mission_application_id: str = ""
    operation: str
    scope: str = "full"
    status: str
    pid: int | None = None
    requested_at: str = ""
    started_at: str = ""
    finished_at: str = ""
    exit_code: int | None = None
    validation_status: str = ""
    result_summary: dict[str, Any] = Field(default_factory=dict)
    error: str = ""
    cancellable: bool = False


class InspectJobListRead(BaseModel):
    total: int = 0
    runs: list[InspectRunRead] = Field(default_factory=list)


class InspectInventoryProject(BaseModel):
    inspect_id: str
    name: str
    mission_application_id: str | None = None
    mapped: bool = False
    repository_path: str | None = None
    reachable: bool = False
    execution: str = "never-inspected"
    freshness: str = "unknown"
    enrichment: str = "unknown"
    evidence: str = "unknown"
    capabilities: int = 0
    usages: int = 0
    last_run_id: str | None = None
    last_run_status: str | None = None
    last_run_at: str | None = None
    inspected_head_sha: str | None = None
    stale_reason: str = ""
    primary_action: str = "inspect"
    available_actions: list[str] = Field(default_factory=list)


class InspectInventoryRead(BaseModel):
    available: bool
    stale_refresh: bool = False
    total: int = 0
    counts: dict[str, int] = Field(default_factory=dict)
    projects: list[InspectInventoryProject] = Field(default_factory=list)
    unmapped: list[InspectInventoryProject] = Field(default_factory=list)


# --------------------------------- software-project reconciliation (MC-PROJECTS-QUALITY-01 Phase 1)
# Read-only report comparing the software inventory under a discovery root
# against persisted Project/Repository/Git/Application state. No writes.


class ReconciliationProjectEntry(BaseModel):
    id: str
    name: str
    kind: str
    status: str
    archived: bool = False
    has_book: bool = False
    repository_paths: list[str] = Field(default_factory=list)
    missing_paths: list[str] = Field(default_factory=list)


class ReconciliationCandidateEntry(BaseModel):
    path: str
    name: str
    classification: str = "unknown"
    confidence: float = 0.0
    source: str = "indexed"
    repo_uid: str = ""
    git_indexed: bool = False
    application_linked: bool = False


class ReconciliationMissingPath(BaseModel):
    path: str
    reason: str = ""


class ReconciliationCollision(BaseModel):
    basename: str = ""
    repo_uid: str = ""
    paths: list[str] = Field(default_factory=list)


class ReconciliationAppEntry(BaseModel):
    id: str
    name: str
    repository_path: str | None = None
    enabled: bool = True
    related_projects: list[str] = Field(default_factory=list)


class ReconciliationCounts(BaseModel):
    projects_total: int = 0
    software_projects: int = 0
    book_legacy_projects: int = 0
    repositories_total: int = 0
    repositories_under_root: int = 0
    git_repositories_total: int = 0
    applications_total: int = 0
    unlinked_candidates: int = 0
    missing_paths: int = 0
    basename_collisions: int = 0
    shared_repo_uids: int = 0
    git_backfill_pending: int = 0
    repositories_never_observed: int = 0


class ProjectReconciliationRead(BaseModel):
    software_root: str | None = None
    root_exists: bool = False
    root_enabled: bool | None = None
    discovery_roots: list[dict[str, Any]] = Field(default_factory=list)
    counts: ReconciliationCounts = Field(default_factory=ReconciliationCounts)
    software_projects: list[ReconciliationProjectEntry] = Field(default_factory=list)
    book_legacy_projects: list[ReconciliationProjectEntry] = Field(default_factory=list)
    unlinked_candidates: list[ReconciliationCandidateEntry] = Field(default_factory=list)
    missing_paths: list[ReconciliationMissingPath] = Field(default_factory=list)
    basename_collisions: list[ReconciliationCollision] = Field(default_factory=list)
    shared_repo_uids: list[ReconciliationCollision] = Field(default_factory=list)
    applications: list[ReconciliationAppEntry] = Field(default_factory=list)
    live_scan: dict[str, Any] | None = None
    notes: list[str] = Field(default_factory=list)


# ----------------- software-project identity cutover (MC-PROJECTS-QUALITY-01)


class IdentityLinkRead(BaseModel):
    path: str
    role: str = "primary"


class IdentityEligibleRead(BaseModel):
    path: str
    name: str
    classification: str = "unknown"
    confidence: float = 0.0
    evidence: list[str] = Field(default_factory=list)
    repo_uid: str = ""
    is_git: bool = False
    kind: str = "project"
    project_id: str = ""
    links: list[IdentityLinkRead] = Field(default_factory=list)
    application_id: str | None = None


class IdentityReviewRead(BaseModel):
    path: str
    name: str
    classification: str = "unknown"
    confidence: float = 0.0
    evidence: list[str] = Field(default_factory=list)
    repo_uid: str = ""
    is_git: bool = False
    reason: str = ""


class IdentitySkippedRead(BaseModel):
    path: str
    name: str
    classification: str = "unknown"
    confidence: float = 0.0
    repo_uid: str = ""
    is_git: bool = False
    reason: str = ""


class IdentityPolicyRead(BaseModel):
    auto_register: bool = False
    approved_at: str | None = None
    approved_root: str | None = None


class IdentityPreviewRead(BaseModel):
    root: str | None = None
    policy: IdentityPolicyRead = Field(default_factory=IdentityPolicyRead)
    counts: dict[str, int] = Field(default_factory=dict)
    eligible: list[IdentityEligibleRead] = Field(default_factory=list)
    needs_review: list[IdentityReviewRead] = Field(default_factory=list)
    skipped: list[IdentitySkippedRead] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)


class IdentityApplyRequest(RawModel):
    paths: list[str] = Field(default_factory=list)
    all_eligible: bool = False
    confirm: bool = False
    approve_policy: bool = False
    root: str | None = None


class IdentityApplyRead(BaseModel):
    root: str | None = None
    created: list[dict[str, Any]] = Field(default_factory=list)
    skipped: list[dict[str, Any]] = Field(default_factory=list)
    counts: dict[str, int] = Field(default_factory=dict)
    policy: IdentityPolicyRead = Field(default_factory=IdentityPolicyRead)
    backup: str | None = None


class IdentityAutoRegisterRequest(RawModel):
    confirm: bool = False
    root: str | None = None


class IdentityRollbackRequest(RawModel):
    confirm: bool = False


class IdentityRollbackRead(BaseModel):
    removed: list[dict[str, Any]] = Field(default_factory=list)
    retained: list[dict[str, Any]] = Field(default_factory=list)
    counts: dict[str, int] = Field(default_factory=dict)


class SoftwareProjectRead(BaseModel):
    id: str
    name: str
    description: str = ""
    kind: str = "project"
    status: str = "active"
    pinned: bool = False
    archived: bool = False
    origin: str = "curated"
    priority: int = 100
    classification: str = "unknown"
    confidence: float = 0.0
    path: str | None = None
    repository_count: int = 0
    repo_uid: str = ""
    branch: str | None = None
    commit_hash: str | None = None
    last_commit_at: str | None = None
    last_observed_at: str | None = None
    accessible: bool = False
    missing: bool = False
    stale: bool = False
    applications: list[dict[str, str]] = Field(default_factory=list)
    open_task_count: int = 0
    pending_recommendation_count: int = 0
    needs_attention: bool = False
    quality_state: str = "unassessed"
    inspect_project_id: str | None = None
    current_milestone: str = ""
    next_action: str = ""
    updated_at: str | None = None


class SoftwareInventoryRead(BaseModel):
    total: int = 0
    limit: int = 50
    offset: int = 0
    items: list[SoftwareProjectRead] = Field(default_factory=list)


class ProjectGitLinkRead(BaseModel):
    repository_id: str
    path: str
    role: str = "primary"
    classification: str = "unknown"
    accessible: bool = False
    git_repo_id: str | None = None
    repo_uid: str = ""
    branch: str | None = None
    head_sha: str | None = None
    total_commits: int = 0
    backfill_complete: bool = True
    has_agents: bool = False
    has_description: bool = False
    context_status: str = "missing"
    latest_review_status: str | None = None
    latest_review_verdict: str | None = None


# ---------------- software quality evaluation (MC-PROJECTS-QUALITY-02)


class SoftwareCharterCreate(RawModel):
    project_id: str = Field(min_length=1, max_length=120)
    purpose: str = ""
    users: str = ""
    capabilities: list[str] = Field(default_factory=list)
    interfaces: list[str] = Field(default_factory=list)
    acceptance: list[str] = Field(default_factory=list)
    non_goals: list[str] = Field(default_factory=list)
    constraints: list[str] = Field(default_factory=list)
    lifecycle: str = ""
    dependencies: list[str] = Field(default_factory=list)
    verification_expectations: str = ""
    evidence_refs: list[str] = Field(default_factory=list)
    provenance: dict[str, Any] = Field(default_factory=dict)


class SoftwareCharterRead(BaseModel):
    id: str
    project_id: str
    revision: int
    status: str
    purpose: str
    users: str
    capabilities: list[str] = Field(default_factory=list)
    interfaces: list[str] = Field(default_factory=list)
    acceptance: list[str] = Field(default_factory=list)
    non_goals: list[str] = Field(default_factory=list)
    constraints: list[str] = Field(default_factory=list)
    lifecycle: str = ""
    dependencies: list[str] = Field(default_factory=list)
    verification_expectations: str = ""
    evidence_refs: list[str] = Field(default_factory=list)
    provenance: dict[str, Any] = Field(default_factory=dict)
    supersedes: str | None = None
    created_by: str = ""
    created_at: str
    updated_at: str


class SoftwareCharterDraftValue(BaseModel):
    value: str = ""
    source: str = ""


class SoftwareCharterDraftRead(BaseModel):
    project_id: str
    status: str = "draft"
    purpose: SoftwareCharterDraftValue = Field(default_factory=SoftwareCharterDraftValue)
    users: SoftwareCharterDraftValue = Field(default_factory=SoftwareCharterDraftValue)
    capabilities: list[SoftwareCharterDraftValue] = Field(default_factory=list)
    interfaces: list[SoftwareCharterDraftValue] = Field(default_factory=list)
    acceptance: list[SoftwareCharterDraftValue] = Field(default_factory=list)
    non_goals: list[SoftwareCharterDraftValue] = Field(default_factory=list)
    constraints: list[SoftwareCharterDraftValue] = Field(default_factory=list)
    lifecycle: SoftwareCharterDraftValue = Field(default_factory=SoftwareCharterDraftValue)
    dependencies: list[SoftwareCharterDraftValue] = Field(default_factory=list)
    verification_expectations: SoftwareCharterDraftValue = Field(default_factory=SoftwareCharterDraftValue)
    note: str = ""


class SoftwareEvaluationCreate(RawModel):
    project_id: str = Field(min_length=1, max_length=120)
    model: str = Field(default="", max_length=200)
    charter_id: str | None = None
    force: bool = False


class SoftwareEvaluationPreviewRead(BaseModel):
    prompt: str
    prompt_hash: str = ""
    prompt_chars: int = 0
    model: str = ""
    route: str = ""
    evidence_id_count: int = 0
    evidence_fingerprint: str = ""
    charter: dict[str, Any] | None = None
    rubric: dict[str, Any] = Field(default_factory=dict)
    calls_planned: int = 0
    calls: list[dict[str, Any]] = Field(default_factory=list)


class SoftwareDimensionRead(BaseModel):
    state: str = "abstained"
    max: int = 0
    score: int | None = None
    confidence: float = 0.0
    rationale: str = ""
    positives: list[str] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)
    unknowns: list[str] = Field(default_factory=list)
    na_reason: str = ""
    evidence_refs: list[str] = Field(default_factory=list)
    findings: list[dict[str, Any]] = Field(default_factory=list)


class SoftwareEvaluationRead(BaseModel):
    id: str
    project_id: str
    charter_id: str | None = None
    charter_revision: int | None = None
    repo_uid: str = ""
    repo_path: str = ""
    head_sha: str | None = None
    evidence_fingerprint: str = ""
    rubric_id: str = "software-quality-v1"
    rubric_version: int = 1
    prompt_version: str = "1"
    requested_model: str | None = None
    observed_model: str | None = None
    model_route: str = ""
    status: str = "queued"
    overall: float | None = None
    max_attainable: float = 1000
    coverage_percent: float | None = None
    dimensions: dict[str, SoftwareDimensionRead] = Field(default_factory=dict)
    uncertainty: str = ""
    limitations: list[str] = Field(default_factory=list)
    execution: dict[str, Any] = Field(default_factory=dict)
    error: str | None = None
    prompt_hash: str = ""
    previous_evaluation_id: str | None = None
    created_at: str
    completed_at: str | None = None
    freshness: str = "unknown"
    freshness_reasons: list[str] = Field(default_factory=list)


class SoftwareEvalReviewCreate(RawModel):
    model: str = Field(default="", max_length=200)


class SoftwareEvalReviewRead(BaseModel):
    id: str
    evaluation_id: str
    reviewer_model: str = ""
    model_route: str = ""
    status: str = "queued"
    verdict: str = ""
    rationale: str = ""
    finding_verdicts: list[dict[str, Any]] = Field(default_factory=list)
    usage_info: dict[str, Any] = Field(default_factory=dict)
    error: str | None = None
    created_at: str
    completed_at: str | None = None


class SoftwareEvaluationDetailRead(BaseModel):
    evaluation: SoftwareEvaluationRead
    reviews: list[SoftwareEvalReviewRead] = Field(default_factory=list)
    findings: list["SoftwareFindingRead"] = Field(default_factory=list)


class SoftwareCompareRead(BaseModel):
    compatible: bool = False
    reason: str = ""
    warnings: list[str] = Field(default_factory=list)
    delta: float | None = None
    first: SoftwareEvaluationRead
    second: SoftwareEvaluationRead


class SoftwareFindingRead(BaseModel):
    id: str
    project_id: str
    fingerprint: str = ""
    severity: str = "medium"
    component: str = ""
    title: str = ""
    expected: str = ""
    observed: str = ""
    impact: str = ""
    proposal: str = ""
    verification_required: str = ""
    evidence_refs: list[str] = Field(default_factory=list)
    source_evaluations: list[str] = Field(default_factory=list)
    status: str = "proposed"
    verified: bool = False
    resolution_evidence: list[str] = Field(default_factory=list)
    history: list[dict[str, Any]] = Field(default_factory=list)
    reviews: list[dict[str, Any]] = Field(default_factory=list)
    created_at: str
    updated_at: str


class SoftwareFindingReviewCreate(RawModel):
    decision: str = Field(min_length=1, max_length=20)
    reason: str = Field(default="", max_length=2000)
    reviewer: str = Field(default="owner", max_length=120)


class SoftwareFindingResolve(RawModel):
    resolution_evidence: list[str] = Field(min_length=1, max_length=20)


class SoftwareFindingReopen(RawModel):
    reason: str = Field(default="", max_length=2000)


class SoftwarePromptCreate(RawModel):
    project_id: str = Field(min_length=1, max_length=120)
    finding_ids: list[str] = Field(min_length=1, max_length=15)
    scope: str = Field(default="", max_length=500)


class SoftwarePromptRead(BaseModel):
    id: str
    project_id: str
    finding_ids: list[str] = Field(default_factory=list)
    scope: str = ""
    prompt: str = ""
    provenance: dict[str, Any] = Field(default_factory=dict)
    created_at: str


class SoftwareCultivationReportCreate(RawModel):
    project_id: str = Field(min_length=1, max_length=120)
    goal_id: str = Field(min_length=1, max_length=120)
    item_id: str | None = None
    note: str = Field(default="", max_length=2000)
    finding_id: str | None = None
    evaluation_id: str | None = None


class SoftwareCultivationReportRead(BaseModel):
    evidence_id: str
    verified: bool
    reference: str


# ------------------------------------------------------------------ cost
# Mirrors backend/mission_control/opencode_cost. Frontend types in
# frontend/src/types/api.ts carry the same names with a mirror comment.
class CostStatusRead(BaseModel):
    available: bool
    source_path: str = ""
    reason: str = ""
    error: str | None = None
    sessions: int = 0
    messages: int = 0


class CostTotalsRead(BaseModel):
    requests: int = 0
    recorded_cost: float = 0.0
    input: int = 0
    output: int = 0
    reasoning: int = 0
    cache_read: int = 0
    cache_write: int = 0
    throughput: int = 0


class CostModelRead(BaseModel):
    model: str = ""
    provider: str = ""
    variant: str = ""
    billing_category: str = "unknown"
    billing_reason: str = ""
    requests: int = 0
    recorded_cost: float = 0.0
    input: int = 0
    output: int = 0
    reasoning: int = 0
    cache_read: int = 0
    cache_write: int = 0
    throughput: int = 0


class CostMinuteRead(BaseModel):
    minute: str
    requests: int = 0
    recorded_cost: float = 0.0


class CostProjectRead(BaseModel):
    project_id: str = ""
    worktree: str = ""
    name: str | None = None
    sessions: int = 0
    requests: int = 0
    recorded_cost: float = 0.0
    input: int = 0
    output: int = 0
    reasoning: int = 0
    cache_read: int = 0
    cache_write: int = 0
    throughput: int = 0


class CostSessionRead(BaseModel):
    session_id: str
    project_id: str = ""
    project_worktree: str = ""
    project_name: str | None = None
    parent_id: str | None = None
    title: str | None = None
    directory: str = ""
    model: str = ""
    agent: str | None = None
    billing_category: str = "unknown"
    billing_reason: str = ""
    billing_mixed: bool = False
    models: list[str] = Field(default_factory=list)
    requests: int = 0
    recorded_cost: float = 0.0
    input: int = 0
    output: int = 0
    reasoning: int = 0
    cache_read: int = 0
    cache_write: int = 0
    throughput: int = 0
    max_input: int = 0
    rollup_cost: float = 0.0
    time_created: int = 0
    time_updated: int = 0


class CostSummaryRead(BaseModel):
    available: bool
    source_path: str = ""
    reason: str = ""
    error: str | None = None
    date_label: str = ""
    timezone: str = "Europe/Dublin"
    start_ms: int = 0
    end_ms: int = 0
    totals: CostTotalsRead = Field(default_factory=CostTotalsRead)
    by_model: list[CostModelRead] = Field(default_factory=list)
    by_project: list[CostProjectRead] = Field(default_factory=list)
    timeline: list[CostMinuteRead] = Field(default_factory=list)
    failures: dict[str, int] = Field(default_factory=dict)
    scanned: int = 0
    truncated: bool = False
    provenance: str = (
        "Local OpenCode records only: `cost` is the balance charge "
        "(zero for Go usage within allowance and for free models). "
        "Go allowance consumption (`opencode.allowance`) is not retained locally."
    )


class CostSessionListRead(BaseModel):
    available: bool
    source_path: str = ""
    reason: str = ""
    error: str | None = None
    total: int = 0
    limit: int = 100
    offset: int = 0
    items: list[CostSessionRead] = Field(default_factory=list)


class CostCallRead(BaseModel):
    seq: int = 0
    time_created: int = 0
    model: str = ""
    provider: str = ""
    variant: str = ""
    cost: float = 0.0
    input: int = 0
    output: int = 0
    reasoning: int = 0
    cache_read: int = 0
    cache_write: int = 0
    throughput: int = 0


class CostFailureRead(BaseModel):
    seq: int = 0
    time_created: int = 0
    kind: str = ""
    excerpt: str = ""


class CostSessionDetailRead(BaseModel):
    available: bool
    source_path: str = ""
    reason: str = ""
    error: str | None = None
    session_id: str = ""
    project_id: str = ""
    project_worktree: str = ""
    project_name: str | None = None
    parent_id: str | None = None
    children: list[str] = Field(default_factory=list)
    title: str | None = None
    directory: str = ""
    model: str = ""
    agent: str | None = None
    rollup_cost: float = 0.0
    rollup_input: int = 0
    rollup_output: int = 0
    rollup_reasoning: int = 0
    rollup_cache_read: int = 0
    rollup_cache_write: int = 0
    time_created: int = 0
    time_updated: int = 0
    calls: list[CostCallRead] = Field(default_factory=list)
    by_model: list[CostModelRead] = Field(default_factory=list)
    failures: list[CostFailureRead] = Field(default_factory=list)
    message_counts: dict[str, int] = Field(default_factory=dict)
    provenance: str = (
        "Per-message `cost` summed from local records; session rollup shown separately. "
        "Zero cost does not mean zero allowance use."
    )


class CostFindingRead(BaseModel):
    id: str
    title: str
    detail: str = ""
    severity: str = "info"
    session_ids: list[str] = Field(default_factory=list)
    minutes: list[str] = Field(default_factory=list)


class CostEfficiencyRecommendationRead(BaseModel):
    id: str
    title: str
    detail: str = ""
    severity: str = "info"
    model: str = ""
    billing_category: str = "unknown"
    session_ids: list[str] = Field(default_factory=list)
    action: str = "none (advisory only)"


class CostEfficiencyRead(BaseModel):
    available: bool
    source_path: str = ""
    reason: str = ""
    error: str | None = None
    date_label: str = ""
    timezone: str = "Europe/Dublin"
    start_ms: int = 0
    end_ms: int = 0
    recommendations: list[CostEfficiencyRecommendationRead] = Field(default_factory=list)
    provenance: str = (
        "Advisory only. No model is switched, no paid call is made, no Worker "
        "configuration is changed. Verify quality and latency before any change."
    )


class CostCatalogueModelRead(BaseModel):
    id: str = ""
    provider: str = ""
    available: bool = False
    list_price_note: str = ""


class CostCatalogueRead(BaseModel):
    available: bool
    source_path: str = ""
    reason: str = ""
    error: str | None = None
    pi_available: bool = False
    pi_models: list[CostCatalogueModelRead] = Field(default_factory=list)
    pi_detail: str = ""
    go_available: bool = False
    go_models: list[CostCatalogueModelRead] = Field(default_factory=list)
    go_detail: str = ""
    provenance: str = (
        "Catalogue lookups are read-only and never start a model call. "
        "Unknown means unverified, never assumed free or paid."
    )


class CostAttributionRead(BaseModel):
    available: bool
    source_path: str = ""
    reason: str = ""
    error: str | None = None
    retained: list[str] = Field(default_factory=list)
    missing: list[str] = Field(default_factory=list)
    instrumentation: list[str] = Field(default_factory=list)
    unknown_sessions: int = 0
    unknown_requests: int = 0
    provenance: str = (
        "Unknown means unattributed, never guessed. Direct application calls "
        "that bypass OpenCode sessions leave no local rows."
    )


class CostSpikesRead(BaseModel):
    available: bool
    source_path: str = ""
    reason: str = ""
    error: str | None = None
    date_label: str = ""
    timezone: str = "Europe/Dublin"
    start_ms: int = 0
    end_ms: int = 0
    findings: list[CostFindingRead] = Field(default_factory=list)


SoftwareEvaluationDetailRead.model_rebuild()


# -------------------------------------------------- AITEST-02 testing schemas
class AitestProjectRead(BaseModel):
    project_id: str
    name: str = ""
    root: str = ""
    remote_url: str = ""
    mc_project_id: str = ""
    integration_state: str = "observation"
    policy: str = "observe"
    aitest_version: str = ""
    last_receipt_id: str = ""
    last_status: str = ""
    last_seen_at: str = ""


class AitestTestRead(BaseModel):
    project_id: str
    logical_id: str
    relpath: str = ""
    class_name: str = ""
    func_name: str = ""
    duration_ms: float = 0
    band: str = "UNASSESSED"
    lifecycle: str = "DISCOVERED"
    last_outcome: str = ""
    last_seen_at: str = ""


class AitestReceiptRead(BaseModel):
    execution_id: str
    project_id: str
    snapshot_id: str = ""
    status: str = "PENDING"
    discovered: int = 0
    executed: int = 0
    passed: int = 0
    failed: int = 0
    skipped: int = 0
    quarantined: int = 0
    deferred: int = 0
    timed_out: int = 0
    unobserved: int = 0
    duration_ms: float = 0
    created_at: str = ""


class AitestIssueRead(BaseModel):
    id: int
    project_id: str
    test_logical_id: str = ""
    kind: str = "UNKNOWN"
    title: str = ""
    status: str = "open"
    created_at: str = ""
    updated_at: str = ""


class AitestSummaryRead(BaseModel):
    projects: int = 0
    total_tests: int = 0
    assessed: int = 0
    unassessed: int = 0
    healthy: int = 0
    failing: int = 0
    quarantined: int = 0
    deferred: int = 0
    repair_needed: int = 0


class AitestQualityRead(BaseModel):
    project_id: str
    mode: str = ""
    snapshot: str = ""
    tests_evaluated: int = 0
    findings: dict[str, int] = Field(default_factory=dict)
    recommendations: dict[str, int] = Field(default_factory=dict)
    verification_gaps: int = 0
    redundancy_candidates: int = 0
    coverage_percent: float | None = None
    mutations_attempted: int = 0
    mutations_killed: int = 0
    latest_at: str = ""
    cost_ms: float = 0


class AitestEventIngest(BaseModel):
    model_config = ConfigDict(extra="allow")

    schema_version: str = "aitest.event.v1"
    event_id: str
    event_type: str
    project_id: str
    source_snapshot_id: str = ""
    occurred_at: float = 0
    producer_version: str = ""
    policy_version: str = ""
    payload: dict[str, Any] = Field(default_factory=dict)
