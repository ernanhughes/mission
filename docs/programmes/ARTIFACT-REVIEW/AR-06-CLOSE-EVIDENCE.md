# AR-06-CLOSE — live editorial workflow evidence (2026-12-03)

**Result: one complete bounded live workflow executed.** A selected passage from the
isolated Distillation chapter was source-verified, sent to Worker for three
alternatives, the selected alternative was independently critiqued, and the exact
result was retained in Workbench as a **pending** proposal. Nothing was approved,
applied, or written to the manuscript.

Machine-readable record: `AR-06-CLOSE-EVIDENCE.json`.

## Source identity

| Field | Value |
|---|---|
| Project | `ar04a-r2-isolated-distillation` |
| Book | `c4c0d29b-cfa0-56a6-9c23-37fc014dfde3` |
| Chapter | `06-chapter.md` (Response-Based and Logit Distillation) |
| Canonical path | `C:\Projects\mission\data\ar04a-r2\books\distillation\content\books\distillation\06-chapter.md` |
| ALIVE capture | `5b1eb8aa-9645-4de3-86a9-38eadacdcaaa` |
| Source mode | `live` |
| Complete source SHA-256 | `0652cd1f1fbf3eda0108b4720c96c43e5b5699a179bfeaa42c29c7e98eb0f539` |
| ALIVE body SHA-256 | `ba1ef58c82ef23ca2030aad4b6b65c2cf6d83a792963b8452602ac46fbcfd014` |
| Offset basis | ALIVE Markdown body (front matter stripped) |
| Selected span (ALIVE body) | Unicode code points 899–1100 |
| Equivalent span (canonical file) | Unicode code points 1462–1663, including front matter |
| Selected text SHA-256 | `2297f94f381f5abcba0b8ae16d5c3cfd15f0d84815e66bd0a4e42bd9363de063` |

Selected original passage:

> The choice matters because different signals preserve different information.
> It also matters because a more complicated signal is not automatically a better
> teacher. This chapter's central question is:

## Generation

| Field | Value |
|---|---|
| Worker request | `wrq_2787b50161f7464215dc90cc5ac66530` |
| Execution | `10144c78-5b19-4088-83d8-e157fcbaa206` |
| Route / observed model | `default_deepseek_go` / `deepseek-v4.1-flash` |
| Status | `SUCCEEDED` |
| Tokens | 212 input, 1,069 output, 1,281 total |
| Latency | 13,397 ms |
| Cost | **$0.0006732 allowance-equivalent estimate** (not an invoice) |

Three returned alternatives (all unaccepted):

1. “The choice matters because different signals preserve different information.
   It also matters because a more complicated signal is not necessarily a better
   teacher. This chapter's central question is:”
   — SHA-256 `755c8e58…`
2. “The choice matters because different signals preserve different information.
   It also matters because greater signal complexity does not by itself make a
   better teacher. This chapter's central question is:”
   — SHA-256 `b187ee7c…`
3. “The choice matters for two reasons: different signals preserve different
   information, and a more complicated signal is not automatically a better
   teacher. This chapter's central question is:”
   — SHA-256 `57cbd6da…`

Alternative 1 was selected for critique and retained.

## Independent critique

| Field | Value |
|---|---|
| Worker request | `wrq_4c4346107c2ac1cfce0edc0372b19510` |
| Execution | `0b1a14f4-1863-43ac-86e8-265af3c6d0ec` |
| Route / observed model | `default_luna_go` / `gpt-6-luna` |
| Status | `SUCCEEDED` |
| Meaning preserved | `true` |
| Protected content preserved | `true` |
| Recommendation | `revise` |
| Cost | **$0.00034090–$0.00052005 allowance-equivalent estimate** (tier unknown; not an invoice) |

Actual critique issues:

1. “‘Not necessarily’ is close to ‘not automatically,’ but slightly shifts the
   nuance; retaining the original wording would be more faithful.”
2. “The edit removes the newline after the first sentence, which may erase an
   intended paragraph break.”

The critique was advisory. It did not authorise acceptance or application.
The generation hash identifies the chosen ancestor alternative; the critique
hash binds the exact final replacement. In this run both hashes are
`755c8e58…` because the selected alternative was retained unchanged.

## Pending proposal

| Field | Value |
|---|---|
| Workbench conversation | `20261203-180010-e14c` |
| Proposal | `rs-20992e3440e34a85` |
| State | `pending` |
| Bound source | `0652cd1f…` |
| Bound generation ancestor | `755c8e58…` |
| Bound replacement / critique | `755c8e58…` |
| Workbench checks | 7/7 pass: proposal valid, structure unchanged, only target changed, numbers/links/code spans preserved, 28→28 words |
| Writer validation | not run |
| Approval | not recorded |
| Commit | none |
| `applied` | `{}` |
| Manuscript hash after retention | unchanged `0652cd1f…` |
| Isolated book git status | clean |

## Budget and call bounds

- Cap: **$5.00** allowance-equivalent.
- Ledger estimate after the run: **$0.013688**; reserved: **$0.00**.
- The generation and critique calls are both present as `settled` in the
  persistent ledger, with source, selection and candidate hashes; the
  generation entry additionally carries the instruction hash.
- One generation call and one critique call were made for this workflow. There
  was no retry, fallback, or extra model call.
- Worker quota/invoice state remains unknown; all costs are estimates.

## Negative controls exercised live

| Test | Result |
|---|---|
| Wrong selected text, correct span | HTTP 409 `selection_binding_failed` |
| Correct text, stale capture reference | HTTP 409 `source_capture_changed` |
| Repeat proposal admission with same idempotency key | HTTP 200, `duplicate: true`, same `rs-20992e3440e34a85`, still `pending` |
| Manuscript hash after retention | unchanged |
| Approval/apply | never called |

## Restart recovery

The first managed Workbench restart exposed a real defect: `workbench.cmd`
unconditionally assigned `WORKBENCH_HOME=%~dp0`, overriding the AR-06 service
home and making the durable conversation temporarily unaddressable. The
proposal remained intact on disk. `workbench.cmd` was corrected to preserve an
explicit `WORKBENCH_HOME`, and `app-lifecycle.ps1` now resolves the managed
Workbench home, book root, project and books root from persisted User/Machine
values rather than trusting a stale ambient shell.

A second restart was run from a shell with `WORKBENCH_HOME`,
`WORKBENCH_BOOK_ROOT`, `WORKBENCH_PROJECT` and `WORKBENCH_BOOKS_ROOT` removed.
The restarted process recovered the persisted User values, and proposal
`rs-20992e3440e34a85` read back as `pending`, with no approval and no commit.
This is the durable recovery result; the first failed restart is preserved as
evidence, not hidden as a successful run.

## Reproduction

```powershell
# Focused deterministic tests (AI-test harness explicitly disabled)
$env:PYTHONPATH='backend'
python -m pytest backend/tests/test_editorial_ai.py backend/tests/test_editorial_ai_routing.py -q --aitest-mode=off
# actual after the hardening pass: 12 passed, 2 warnings in 13.78s

# Read-only source check (no Worker call)
python scripts/ar06_close_live.py

# Full bounded live run (requires Worker, Mission, Workbench, Writer and ALIVE):
# one generation, one critique, one pending-only proposal admission.
python scripts/ar06_close_live.py --execute-live --evidence docs/programmes/ARTIFACT-REVIEW/AR-06-CLOSE-EVIDENCE.json

# Read back the retained proposal
Invoke-RestMethod 'http://127.0.0.1:8790/api/editorial-ai/proposals/20261203-180010-e14c/rs-20992e3440e34a85'

# Confirm the manuscript is unchanged
(Get-FileHash -Algorithm SHA256 'C:\Projects\mission\data\ar04a-r2\books\distillation\content\books\distillation\06-chapter.md').Hash
```

## Independent review

A focused independent review returned **PASS WITH CONDITIONS** on the live
workflow. It confirmed the pending proposal, source/capture binding, exact
replacement/critique hash binding, settled budget, zero reservation, unchanged
manuscript and clean git status. Its conditions were addressed by:

- recording the ALIVE-body offset basis and canonical-file offsets;
- verifying ALIVE `markdown_sha256` in `_source` and adding a deterministic
  mismatch assertion;
- resolving managed restart state from persisted User/Machine values and
  verifying a clean-shell restart;
- adding deterministic wrong-selection and invalid-span assertions.

The browser readback was also exercised: Review Studio rendered the
authoritative pending proposal, source hash, Worker IDs, original and
replacement, and the screenshot is
`docs/acceptance/AR-06-CLOSE/review-studio-pending-proposal.jpeg`.

Remaining limitations: a full browser-driven selection→generation→critique
walkthrough and a Stephanie-originated chat turn were not run, and Workbench
proposal persistence is live-verified rather than independently unit-tested
from Mission.

## Boundaries

- No approval, apply, undo, or manuscript modification.
- No purchase, commit, push, or publication.
- No claim of L3/L4 or of AR-06 ecosystem-wide acceptance.
- AR-06 is not claimed fully accepted: browser/Stephanie-originated acceptance
  and the final owner decision remain outstanding.
