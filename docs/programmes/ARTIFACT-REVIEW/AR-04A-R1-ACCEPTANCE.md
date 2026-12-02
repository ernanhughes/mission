# AR-04A-R1 — Acceptance decision

**Verdict: PARTIAL QUALIFICATION; AR-04A remains NOT ACCEPTED. AR-04B remains HOLD.**

| Gate | Verdict | Evidence |
| --- | --- | --- |
| A. Current-source live read | Partial pass | Actual Review Studio browser showed live source, current chapter, matching raw-file hash, body hash, exact paragraph, and selection hash. Pinned-to-live switch was made through Mission API rather than the visible control. |
| B. Isolated workspace registration | Not done | No isolated copy was registered into the Writer evidence feed. |
| C. Real Worker execution | Not done | No inference call was made. |
| D. Mission-to-Workbench admission | Not done | The configured Workbench listener on 7420 is not the isolated AR-04A branch and lacks candidate admission. |
| E. Reload and immutability | Not done live | No Proposal ID exists. |
| F. Source/candidate identity | Partial pass | Live source and exact selected text identities were displayed and matched. No candidate identity was produced. |
| G. Writer validation | Unresolved | No proposal-bound Writer validation was executed. |
| H. Operator identity/approval | Unresolved | Localhost access is not a human principal; no proposal approval occurred. |
| I. AR-03 reliability closure | Not complete | The requested delayed/out-of-order, selection/capture race, malformed response, protected content, storage/navigation, actual download, and repeated-text cases were not closed in this live run. |
| J. Independent review | Not done | No independent Worker review request was made. |
| K. Canonical mutation protection | Pass for this run | No manuscript bytes were written or applied; post-run live raw-file hash remained unchanged. |
| L. Durable evidence | Partial | Hashes and exact span are recorded in `AR-04A-R1-LIVE-EVIDENCE.md`; requested durable screenshots were not saved. |

## Budget and execution

Review Studio displayed `$0.0069` estimated cumulative allowance-equivalent use and `$0.00` reserved of `$5.00`. No new Worker inference or critique call was made in this run. Worker preflight reported request quota/admissibility as unknown. These estimates are not invoices.

## Decision

AR-04A-R1 has established that the current live source can be read in Review Studio and an exact paragraph can be selected after loading the updated Mission backend. It has not demonstrated the required isolated Mission → Worker → Workbench proposal flow, Writer validation, authority contract, full reliability closure, independent review, or screenshot evidence. AR-04A therefore does not pass. Do not begin AR-04B application work or apply a proposal until the required gates are closed and AR-04A is accepted.

See `AR-04B-HANDOFF.md` for the gated next work. No merge or push was performed; unrelated working-tree changes were preserved.
