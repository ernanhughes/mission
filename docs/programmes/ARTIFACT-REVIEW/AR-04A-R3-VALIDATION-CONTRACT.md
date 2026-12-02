# AR-04A-R3 — Writer validation contract

## Observed result

The retained Writer artifact is `data/ar04a-r2/writer-validation/validation-result.json`, produced by `writer quality verify` under policy `writer.quality.cli.v1`. Its result is `passed_with_semantic_unknown` and is bound to proposal `rs-90220e2783264259`, source digest `0652cd1f1fbf3eda0108b4720c96c43e5b5699a179bfeaa42c29c7e98eb0f539`, selected paragraph digest `2297f94f381f5abcba0b8ae16d5c3cfd15f0d84815e66bd0a4e42bd9363de063`, and replacement digest `264928ff38f9d5fbc1140662b0034a1806931146dd1c28c8c038e079b6847a54`. `applied=false`; before/after source digests match.

| Layer | Observed meaning |
|---|---|
| Source integrity | Passed for the exact input fingerprint. |
| Declaration consistency | Passed. |
| Edit scope | Passed for the submitted candidate request. |
| Structural preservation | Passed under deterministic CLI rules. |
| Regression | Reported passed by the CLI contract, but no original findings file or revised-finding comparison was supplied. Treat as limited evidence, not a broad no-regression guarantee. |
| Finding-specific evaluation | Unknown. No Writer finding/report exists for this author-initiated revision. Do not relabel unknown as not applicable or pass. |
| Semantic criticism | Separate Worker critique is advisory; it is not Writer validation or human approval. |
| Human editorial judgment | Pending; no approval exists. |
| Protected content | No comprehensive Writer guarantee is established by this result. Keep relevant policy and protected-token checks separate. |

## Two proposal classes

1. **Finding-driven remediation:** validation identifies the exact finding/report, proves it belongs to the current source and policy, and records a finding-specific resolution result. Missing or stale finding evidence fails this class.
2. **Author-initiated revision:** it need not invent a Writer finding. It passes applicable source, structural, scope and document-policy checks. Finding-specific evaluation may be `not_applicable` only when Writer's versioned policy explicitly supports that status for this proposal class. Semantic criticism remains advisory, and a verified human approves the exact proposal where policy requires it.

The retained receipt does not support a finding-specific `not_applicable` outcome. Its actual value remains `unknown`.

## Required Writer receipt and Workbench consumption

Before AR-04B applies anything, Writer must expose a versioned immutable receipt with validation ID and digest; proposal/candidate revisions; complete current source, selected paragraph and replacement digests; workspace/book/chapter identity; proposal class; policy/version; individual check statuses; finding identity/status where applicable; creation/expiry; supersession/revocation state; and `applied=false` for read-only qualification.

Workbench must retrieve or verify the receipt from the trusted Writer boundary, recompute proposal source and replacement identities, ensure policy allows the proposal class/outcome, and reject missing, stale, superseded or mismatched receipts. Mission may display evidence but cannot declare Writer validation valid. Candidate/source/policy changes invalidate the result. The retained CLI JSON is not shown to be signed or independently retrievable by Workbench and cannot yet satisfy this consumption contract by itself.

No new validator or mutation engine is authorized here. The executable boundary and tests remain AR-04B work; this gate remains open pending qualification.
