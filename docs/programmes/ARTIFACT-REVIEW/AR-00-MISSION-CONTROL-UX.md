# AR-00 Mission Control UX

Existing `Layout`, React Router, command palette, Inbox and specialist pages provide the shell. Add first-class **Review Studio** navigation and `/review-studio` route; preserve the current route/query as return context.

## Review Centre

Queue cards show artifact name/type/project, owning source, reason (action, exception, disagreement, risk or information), owner status, freshness/base revision, priority reason and next permitted action. Filters: project, type, status, attention class. Counts derive from available source data and must be labelled partial when an adapter is unavailable. Resume list is based on persisted review-session pointers if an existing store supports it; otherwise do not invent session continuity.

## Artifact Studio

Header: source and revision, project, owner, return link, freshness. Main canvas uses the owner renderer. Selection creates an exact source target with context and hash. Side panel: findings/evidence, proposed alternatives, critic notes, validation rows and explicit approval state. Show original and changed text side-by-side/inline; manual draft edit remains noncanonical. Disabled actions explain owner capability/contract unavailable. Deep-link supports artifact/session/target identifiers without embedding content in URL.

Reuse existing MC styling, status vocabulary, command palette and operational page patterns. Initial release need not implement every card/filter or renderer, but must reach one actual source-backed review from a project/book page. Do not present illustrative counts as live data or aggregate quality into one score.
