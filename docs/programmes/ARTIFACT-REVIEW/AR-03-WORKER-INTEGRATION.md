# AR-03 — Worker integration

Worker remains the sole model execution boundary. AR-03 did not submit a request to `/v1/work` and did not invoke provider probes or free-pool refresh endpoints.

At inspection time the cached Worker availability and free-pool lists were empty, provider request admissibility and authentication state were unknown, and the passive preflight decision was `PROCEED_WITH_UNKNOWN_STATE`. Historical usage included calls with unknown billed amounts. These facts do not prove a free/private route or known cost terms. Consequently no model request is eligible under the current authorization, and live AI acceptance is BLOCKED.

No direct provider call, automatic retry, inference simulation, or fabricated output is used. Re-evaluate the passive Worker evidence before enabling inference. A future integration must use the existing Worker work API and capability routing, bound context to the selected passage, and retain Worker execution and usage provenance.
