"""Reproduce the AR-06-CLOSE live editorial workflow.

Default run is read-only: it resolves the isolated chapter, verifies the source
identity and prints the exact selection. Pass ``--execute-live`` to make one
Worker generation call, one independent Worker critique call and one
pending-only Workbench proposal admission.

The live run requires local Worker, Mission, Workbench, Writer and ALIVE
services. It never approves or applies the retained proposal. Costs are Worker
allowance-equivalent estimates, not provider invoices.

Usage:
    python scripts/ar06_close_live.py
    python scripts/ar06_close_live.py --execute-live --evidence path/to/evidence.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import httpx

MISSION = "http://127.0.0.1:8790"
PROJECT = "ar04a-r2-isolated-distillation"
CHAPTER = "06-chapter.md"
PASSAGE = (
    "The choice matters because different signals preserve different information.\n"
    "It also matters because a more complicated signal is not automatically a better\n"
    "teacher. This chapter's central question is:"
)
INSTRUCTION = (
    "Improve precision and readability while preserving the argument, "
    "the distinction between information preserved and teacher quality, "
    "and the transition to the chapter's central question."
)


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def headers() -> dict[str, str]:
    return {
        "Origin": MISSION,
        "Sec-Fetch-Site": "same-origin",
        "X-Mission-Control-Request": "1",
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--execute-live", action="store_true")
    parser.add_argument("--evidence", type=Path, default=None)
    args = parser.parse_args()

    with httpx.Client(timeout=180.0, trust_env=False) as client:
        status = client.get(f"{MISSION}/api/living-book/projects/{PROJECT}")
        status.raise_for_status()
        status_data = status.json()
        book = status_data["book"]
        source = book["source"]
        chapter = client.get(f"{MISSION}/api/living-book/projects/{PROJECT}/chapters/{CHAPTER}")
        chapter.raise_for_status()
        chapter_data = chapter.json()
        markdown = chapter_data["markdown"]
        if status_data.get("state") != "ready" or source.get("mode") != "live":
            print("The isolated chapter is not a ready live source; nothing was sent.", file=sys.stderr)
            return 1
        start = markdown.index(PASSAGE)
        end = start + len(PASSAGE)
        binding = {
            "project_id": PROJECT,
            "chapter_id": CHAPTER,
            "capture_ref": source["capture_ref"],
            "source_mode": source["mode"],
            "source_sha256": chapter_data["sha256"],
            "start": start,
            "end": end,
            "selected_text": PASSAGE,
            "selected_sha256": sha(PASSAGE),
        }
        print(json.dumps({
            "project_id": PROJECT,
            "chapter_id": CHAPTER,
            "capture_ref": binding["capture_ref"],
            "source_sha256": binding["source_sha256"],
            "start": start,
            "end": end,
            "selected_sha256": binding["selected_sha256"],
            "selected_text": PASSAGE,
        }, indent=2, ensure_ascii=False))
        if not args.execute_live:
            print("\nRead-only check only. Pass --execute-live to make bounded Worker calls.", file=sys.stderr)
            return 0

        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        evidence: dict = {
            "schema": "ar06.close.live-evidence/1",
            "started_at": datetime.now(timezone.utc).isoformat(),
            "source": {**binding, "book_id": book["id"], "canonical_path": chapter_data["path"]},
        }
        generated = client.post(
            f"{MISSION}/api/editorial-ai/generate",
            json={**binding, "idempotency_key": f"ar06-close-{stamp}-generate",
                  "operation": "precision", "instruction": INSTRUCTION},
            headers=headers(),
        )
        generated.raise_for_status()
        generated_data = generated.json()
        evidence["generation"] = generated_data
        candidate = generated_data["candidates"][0]

        critique = client.post(
            f"{MISSION}/api/editorial-ai/critique",
            json={**binding, "idempotency_key": f"ar06-close-{stamp}-critique",
                  "candidate": candidate["text"]},
            headers=headers(),
        )
        critique.raise_for_status()
        critique_data = critique.json()
        evidence["critique"] = critique_data

        proposal = client.post(
            f"{MISSION}/api/editorial-ai/proposals",
            json={
                **binding,
                "instruction": INSTRUCTION,
                "replacement": candidate["text"],
                "generation_worker_request_id": generated_data["worker_request_id"],
                "generation_candidate_sha256": candidate["sha256"],
                "critique_worker_request_id": critique_data["worker_request_id"],
                "critique_candidate_sha256": critique_data["candidate_sha256"],
                "idempotency_key": f"ar06-close-{stamp}-proposal",
            },
            headers={**headers(), "Content-Type": "application/json"},
        )
        proposal.raise_for_status()
        evidence["proposal"] = proposal.json()
        evidence["completed_at"] = datetime.now(timezone.utc).isoformat()
        if args.evidence:
            args.evidence.parent.mkdir(parents=True, exist_ok=True)
            args.evidence.write_text(json.dumps(evidence, indent=2, ensure_ascii=False) + "\n",
                                     encoding="utf-8")
            print(f"\nEvidence written to {args.evidence}")
        else:
            print(json.dumps(evidence, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
