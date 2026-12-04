# 29 — Programme-document inventory and missing-source report

**Checked:** 2026-12-04 · **Scope:** `docs/architecture/cultivation-harness`, accessible Codex attachment index, relevant project trees and Harness book chat archive.

## Present locally before this corrective action

The architecture package contained `00`–`24`, `HARNESS-01-COMMISSION.md`, `README.md`, `SOURCE-REGISTRY.md` and `TRACEABILITY.md`. The package included an original HARNESS-02 draft and an implementer report for 02A.

## Source known by reference, body unavailable

| Referenced source/document | Evidence of reference | Local body found? | Handling |
|---|---|---:|---|
| `CULTIVATION-HARNESS-02A-R1 — Complete the Operational Cultivation Path` | Latest owner attachment says it exists in an earlier programme conversation | No | Record as pending in 26; do not reconstruct from six priorities |
| Proposed HARNESS book-purpose contract | Latest owner attachment says it appears immediately before R1 and will be supplied by owner | No | Record source-backed evidence only in 27; keep authoritative purpose unknown |
| Review findings `CH02-F01`–`CH02-F08` | Latest owner attachment lists the identifiers for document 25 | Finding text not found | Preserve IDs as placeholders; no severity/disposition invented |

The attachment index contained 1,270 paths. The exact R1 title and purpose-contract phrase matched only the context-reconciliation attachment, not the missing source. The Harness book's `chats/` archive was also searched for the exact R1 title and phrase; no match was found. This is an evidence limit, not a claim that the source does not exist in the owner's external conversation.

## Related records present but not substitutes

- `23-HARNESS-02-COMMISSION.md`: original draft implementation brief, with its own gates.
- `24-HARNESS-02A-IMPLEMENTATION.md`: implementer report, not R1 and not independent acceptance.
- `22-INDEPENDENT-REVIEW.md`: independent source review remains pending.
- `CULTIVATION-HARNESS-01` attachment: conditional architecture decision and explicit authorization for 02A only; it does not contain R1's complete remediation criteria.

## Current inventory outcome

This corrective action creates documents 25–30 and the register, owner direction and handoff. Documents 25–28 make missing content and authorization status visible, but do not claim to fulfill the unrecovered substantive review, R1 commission or complete purpose contract. The programme remains paused until the owner supplies those exact sources.


## Recovery event — 2026-12-04

The three source documents were recovered into this package and their SHA-256 values matched `SHA256SUMS.txt`: CH02 review, complete 17-section R1 commission, and proposed book-purpose contract. The original missing-source observations above remain as history; they are no longer current. See [31 — recovery event](31-HARNESS-02A-R1-SOURCE-RECOVERY.md). The programme owner then approved R1 engineering and separately confirmed the proposed purpose contract.

Still not authorized: HARNESS-02B, inference, disclosure of manuscript passages to a model, production restart, or canonical manuscript modification.
