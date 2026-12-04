-- REIN-UI-02: versioned pending-only REIN action proposal store (PostgreSQL).
-- Pending is not approval: status is pending/deferred/rejected only.
CREATE TABLE IF NOT EXISTS rein_action_proposals (
    id TEXT PRIMARY KEY,
    schema_version TEXT NOT NULL DEFAULT 'rein-action-proposal-v1',
    dedupe_key TEXT NOT NULL UNIQUE,
    source_kind TEXT NOT NULL,
    source_finding_id TEXT NOT NULL,
    source_snapshot_digest TEXT NOT NULL,
    source_snapshot_observed_at TEXT NOT NULL DEFAULT '',
    source_snapshot_source TEXT NOT NULL DEFAULT '',
    repository TEXT NOT NULL DEFAULT '',
    revision TEXT NOT NULL DEFAULT '',
    source_state TEXT NOT NULL DEFAULT '',
    category TEXT NOT NULL,
    title TEXT NOT NULL DEFAULT '',
    description TEXT NOT NULL DEFAULT '',
    evidence TEXT NOT NULL DEFAULT '[]',
    engineering_prompt TEXT NOT NULL DEFAULT '',
    dependencies TEXT NOT NULL DEFAULT '[]',
    blockers TEXT NOT NULL DEFAULT '[]',
    required_permissions TEXT NOT NULL DEFAULT '[]',
    expected_outcome TEXT NOT NULL DEFAULT '',
    acceptance_criteria TEXT NOT NULL DEFAULT '[]',
    status TEXT NOT NULL DEFAULT 'pending',
    status_actor TEXT NOT NULL DEFAULT '',
    status_reason TEXT NOT NULL DEFAULT '',
    status_changed_at TEXT NOT NULL DEFAULT '',
    created_by TEXT NOT NULL DEFAULT 'local-operator',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_rein_actions_status
    ON rein_action_proposals (status, created_at);
CREATE INDEX IF NOT EXISTS idx_rein_actions_source
    ON rein_action_proposals (source_kind, source_finding_id);

CREATE TABLE IF NOT EXISTS rein_action_events (
    id TEXT PRIMARY KEY,
    proposal_id TEXT NOT NULL,
    from_status TEXT NOT NULL DEFAULT '',
    to_status TEXT NOT NULL DEFAULT '',
    actor TEXT NOT NULL DEFAULT '',
    reason TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_rein_action_events_proposal
    ON rein_action_events (proposal_id, created_at);
