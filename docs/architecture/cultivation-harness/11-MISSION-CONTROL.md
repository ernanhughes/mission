# 11 — Mission Control integration

## Existing surfaces to reuse

Mission already exposes Projects, application registry/lifecycle, Cultivation, unified inbox/search, controlled actions, Worker health, cross-application experiments, Harness H6, execution timelines, approvals and Living Book reading rooms. Its README says it coordinates existing systems rather than replacing them. Reuse these routes/navigation and established ownership labels.

H6's report documents a six-tab Harness area and one isolated synthetic execution; operational activation remains unapproved/unperformed, raw Worker artifacts may be process-local, and no correctness/effectiveness was established. This is a material starting point, not grounds to claim a production team.

## Proposed operator needs

An eventual operator view could show participant purpose/health/contract version; objective and scope; active trace with parent/child runs; effective model/policy/resource reservation; events and artifact references; stale/unknown indicators; outstanding human decisions; and evaluation/decision lineage. Keep source facts in owner workspaces and link out to them.

Do not build these views in this stage. First prove a user workflow needs them and reconcile the existing Harness UI with the newer Worker/Pi architecture.

## Authority and affordances

Mission may create an approved workflow request, cancel through declared boundaries, show provenance and record the human decision. It must not impersonate Check/Work/Writer/Workbench or mark their state as changed when only its local cache changed. Distinguish:
- available vs healthy vs contract-qualified;
- discovered capability vs invocable capability;
- proposal vs authorized action;
- Worker acceptance vs independent evaluation;
- execution result vs owner acceptance;
- unknown cost vs zero cost.

## Open operational questions

Is H6 active/eligible for extension or should the H6/H7 plan remain isolated? Which route is configured for Worker now? How are usage reservations persisted across service restarts? What is the correct recovery path if Worker returns an ambiguous outcome? These require separate authorized operational verification, not HARNESS-00.
