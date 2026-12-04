# HARNESS-02A-R1 — route, cost and operational preflight

**State:** prepared, not authorized for inference or operational execution.  
**Checked:** 2026-12-04, read-only Worker and Workbench endpoints.

## Worker route observations

Worker is healthy at `http://127.0.0.1:7317`. The configured generation and review routes are:

| Role | Worker route ID | Resolved model | Tier / data policy | Published allowance-equivalent rate | Current observation |
|---|---|---|---|---|---|
| Generation | `default_deepseek_go` | `opencode-go/deepseek-v4.1-flash` | subscription / private | $0.15 input and $0.60 output per million tokens | Health is last-observed available; `PROCEED_WITH_UNKNOWN_STATE`; authentication, quota and request admissibility unknown. State ref `provider-state-ec1a0229-5504-4694-be29-70ac5c9a8abc`. |
| Independent review | `default_luna_go` | `opencode-go/gpt-6-luna` | subscription / private | $0.10 input and $0.50 output per million tokens | Health is last-observed available; `PROCEED_WITH_UNKNOWN_STATE`; authentication, quota and request admissibility unknown. State ref `provider-state-4e4d2478-d56c-4138-9f54-9e6885f4939e`. |

Rates are from Worker’s OpenCode Go catalogue observation dated 2026-11-08. They are allowance-equivalent estimates, not an invoice, current quota, or provider-enforced spend cap. The exact explicit `model` route is one of the selected policy's routes; Worker resolves an explicit route to a single route, so it does not fall back to another model. The request must still set `data_policy: private`, one attempt, bounded timeout and output.

`GET /v1/models/availability?model=...` returned `models: []` and `discovered_at: null`. This endpoint exposes the process's cached availability observation; no discovery run had populated that cache. It does not show that the configured routes are absent. Catalogue configuration and last-observed provider state exist, while present account/quota admission is unknown. No discovery command or model probe was run in this pass.

### Read-only route recheck — 2026-12-04

During the resumed R1 implementation pass, GET requests to Worker `/v1/models/catalogue` and `/v1/models/preflight` were repeated. Both route IDs remain configured with the previously recorded subscription rates and `private` data policy. The default policy currently lists three routes and reports `attempts_per_route: 1`; this is configuration evidence, not proof of present provider admission. Both route preflights returned `PROCEED_WITH_UNKNOWN_STATE`, `selected: null`, and a warning that quota is not observed. Current account credentials, quota and request admissibility remain unknown. No model request, provider discovery, reservation or inference was performed.

The typed R1 payload builder names `default_deepseek_go` explicitly and declares no fallback. Worker enforcement must be verified at the dispatch boundary before relying on this as an operational attempt limit. The current R1 response validator expects exactly three alternatives, so the planned generation output allowance was raised to 1,200 tokens; the revised allowance-equivalent estimate is recorded below.

## Exact synthetic qualification probe proposed for later approval

**Route:** Worker `default_deepseek_go` → `opencode-go/deepseek-v4.1-flash`, using the Worker `default` policy with this explicit model route; route data policy `private`; exactly one invocation; no retry or fallback.

**Synthetic prompt:**

> Improve this synthetic two-sentence passage for clarity without changing either fact. Return JSON with exactly `replacement` and `rationale`. Do not add a claim. Passage: “The service checks the input. The service writes the output.”

**Bounds:** maximum 512 input tokens, 128 output tokens, 30-second timeout, maximum one Worker request. No book text, repository details or confidential project data. The expected deterministic checks are valid JSON, both original facts preserved, no additional claims, and output within bounds. A failure is recorded as a failed synthetic qualification; it does not trigger an automatic retry.

**Estimated allowance-equivalent cost:** at the recorded rate, at most $0.0001536 for 512 input and 128 output tokens. Actual Worker accounting and observed usage would be recorded if later run; billed cost remains unknown. **Reserved now: $0.00; probe not run.**

## Proposed first-candidate investigation ceiling

No manuscript passage will be submitted without the separate operational approval. If that approval is later given, the proposed invocation budget is:

| Invocation | Route | Maximum input / output tokens | Published-rate upper estimate |
|---|---|---:|---:|
| Synthetic qualification | `default_deepseek_go` | 512 / 128 | $0.0001536 |
| Candidate generation (three alternatives plus rationales) | `default_deepseek_go` | 1,200 / 1,200 | $0.0009000 |
| Independent evaluation | `default_luna_go` | 1,800 / 400 | $0.0003800 |
| One targeted correction, only if justified | `default_deepseek_go` | 1,800 / 500 | $0.0005700 |
| **Total** | **At most four calls** | **5,312 input / 2,228 output tokens** | **$0.0020036 allowance-equivalent estimate** |

Reserve **$0.50 per possible invocation, $2.00 total**, leaving $3.00 of the investigation's $5.00 hard ceiling unreserved. This is the project's conservative application-side reservation convention, not a provider charge. Reconcile actual Worker usage and cost data after each call; unknown quota/billing remains unknown. Do not dispatch if the reservation cannot be durably recorded or if Worker cost state is unknown in a way that could exceed the hard ceiling. **No reservation has been created and no inference is authorized by this plan.**

## Workbench blocker

A read-only `GET http://127.0.0.1:7420/api/chapter-improve/config` returned `enabled: false` with reason: `Owner pairing is disabled. Start Workbench with --author-decisions from an interactive terminal.` The Workbench API source confirms Chapter Improve is mounted only when paired author authority and PostgreSQL run store are both present. This task did not restart Workbench, enable pairing, or bypass the owner-acceptance boundary. Until the owner-directed pairing path is available, Workbench candidate review/handoff is an operational blocker.

## Approval boundary

The programme owner has approved R1 engineering and confirmed the book-purpose wording. That does not authorize the synthetic probe, actual candidate generation, passage disclosure to Worker, HARNESS-02B, production restart, or manuscript change. Before the synthetic probe, present and obtain approval for the exact route, data policy, one-call bound, token limits, cost reservation, and prompt above. Before any real candidate call, separately obtain HARNESS-02B approval and author selection of one candidate. Canonical manuscript application remains an explicit Workbench author decision.
