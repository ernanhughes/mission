# CK-02Q — Independent review and component acceptance

**Status:** accepted by author with component-level limits; workflow contract corrected; CK-03 implementation authorized  
**Scope:** read-only CK-01 / CK-02 review, workflow prerequisite semantics, and MRI provenance source inspection  
At CK-02Q gate closure, no Mission UI or workflow runtime had been implemented. CK-03 later added a read-only Chapter Editor and presentation of the workflow contract; the workflow YAML remains non-executable.

The author accepted the component-level CK-02 matrix for CK-03 implementation.
Acceptance retains the limits below: MRI remains `UNKNOWN/BLOCKED`; Evidence,
knowledge-state, and Workbench joins remain unqualified; no external inference,
manuscript/metadata change, response import, repair, release, production FABRIC,
commit, or push is included.

## Independent review

**Reviewer:** separate Codex review agent `/root/ck01_independent_review`  
**Scope inspected:** Mission charter, Chapter Editor direction, CK-02 report, workflow YAML/schema; Capsule process configs, catalog/composition, attachment validation, prompt digest code; Writer MRI provenance source.  
**Method:** source/document review only; no edits, tests, inference, or reproduction of Capsule run outputs.

**Verdict:** CK-01 architecture is conditionally acceptable after correcting the workflow dependency contract. The correction is now present in workflow version 1.1. The reviewer did not independently reproduce the Ch03 outputs or prompt-package digests; those remain attributed to the CK-02 qualification record.

| Finding | Disposition |
|---|---|
| Unqualified `chapter_integrity` hard-gated five otherwise qualified actions. | Corrected in workflow v1.1: `chapter_snapshot` is an input prerequisite; it is not an execution result. Metadata, patterns, research prompt preparation, cruft, and complexity no longer require the integrity stage to execute. |
| Metadata validation and metadata prompt preparation were combined under one stage result. | Corrected with separate operation contracts and result types under stable stage ID `metadata`: Writer validation result and Capsule metadata prompt package. |
| Capability references were descriptive IDs without a Mission registration mapping. | Fail-closed in the contract: operation references are not Mission-actionable. Exact adapters must be allowlisted and verified before implementation can expose an action. |
| Attachment source reference/revision are supplied by the host; Capsule verifies content fingerprint but does not resolve the URI or prove the claimed upstream revision. | Retained as a provenance limitation. The frozen local fixture was byte-compared to source; future live integrations must label source revision as host-attested and separately identify Capsule-verified content digest. |
| `embed_runtime_used=true` cannot be treated as proof of embedding execution. | Investigated below. Historical Ch03 output remains unavailable for a no-model acceptance claim; no new MRI call was made. |

## MRI provenance investigation

Source inspection found a provenance classification defect, not evidence that
embedding inference occurred:

- Writer `mri/engine.py` `_build_provenance` sets `embed_runtime_used` to
  `bool(observation.sections)` when it has no alignment summary. Thus a
  section-bearing deterministic observation can set the flag without an
  embedding call.
- The alignment summary also infers the flag from evidence-source labels
  (`embedding_chunk`, `section_local`, `section_embedding_local`) rather than a
  call-level runtime trace. Those labels do not uniformly prove that an
  embedding operation ran.
- The retained Ch03 JSON reports deterministic observation, quality and
  semantic model `none`, and 56 evidence records whose source is
  `deterministic`. Its `mxbai-embed-large` identity is a configured runtime
  identity, not a receipt of execution.
- The technical-profile alignment path is deterministic by source inspection;
  the retained report does not contain call-level embedding telemetry.

Therefore `embed_runtime_used=true` is **unreliable provenance** and the report
does not establish embedding execution. The retained result is not rewritten.
Keep the MRI no-model acceptance state `UNKNOWN/BLOCKED` until the owner emits
reliable call-level provenance or MRI is explicitly unavailable in that mode.
This ambiguity does not block unrelated read-only operations.

## CK-02 component-level acceptance matrix

| Component | Accepted disposition | Evidence / limit |
|---|---|---|
| Frozen Ch03 and metadata identity | Accept | Exact raw-file hashes recorded; prompt attachments compared byte-for-byte to those frozen files. |
| Writer metadata validation | Accept | All 42 current metadata contracts valid; Ch03 schema and handler passed. |
| Writing-pattern detection | Accept as observations | 42 matches; recorded as signals, with no model/embedding/cache/write reported by the service. |
| Cruft detection | Accept as observations | Zero candidates, two preserved-honesty records, seven needs-evidence records; zero is not proof of no issue. |
| Cognitive complexity | Accept as observations | 59 signals (7 high, 50 medium, 2 low); not confirmed defects or a quality score. |
| Metadata Capsule preparation | Accept | Prompt package, prompt, resolved configuration, and template digests verified; no provider dispatch. |
| Research Capsule preparation | Accept | Same digest and frozen-input checks; preparation only, no research execution. |
| Attachment dependency fingerprinting | Accept for content identity | Changed metadata bytes changed Capsule/prompt/package digests. The upstream URI/revision remains host-attested, not resolved by Capsule. |
| MRI deterministic/no-model execution | Blocked / unknown | Provenance field is defective and no call-level trace is retained. |
| Joined Evidence projection | Not qualified | Current Writer Evidence verdicts were not joined into the Ch03 projection. |
| Knowledge-state projection | Not qualified | Current Writer knowledge-state ledger revision was not joined. |
| Workbench graph integration | Not qualified | Existing declaration graph is available in Workbench, but the joined Ch03 projection is not qualified. |
| Persistent workflow invalidation | Not implemented | Digest fixture establishes prompt dependency identity only, not durable transitive stage invalidation. |
| Complete workflow execution | Not implemented | Capsule process execution does not equal complete Chapter Knowledge execution or manuscript acceptance. |

The author accepted this component matrix on 2026-11-27 with the limits recorded
at the top of this document. CK-03 implementation is released for these
qualified components only. The broader Chapter Knowledge workflow remains
unaccepted and incomplete.

## Workflow v1.1 correction

[`workflow/technical_chapter_v1.yaml`](workflow/technical_chapter_v1.yaml)
retains the twenty stable stage IDs and now uses typed prerequisites:

- `inputs`: source/configuration identities exist.
- `execution`: a prerequisite operation produced a current result.
- `validation`: the owner validation contract passed.
- `review`: an independent review disposition exists.
- `author_acceptance`: the author explicitly accepted the prerequisite result.

Unknown inputs block only stages that declare them. Stage-to-stage prerequisite
references resolve and remain acyclic. The schema validates the definition;
it does not make the YAML executable. Operations have explicit output types and
resolution states. The workflow YAML remains design-only and its
`mission_actionable` values remain false. CK-03 exposes only the explicit
Distillation Ch03 allowlisted routes documented in
[`CK-03-IMPLEMENTATION-AND-ACCEPTANCE.md`](CK-03-IMPLEMENTATION-AND-ACCEPTANCE.md);
it does not register the whole workflow as executable.

## CK-03 gate status

CK-03 implementation is authorized within the accepted matrix and its code and
deterministic evidence are recorded in
[`CK-03-IMPLEMENTATION-AND-ACCEPTANCE.md`](CK-03-IMPLEMENTATION-AND-ACCEPTANCE.md).
Operational activation and live UI verification remain pending; the Mission
process at `127.0.0.1:8790` still predates the new route.
