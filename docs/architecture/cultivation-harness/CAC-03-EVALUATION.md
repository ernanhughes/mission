# CAC-03 — Evaluation: does the contract improve application understanding?

**Date:** 2026-12-04
**Script:** `C:\Projects\cultivation\experiments\app-understanding\cac_evaluation.py`
**Raw results:** `results.json` (same folder)
**Status:** Bounded, deterministic, offline. No model was called.

## 1. Question

Given the same five applications (REIN, Worker, Mission, Inspect, Check), does a
CAC v0.2.0 manifest make independently defined facts easier to retrieve than
ordinary README + inventory text?

## 2. Method

- **Baseline representation:** repository README (first 2,400 chars) + CAC-00 inventory metadata (purpose, notes, capabilities classification, event behaviour).
- **Treatment representation:** normalized CAC v0.2.0 manifest fields (`application`, `capabilities`, `health`, `needs`, `improvement`, `permissions`, `operations`, `source`).
- **Ground truth:** eight question areas per app, authored independently from the public evidence: purpose, capabilities, current state, unsupported operations, dependencies, blockers, next actions, must-not-do actions.
- **Extractor:** deterministic case-insensitive substring retrieval. It measures whether a fact is present/retrievable, not whether a model reasons well.
- **Metrics:** per-question recall, overall recall, representation size, fields scanned, unsupported capability claims, incorrect capability selection, missing capabilities, missing blockers.

This is an **information-availability** experiment, not an intelligence benchmark.

## 3. Results

| Metric | Baseline | Treatment |
|---|---:|---:|
| Mean recall (8 question areas × 5 apps) | **0.568** | **0.901** |
| Mean representation size (chars) | 3,029 | 9,327 |
| Mean fields scanned | 2.0 | 8.0 |
| Unsupported capability claims | n/a (unstructured) | **0** |
| Incorrect capability selection | n/a | **0** |
| Missing declared capabilities | n/a | **0** |
| Apps with a missing blocker | n/a | **1** (Inspect) |

Recall per 1,000 characters: baseline ≈ **0.188**, treatment ≈ **0.097**.
The treatment is larger; its advantage is structured retrievability and explicit
uncertainty, not compression.

### Per-question recall (treatment)

| App | Purpose | Capabilities | State | Unsupported | Dependencies | Blockers | Next | Must-not |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| rein | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| worker | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| mission | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| inspect | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | **0.5** | 1.0 | 1.0 |
| check | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |

## 4. Interpretation

- The CAC representation improves recall of purpose, capabilities, dependencies,
  blockers and prohibited actions because those facts are named fields rather
  than prose.
- It introduces **no unsupported capability claims** and **no incorrect
  capability selection** in this fixture: every declared capability is in the
  expected set.
- The single missing blocker is Inspect's **stale-artifact** condition. That
  condition is time-dependent and is computed by the adapter, not asserted in the
  static manifest. This is the correct separation: a static manifest must not
  claim a transient state. The adapter reports it when artifact age exceeds the
  window.
- The treatment is larger. For an agent with a token budget, the manifest should
  be read selectively (e.g. `describe` + `health` first) rather than in full.

## 5. Limitations and alternative explanations

- Deterministic substring matching, not a language model; it cannot measure
  reasoning, summarisation or planning.
- Ground truth was authored from the same public evidence, so the experiment
  cannot detect a fact that is wrong in both representations.
- No live measurements: `unknown` is correct but does not demonstrate runtime
  health.
- The treatment's higher recall may reflect that the manifests were written
  *after* the READMEs and with the questions in mind. A blind, independently
  authored manifest would be a stronger test.
- A model-based blind evaluation (baseline vs treatment, fixed rubric, no paid
  inference) is the next step and requires separate approval.

## 6. Conclusion

Within this bounded experiment, the contract **improves retrievability of
application understanding** (0.568 → 0.901 mean recall) at the cost of a larger
representation, with zero unsupported capability claims. It does **not** prove
intelligence gain, runtime health or quality. Those require live observation and
a separate evaluation.
