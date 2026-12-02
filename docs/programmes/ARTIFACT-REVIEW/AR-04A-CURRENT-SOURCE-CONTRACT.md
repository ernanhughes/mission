# AR-04A — Current-source contract

## Read path

Mission Control resolves the project through its registered Living Book configuration and reads chapter Markdown through ALIVE. Review Studio now exposes explicit controls to refresh the registered source, switch to ALIVE `live` mode, or pin the currently identified capture for historical review. A proposal request is accepted only when the submitted mode and capture still match ALIVE, the body digest matches, the selected Unicode code-point span reproduces the exact selected text, and ALIVE maps the chapter to one direct Markdown file under its registered manuscript root.

The ALIVE body digest and Workbench raw-file digest are distinct identities. Workbench rereads the file through the active pinned chapter conversation and stores the raw source digest, normalized text digest, exact paragraph digest and current Git `HEAD` where available. It rejects stale bytes, missing or repeated paragraph matches, and unpinned chapters. It does not silently rebase a historical selection.

## Mapping limits

AR-03 selection spans describe ALIVE Markdown-body Unicode code points; they are not canonical file offsets. The retained Workbench proposal is paragraph-scoped and is admitted only when the selected original equals exactly one editable Workbench paragraph. Partial-paragraph selections therefore fail closed at admission. This gate has not established lossless byte-span mapping for arbitrary within-paragraph selections, Markdown transforms, or all manuscript formats. Those remain outside the qualified scope.

## Runtime status

The existing registered Distillation ALIVE binding was observed in `pinned` mode at capture `a632c716-f82b-42a0-85eb-e275caea0e96`, rooted at `C:\books\distillation\content\books\distillation`. This is historical-source evidence, not proof of a current manuscript read. The new source-mode controls and API are covered by implementation inspection, but no live-mode switch or current-source UI read was executed in this gate. A human-visible live read against an explicitly selected source is still required before AR-04A can pass.

## Safety boundary

The source-mode and refresh routes operate only on the already registered ALIVE project. No unrestricted filesystem endpoint was added. No canonical manuscript was modified during this gate. Historical review can generate candidates but Mission refuses to retain them as current-source proposals.
