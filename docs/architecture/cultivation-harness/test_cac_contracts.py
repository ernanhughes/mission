"""CAC contract check (CAC-01 artifact, updated for the canonical v0.2.0 contract).

Delegates to the shared `cultivation` SDK so the check cannot drift from the
canonical semantics. Read-only.

Run:
    python test_cac_contracts.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SDK_SRC = Path(r"C:\Projects\cultivation\src")
if SDK_SRC.exists() and str(SDK_SRC) not in sys.path:
    sys.path.insert(0, str(SDK_SRC))

from cultivation import load_manifest, run_conformance, validate_manifest  # noqa: E402

MANIFESTS = {
    "rein": Path(r"C:\Projects\rein\cultivation-app.json"),
    "worker": Path(r"C:\Projects\worker\cultivation-app.json"),
    "mission": Path(r"C:\Projects\mission\cultivation-app.json"),
    "inspect": Path(r"C:\Projects\inspect\cultivation-app.json"),
    "check": Path(r"C:\Projects\check\cultivation-app.json"),
}


def main() -> int:
    failures: list[str] = []
    for name, path in MANIFESTS.items():
        print(f"\n== {name} -> {path} ==")
        if not path.exists():
            failures.append(f"{name}: manifest not found")
            continue
        manifest = load_manifest(path)
        errors = validate_manifest(manifest)
        if errors:
            failures.extend(f"{name}: {e}" for e in errors)
            print("  structure: FAILED")
            for e in errors:
                print(f"    - {e}")
        else:
            print(f"  structure: valid (cac_version={manifest.get('cac_version')})")
        result = run_conformance(manifest=manifest)
        print(f"  conformance: {result['passed']} passed, {result['failed']} failed")
        if not result["ok"]:
            failures.append(f"{name}: conformance failed")
            for row in result["results"]:
                if row["result"] != "passed":
                    print(f"    - {row['case']}: {row['notes']}")
    print()
    if failures:
        print(f"{len(failures)} CHECK(S) FAILED")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("ALL CAC CONTRACT CHECKS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
