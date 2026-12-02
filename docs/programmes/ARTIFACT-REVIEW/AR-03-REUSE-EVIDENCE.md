# AR-03 — Reuse evidence

- `ReviewStudioPage` reuses Mission Control's Writer artifact list, ALIVE status/chapter proxy, existing ALIVE Markdown renderer, and its supported prose selection spans.
- The source span contract comes from `BookMarkdown`; it is body-relative Unicode code points and excludes front matter.
- Writer's existing passage-repair endpoints include apply behavior and source-bound checks. They were not called: AR-03 candidates must remain separate from Writer's apply path until explicit authority is designed.
- Workbench's exact-edit capsule is scoped to its current active chapter and is not a safe implicit bridge for a pinned ALIVE capture.
- Worker has a passive cached runtime view in Mission Control. The existing workflow Worker client is tied to approved experiment execution and is not repurposed as an editorial router.
- The manual candidate is browser-session state, not a new authoritative proposal store. No new database table, migration, event bus, Fabric activation, or model router was added.
