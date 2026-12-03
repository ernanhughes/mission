# AR-06 — Stephanie integration implementation record

**Status: PARTIAL — deterministic read-only tool integration is implemented and deployed. The Worker-backed persistent chat loop is configured and restarted in Stephanie; an authenticated live turn is still unproven because owner credentials are not provisioned.**

Implemented in Stephanie:

- `stephanie/tools/mission_books.py`: list/resolve Writer-registered books, list chapters, read a current ALIVE-backed chapter by registered IDs, and inspect one exact Review Studio proposal. No caller path is accepted; source reads return capture and digest evidence.
- `sis/routes/mission_tools.py`: small read-only tool manifest and invocation API; it exposes no approval/apply/undo operations.
- `sis/main.py`: registers the route.
- `tests/test_mission_books_tools.py`: registry boundaries, freshness, path secrecy, and proposal semantics.
- `sis/services/worker_chat.py`: private Worker route preflight, prompt-constrained response schema plus local schema validation, bounded tool-call continuation, read-only tool allow-list, per-call persistent budget reservations, Worker usage reconciliation, and request provenance.
- `sis/services/chat_execution.py` and `sis/routes/chats.py`: Worker route is selected in persistent conversation execution, without calling the direct LLM or local fallback.
- `tests/test_worker_chat.py`: deterministic loop, tool authorization, continuation, schema/dependency rejection, budget gate, and confirmed-undispatched reservation release coverage. This focused test module is marked `long`; its latest transport assertions have not yet been rerun.
- Local `.env` selects `sis_assistant_01`; the profile now selects only private Worker route `default_deepseek_go`. Worker preflight and local structured-output validation are performed per inference; no direct provider or local route is enabled. Paid Worker `structured.v1` remains blocked when no provider-enforced monetary cap exists. By latest owner direction, password authentication is disabled for this local loopback service (`SIS_AUTH_DISABLED=true`). The running service is bound to `127.0.0.1`; remote insecure auth acknowledgement is false.

Proposal state now distinguishes `application_recorded` (historical) from `currently_applied` (current lifecycle status), so an undone proposal is not presented as currently applied.

## Approved slice

1. **Implemented:** Stephanie's read-only API tools resolve registered-book metadata and current ALIVE chapter content through Mission Control.
2. The user explicitly asks Stephanie to discuss or improve a passage.
3. If Worker generation is explicitly enabled and preflight succeeds, Stephanie submits an editorial suggestion through Mission Control's existing Worker-backed candidate path.
4. Mission Control retains the candidate as a Workbench Review Studio proposal. Stephanie may read its state and present it to the user.
5. **Implemented boundary:** Apply, undo, approval, book-path selection, and filesystem access are not exposed through Stephanie's tool manifest.

Use the existing Stephanie-to-Mission integration where present. Do not add a competing assistant, registry, event bus, model-provider client, or mutation executor. Book passages may be sent only through the already authorized Worker routing and existing per-investigation `$5.00` ceiling; report estimates as allowance-equivalent, not provider invoices. Do not use local Ollama for editorial quality decisions.

## Preconditions and exit evidence

- **Done:** enable the Worker-only chat profile and verify the managed listener, current private Worker route preflight, and owner-directed loopback-only no-password mode.
- Identify its existing HTTP/tool registration and conversation persistence surfaces.
- Bind every book and chapter identifier to Mission's registered project response; reject arbitrary paths and caller-supplied project roots.
- Preserve request provenance; never treat a supplied Worker request ID as proof of Worker execution.
- Demonstrate read, user-directed suggestion, durable proposal readback, repeat request idempotency, and refusal of mutation requests.
- Verify Mission, Workbench, Writer, and ALIVE short integration suites. Run long suites only for a release gate and label them.
- Capture a browser walkthrough and proposal screenshot.

No live conversation, suggestion generation, proposal admission, or acceptance claim is made by this record. Managed restart is verified; the required next evidence is owner provisioning followed by an authenticated multi-turn book conversation with a current source-bound read, and a user-directed proposal request followed by durable Workbench readback/idempotency and browser walkthrough.
