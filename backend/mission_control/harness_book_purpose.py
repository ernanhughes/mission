"""Owner-confirmed purpose contract for the Harness book.

Source of truth and approval provenance are recorded in
``docs/architecture/cultivation-harness/27-HARNESS-BOOK-PURPOSE.md`` and
``31-HARNESS-02A-R1-SOURCE-RECOVERY.md``. This typed runtime projection keeps
book intent separate from application SoftwareCharter rows.
"""

from __future__ import annotations

import hashlib
from copy import deepcopy
from pathlib import Path
from typing import Any

PURPOSE_CONTRACT: dict[str, Any] = {
    "schema_version": "mission.harness-book-purpose.v1",
    "book_project_id": "harness",
    "revision": "1.0.0",
    "status": "confirmed",
    "confirmed_at": "2026-12-04",
    "authority": "programme_owner_confirmation",
    "source": "docs/architecture/cultivation-harness/27-HARNESS-BOOK-PURPOSE.md",
    "confirmation_record": "docs/architecture/cultivation-harness/31-HARNESS-02A-R1-SOURCE-RECOVERY.md",
    "purpose": (
        "Teach the principles, architecture, implementation and evaluation of harness engineering "
        "through first-principles explanations, practical examples, reproducible experiments and "
        "demonstrated engineering experience. The book should enable readers to understand how "
        "intelligence, deterministic capabilities, knowledge, tools, policies, state and evaluation "
        "can be organised into reliable and increasingly capable systems."
    ),
    "educational_objectives": [
        "What a harness is and why it is necessary.",
        "How to organise intelligent and deterministic capabilities.",
        "How to represent objectives, context, state and knowledge.",
        "How to govern intelligent execution.",
        "How to coordinate applications and intelligent agents.",
        "How to evaluate outcomes rather than merely execution.",
        "How to recover from failures.",
        "How to retain and reuse knowledge.",
        "How to improve a harness through evidence and experience.",
        "How to construct practical harness-based systems.",
    ],
    "engineering_relationship": (
        "The book is developed alongside the Applied Harness Engineering programme. Our existing "
        "application ecosystem serves as a practical laboratory in which architectural concepts "
        "can be implemented, evaluated and challenged. Engineering discoveries should inform the "
        "book. The book should also inform subsequent engineering decisions."
    ),
    "editorial_principles": [
        "Explain concepts from first principles.",
        "Prefer clarity over unnecessary complexity.",
        "Use practical examples and diagrams where they improve understanding.",
        "Distinguish demonstrated behaviour from architectural hypotheses.",
        "Preserve negative experimental results.",
        "Avoid unsupported effectiveness claims.",
        "Introduce abstractions only where they solve identifiable problems.",
        "Maintain a coherent learning progression.",
        "Evaluate improvements against educational utility, not mechanical readability alone.",
    ],
    "quality_objective": (
        "Technically accurate, accessible, coherent, practical, evidence-grounded and suitable for "
        "readers seeking to understand and apply harness engineering. The editorial process targets "
        "a reader-oriented quality score of 950/1000 using an appropriately defined and independently "
        "applied rubric. Mechanical review signals are inputs to editorial assessment, not substitutes."
    ),
    "non_goals": [
        "The book is not exclusively a Mission Control manual.",
        "The book is not a catalogue of our applications.",
        "The book is not an argument that one harness architecture is universally superior.",
        "The book must not present proposed capabilities as implemented functionality.",
    ],
    "cultivation_policy": [
        "Automated processes may inspect approved material, identify improvement opportunities, generate isolated candidate changes, evaluate proposals and retain supporting evidence.",
        "Canonical manuscript changes require explicit author approval through the established application mechanism.",
        "Significant improvements retain their purpose, provenance, evaluation and relevant learning.",
    ],
}

# Fixed, source-bound shortlist fixtures for HARNESS-02A-R1. These records
# prepare an owner decision; they do not represent selection or execution
# authorization. Digests bind the records to the frozen Writer audit inputs.
CANDIDATE_BINDINGS: dict[str, dict[str, str]] = {
    "candidate-06-stale-base": {
        "chapter_id": "chapter:harness:06-chapter",
        "source_path": "content/books/harness/06-chapter.md",
        "writer_chapter_path": "books/harness/06-chapter.md",
        "source_sha256": "a09236f8a27932f7020e08f3d5ab0a64be465f4663a7b560b18d955f6129d468",
        "report_id": "edit-20261204T005824203220Z-2fddb251c810",
        "report_fingerprint": "2fddb251c810768e32830a9bdd98bae0ee80c8e34f8545b0f761ca76753b0138",
        "finding_id": "edfinding:40f89426387269e9",
        "start_line": 305,
        "end_line": 316,
        "educational_objective": "How to govern intelligent execution.",
    },
    "candidate-17-durable-journal": {
        "chapter_id": "chapter:harness:17-chapter",
        "source_path": "content/books/harness/17-chapter.md",
        "writer_chapter_path": "books/harness/17-chapter.md",
        "source_sha256": "ca7fcd29f162acb7761aca8a54fe255f5b816b036d15e3d1fd99b5a2af8b591e",
        "report_id": "edit-20261204T005824203220Z-2fddb251c810",
        "report_sha256": "c496af870711f8f6bb1b3dd33ddabc478ac21707a978f84b60700cac717257c7",
        "report_fingerprint": "2fddb251c810768e32830a9bdd98bae0ee80c8e34f8545b0f761ca76753b0138",
        "finding_id": "edfinding:946d2a3c2a26dc70",
        "start_line": 387,
        "end_line": 400,
        "educational_objective": "How to recover from failures.",
    },
    "candidate-27-route-admission": {
        "chapter_id": "chapter:harness:27-chapter",
        "source_path": "content/books/harness/27-chapter.md",
        "writer_chapter_path": "books/harness/27-chapter.md",
        "source_sha256": "1bbcdf88b24b1a1f7449479b4eca147f65084f256db631b7595b68bea6e41d43",
        "report_id": "edit-20261204T005824203220Z-2fddb251c810",
        "report_fingerprint": "2fddb251c810768e32830a9bdd98bae0ee80c8e34f8545b0f761ca76753b0138",
        "finding_id": "edfinding:19db364b66aa21c2",
        "start_line": 445,
        "end_line": 454,
        "educational_objective": "How to evaluate outcomes rather than merely execution.",
    },
}

# Owner-approved HARNESS-02B experiment framing for the selected candidate.
# This is part of the execution scope, not merely review documentation.
EXPERIMENT_SCOPE_BINDINGS: dict[str, dict[str, Any]] = {
    "candidate-17-durable-journal": {
        "educational_subobjective": (
            "Improve the reader's understanding of how durable event records support safe recovery, replay, "
            "idempotency and terminal-state enforcement, while distinguishing expenditure authorization "
            "from execution history and reconstructed state."
        ),
        "evaluation_rubric": [
            "Technical accuracy: Are all original technical claims intact?",
            "Conceptual clarity: Are the responsibilities of the ledger and journal distinguishable?",
            "Educational progression: Do the concepts appear in a logical sequence?",
            "Recovery explanation: Does the reader understand how replay supports recovery?",
            "Precision: Are unsupported guarantees avoided?",
            "Readability: Is cognitive load reduced without removing substance?",
            "Integration: Does the relationship with Chapter 4 remain meaningful?",
        ],
    },
}


def confirmed_harness_book_purpose() -> dict[str, Any]:
    """Return a defensive copy of the authoritative, versioned book intent."""
    if PURPOSE_CONTRACT["status"] != "confirmed" or PURPOSE_CONTRACT["authority"] != "programme_owner_confirmation":
        raise RuntimeError("Harness book purpose is not confirmed; fail closed")
    return deepcopy(PURPOSE_CONTRACT)


def objective_alignment(
    *,
    purpose_revision: str,
    educational_objective: str,
    candidate_effects: list[str],
) -> dict[str, Any]:
    """Deterministically bind a proposed task to confirmed intent and effects.

    This is a contract check, not a claim that a model understands or follows
    the purpose. Callers must provide the exact registered objective and the
    only permitted effect; unknown/stale scope fails closed.
    """
    try:
        purpose = confirmed_harness_book_purpose()
    except RuntimeError:
        return {"allowed": False, "reason": "purpose_not_confirmed"}
    if purpose_revision != purpose["revision"]:
        return {"allowed": False, "reason": "purpose_revision_stale"}
    if educational_objective not in purpose["educational_objectives"]:
        return {"allowed": False, "reason": "objective_not_in_confirmed_purpose"}
    if candidate_effects != ["candidate_artifact"]:
        return {"allowed": False, "reason": "candidate_effect_scope_invalid"}
    return {
        "allowed": True,
        "project_id": purpose["book_project_id"],
        "purpose_revision": purpose["revision"],
        "educational_objective": educational_objective,
        "allowed_effects": ["candidate_artifact"],
        "canonical_source_mutation": False,
        "evidence": purpose["source"],
        "authority": purpose["authority"],
    }


def candidate_scope_preflight(
    *, candidate_id: str, purpose_revision: str, candidate_effects: list[str]
) -> dict[str, Any]:
    """Bind one frozen shortlist finding to confirmed intent without dispatch."""
    try:
        purpose = confirmed_harness_book_purpose()
    except RuntimeError:
        return {"allowed": False, "reason": "purpose_not_confirmed"}
    if purpose_revision != purpose["revision"]:
        return {"allowed": False, "reason": "purpose_revision_stale"}
    candidate = CANDIDATE_BINDINGS.get(candidate_id)
    if candidate is None or candidate["educational_objective"] not in purpose["educational_objectives"]:
        return {"allowed": False, "reason": "candidate_not_bound_to_confirmed_objective"}
    if candidate_effects != ["candidate_artifact"]:
        return {"allowed": False, "reason": "candidate_effect_scope_invalid"}
    objective = candidate["educational_objective"]
    experiment_scope = EXPERIMENT_SCOPE_BINDINGS.get(candidate_id)
    principles = purpose["editorial_principles"]
    evaluation_rubric = (
        list(experiment_scope["evaluation_rubric"])
        if experiment_scope else [
            f"Educational objective: {objective}",
            "Technical claims remain aligned with the cited source and deterministic evidence.",
            "Reader can explain the causal sequence or decision illustrated by the passage.",
            principles[0],
            principles[3],
            principles[-1],
        ]
    )
    return {
        "allowed": True,
        "state": "preflight_only",
        **candidate,
        "purpose_revision": purpose["revision"],
        "purpose_authority": purpose["authority"],
        **(experiment_scope or {}),
        "evaluation_rubric": evaluation_rubric,
        "allowed_effects": ["candidate_artifact"],
        "canonical_source_mutation": False,
        "dispatch_authorized": False,
        "requires_harness_02b": True,
    }


def verify_registered_candidate_source(candidate_id: str, registered_roots: list[str]) -> dict[str, Any]:
    """Verify a frozen shortlist source under an authoritative registered root.

    Only the fixed shortlist binding supplies the relative path and expected
    digest. Caller-provided paths and manuscript text are never accepted.
    Multiple matching roots fail closed so project aliases cannot choose the
    source identity implicitly.
    """
    candidate = CANDIDATE_BINDINGS.get(candidate_id)
    if candidate is None:
        return {"verified": False, "reason": "candidate_not_registered"}
    relative = Path(candidate["source_path"])
    if relative.is_absolute() or ".." in relative.parts or relative.drive:
        return {"verified": False, "reason": "registered_source_path_invalid"}

    matches: list[tuple[Path, Path, str]] = []
    seen_roots: set[str] = set()
    for raw_root in registered_roots:
        try:
            root = Path(raw_root).resolve(strict=True)
            root_key = str(root).casefold()
            if root_key in seen_roots:
                continue
            seen_roots.add(root_key)
            source = (root / relative).resolve(strict=True)
            source.relative_to(root)
            if not source.is_file():
                continue
            digest = hashlib.sha256(source.read_bytes()).hexdigest()
        except (OSError, RuntimeError, ValueError):
            continue
        matches.append((root, source, digest))

    if not matches:
        return {"verified": False, "reason": "registered_source_unavailable"}
    if len(matches) != 1:
        return {"verified": False, "reason": "registered_source_ambiguous"}
    root, _source, digest = matches[0]
    if digest != candidate["source_sha256"]:
        return {"verified": False, "reason": "candidate_source_stale", "observed_sha256": digest}
    return {
        "verified": True,
        "reason": "source_matches_frozen_candidate",
        "source_path": candidate["source_path"],
        "source_sha256": digest,
        "registered_root": str(root),
    }
