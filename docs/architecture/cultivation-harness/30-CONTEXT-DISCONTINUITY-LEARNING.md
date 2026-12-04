# 30 — Learning record: commission context discontinuity

**Record status:** observed incident and design hypothesis; not evidence that a remedy improves team performance.

## Incident

A detailed HARNESS-02A-R1 commission and book-purpose contract were retained in a programme-owner conversation but were not present in the Mission architecture package or accessible attachments. A later agent saw only six summary priorities and began reconstructing scope. The owner then stopped implementation and required the missing source to be persisted before work resumed.

The failure was not that no work had been done: HARNESS-02A implementation and a baseline report existed. The failure was that a new participant could not distinguish the complete governing commission from a summary, supporting architecture decisions and an implementer's report without searching fragmented conversation history.

## Evidence and epistemic status

- **Observed:** package contained documents through 24 but no R1 file, owner-direction file, commission register or current handoff.
- **Observed:** the current owner attachment references the R1 title, CH02-F01–F08 and a proposed purpose contract but does not contain their substantive bodies.
- **Observed:** 1,270 indexed attachment paths were searched; only the current context-reconciliation attachment matched the missing title/phrase.
- **Observed:** code implementation was paused before additional R1 changes; existing changes were preserved.
- **Hypothesis:** stable commission identity, provenance links, explicit authorization state and a handoff may lower the amount of context reconstruction needed after a session transition.
- **Unknown:** whether these documents will be discovered, trusted, kept current or improve execution quality; no comparative trial has been run.

## Harness implications

1. **Persistent context:** store durable decision/commission records outside transient conversation history.
2. **Commission identity:** every commission should have a stable ID, exact body, source, version, authorization, scope and supersession link.
3. **Handoffs:** a concise current handoff should link completed evidence, current repositories/revisions, dirty-state warnings, pending decisions and prohibited actions.
4. **Instruction provenance:** separate owner direction, accepted architecture, proposed recommendations, execution instructions and review verdicts. Do not let a summary silently replace its source.
5. **Authorization:** status must distinguish proposed, authorized, paused, implemented, independently reviewed and operationally accepted.
6. **Recovery:** when an expected source is missing, search bounded authoritative locations, report what was searched, mark content pending, preserve existing work and stop dependent implementation.
7. **Shared team knowledge:** link domain-owned reports and artifacts; do not duplicate them as if Mission owns their truth.

These are documentation and process lessons for now. This record does not commission a general-purpose commission-management service, event bus or memory system.

## Book case-study map

Potential chapters based on the current outline:

- Chapter 08, “Evidence Selection, Provenance, and Compaction” — distinguish source commission from summaries and select authoritative context.
- Chapter 09, “Sessions Versus Durable Task State” — move active intent into persistent records.
- Chapter 10, “Checkpoints, Retries, and Ambiguous Effects” — pause safely when authorization source is unavailable.
- Chapter 21, “Experience: Traces, Outcomes, Skills, and Cases” — retain a reviewable incident record.
- Chapter 22, “Selecting Relevant History” — retrieve the commission and handoff needed for the next task.
- Chapter 23, “Temporal Integrity and Contamination” — distinguish current commission from superseded decisions and stale summaries.

This is an editorial mapping proposal only. The chapters remain drafts; no manuscript was changed and no claim of implementation or demonstrated learning was added to the book.
