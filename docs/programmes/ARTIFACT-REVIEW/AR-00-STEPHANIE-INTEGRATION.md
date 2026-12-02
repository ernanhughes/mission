# AR-00 Stephanie integration

Stephanie has tested Writer handoff and bridge paths (`tests/test_writer_handoff.py`, `test_writer_bridge.py`, `test_sis_writer_routes.py`) and a ZeroMQ-backed bus. Those demonstrate reusable integration surface, not a shared MC review session or guaranteed common state.

Recommended role: Stephanie resolves discovery requests to owner IDs, opens/returns MC deep links, reads source-backed evidence, and invokes bounded propose/critic/decision tools through existing contracts. Human approval must name an exact proposal and revision; conversational acknowledgements or ambiguous references are not approval. Critic operations must not receive editing authority. Stephanie reads current owner state on resume rather than trusting stale chat memory.

Before implementation map the tested writer handoff request/response, path allowlist, persistence, idempotency, tool registration, identity and authorization; inspect context capsules and bus subscriptions. Prefer an MC link/handoff in the first slice. Do not add a review assistant, memory database, or competing approval flow.
