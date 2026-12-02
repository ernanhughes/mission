# Mission Control — agent guidance

## Model routing and investigation budget

- The user authorises up to **$5.00 per investigation**. Treat this as a hard
  project-level ceiling for that investigation; record Worker usage estimates
  and reservations persistently where the feature supports it. Do not spend
  beyond the ceiling without fresh user authorisation.
- Use the existing **Worker** service for model work. Do not call model
  providers directly.
- Prefer cheap, high-quality Worker routes. The current preferred pattern is
  DeepSeek V4.1 Flash for generation and GPT-6 Luna for an independent review
  when a second model materially improves quality. Confirm route availability,
  data policy, and Worker cost estimates before inference; select the cheaper
  suitable route when alternatives meet the quality bar.
- Do not use local Ollama models for editorial quality decisions. The user
  rejected them as too unreliable for this project.
- Muse Spark 1.3 Contributor is not a qualified editorial default: a synthetic
  probe returned unrelated content. The user has expressly allowed book
  passages to that model despite its training-use terms, but prefer a suitable
  private-data Worker route when quality and cost are acceptable. Requalify
  Muse synthetically before relying on it again.
- Treat subscription token rates as allowance-equivalent estimates, not
  provider invoices or provider-enforced spend caps. Preserve a bounded
  application-side reservation and report unknown quota or billing state.

## Test execution policy

- Run focused test files for the code you changed plus their immediate
  neighbours. Do not run the full backend or frontend suite as a default.
- Any test taking more than ~2 seconds wall-clock is a **long** test. Mark it
  `@pytest.mark.long` (backend) or the frontend equivalent and question whether
  it belongs in the routine loop.
- Do not run `long` tests during ordinary implementation, verification or
  review loops, and do not put them in stage prompts. Run them only when the
  change directly targets that corpus or a release/acceptance gate requires
  it; otherwise record them as deliberately deferred.
- Writer (`C:\Projects\writer`) excludes `long`, `slow`, `model` and
  `integration` tests in `pytest.ini`. The capability-resolution corpus
  (`test_capability_resolution_corpus`) is a ~2-minute `long` test and is not a
  per-stage smoke test. See `C:\Projects\writer\AGENTS.md`.
- A stage/verification report should name the short suites that ran and any
  long suite that was intentionally skipped.

## Application lifecycle operations

- Use `D:\tools\mc.bat status` before and after deployment work. For a single
  core service use `mc restart workbench`, `mc restart writer`, `mc restart
  worker`, `mc restart alive` or `mc restart mission`.
- The core launchers also accept `start`, `stop`, `restart`, `status` and
  `help`. Their shared implementation is
  `C:\Projects\mission\scripts\app-lifecycle.ps1`.
- Wait for a healthy status and the configured readiness endpoint before
  reporting an application ready. A listener alone is not readiness.
- Never terminate a port owner unless its executable/command line and
  instance identity have been verified. A conflict is a stop condition; do
  not use broad Python/Bun process kills. `stop -Force` is an explicit,
  identity-checked fallback only.
- `mc stop` leaves PostgreSQL untouched. PostgreSQL is check-only in all
  Mission Control environment commands.
- Preserve application-specific commands such as `worker.cmd serve`,
  `writer.cmd web`, `workbench.cmd --port ...`, `alive.cmd --port ...` and
  Mission Control's `--dev`/`--rebuild` forms.
- See `docs/APP-LIFECYCLE-01-COMMAND-CONTRACT.md` and
  `docs/APP-LIFECYCLE-01-TEST-RESULTS.md` for current behavior and limitations.
