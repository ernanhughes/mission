# CK-02 — Ch03 deterministic and prompt-package qualification

**Status:** qualified components accepted by the author with limits on 2026-11-27; CK-03 implementation followed  
**Observed:** 2026-11-27  
**Chapter source:** `C:\books\distillation` / Chapter 03  
**Inference:** no Capsule prompt dispatch; MRI provenance requires clarification before it can satisfy the no-model gate

## Frozen source identity

| Input | Identity |
|---|---|
| Repository | `C:\books\distillation` |
| Branch / HEAD | `main` / `f46bc8aae958c7892d5db3c70bead10e3f5ceb6c` |
| Chapter | `content/books/distillation/03-chapter.md` |
| Chapter SHA-256 | `04681e7525cd275c57a1b26453b1a28752be130de420b78bed4c7362b7c10bab` |
| Metadata | `metadata/03-chapter.yaml` |
| Metadata SHA-256 | `d3ab7fbc8598b2c21d91775cb905c158011d4e3f0c5a1cc498b7ddbcff90af1e` |
| Source worktree | Pre-existing untracked work remains untouched; no tracked chapter/metadata changes were introduced. |

The hashes above are raw-file SHA-256 values. Chapter and metadata bytes
attached to both Capsule packages were compared byte-for-byte to these source
files.

## Deterministic and owner-system results

### Metadata and intended structure

`writer metadata validate --project distillation --project-root C:\books\distillation --json`
validated all 42 current chapter metadata contracts. All 42 were valid. Ch03
resolved to `writer.metadata.technical_chapter.v1`, with schema and handler
validation both passing and no warnings/errors.

The Ch03 contract declares 18 concepts, five arguments, 13 evidence entries,
seven inherited concepts, and nine introduced concepts. Its declared title is
“A teacher is more than a larger model.” A separate Writer Argument metadata
read returned `ok: true`; it did not create a joined current Evidence or
Workbench graph result.

### Pattern, cruft, and complexity

All three outputs bind to the frozen chapter hash and are read-only:

| Capability | Result | Limits |
|---|---|---|
| Writer artifact pattern service, schema `writer.artifact.patterns/1` | 42 pattern matches across six types; `model_calls=none`, `embedding_calls=none`, `writes=none`. | Matches are review signals. The service’s artifact score is not chapter quality. |
| Writer `cruft review` | 0 candidate findings; 2 preserved-honesty records; 7 needs-evidence records; no model candidates. | Zero findings does not establish that the chapter contains no cruft or needs no evidence. |
| Writer `complex review` | 59 findings/signals: 50 medium, seven high, two low; 41 model-candidate items; coverage 78 assessed blocks / 4,126 assessed words. | Heuristic observations/candidates, not confirmed defects or comprehension evidence. |

No independent semantic classification of these outputs was performed.

### MRI — not yet accepted for the no-model gate

The existing MRI CLI was invoked with deterministic observer and beat modes,
`--quality-model none`, `--semantic-model none`, and output directed to a
temporary directory. It returned `succeeded_with_warnings`, matching the
frozen chapter hash; the quality and semantic stages were skipped. It reported
15 sections and these warnings: `chapter_reducer_fallback`,
`deterministic_section_observer`, `reference_section`, and
`no_explicit_findings_extracted`.

The same report has `embed_runtime_used: true` and names an embedding identity
based on `mxbai-embed-large`. The report does not establish whether that flag
comes from section-local evidence or an actual embedding call. Therefore this
run is retained as an observed, **unqualified** result; it is not used as proof
that MRI completed without a model/runtime call. The safe CK-02 state is
`UNKNOWN/BLOCKED` for the no-model MRI requirement until this provenance is
resolved. No MRI prompt, provider, semantic, or quality model was intentionally
requested, and no further MRI call was made.

The report’s alignment includes 18 concepts, five arguments, 13 evidence
items, zero declared-not-observed entries, and 40 observed-not-declared items.
Those counts are not interpreted as correctness or gap findings without
independent identity/source reconciliation.

### Evidence, knowledge-state, and graph joins

The exact Ch03 metadata is validated and includes authored Argument and
Evidence declarations. CK-02 did not establish current Evidence-owned verdicts,
Writer knowledge-state ledger revision, or an active-chapter Workbench graph
projection for this source. Those inputs remain `UNKNOWN/NOT_ASSESSED`; they
must not be displayed as empty or complete. This is a concrete join/adapter gap,
not authorization for Mission to recreate those domains.

## Real Capsule prompt packages

Two new Hydra-composed process definitions reuse Capsule’s existing
`collect_document_context` and `compile_capsule` actions and its existing
Jinja handoff template `repository/handoff.md.j2`:

- `chapter.metadata.generate` v1.0
- `chapter.research.discover` v1.0

Both were executed in `prepare-prompt` mode for the frozen Ch03 chapter and its
actual metadata attachment. Capsule process validation reports both
executable, with two stages and six registered actions in the catalogue.
The package verifier recomputed package, prompt, and resolved configuration
digests; it compared the chapter and metadata attachment bytes to the frozen
source. All checks passed.

| Package | Run ID | Package digest | Prompt digest | Config digest | Template digest |
|---|---|---|---|---|---|
| Metadata | `run_84ea46cc3e3e41e8a30458ac8a92ee3c` | `sha256:3a31e78298984150cb754d08a7c89ce8fd5efd5149a5969d50af99c5cfed6c08` | `sha256:356191ef3ae834eeb36dc948d0a86213347f6f908dfc0ad2105b069d2c7bab05` | `sha256:97ff616a26a5082476a053a87fa256588c54611c29cb9942f3335a107e5e46f0` | `sha256:109b5776a3d1127952acc53f4501203e5bc122660d8a609ab39094797e97eddc` |
| Research | `run_4ce1e81bf80e423b89bfd0810d16ca67` | `sha256:0c2d286ea27757e49c3435d30ba04b6d6a128df039edad27b11f4b29f27876b9` | `sha256:6a0a882589231f5e371b87f1445e1ed75f0dd835bb6637fc8dc781cfea0b818d` | `sha256:e887fd0a13b9e93dd0e6f2a537bb1c555838a2425bd671f63985b304ef3a2829` | `sha256:109b5776a3d1127952acc53f4501203e5bc122660d8a609ab39094797e97eddc` |

Both packages bind chapter SHA
`04681e7525cd275c57a1b26453b1a28752be130de420b78bed4c7362b7c10bab` and
metadata SHA
`d3ab7fbc8598b2c21d91775cb905c158011d4e3f0c5a1cc498b7ddbcff90af1e`. The
package records `preliminary_analysis=not_run`, `dispatch=not_dispatched`, and
`external_dispatch_performed=false`; external provider/model, usage, and
billing remain unknown. The exact prompt packages are retained under the
ignored local evidence directory `data/chapter-knowledge/ck02/`.

Capsule verifies each supplied attachment's content fingerprint against the
attached bytes. Its source URI and declared upstream revision are still
host-supplied claims; Capsule does not resolve a Workbench URI or verify that
the upstream revision identifies those bytes. For this frozen local fixture,
the attached bytes were independently compared byte-for-byte with the selected
chapter and metadata files. A live Chapter Editor must display the upstream
revision as host-attested and the content SHA as Capsule-verified.

## Dependency/freshness fixture

A disposable Capsule fixture held the chapter bytes and process definition
constant while changing one metadata attachment. The metadata attachment
fingerprint changed, and the resulting Capsule, rendered-prompt, and package
digests all changed; the chapter revision and resolved process-configuration
digest stayed constant. This qualifies dependency identity for prompt
preparation. It does **not** qualify a persistent stage-state engine or
transitive workflow invalidation; Mission has no Chapter Editor stage store or
renderer yet.

## Proposed reusable workflow contract

The Chapter Editor design also has a versioned, machine-readable proposal at
[`workflow/technical_chapter_v1.yaml`](workflow/technical_chapter_v1.yaml),
constrained by [`workflow/technical_chapter_v1.schema.json`](workflow/technical_chapter_v1.schema.json).
It declares 20 stages, dependency and invalidation inputs, execution modes,
qualification states, and acceptance descriptions. It is explicitly
`design_only`: Mission does not load or execute it. The schema validates the
shape of the contract; it does not resolve `capability_refs`, certify the
stage qualifications, or make the workflow operational. Capability references
are documentation identifiers pending a future owner/API mapping.

## Verification and scope

Focused Capsule verification:

```text
tests/test_process_execution.py
  selected: chapter_prompt_processes, document_attachment_fingerprint,
  changed_metadata_attachment, unsaved_document_content,
  hydra_composes_two_reusable_processes
  result: 5 passed, 13 deselected
  slowest selected test: 1.07s
```

The pre-existing multi-process prompt test measured 3.14s during initial
qualification and is now marked `@pytest.mark.long`; it is deliberately
deferred from the final short verification loop. No Mission UI tests were run
because no UI code changed. Process schema validation succeeded for both new
Capsule definitions. The proposed workflow YAML/schema were structurally
validated (20 unique stage IDs; all dependency references resolve; acyclic
dependency graph; schema constraints pass). The original chapter and metadata hashes are unchanged;
no manuscript, metadata, Workbench data, production FABRIC, deployment, commit,
or push was changed/performed.

Repositories changed: Mission programme docs and ignored local CK-02 evidence;
Capsule process YAML, bounded attachment handling, and focused tests. Writer
and Distillation source repositories were read-only. No model inference or
external prompt submission was part of Capsule prompt preparation. The MRI
provenance caveat above remains open.

## Current acceptance decision

The author accepted the qualified CK-02 components with limits on 2026-11-27.
The independent CK-01 review completed conditionally after the workflow v1.1
prerequisite correction; see [CK-02Q review and acceptance](CK-02Q-REVIEW-AND-ACCEPTANCE.md).
MRI's no-model status remains unknown/blocked. Evidence, knowledge-state, and
Workbench joins remain unqualified. Initial Worker reviewer attempts returned
no review and retain unknown inference/usage status; the separate Codex review
is recorded in CK-01 review status.
