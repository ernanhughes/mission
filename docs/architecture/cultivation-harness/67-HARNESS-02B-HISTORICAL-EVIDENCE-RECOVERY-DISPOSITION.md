# HARNESS-02B — Historical evidence recovery disposition

**Recorded:** 2026-12-05 13:00 UTC  
**Authority:** Bounded, read-only recovery commission supplied by the programme owner after document 66.  
**Disposition:** **C — exact authoritative Luna evidence unavailable after bounded recovery.** No architecture or operational work is authorized by this report.

## Authorization record correction

Document [65](65-HARNESS-02B-POLICY-INTEGRATION-AUTHORIZATION.md) now preserves the owner’s original authorization verbatim in a clearly labeled block. Its separate operational interpretation is labeled as such. The prior transcription had altered two sentences about the submission limit and the four editorial calls; the verbatim source text is now authoritative, and the altered wording is not represented as a quotation.

## Bounded recovery performed

The investigation targeted only the exact blocked Luna request `wrq_cc9cc1c1d6d046629a5b2a8549498f4d`, Worker execution `e9ef2069-c7c3-4d7e-af0b-8aab4cfd320a`, Mission execution `wx:hc:d58599df092bc67ce3530f71b608f622`, and envelope `we:44ccc3ebd17749fa`. It checked the supported protected Worker result getter, Worker request/job and execution interfaces, persistent usage-call query, Mission execution/response records and reconciliation settings, the existing Worker/Mission lifecycle logs and evidence directories, and the already identified project/lifecycle backup locations. No broad filesystem search was performed.

Findings:

- The authenticated Mission-to-Worker retained-result getter returned **404** for the exact Luna request. The corresponding retained result file is absent. Worker retention only saves successful model outputs, so this policy-block result was not retained there.
- Worker `/v1/jobs` has no matching in-memory job. The execution-ledger interface reports that no readable ledger window is available on this Worker process; it does not prove that the historical execution never existed. Worker’s persistent usage-call query returns no record for the Luna request. That absence alone is not evidence that no provider attempt occurred.
- Mission retains the Luna execution as `outcome_unresolved`, with its exact request/execution/envelope references. No digest-bound original response or Luna reconciliation record was found in the supported Mission stores. The narrow searches of existing logs, evidence/result directories and identified backup locations found no machine-generated Luna artifact. The existing document-62 narrative reports `BLOCKED`, `NOT_STARTED_POLICY_BLOCKED`, empty provider attempts/events and zero latency, but it does not contain the original response bytes or their digest and cannot substitute for them under the accepted contract.
- Therefore the evidence needed to prove the exact correlated pre-provider policy block and safely reconcile the original claim is unavailable. The investigation did not infer non-dispatch from the missing usage entry, rewrite the unresolved marker, release a reservation or create a successor.

## DeepSeek evidence and freshness

The original DeepSeek Worker response and usage record remain available at `evidence/HARNESS-02B-original-probe/worker-result.json` and `worker-usage-call.json`. Their SHA-256 values were independently recomputed as `4699dff165156901a20af6059da7062b66d95da79704bd3c4b980c1afbcb4332` and `064b2c195bf6c5e731f7fc19b5c363fbf084a94abf4b094da0f2cdc6aa5a7cf6`. Both exactly match the Mission reconciliation event for execution `wx:hc:4a450f295c65c3029cf6417812b81100`. The usage call identifies request `wrq_bed821dc77e642b388d345c1f4cf6395`, execution `1669f978-5677-49d0-9eeb-b9c7752b1de6`, route `default_deepseek_go`, policy `harness.cultivation.generator`, and successful dispatch. Its recorded time, 2026-12-05 01:12 UTC, is within the configured 24-hour evidence freshness window at this report’s time.

This validates the DeepSeek artifact identity and freshness only. It does not establish route qualification, resolve the Luna block, or authorize reuse after the freshness window expires. Current Mission status reports route qualification `not_recorded` and `dispatch_enabled: false`; Writer report and Workbench pairing both require revalidation. The live Workbench pairing endpoint remains disabled and says to start with `--author-decisions` from an interactive terminal. Core Worker, Writer, Workbench, Alive and Mission services are healthy/ready under `mc status`; optional catalogue services are stopped.

## Operational state and boundary

The exact Mission execution is still unresolved. The original Luna probe reservation was last read as claimed, with the original reservation plan’s expiry at 2026-12-05 03:08:16 UTC; expiry is not a release or authorization. The current Mission status still reports the six-operation plan recorded, but route qualification absent and dispatch disabled. No reservation state was changed in this recovery. No Worker request, provider attempt, reservation mutation, owner pairing, source change, manuscript disclosure/edit, service restart, commit or push occurred.

Under the required three-way classification this is **C**, not A or B: no original Luna evidence artifact was found to evaluate against the exact contract. There is consequently no remaining recovery step in this bounded search. HARNESS-02B operational completion remains blocked; the four editorial calls were not made, and no cultivation outcome exists.

## Minimal retention architecture recommendation

For future work, Worker should emit a bounded, authenticated terminal-operation receipt for **every** terminal state, including pre-provider policy blocks, instead of retaining only successful model outputs. The receipt should preserve request and execution IDs, operation/envelope and version-pinned authorization references, reservation/submission ID, route and policy identity/version, terminal state and typed block reason, provider-dispatch state, attempt/event counts, timestamps, safe model identity fields, and a canonical evidence digest. Mission should retrieve and reconcile this receipt by exact ID through the protected getter. Keep receipt retention long enough to cover the configured reconciliation window and expose expiry explicitly. Do not retain prompts, book passages, model output, credentials or provider secrets in this operational receipt. Missing, expired or uncorrelated receipts must remain unresolved; they must never be reconstructed from narrative or inferred from absent usage.

This is a recommendation only. The existing implementation and retention policy were not changed, no HARNESS-03 was started, and any implementation or new operation requires a separate commission.
