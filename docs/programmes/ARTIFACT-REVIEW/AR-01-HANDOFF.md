# AR-01 implementation handoff

## Objective

Deliver both a Review Centre and the beginnings of the actual Artifact Studio inside Mission Control. The workspace must compose real existing owners and include the actual artifact viewing area. Do not implement editing or canonical mutation until AR-00's apply authority and source contracts are closed.

## Entry checklist

- Refresh repository/capability catalogue; record full SHAs and dirty paths.
- Choose the first artifact source (recommended: the already integrated Writer finding/report or ALIVE book chapter) and document owner, immutable ID/revision, read endpoint, freshness and error behavior.
- If choosing a chapter, prove MC/ALIVE reading route returns exact source revision and selection can map losslessly; Reader repository is narration/TTS and is not the document viewer.
- Confirm whether existing `/inbox` and `/writer` data can be composed without a second persistence store.

## Deliverable

- `/review-studio` route and first-class nav/command-palette entry in the existing MC SPA.
- Review Centre list with real owner-backed items, explicit type/source/status/freshness/attention reason, filters supported by source data, and useful unavailable/partial states.
- Read-only Artifact Studio detail using the existing owner renderer, plus deep links, source metadata, contextual evidence and return-to-origin context.
- No fabricated count, local copy of canonical text, direct model calls, new database authority or write action.
- Focused backend adapter/API and frontend component tests, plus immediate neighboring tests; no full-suite default and no `long` tests.
- Report runnable commands/results and deliberately skipped long tests.

## Verification / rollback

Verify live source IDs and freshness through the existing adapter contract in tests; verify missing/malformed source data produces explicit unavailable state; verify deep links preserve source IDs and do not route to the wrong artifact. Roll back by removing route/nav and adapter registration. Keep the existing inbox and specialist pages unchanged in authority.

## Subsequent slice (separate gate)

Only after confirmed source mapping and mutation owner: open real chapter → select exact paragraph → Worker alternatives/critic → owner validation → explicit approval → owner apply → read-back hash and receipt → MC reconciliation. Test stale base, duplicate text, moved target, duplicate request and timeout before any real canonical write.
