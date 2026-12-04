# 18 — Candidate project-understanding and team-participation contracts

**Status:** conceptual version 0.1 for HARNESS-02; no schema or database is authorized here.

## Project understanding record

A project profile is a versioned set of attributable claims, not a free-form AI-generated “self.” The first three representative profiles are:

1. **Mission Control** — ecosystem coordinator, with evidence from README.md, AGENTS.md, PROJECT-INTELLIGENCE.md and API/source capability records.
2. **Worker** — governed execution/model gateway, with evidence from README.md, request/result schemas, executor/runtime and usage-ledger source.
3. **Harness Engineering book** — research/authoring asset, with evidence from C:\books\harness\README.md, AGENTS.md, planning/outline.md and chapter/metadata revisions.

These vary across operator, execution provider and cultivated knowledge asset. They are initial examples, not claims that those systems currently publish this API.

### Record structure

| Field | Requirement |
|---|---|
| project_ref | Stable owner namespace + owner ID; path/name are display/locator only |
| profile_version | Contract version and profile revision/hash |
| generated_at / observed_at | UTC time, distinguish generation from source observation |
| claims[] | Predicate, value, epistemic class, owner, source references, observed/valid interval, status and supersession |
| capabilities[] | References to the participation/capability contract; discovery is not authority |
| objectives[] | Owner-linked objective refs with current state and desired outcome; no duplicate objective truth |
| constraints[] | Source-backed scope/security/data/quality limits, classed as asserted or enforced |
| relationships[] | Typed references, direction, owner, evidence and freshness |
| history_refs[] | Run/decision/evaluation IDs, not copied transcripts |
| unknowns[] | Explicitly unreported, unavailable or unverified dimensions |

Each claim requires a source reference containing repository/system, revision, path/locator, content fingerprint if applicable, observed time and evidence classification. A project can omit fields; omission means unknown, not false.

### Epistemic classes and lifecycle

- **HUMAN_INTENT:** human-maintained purpose, objectives, priorities or constraints.
- **DETERMINISTIC_OBSERVATION:** source/system observation with method and revision.
- **AI_INTERPRETATION:** derived hypothesis with model, prompt/context references and review state.
- **HISTORICAL:** prior observation/run; never implicitly current.
- **UNKNOWN / UNAVAILABLE:** missing or inaccessible evidence.

Review status is separately one of UNREVIEWED, ACCEPTED_FOR_USE, REJECTED, SUPERSEDED. Accepted-for-use is an explicit human/domain-owner decision; it does not change provenance into observed fact. Freshness derives from source revision/time and an owner-set validity rule. Correction appends a supersession/retraction record; it does not erase the old claim.

AI interpretation cannot write back as human intent or deterministic observation. No confidence score unless calibrated for the particular claim/evaluator.

## Team task contract

One shared task envelope connects, but does not replace, owner records:

| Field | Minimum meaning |
|---|---|
| task_ref | Stable Mission-owned ID and contract version |
| purpose_ref | Why this task matters, with parent programme/project objective reference |
| project_ref / asset_ref | Exact stable project and chapter/book asset identities |
| objective | Desired change/result, success criteria, stop criteria and objective revision |
| participants | Explicit IDs and assigned roles; no automatic capability selection from name alone |
| context_manifest | Exact source revisions, evidence references, disclosure scope and exclusions |
| capabilities | Versioned invocations, input/output contract, preconditions, effects and owner |
| authority | Approval reference, actor, scope, permitted effect, expiration and budget |
| evaluation | Named owner/method/rubric/revision, independence class and decision threshold |
| resources | Estimated/reserved/observed tokens, money, calls, latency and unknowns |
| lifecycle | State transitions, actor/cause, timestamps, cancellation, retries and ambiguous outcome |
| artifacts | Owner IDs/URIs, content hashes, retention/freshness, not copies by default |
| knowledge_destination | Proposed record location and who can accept/promote it |

### Capability descriptor

A participating application declares stable owner and capability IDs; versioned input/output schemas; read/write/side-effect class; preconditions/dependencies; authorization required; permitted data scope; availability/readiness observation; estimate/limit; timeout/cancellation; idempotency; error and recovery semantics; and evidence/result references. Operational availability is checked separately from registration.

### Request semantics

Participants receive only the context necessary for their assigned task. A shared objective does not grant shared filesystem, database, source or capability access. Owner-authoritative constraints are enforced at the owner boundary, not by prompt wording. The task envelope is coordination metadata; it is not itself a capability grant unless the relevant executor verifies its authorization reference.

The team outcome is not consensus. Preserve separate proposals, deterministic checks, independent evaluation and human decision. Record dissent, abstention and partial failure. Retrieval of past knowledge is a context input, not evidence that the team learned or improved.

## Contract test cases proposed for HARNESS-02

1. Mission, Worker and book profiles retain distinct human intent, observation, AI interpretation and unknown statuses.
2. A source change marks only dependent claims stale; it does not update domain state.
3. Missing participant capability is rejected before execution.
4. A scope mismatch cannot invoke a capability even when the shared objective refers to it.
5. Duplicate task submission is idempotent and ambiguous Worker transport yields UNKNOWN, never auto-retry without reconciliation.
6. Costs remain estimated/reserved/observed/unknown; reservation over $5.00 blocks inference.

These are deterministic contract tests only if an implementation is separately authorized.
