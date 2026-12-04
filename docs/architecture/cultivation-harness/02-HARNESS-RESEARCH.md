# 02 — Harness research

**Read on:** 2026-12-04. External source state is a web observation, not a pinned clone; no code was imported or run.

## Pi framework (earendil-works/pi)

The official repository describes Pi as an AI-agent toolkit: unified LLM API, agent loop, TUI and coding-agent CLI, under MIT. This is a programmable execution layer, not by itself ecosystem authorization, durable workflow, project identity or operator UI. Our Pi Agents book/examples target pinned Pi 1.0.4; do not infer installed/latest Pi behavior matches that pin. Worker includes Pi executors; Workbench uses JSONL RPC.

**Applicability:** session/tool/event primitives and replaceable execution. Keep authority, cross-application trace and durable ownership outside untrusted model output.

## DeepSeek Harness

The public repository describes a plugin-oriented “everything is a plugin” harness and is MIT-licensed. Its architecture is connected to Cordis and the spatiotemporal composability paper. Inspect extension points and lifecycle/reconciliation as a design reference; current repository is high-churn and must be pinned before implementation comparison. A plugin loader is not evidence this ecosystem needs a second plugin runtime.

## wangmiaozero/pi-harness — Pi Harness

This is a distinct, substantial operational superset around Pi with observability, governance, recovery, evaluation and multi-agent orchestration. The GitHub page identifies AGPL-3.0. It is not Pi itself, nor the separate pi-harness/pi-harness project. Evaluate contracts and concepts, but avoid code reuse or deployment assumptions without license/architecture review. It overlaps capabilities split across Worker, Mission, Workbench, Praxis and ALIVE.

## Spatiotemporal composability

The paper *A Programming Paradigm for Spatiotemporal Composability* (arXiv:2608.25512, v1 submitted 2026-08-26) distinguishes:
- **Temporal composability:** a component’s effects can be reverted when removed.
- **Spatial composability:** dependencies are declared and components react to context changes.

It formalizes reversible effects and reactive coeffects in a context paradigm and implements them in Cordis. This does not demonstrate that our heterogeneous applications can be safely hot-swapped or resolve our authority and data-ownership concerns.

**Potential experiment:** test whether an adapter registration can be added, disabled and removed without orphaning event subscriptions, run state or external side effects. An effect ledger cannot undo an email, provider request or author-published edit; those require compensation/explicit decision, not pretend rollback.

## Existing internal research takes precedence

Mission’s HARNESS-EVOLUTION-01 already documents H0 capability inventory, H1 external research, competing architectures and contract reconciliation. Its comparative notes include Exo, Meta-Harness, HDA and SEAGym and reject wholesale runtime dependencies absent a concrete gap. HARNESS-00 records this work as prior evidence, not fresh acceptance of this package.

## Synthesis

A three-layer hypothesis is the least duplicative starting point: Pi (or another selected engine) runs agent sessions/tools; Worker is the governed, cost-aware execution gateway and work lifecycle where that contract fits; Mission Control coordinates objective/authorization/participants and displays evidence; each application remains authority for its own domain records.

A shared event bus, universal memory, replacement runtime, or whole Pi Harness adoption is not justified by this desk research. Validate the hypothesis with actual contracts and a thin workflow.
