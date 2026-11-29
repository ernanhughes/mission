# CK-05 — Authoritative Freshness, Evidence Joins and Candidate Provenance

**Status: BLOCKED — bounded live qualification completed, operational acceptance not met.**

CK-05 adds owner-backed saved-source identity, response freshness reassessment,
and a guarded path for retaining Capsule research claims in Writer's existing
Evidence ledger. It does not qualify research, semantic correctness, a
Workbench proposal, or an accepted editorial change. The Ch03 pilot and the
CK-03/04 exclusions remain in force.

## Scope and operational state

- Mission backend `127.0.0.1:8792/api/health` is healthy (schema 54), but its
  source-identity route still returns `UNKNOWN` because the existing Writer
  service on `:8010` is an older process. Production Mission `:8790` was left
  running; its health was checked and returned `ok`.
- A dedicated read-only identity bridge on `:8793` runs the existing Mission
  source-identity function against the qualification database in a PostgreSQL
  read-only transaction and reads Writer identities from `:8011`. It returns
  `AVAILABLE`. A second Vite process on `:5174` sends only the Ch03 identity
  route to that bridge; all other Mission API traffic still goes to `:8792`.
- Existing Stephanie `:8766` remains untouched. Qualification Stephanie
  `:8767` is ready in passwordless, prompt-only mode, with chat/inference
  disabled. It reads the same operational Capsule database as `:8766` and uses
  the Mission identity bridge. Evidence intake is unavailable: the isolated
  Writer `:8012` process ran a pre-hardening launcher and has been stopped;
  Writer also has no Capsule-owned provenance verifier.
- Capsule reconciliation: the live operational `capsule` database contains
  11 responses across four packages and several subjects/processes. The exact
  Ch03 scope is three packages and **nine responses** (six metadata, three
  research); two repository-review responses account for the other two. The
  reported 11 and Ch03 count are different scopes, not missing history.
- Writer `:8011` exposes the current identity, metadata validation, and
  candidate routes. Its shared PostgreSQL schema is missing
  `evidence_records.source_path_hash`. A live candidate intake therefore
  failed before its evidence record could be read. One deterministic claim row
  from that attempt was committed without a corresponding evidence record;
  it is preserved and was not repaired. No operational migration was run.
- The pre-hardening isolated Writer `:8012` listener was stopped after review;
  its SQLite evidence file remains untouched. Writer `:8011` remains a
  dedicated qualification process but still runs pre-provenance-hardening
  code. The PostgreSQL schema mismatch blocks its earlier candidate attempt
  before record lookup/write; do not use it for Evidence intake. Workbench
  `:7420` has no Capsule-origin proposal route; the inspected builder remains
  Worker-receipt-bound.
- No genuine inference, external submission, web research, manuscript or
  metadata write, production FABRIC action, publish, commit, or push occurred.

## Track A — source identity and freshness

Writer now exposes
`GET /api/metadata/source-identities?project_id=distillation&chapter=03-chapter.md`.
It reports raw-byte SHA-256 for the registered chapter and metadata files,
normalized metadata identity, repository commit/working-tree state when Git is
available, and `unsaved_editor_state: UNOBSERVED`. It reads the source twice
and reports a race instead of returning a mixed observation. Writer is the
authority for the registered chapter and metadata files.

Mission exposes
`GET /api/publication/chapter-editor/distillation/03-chapter.md/source-identities`.
It checks that Writer's registered resolved paths and digests match Mission's
selected Ch03 files and adds the Mission-owned CK-03 context digest. A
same-content file at a different path is a mismatch. A missing service,
path mismatch, or context identity yields `UNKNOWN`. Saved working-tree identity,
committed repository state, and unobserved unsaved editor state remain distinct.

Stephanie reassesses all declared package inputs using this loopback-only owner
route. It compares the immutable package identity with current Writer chapter
and metadata hashes plus the declared Mission context. It appends a new
Capsule `freshness` event; it does not rewrite the response or prior events.
Caller context equality is diagnostic only. `CURRENT` requires every declared
input to be supported by an owner identity and to match; a demonstrated change
is `STALE`; unavailable/unsupported identity is `UNKNOWN`. An unsupported
dependency makes the overall result `UNKNOWN` even where other inputs match.

Qualification: deterministic unit/route tests cover matching, changed chapter,
unknown authority, unavailable service, unsupported/empty/duplicated dependency
sets and a false caller-currentness claim. An empty declared dependency list
cannot produce `CURRENT`. The operational `capsule` database was reconciled by
scope without rewriting packages or raw responses. Through the current
passwordless qualification Stephanie host and the read-only Mission identity
bridge, freshness was refreshed for all nine Ch03 responses. Every declared
input matched its owner identity:

| Package process | Responses assessed | Result | Inputs compared |
|---|---:|---|---|
| `chapter.metadata.generate` | 6 | `CURRENT` | chapter, metadata, CK-03 context |
| `chapter.research.discover` | 3 | `CURRENT` | chapter, metadata, CK-03 context |

The chapter and metadata raw-byte digests matched Writer's registered paths;
the CK-03 context digest matched Mission's working tree. Repository state was
`CLEAN`. Unsaved-editor state remains `UNOBSERVED`, so the result establishes
the saved source set only. Each refresh appended a Capsule freshness event;
the original package, raw response and existing events remain intact. The two
repository-review responses were outside the Ch03 adapter's supported scope
and were not refreshed by this qualification.

Mission `:8792` still reports the older Writer connection as unavailable. The
qualified UI on `:5174` uses the route-specific `:8793` read-only bridge for
the identity request and therefore displays the live `AVAILABLE` comparison.
Stephanie response detail displays the latest appended freshness and domain
events.

Freshness remains operation-scoped, not a universal transitive invalidation
graph. Only the package's explicitly declared inputs are compared. Research
verification, readability, cruft, candidate transformation, semantic
preservation, and technical-validation dependencies are not inferred from
chapter/metadata hashes. Missing dependency contracts remain unknown.

## Tracks B and C — Writer validation, Evidence, and candidate provenance

Writer's existing `/api/metadata/validate-candidate` now compares both supplied
source revisions with current Writer-owned chapter and metadata identities. It
returns `STALE` on mismatch and remains read-only. Focused tests cover valid,
invalid, wrong-chapter, stale chapter/metadata, and no-write behavior. A
retained structurally valid metadata response
(`rsp_75b60da0b090423b801fc7d85dc40f5c`) was validated by Writer `:8011` and
returned `VALIDATED`, `source_identity_state=CURRENT`, zero issues, zero model
calls, and `writes=false`. The same Stephanie adapter also returned the same
state against isolated Writer `:8012`.

Stephanie's research response path submits structured candidates to Writer's
`POST /evidence/api/capsule-research-candidates`. Review found request fields
alone cannot establish immutable Capsule provenance. The route now requires
the Writer runtime to provide `verify_capsule_response_provenance`, which must
resolve package and response from Capsule-owned history and return exact
matching identities. Without that owner capability, the route fails closed
with 503; a well-formed but mismatched proof is rejected with 409. Writer has
no such authority provider installed, so the hardened route is currently
unavailable until that integration exists. The proof contract also binds the
`chapter.research.discover` process, exact project/chapter subject, package
chapter/metadata source revisions, and a digest of submitted candidates. The
Capsule owner must derive that candidate projection from the retained response
using the versioned research parser; echoing the request digest is not enough.
Those owner-side semantics remain unimplemented and unqualified.

The Writer Evidence store now has a transaction method that inserts a
candidate batch atomically and refuses partial existing pairs or mixed
existing/new batches for explicit reconciliation. The route requires this method and no longer writes claims
and records through separate commits. Focused route tests use a memory store;
the production SQLAlchemy batch method has not yet been qualified against a
disposable database. The existing Writer DTO/ORM path also does not persist
DTO `meta` fields, so citation, locator, passage, relationship, and Capsule
provenance have not been shown durable in the real Evidence database. A
reviewed additive Writer schema change and isolated persistence test remain
required; no Writer migration was applied.

All imported records are `RAW_UNVERIFIED`, `abstain`, `pending`, `raw`, and
freshness `unknown`, with internal privacy. A source claiming `VERIFIED` stays
only a recorded model claim; the authoritative verification status is
`UNVERIFIED`, with no verification authority. The route performs zero model
calls, external fetches, manuscript writes, or promotion. Source-owner mismatch
returns 409 before ledger writes. Deterministic route tests cover false
verified claims, forged/missing/mismatched provenance authority, empty
normalized batches, idempotent retry, stale-source rejection, and unchanged
chapter bytes. The SQLAlchemy batch store rolls back all candidate pairs on
insert failure; in-memory SQLite tests also cover duplicate replay and reject
mixed existing/new batches. Production database behavior still needs
qualification.

The route does not verify bibliography existence or claim support. Unknown or
missing source, unsupported claim, absent quotation, insufficient support,
and bounded support are therefore not promoted by this adapter. No existing
deterministic verifier was shown to establish all these distinctions without
inference or external research; candidates remain unverified.

Before the provenance fail-closed correction, operational intake to Writer
`:8011` was attempted using the retained research
response `rsp_55789c89465b4cfc848fac8827d48a8d`. The PostgreSQL
`evidence_records` table lacks `source_path_hash`, so the ORM record lookup
returned HTTP 503 before an evidence record could be written. The old route
order had already committed one of three deterministic claim rows; a
read-only query confirmed one claim and zero records for this response. That
incomplete row remains untouched. No operational migration or repair was run.

Before that correction, the same Stephanie adapter sent the exact retained
response to isolated Writer `:8012`, backed by a newly created SQLite database under `%TEMP%`.
Intake returned `RAW_UNVERIFIED` for three candidates. First-run creation
count was three; replaying the exact payload created zero additional claims
or records. A read-only query confirmed three claims and three records, all
`verification_label=abstain`, `review_status=pending`,
`promotion_status=raw`, `freshness_status=unknown`, and
`privacy_tier=internal`. This is historical evidence for the earlier adapter
version and disposable storage only. It does not qualify the hardened route,
Capsule authority resolution, durable provenance fields, or operational
PostgreSQL persistence. The current qualification runtime has no Capsule
verifier and returns 503 before writing.

Knowledge-state and Workbench declaration joins remain `NOT_ASSESSED` or
unknown. No graph store or duplicate semantic owner was added. MRI remains
`UNKNOWN/BLOCKED`.

Workbench's existing `build_candidate_proposal` in
`src/workbench/publication_proposals.py` is explicitly for Worker-produced
candidates: it requires passing verification, a dispatch ledger, a ledger row
binding the exact replacement digest, and record-chain identity. It now also
refuses a missing candidate fingerprint or verification whose after-fingerprint
does not match it. However, the builder still accepts a caller-supplied ledger
and synthesizes record-chain markers; it does not independently load and
validate a retained Worker transformation record. Its tests use fixture
receipts, so the actual Worker provenance join remains unqualified. The
proposal remains pending and source/span-bound. No Capsule, author, or
deterministic Writer origin adapter exists in that contract. We did not
manufacture Worker evidence. A Capsule-origin candidate path therefore remains
an owner-system capability gap, not an accepted Workbench proposal.

Proposed convergence contract (design only): add a tagged origin receipt to
the existing proposal builder. The Capsule variant must be read back from
Capsule and bind the immutable package digest, rendered-prompt digest, raw
response ID/digest, exact source fingerprint, and exact replacement-byte
digest. Writer must bind its domain-validation result and evidence record IDs;
an independent reviewer must bind that same source and replacement; the
existing Workbench stale/span checks and explicit author decision remain
mandatory. The Worker variant continues to require its current dispatch
ledger/record-chain join. This contract needs Workbench-owner review before
implementation; a digest-shaped caller claim alone is not a verified Capsule
receipt.

The isolated service qualification stored these three records for response
`rsp_55789c89465b4cfc848fac8827d48a8d`:

- `capr_c1128a6c56669cfaba6d86b0dc0bf7a18134399a249de277`
- `capr_ee6dfc7e4202bd1cee5c471e8ed1decf18e4385c2823d5ae`
- `capr_fe042aacd8e01fa4fe0f1d65e33a1640274ac28179143823`

They are disposable Evidence records, not Workbench proposals or independent
semantic reviews. No replacement bytes were advanced to proposal state, and
no “passing” review was synthesized. The live Workbench OpenAPI still exposes
only its existing conversation proposal actions; the inspected
`build_candidate_proposal` requires Worker verification and dispatch-ledger
binding, and no Capsule-origin route is installed. A governed proposal
demonstration remains blocked pending a source-specific provenance contract
plus actual independent validation in Workbench; Apply/Undo compatibility
must then be qualified without adding a second mutation path.

## Track D — Capsule historical integrity

Read-only queries found ten malformed `process_runs` rows in
`capsule_qualification`: nine `test_…` IDs and `ck04q_8e791c3bbc9440329775e97cf45092a8`.
The `test_…` IDs are `test_2d51c5169b1840889e02d591a7bf0770`,
`test_8161ea083a7e4a0a9284392e3aaf1523`,
`test_8de95af9bdd049ecba775a8ee92d8359`,
`test_f98fdd8c45d74acc906e8e3b68c21062`,
`test_62b277ef33b348e48f51834cd06388d1`,
`test_2d8bb97edefc4a75bf39be7cfbdc6a6d`,
`test_fbb7d22135f94c7ea351b8319f9b4150`,
`test_bdc354d7e09f461fa32c136c1ca68adf`, and
`test_78acbdd38b544d5480614ea7b15eaf6b`.
They contain empty configuration objects and placeholder configuration
digests, so `PostgresProcessRunStore.get()` rejects them under the current
integrity contract. `list_recent()` calls `get()` for selected IDs and fails
the whole listing when it encounters one such row; it does not return a partial
page or quarantine the row. Their exact original writer/schema version cannot
be established from the retained records, so we do not claim a verified root
cause or that fail-closed is the right permanent history contract.

The operational `capsule` database contained no malformed process runs in the
read-only audit. It currently contains four packages and 11 responses across
all processes. Three Ch03 packages carry nine responses (six metadata and
three research); those nine now have `CURRENT` freshness events. Two
repository-review responses are outside the Ch03 comparison. No package/raw
response was updated, deleted, truncated, or repaired; freshness was appended
as lifecycle history.
The current lifecycle test fixture now creates valid runs through
`PostgresProcessRunStore.begin()` rather than inserting placeholder integrity
data directly. On the dedicated non-production database
`capsule_ck05_qual_20261127`, the adjacent `tests/integration/test_postgres_store.py`
passed (1 passed, 1.33 s), and the response lifecycle plus store qualification
passed earlier (2 passed, 2.97 s). This separates a clean isolated test result
from the contaminated shared qualification history. A history recovery or
quarantine contract remains undecided; no silent bypass was introduced.

## Focused verification

- Writer: `tests/web/test_capsule_evidence_adapter.py -m fast` — 8 passed,
  1.47 s. It includes disposable in-memory SQLite transaction rollback tests.
  The suite was run using the documented AITest escape hatch
  (`--aitest-mode=off`) after AITest's supervised command exited nonzero
  without executing the selected new tests; no AITest receipt is claimed for
  this escape-hatch run. The transaction failure case verifies claim and
  record writes roll back together.
- Stephanie: `tests/test_response_assessment.py` — 11 passed, 0.62 s; includes
  current/stale/unknown freshness, empty/duplicate dependencies, loopback
  Writer origins, and metadata and research adapter coverage.
- Mission backend: `backend/tests/test_chapter_editor.py -m 'not long'` — 9
  passed, 1 deselected, 1.00 s; includes equal-digest/wrong-path rejection.
- Mission frontend: the targeted source-bound Chapter Knowledge test — 1
  passed, 8 skipped by name filter, 1.53 s. It is in the suite marked long;
  only this relevant acceptance case was selected.
- Mission Vite/TypeScript production build completed successfully; Vite
  emitted its existing large-chunk advisory. The route-specific Vite proxy was
  exercised live through `:5174` and returned `state=AVAILABLE`.
- Workbench: `tests/test_publication_proposals.py` — 15 passed, 1.03 s;
  includes verification-to-candidate fingerprint binding and pending/no-apply
  behavior. These fixture tests do not qualify an actual Worker receipt join.
- Capsule: `tests/integration/test_postgres_store.py` on the dedicated
  qualification database — 1 passed, 1.33 s. The response/store PostgreSQL
  integration checks previously passed 2 tests in 2.97 s on that isolated
  database. These PostgreSQL integration tests are long-class tests and were
  run only for the CK-05 history acceptance gate. No unrelated full suite was
  run.
- The prior CK-04 long handoff suite was not repeated. The operational Writer
  PostgreSQL Evidence schema mismatch and absent Capsule-origin Workbench
  route remain blockers. No unrelated full suite was run.
- Independent read-only review: round 1 returned BLOCKED on five findings.
  Round 2 confirmed the initial hardening and identified a remaining required
  provenance join plus a mixed-batch contract mismatch. Round 3 returned
  **CONDITIONAL** for the fail-closed code: the verifier contract now binds
  process, subject, source revisions, and candidate projection; batch storage
  rejects mixed existing/new sets. The reviewer found no new material issue in
  this deferred boundary, while emphasizing that the absent verifier must
  actually resolve immutable Capsule history and derive candidates with the
  versioned parser before intake is enabled. Operational acceptance remains
  **BLOCKED**. Durable provenance is not stored by the existing Evidence ORM,
  and actual Worker record loading remains open.

## Operating and inspection path

1. Open the qualification Chapter Editor at
   `http://127.0.0.1:5174/projects/distillation/publishing?tab=chapter-editor`.
   This Vite instance proxies ordinary Mission API traffic to `:8792` and the
   exact Ch03 source-identity route to the read-only bridge on `:8793`. The
   existing shared UI on `:5173` still uses `:8792` directly and can show
   `UNKNOWN` for that identity route.
2. In **Authoritative source identity**, inspect chapter and metadata hashes,
   Mission context hash, repository state, and `unsaved-editor state:
   UNOBSERVED`. Current saved source identities are `AVAILABLE` and match the
   retained packages. The current hash comparison establishes saved bytes only.
3. Use **Prepare research discovery prompt** to open passwordless qualification
   Stephanie at `http://127.0.0.1:8767`. Select the exact retained package;
   response details show package/response identity and append-only freshness,
   validation, evidence-intake, and review/author/application states.
4. **Refresh freshness** appends another assessment. All nine existing Ch03
   responses currently read `CURRENT`; the two repository-review responses
   are outside this adapter's scope. A mismatch yields `STALE`; unavailable or
   unsupported authority yields `UNKNOWN`.
5. Do not use Evidence intake in the current host: its Writer `:8012` target
   is stopped, while Writer `:8011` still runs pre-hardening code against the
   incomplete PostgreSQL schema. Earlier SQLite intake records are historical
   qualification artifacts from before this hardening; they are raw/unverified
   only. The current Writer source tree fails closed without a Capsule-owned
   verifier, but that change is not loaded into either live Writer process.

Read-only checks used during this stage:

```powershell
Invoke-RestMethod 'http://127.0.0.1:8767/health'
Invoke-RestMethod 'http://127.0.0.1:8793/api/publication/chapter-editor/distillation/03-chapter.md/source-identities'
Invoke-RestMethod 'http://127.0.0.1:8011/api/metadata/source-identities?project_id=distillation&chapter=03-chapter.md'
```

## Acceptance and remaining work

| Requirement | CK-05 result |
|---|---|
| Owner-backed saved chapter/metadata identity | Qualified live through Writer `:8011`, Mission read-only bridge `:8793`, and qualification UI `:5174`; unsaved editor remains unobserved |
| CURRENT/STALE/UNKNOWN, append-only refresh | Nine live Ch03 responses assessed `CURRENT`; mismatch/unavailable cases remain fixture-qualified |
| Stephanie → Writer metadata candidate validation | Earlier live requests to `:8011` and isolated `:8012` returned `VALIDATED`, current source, zero writes/model calls; `:8012` is now stopped, and `:8011` should not be used for candidate intake |
| Capsule → Writer Evidence candidate intake | Historical pre-hardening intake created three raw/unverified records in isolated `:8012`; current source fails closed without the Capsule verifier. `:8012` is stopped; `:8011` has the operational schema mismatch and pre-hardening route process. Existing ORM also does not persist provenance `meta`. Atomic SQLAlchemy batch rollback is covered by isolated SQLite tests. |
| Bibliographic and claim-support verification | Not qualified; candidates remain UNVERIFIED |
| Knowledge-state / graph / MRI | Unqualified; MRI UNKNOWN/BLOCKED |
| Capsule provenance in Workbench proposal | Not supported by existing owner contract; live Workbench exposes no Capsule-origin route |
| Disposable governed proposal | Not produced; Writer evidence candidates are not Workbench proposals |
| Capsule historical compatibility | Clean isolated gate passed; contaminated qualification rows preserved; recovery contract open |
| Accepted intellectual improvement | Not achieved; CK-06 remains pending |

CK-05 remains **BLOCKED** for operational acceptance until Writer is connected
to Capsule-owned package/response verification; a versioned Writer schema
change durably stores candidate provenance and supports the live PostgreSQL
Evidence schema; the existing orphan claim from the failed attempt is
dispositioned through an explicit history-preserving path; Workbench validates
real Worker transformation records and accepts a governed Capsule-origin
candidate contract; and independent verification/author-decision joins are
demonstrated. The batch store rollback passes an isolated SQLite fixture test,
but production DB behavior and the runtime authority provider remain
unqualified. All nine saved Ch03 package input sets currently match
owner-source identities, but source identity does not verify citations,
research claims, or semantic correctness. No accepted intellectual
improvement is claimed; CK-06 remains pending.

## CK-05A/B follow-up — Capsule authority and isolated PostgreSQL (2026-11-27)

This follow-up supersedes earlier statements above that the current source has
no Capsule verifier, that provenance cannot round-trip through the Writer ORM,
or that only SQLite qualifies the batch store. It does not change the CK-05
operational status or qualify the existing Chapter Editor UI, Workbench, or
operational Writer database.

### CK-05A — Capsule provenance authority

Capsule now exposes `response resolve` and `response project` through its
existing local CLI. The registered consumer identities are
`writer.evidence.capsule_import` and `stephanie.response.assessment`; each is
bound to `chapter.research.discover@1.0` and
`distillation-03-chapter`. Resolution revalidates the embedded package IDs and
full digest against the indexed key, rendered-prompt digest, immutable
process-run configuration, output contract, Capsule materialization, source
input identities, response association, raw response digest and byte count.
It rejects unknown or unregistered consumers, incompatible process/subject,
and changed package/response identities. It returns origin/integrity only;
provider identity remains `UNKNOWN`, and research remains unverified.

The registered parser is
`capsule.research.dossier.projection@1.0.0`. It validates bounded types and
fields, canonicalizes URL/DOI and verification evidence, forces assessment
verification to `UNVERIFIED`, and hashes the canonical derived projection.
Invalid JSON/schema returns a Capsule-owned `INVALID` projection state. The
projection is non-executing and preserves content as inert data. Stephanie no
longer parses research responses independently. Its Writer request contains
only project, chapter, package digest and response ID; Writer invokes Capsule
itself through a curated local subprocess environment. Database credentials
stay server-side and are not passed through a browser request. This boundary
trusts the local Writer process and its environment; it is not a network
Capsule service or OS-level consumer identity protocol.

Read-only resolution of the retained synthetic response
`rsp_55789c89465b4cfc848fac8827d48a8d` succeeded from existing Capsule history:

| Identity | Resolved value |
|---|---|
| Package digest | `sha256:895366659e880ea531b104a3e15b09c23fb466ac453c57ae4b34632a0f9a1a60` |
| Rendered-prompt digest | `sha256:9cf3b5e224cdfc9a7c77bf29ba077bea91ec60b2fc951128c1c23f10dc5dcd92` |
| Raw response digest | `sha256:b323b46946c2cbef51a66c7d0d77ce0b009fb157baf6d1f851a30c097e2323a9` |
| Process and subject | `chapter.research.discover@1.0` · `distillation-03-chapter` |
| Derived projection | `sha256:80fcd900a41527500c74fd9391a6346e798e4098e61293ac8073e5ab6cb32e10` |
| Projection | `PROJECTED`, three candidates, parser `capsule.research.dossier.projection@1.0.0` |

Negative checks rejected unknown response, wrong expected package and
unregistered consumer. Unit tests cover invalid shapes, unhashable or wrongly
typed fields, unregistered candidate fields, and package embedded-ID mismatch.
Capsule’s existing append-only constraints protect retained package/response
rows from in-place mutation. No raw response or prompt was copied into the
Writer Evidence provenance record.

### CK-05B — Writer provenance, migration and PostgreSQL qualification

Writer `EvidenceRecordDTO` now carries nullable `provenance`; the ORM stores
it in nullable `evidence_records.provenance_json` and round-trips it after a
new database session. Older records with no provenance remain `NULL`. The
explicit Evidence migration v1 adds nullable `source_path_hash` and
`provenance_json`, adds `ix_evidence_records_source_path_hash`, and records
`evidence_schema_migrations` version 1. It never backfills provenance or runs
on application startup. Applying it requires the caller to name an exact
`expected_database`; `scripts/migrate_evidence_provenance.py` is dry-run by
default and requires explicit environment variables plus `--apply` to mutate.

The migration was applied to the dedicated isolated database
`writer_ck05ab_migration_20261127`, seeded with a representative legacy row.
The row’s ID and meaningful fields were unchanged; its absent path hash and
provenance remained `NULL`; replay reported v1 and made no change. Separate
isolated Writer runtime `writer_ck05ab_integrated_20261127` was pre-migration
seeded with a legacy unknown-origin row, migrated, then used by the full
Writer web application on `http://127.0.0.1:8012` (async lifespan workers
disabled). OpenAPI exposed
`POST /evidence/api/capsule-research-candidates`.

The actual controlled route path used the existing Stephanie adapter function
to post only Capsule IDs to that Writer service. Writer independently invoked
Capsule’s CLI against retained PostgreSQL history, compared the retained
chapter and metadata digests with current Writer identities, derived three
candidate claims, and committed all three claim/evidence pairs in one
transaction. A new session recovered all three records and their complete
Capsule/parser/source/citation provenance. Replay created zero rows. The
stored status remained `verification_label=abstain`,
`review_status=pending`, `promotion_status=raw`,
`freshness_status=unknown`, and `privacy_tier=internal`. No model call, external
fetch, manuscript write, metadata change, or promotion occurred. Actual
candidate IDs:

- `cap_ee6dfc7e4202bd1cee5c471e8ed1decf18e4385c2823d5ae` /
  `capr_ee6dfc7e4202bd1cee5c471e8ed1decf18e4385c2823d5ae`
- `cap_c1128a6c56669cfaba6d86b0dc0bf7a18134399a249de277` /
  `capr_c1128a6c56669cfaba6d86b0dc0bf7a18134399a249de277`
- `cap_fe042aacd8e01fa4fe0f1d65e33a1640274ac28179143823` /
  `capr_fe042aacd8e01fa4fe0f1d65e33a1640274ac28179143823`

PostgreSQL qualification covered complete insert, exact replay, different
batch, claim-insert failure, Evidence-insert failure, rollback of both rows,
partial pair refusal, mixed batch refusal, concurrent duplicate submissions,
and reopened-session provenance. Two calls synchronized before insertion
returned one create and one duplicate. A separate full database dump/restore
was verified between isolated databases: restored migration version 1, all
three response-linked candidates, and the legacy unknown-origin row were
present. The local server is PostgreSQL 16.8 while only PostgreSQL 18 dump
tools were available; the restore SQL removed the PG17-only
`SET transaction_timeout = 0` directive before loading into the isolated PG16
restore database. The tested backup is
`%TEMP%\writer_ck05ab_integrated_20261127_pg18.dump` (97,842 bytes,
SHA-256 `9595b212fccd0e2b3c3ea7adbdb4fb2529c3921dd1bb34bb73348fefa510f41d`);
restore target `writer_ck05ab_restore_20261127`. The backup and restore files
are local qualification artifacts, not repository deliverables.

The old operational partial claim remains a separate historical issue. Its
claim ID is `cap_ee6dfc7e4202bd1cee5c471e8ed1decf18e4385c2823d5ae`; the related
isolated candidate record above is in a different database and is not a repair
or completion of that operational row. Preserve the incomplete operational
claim for explicit history reconciliation; no repair was made.

### Operational boundary and remaining qualification

No CK-05 migration was applied to operational Writer database `writer`. A
read-only post-check found `source_path_hash` and `provenance_json` still
absent and no Evidence migration ledger. One earlier attempt to start the
standard Writer app from the repository directory let `writer.toml` take
precedence over the requested isolated database URL and exited before
accepting requests. Because there was no pre-start schema inventory, this
record does not claim that unrelated startup DDL could not have occurred.
That process was stopped; there was no Evidence migration or Evidence intake
against the operational service, and no further operational database access
was performed. The controlled `:8012` service is now the normal Writer app,
bound to the separately named isolated integrated database above.

Independent read-only review with `gpt-6-luna` found package-ID binding,
parser-schema bounds, and an exact migration target guard as material issues.
Those were corrected and re-reviewed. The reviewer found no new material code
finding and independently checked the restored database evidence. Review
qualification is isolated; it does not authorize an operational migration.

CK-05A — owner-backed implementation and real retained-history resolution:
**qualified with the local subprocess trust-boundary limitation stated above**.
CK-05B — additive migration, PostgreSQL persistence and controlled Writer
intake: **qualified in isolated PostgreSQL**. The existing Chapter Editor UI
and live Stephanie host were not used to submit this run; the actual
Stephanie-to-Writer adapter code called the controlled Writer HTTP service.
UI-level workflow acceptance remains open. Writer operational migration:
**not applied; independent review is complete, and a separate explicit owner
decision is still required**. CK-05C Workbench source-specific governance remains pending; CK-06
semantic/evidence review and author acceptance remain pending.

Focused direct pytest checks: Capsule projection/package tests, 11 passed
(0.39 s); Stephanie response assessment/adapter tests, 11 passed (0.56 s);
Writer adapter and SQLite transaction tests, 9 passed (1.33 s); isolated
PostgreSQL acceptance gate, 1 passed (1.23 s). Writer tests were run with
`--aitest-mode=off`; these are native pytest results, not AITest receipts.
Unrelated broad and long suites were deliberately skipped.

Before any separate operational decision, use a direct, isolated PostgreSQL
clone of the operational Writer database, after safely quiescing its
application connections; inventory that clone and confirm the independent
review. Do not use backup/restore for this qualification. The explicit
migration activation interface is:

```powershell
$env:WRITER_EVIDENCE_MIGRATION_DSN = '<approved Writer DSN from the secret store>'
$env:WRITER_EVIDENCE_EXPECTED_DATABASE = 'writer'
python scripts\migrate_evidence_provenance.py          # dry-run only
python scripts\migrate_evidence_provenance.py --apply  # only after a separate owner decision
```

The script refuses an apply unless `current_database()` exactly matches the
required database name. Migration v1 is additive and transactional: it adds
nullable columns and an index, records version 1, and preserves all existing
rows with no invented provenance. Recovery is by restoring the verified
pre-migration backup if an owner-approved migration must be rolled back; no
destructive down-migration is defined.

## CK-05C convergence and operational preparation — 2026-11-28

CK-05A/B isolation acceptance remains unchanged. This pass advanced the Writer
startup guard, inspected the real Chapter Editor/Stephanie route, inventoried
the operational Writer schema, and provisioned direct PostgreSQL test clones.
CK-05C and CK-05 overall remain **BLOCKED**; no
operational migration, orphan repair, manuscript change, metadata change,
external submission, model inference, production FABRIC action, commit, or push
was performed.

### Writer qualification startup guard

Writer configuration gives `writer.toml` precedence over `DATABASE_URL` and
`WRITER_DATABASE_URL`. `get_config()` runs before Writer runtime/store
construction, including when the web module is imported. The new opt-in guard
therefore runs after effective config resolution and before that config is
returned for runtime construction. With process-level
`WRITER_QUALIFICATION_MODE=1`, it requires process-level
`WRITER_EXPECTED_DATABASE`, requires PostgreSQL, and verifies the actual
`current_database()` identity. The guard policy is captured before `.env`
loading, latched for the process lifetime, rechecked on a cached-config path,
and prevents the development fallback after any failed qualification check.
The known operational database name `writer` is refused as an expected target.

Focused native pytest: `tests/core/test_writer_core_config.py` plus
`tests/core/test_evidence_provenance_migration.py`, **16 passed in 0.79 s**.
Controls cover isolated identity success, TOML overriding an environment URL,
actual DB mismatch, missing expected identity, connection failure, non-Postgres
URL, operational expected name, `.env` downgrade/redirect, cached config,
`.env` activation refusal, fallback refusal, and migration dry-run identity
matching. The migration apply path also rechecks the transaction connection's
database identity before lock or DDL; a fake-connection control rejects a
switched transaction target before any mutation. The AITEST-supervised
Writer attempt exited 4 without a pytest report; the successful result is the
direct/native pytest run with the AITEST pytest plugin disabled. Independent
read-only `gpt-6-luna` review initially found the dotenv and cache bypasses;
both were corrected and re-reviewed as **accepted for the startup-guard code
scope**. This is engineering review, not semantic manuscript review.

The guard is implemented in the `codex/ck05c-startup-guard` Writer branch but
has not been activated in the currently listening `:8012` process. That process
is Python 3.11, was launched by the earlier unmodified qualification script,
and does not set the new guard flags. It was not restarted or used for this
intake. A fresh controlled launch must explicitly set both guard variables in
its process environment before import; the live operational Writer service was
not started with qualification flags.

### Operational Writer inventory and isolated database copies

The operational target is PostgreSQL **16.8**, database `writer` on localhost
port 5432, resolved from the repository `writer.toml`. Read-only inventory
found 732 public tables, 8 rows in `evidence_records`, one row in
`evidence_claims`, no `evidence_schema_migrations` table, and no public
`alembic_version` or other migration-named table. The `evidence_records`
columns `source_path_hash` and `provenance_json` are absent. The known partial
claim `cap_ee6dfc7e4202bd1cee5c471e8ed1decf18e4385c2823d5ae` remains one claim
row with zero associated Evidence records; it has no metadata linking a Capsule
response. It was not repaired. No historical baseline exists to rule out
unrelated DDL during the earlier startup; the retained logs do not establish
such a baseline.

The user redirected qualification away from backup/restore and requested
direct database clones. The in-progress restore was stopped, the task-created
partial target `writer_ck05c_restore_20261127` was removed, and the exact
3,663,573,344-byte temporary archive created for this attempt was deleted.
No Evidence migration was run against operational `writer`.

Direct template clones were created from the live source databases while they
had no other connections:

| Source | Isolated test copy | Source/copy base tables | Status |
|---|---|---:|---|
| `ai` | `ai_test` | 83 / 83 | Cloned and identity/table-count checked |
| `alive` | `alive_test` | 47 / 47 | Cloned and identity/table-count checked |
| `capsule` | `capsule_ck05c_test_20261128` | 6 / 6 | Cloned and identity/table-count checked |

User-scope `AI_TEST_DSN` and `ALIVE_TEST_DSN` now point to their respective
copies. Capsule's existing `capsule_test` database was left untouched; the
separate dated Capsule clone is available for this qualification. The
operational `writer` database has eight idle application sessions, so
PostgreSQL cannot use it as a clone template yet. Those sessions and the live
service were left untouched. A Writer test clone remains pending a safe
application quiesce; no backup/restore path was started again.

### Chapter Editor UI integration

The qualification page at
`http://127.0.0.1:5174/projects/distillation/publishing?tab=chapter-editor`
loaded Distillation Chapter 03 and showed the chapter and metadata digests,
metadata validation `VALIDATED`, source comparison `AVAILABLE`, repository
state `CLEAN`, unsaved-editor state `UNOBSERVED`, and workflow `DESIGN_ONLY`.
The displayed source identity came through Mission's special `:8793` identity
bridge, which is configured to read Writer `:8011`; the normal Mission backend
`:8792` still defaults Writer observation requests to `:8010`. Neither route is
bound to the requested controlled `:8012` Writer process. The `:8012` process
was not restarted or used.

Opening Stephanie from the research operation showed the local prompt-only
`:8767` host with the attached Chapter 03 context and deterministic prompt
generator. It did not expose retained Capsule package/response selection or
Writer Evidence intake controls. No prompt was generated and no response was
submitted or replayed. Thus the Chapter Editor render is demonstrated, but
**CK-05AB-UI response selection and Evidence intake are NOT demonstrated**.
No new Evidence records were created.

### Workbench candidate-origin disposition

Workbench's existing untracked `publication_proposals.py` is a Worker-specific
data builder, not a registered route into the conversation proposal store. It
accepts a caller-supplied dispatch ledger and synthesizes chain markers; that
does not independently resolve a retained Worker transformation. Worker
provides `GET /v1/work/{id}` for in-memory work results and VFS ledger history
libraries, but no demonstrated owner-backed API that resolves the exact
transformation record chain needed by this proposal. Do not treat a fabricated
caller receipt as sufficient Worker authority.

Capsule already has `chapter.improve_readability`, but its owner-side response
projection registered for this path is only
`chapter.research.discover` / `capsule.research.dossier.projection@1.0.0`.
The retained CK-05 response is a research dossier, not an exact current-text /
replacement transformation. It cannot be converted into an editorial edit by
the Workbench builder. No new Capsule transformation, Writer validation,
independent semantic review, or Workbench proposal was fabricated. This leaves
the source-specific candidate-origin contract and common Workbench proposal
path blocked pending owner-backed Worker record resolution and a Capsule
transformation projection with exact source/replacement identity. Candidate
Apply/Undo and independent semantic verification remain unqualified.

The existing Workbench focused compatibility suites were run:
`tests/test_publication_proposals.py` and `tests/test_proposals_checks.py`,
**23 passed in 3.49 s**, AITEST receipt `exe_ad0a04c6943949fc`. They establish
current builder/check compatibility only, not owner-backed Worker provenance,
Capsule-origin support, semantic quality, or a real proposal application.
The Workbench full and long suites, Writer integration/PostgreSQL test module,
and broader Mission suites were deliberately not run; they are unnecessary for
the scoped guard tests and the live database migration remains unapproved.

### Acceptance decisions

- CK-05A — remains qualified within its stated owner-backed Capsule scope.
- CK-05B — remains qualified in isolated PostgreSQL only.
- CK-05AB-UI — **open**; the author-facing retained-response intake path is
  absent from the inspected UI/host combination.
- Writer startup guard — independently reviewed and accepted for the code
  scope; the current `:8012` process has not been restarted with the guard.
- Writer operational migration — **not applied**; use a direct isolated clone
  once the live Writer application can be safely quiesced, then qualify only
  against that clone.
- CK-05C — **blocked**; owner-backed Capsule transformation and Worker chain
  resolution, exact candidate validation, independent semantic verification,
  and Workbench proposal integration remain unimplemented/unqualified.
- CK-05 overall — **BLOCKED**. CK-06 genuine improvement remains separate.

## 2026-11-28 continuation — canonical restored Writer test database

The owner confirmed `writer_test` is now a restored copy of operational
`writer` and explicitly authorized its use for qualification. The earlier
database narrative above predates that restore and is superseded for the
current state by `CK-OVERALL-STATUS-NEXT-STAGES-2026-11-28.md`.

`WRITER_TEST_DSN` is available at Windows Machine scope. The current shell did
not inherit it; the qualification command imported it into its child process
without printing the credential. A fresh connection reported
`current_database() = writer_test`, role `writer`, PostgreSQL 16.8.

The restore process ended, but its exit code was not recoverable. The archive
was readable and contained 738 table-data entries. Source/test inventories
matched at 738 user relations. Representative historical row counts matched,
including 8 Evidence records and 1 Evidence claim; full-row digests matched
for those Evidence rows. The known orphan claim remains unchanged. The test
copy is qualified for the described scoped checks with the restore exit-code
limitation recorded.

The Writer qualification path now resolves only `WRITER_TEST_DSN` when
`WRITER_QUALIFICATION_MODE=1`, requires
`WRITER_EXPECTED_DATABASE=writer_test`, rejects configuration redirection,
and checks database identity before initialization. The explicit Evidence
migration ledger has v1 (Capsule provenance columns) and v2 (ORM compatibility
columns/indexes); both were applied to `writer_test` only. Replay was
idempotent. Historical rows retained their original values and new provenance
fields remained null. The known orphan was not repaired. A PostgreSQL-backed
intake gate passed after the ORM drift was corrected; its synthetic records
remain scoped, unverified, pending and raw.

Focused checks: Writer config and migration unit tests — **27 passed in
0.60 s**; PostgreSQL provenance integration gate — **1 passed in 0.75 s**.
The focused web startup and Capsule adapter run had **9 passed, 3 failed**;
all three failures occurred during import because `bleach` is missing from
this environment. The new qualification lifespan test is therefore not yet
executed. No controlled Writer service was started. No model inference,
external submission, manuscript or metadata modification, Evidence promotion,
operational database migration, commit or push occurred.

CK-05AB-UI and CK-05C remain open: browser-based retained-response Evidence
intake, Capsule exact-edit projection, independently resolvable Worker record
chain, and Workbench candidate convergence have not been demonstrated. The
next action is to complete the controlled test-only Writer runtime setup and
then continue those owner-backed integration gaps. The test policy requires
the stage report to distinguish short verification from the longer/full
suites, which remain deliberately deferred.

### 2026-11-28 guarded-runtime and review continuation

An independent read-only gpt-6-luna code review initially identified a
qualification runtime URL override that could bypass the verified config and
insufficient migration shape checks. The code was corrected to reject
alternate URL and injected persistence/memory inputs in qualification mode,
pin qualification DSN and expected identity for the process lifetime, fail
closed on operational DSN identity errors in development, and validate
migration ledger contents plus PostgreSQL column/index shape. A follow-up
independent review found no blockers for those supplied safeguards. A final
review of a small subsequent runtime compatibility adjustment was attempted
but ended with OpenCode `ECONNRESET`; that last delta has test and live smoke
evidence but no separate independent review.

Qualification runtime construction now creates legacy `Memory` internally
from the already verified `WriterConfig.db_url`, after the identity guard has
passed. The controlled service was restarted at
`http://127.0.0.1:8013`; startup completed with bus workers disabled, and
`/desk/health` returned HTTP 200 (`desk_runtime=ok`, `project_catalog=ok`,
overall `degraded` solely because the local artifact report is missing).
The service remains available for the next controlled integration steps.

Post-fix verification:

- `tests/core/test_writer_core_config.py` and
  `tests/core/test_evidence_provenance_migration.py`: **36 passed in 0.87 s**.
- `tests/integration/test_evidence_provenance_postgres.py`: **1 passed in
  1.11 s** against `writer_test`, using UUID-scoped synthetic entries.
- Short `tests/web/test_writer_web_startup.py` and
  `tests/web/test_capsule_evidence_adapter.py`: **11 passed in 6.61 s**;
  the app-import case is marked `@pytest.mark.long` and was deselected.
- Migration dry-run against canonical `WRITER_TEST_DSN`: database
  `writer_test`, version 2, no missing columns or indexes, no changes pending.
- Adjacent `tests/runtime/test_cli_runtime_boundary.py`: **4 passed, 5 failed
  in 16.72 s** on unrelated import-boundary and CLI fixture assertions. This
  longer suite was not repeated. Full/long suites remain deliberately deferred.

No operational database migration, historical orphan repair, manuscript or
metadata change, inference, external submission, Evidence promotion, commit,
or push occurred. CK-05AB-UI and CK-05C still require retained-response UI
intake and owner-backed Capsule/Worker/Workbench provenance integration.


## 2026-11-28 continuation addendum — integrated UI and exact edit

The latest practical acceptance evidence is recorded in `CK-OVERALL-STATUS-NEXT-STAGES-2026-11-28.md`, section “CK-05C practical workflow evidence.” It supersedes earlier statements in this record that the retained-response UI, Evidence intake, and Capsule exact-edit projection were absent. The browser demonstration used local qualification services, a Capsule test DB, `writer_test`, and a synthetic retained response. It created three idempotent raw/pending/unverified Evidence entries and projected one synthetic exact edit without modifying a manuscript.

The exact package/response IDs, digests, candidate IDs, parser version, focused tests, independent Writer delta review, and baseline-comparison disposition are recorded in the dated status addendum. Worker owner-backed HTTP resolution, Workbench candidate integration (held by its repository independent-review gate), semantic review, and Apply/Undo remain unqualified. CK-05 overall remains BLOCKED.


## 2026-11-28 continuation addendum — Workbench bridge review

The independent read-only review of Workbench's existing untracked `publication_proposals.py` bridge is recorded at `C:/Projects/workbench/docs/reviews/CK-05C-WB-INITIAL-BRIDGE-REVIEW.md` and summarized in the dated overall status. The decision is **REJECT for governed Apply integration**: the bridge's package line spans do not meet Workbench's single editable paragraph proposal contract; its caller-supplied Worker ledger and fingerprint fields are not owner-backed provenance; source freshness is not enforced by ordinary Apply; and it has no active tray/conversation or author decision binding.

No Workbench implementation changes were made after review, following the commission's stop condition and Workbench `AGENTS.md` review gate. The existing bridge and tests remain untouched. The gate requires findings to be closed and independently re-reviewed before integration work proceeds. Capsule-origin Workbench inspection, Writer candidate validation, independent semantic review, and disposable Apply/Undo remain NOT DEMONSTRATED. CK-05 overall remains BLOCKED. No tests were run in this read-only review continuation.

## 2026-11-28 continuation addendum — CK-05C-WB-R1 remediation

The owner authorized correction of the rejected CK-05C Workbench bridge findings within the same milestone. The Workbench branch now contains a bounded Capsule exact-edit admission adapter: it resolves Capsule response/package data through the owner interface, binds an exact edit to one canonical editable paragraph in the active book and pinned conversation tray, and persists an ordinary proposal whose application remains blocked pending Writer validation, independent semantic review and explicit author approval. The old Worker builder now refuses caller-asserted provenance. Stephanie exposes a loopback-only, explicit handoff for an eligible retained Capsule exact edit.

This is an implementation report, not milestone or operational acceptance. Independent gpt-6-luna review ACCEPTED WITH LIMITATIONS the bounded fail-closed Capsule pending-proposal code, but rejected governed Apply and milestone acceptance. It found a High bypass where `accept(pid, replacement=...)` could override the immutable candidate after a future eligibility change. Workbench now rejects replacement overrides for Capsule exact edits; the focused regression set passed 20 tests in 2.87 seconds (AITEST receipt `exe_92008abdec04498e`). Independent delta review closed that finding. No positive owner-resolved live Capsule candidate was admitted: prompt preparation on the existing qualification host stopped with `prepared run has no retained prompt for its configured handoff stage`. The synthetic Workbench page demonstrated a controlled refusal for a deliberately nonexistent response, not valid candidate inspection. Writer validation and independent semantic review were NOT_RUN; no approval was created; candidate-specific Apply/Undo was NOT_RUN. Existing unrelated fixture Apply/Undo tests passed, but do not qualify this candidate. The Workbench fast suite timed out at the AITEST wrapper's 30-second limit after 18 selected tests passed, so comprehensive scope remains incomplete. See `C:/Projects/workbench/docs/reviews/CK-05C-WB-R1-RESULTS.md`, `CK-05C-WB-R1-INDEPENDENT-REVIEW.md` and `CK-05C-WB-REVIEW-CLOSURE.md` for exact dispositions, commands, evidence and limitations.

**Current verdict:** limited code-review acceptance for blocked Capsule pending-proposal data; milestone/operational acceptance NOT ACCEPTED. The Accept replacement override is corrected and independently delta-reviewed. Capsule operational admission, Worker resolver/history, Writer validation, semantic verification, real author approval, actual candidate inspection and candidate-specific Apply/Undo remain NOT QUALIFIED. CK-05 overall remains BLOCKED. CK-06 has not started. No real manuscript, production database, production service, model inference, external submission, commit, merge or push was used for this remediation.

## 2026-11-28 continuation — positive CK-05C-WB Capsule admission

The retained synthetic Capsule exact-edit response `rsp_c73b15ef36694b338107cb73ad3d954b` (package `sha256:d4f8ae2d693b8981c62cddf6df4920e95d7300f7fee52a28dde291e919764520`) was resolved and admitted by Workbench's actual candidate route in an isolated environment. It became pending proposal `capsule.1fad4deca42b126bf8a5c86eb4d21789`, bound to canonical paragraph `P5`, with Writer validation `NOT_RUN`, independent semantic review `PENDING`, author approval `PENDING`, and application `eligible: false`. The source was a disposable copy whose digest matched the Capsule source revision. No manuscript was edited. Capsule resolution used only `capsule_ck05c_test_20261128` and may have registered its consumer there. The response metadata says “Synthetic CK-05C fixture” and “Not a real model.”

The proposal record was inspected through the Workbench API; valid-candidate browser navigation/display was not demonstrated. Worker owner-backed resolution and genuine history remain unqualified. Writer validation, independent semantic review, author approval, and candidate-specific Apply/Undo remain outstanding. The fast Workbench suite remains incomplete (AITEST 30-second timeout after 18 selected tests passed). The milestone and CK-05 remain blocked; CK-06 has not started. No inference, production state, real manuscript mutation, external submission, commit, merge, or push occurred. Exact IDs, state and the first failed harness assertion are detailed in Workbench `docs/reviews/CK-05C-WB-R1-RESULTS.md`. This evidence-only continuation changed no code after the independent review.

## 2026-11-28 continuation — CK-05C-WB-R2 deterministic checks and P5 dossier

R2 reused the same retained synthetic Capsule candidate and did not repeat
admission or projection work. The actual original and recommended P5 text,
context, metadata intent, declared argument/Evidence links, exact identities,
Writer observations, and an undispatched semantic-review request are recorded
in Workbench `docs/reviews/CK-05C-WB-R2-P5-REVIEW-DOSSIER.md`.

Writer's deterministic `preflight` ran on disposable full-book before/after
copies. Both owner-backed reports were persisted and reread from qualification
database `writer_test`: `val_report_8d74b7dcd12fb9427172108c` for the original
logical-text fingerprint and `val_report_1b140c7901c22d1b28123bc4` for the
proposed fingerprint. Both report `WARN / REVIEW` with the same Medium
`SUSPICIOUS_FENCE_CAPTURE` warning at lines 438–475, outside P5. The legacy
argument extractor reports identical metadata/argument observations before
and after. These are structural checks, not a Writer-owned exact-candidate
validation contract, semantic correctness, Evidence grounding or readability
gain. The Workbench candidate therefore remains `writer_validation: NOT_RUN`;
candidate validation is NOT QUALIFIED.

An in-process TestClient Accept request against the retained candidate refused
HTTP 400 for Writer validation, semantic review and author approval. Hashes for
the proposal state and disposable chapter were unchanged. This is negative
control evidence only. Candidate-specific Apply/Undo was not run: the candidate
is ineligible and the existing Apply path's ordinary Writer finding link is
absent for this Capsule proposal. An independent read-only gpt-6-luna reviewer
confirmed those limits and recommended keeping the milestone blocked.

R2 focused Workbench tests passed: external-candidate gate tests (2 passed,
receipt `exe_6b94139c59ea4bf9`) and publication proposal tests (2 passed,
receipt `exe_6e8ef8b06a5c48c3`). The broad fast suite remains incomplete from
its earlier AITEST timeout after 18 selected tests. Valid-candidate browser
inspection remains NOT DEMONSTRATED after automatic tool-review rejection of
the disposable UI launch; no alternate launch was attempted. Semantic review
has not been submitted; author approval is not given; Worker provenance is
unqualified. No inference, external submission, actual manuscript/metadata
mutation, operational DB change, migration, commit, merge or push occurred.
CK-05C-WB-R2 and CK-05 remain BLOCKED; CK-06 remains NOT STARTED.

## 2026-11-28 continuation — CK-05C-WB-R3 convergence and practical focus

R3 retains the synthetic P5 admission and paired Writer reports as engineering
evidence, records the minimal Writer-owned exact-candidate receipt contract,
and redirects editorial inspection to the five-condition overview in frozen
Ch03 lines 40–44. The contract is a proposal only: Writer currently validates
text snapshots but does not issue a candidate-bound receipt; Workbench's
canonical Apply path requires a current Writer finding link. No finding was
fabricated and no gate was bypassed. Exact contract, diagnostic dispositions,
opportunity assessment and limits are in
`CK-05C-WB-R3-CONVERGENCE-REPORT.md`.

A `chapter.improve_readability` v1.1 prompt was prepared for the selected
sentence with source fingerprints and bounded chapter context. The rendered
prompt and Capsule JSON package are under `prompts/`. Preparation used
`--no-persist`; no model call, inference, external submission or response
import occurred. The package remains internal and is not an approval or
validation result.

The frozen Ch03 pattern/complexity/needs-evidence observations remain
non-verdict signals. Six of the seven high complexity signals are short
reference entries and the seventh is a formula introduction, not confirmed
editorial defects. MRI remains unknown/blocked, knowledge and Evidence joins
remain unqualified, Worker origin remains separate, and valid-candidate browser
inspection and candidate-specific Apply/Undo remain outstanding. No code,
database, manuscript, metadata, service, commit, merge or push changed in R3.
No tests ran because this was a read-only review and prompt-preparation
continuation; no long suites ran. CK-05 remains BLOCKED; CK-06 remains NOT
STARTED.

## 2026-11-29 continuation — Writer candidate receipt and Workbench resolver

The 2026-11-28 R3 convergence section above records the state at that time. A
bounded implementation now adds Writer's immutable exact-candidate validation
receipt and a Capsule-specific Workbench resolver. Writer independently reads
its registered source, checks exact span/replacement identity, runs paired
preflight, preserves inherited findings, and records candidate-specific delta
without converting profile `WARN / REVIEW` into `PASS`. It leaves semantics,
Evidence grounding, editorial value, origin authority and application
eligibility unknown/not decided. Workbench re-resolves Capsule and fetches the
receipt with current source freshness at the existing canonical editorial
Apply boundary. No finding is fabricated; the existing journaled Apply/Undo
transaction remains the sole mutation path.

The additive PostgreSQL receipt migrations v1/v2 were applied and replayed on
the explicitly verified `writer_test` clone only. The inspected triggers
rejected UPDATE, DELETE and TRUNCATE in transaction-scoped checks, which rolled
back without leaving fixture rows. Operational `writer` was untouched. Writer
focused tests passed 13/13 directly; AITEST selected zero newly added Writer
nodes. Workbench focused candidate tests passed 15/15 under AITEST. The
adjacent proposal/apply scope timed out after 37 passes with no failures; the
final fast-suite attempt timed out after 19 selected tests passed with no
failures, so comprehensive verification is
incomplete. App-wide Writer startup is not qualified because the current
environment's import chain lacks dependencies; the base worktree also fails
its nearest startup test on a missing module.

The first independent review rejected four issues; the first re-review found
one additional P2 on disabled triggers/index shape validation. Migration
inspection now checks trigger enablement, exact valid/ready index definitions,
receipt uniqueness, primary key and required NOT NULL columns. A rollback-only
PostgreSQL refusal test confirmed disabled-trigger and renamed-index states
are rejected. The final independent code-scope review accepted the corrected
implementation. PostgreSQL committed-session
receipt round-trip, full Workbench fast-suite evidence, valid-candidate browser
inspection, independent semantic-review owner integration, a successful
candidate Apply/Undo and author approval remain outstanding. Non-Capsule origin
resolvers remain unsupported/blocked. CK-05 remains **BLOCKED** and CK-06 is
**NOT STARTED**. See the R3 addendum in
`CK-05C-WB-R3-CONVERGENCE-REPORT.md` and Workbench
`docs/reviews/CK-05C-WB-R3-RESULTS.md` for exact commands and limits.
