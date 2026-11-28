# CK-01 independent review — status

**Disposition:** completed with conditional acceptance after workflow correction  
**Requested reviewer:** `opencode-go/deepseek-v4.1-flash` through the local Worker model API  
**Scope:** CK-01 documents only; no chapter prompt or manuscript was submitted

The supplied programme direction explicitly asked for a bounded independent
review and named DeepSeek v4.1 Flash as the economical preference. I attempted
to submit the CK-01 architecture packet through Worker. No review text or
findings were returned, so there is no disposition to record and CK-01 is not
accepted.

| Attempt | Result | Inference status |
|---|---|---|
| Request against `default_deepseek_go` | Blocked before routing: it is a model route ID, not a policy ID. | `NOT_STARTED_POLICY_BLOCKED` |
| Request against the Worker `default` policy | Preferred `default_deepseek_go` route returned `authentication_failed`; the Haiku/Luna routes were skipped after the non-retryable failure. | DeepSeek attempt has `inference_executed=UNKNOWN`; no reviewer output. |
| Explicit `muse_go` under `default` | Blocked before routing because that route is not permitted by `default`. | `NOT_STARTED_POLICY_BLOCKED` |
| Explicit `metadata_muse_go` under `metadata.review.book_consistency` | OpenCode Go returned HTTP 401: API key required. | `inference_executed=UNKNOWN`; no reviewer output. |

Worker did not return reviewer findings, and the provider responses do not
prove whether inference occurred before authentication failure. Usage/billing
are therefore recorded as unknown. No credential was supplied or placed in
the workspace, and no further retry was made. Raw Worker responses are retained
in the ignored local directory `data/chapter-knowledge/ck01-review/`.

**Historical gate at initial CK-02 close:** CK-01 independent review and
dispositions were outstanding. The later Codex review below closes the
independent-review requirement conditionally; CK-03 still waits for the
author's CK-02 contract acceptance.

## Independent Codex review — 2026-11-27

**Reviewer:** separate Codex review agent `/root/ck01_independent_review`  
**Scope:** Mission Charter, Chapter Editor direction, CK-02 qualification,
workflow YAML/schema, Capsule process configs/catalog/composition/attachment
handling/prompt digests, and Writer MRI provenance source.  
**Method:** read-only source and document review. The reviewer did not modify
files, run tests, dispatch a provider model, or reproduce CK-02 run outputs.

**Verdict:** CK-01 architecture conditionally acceptable after workflow
dependency correction. Findings and dispositions are recorded in
[CK-02Q review and acceptance](CK-02Q-REVIEW-AND-ACCEPTANCE.md).

| Finding | Disposition |
|---|---|
| Blocked `chapter_integrity` could make five qualified actions unreachable. | Corrected in workflow v1.1 by separating the source snapshot input from execution prerequisites. |
| Metadata validation and metadata prompt preparation shared one ambiguous stage contract. | Corrected as distinct operation IDs/result types under the stable `metadata` stage. |
| Capability references were not Mission action registrations. | Workflow is fail-closed; all operations remain `mission_actionable: false`. |
| Capsule attachment source refs/revisions are host-supplied. | CK-03 plan requires explicit host-attested provenance plus separate content-digest verification. |
| MRI `embed_runtime_used` is not a call-level receipt. | Source defect documented; historical no-model claim remains unknown/blocked. |

CK-01 independent review is conditionally complete. The author accepted the
CK-02 component matrix with limits on 2026-11-27, releasing CK-03
implementation. Its code and deterministic evidence are recorded in
[CK-03 implementation and acceptance](CK-03-IMPLEMENTATION-AND-ACCEPTANCE.md);
activation in a controlled Mission instance remains pending.
