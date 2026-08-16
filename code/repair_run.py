#!/usr/bin/env python3
"""Repair a completed run: deduplicate the master file and rewrite per-case files.

Two defects affect runs made before the filename fix, and both are repairable
locally without re-extracting anything.

1. Filename collisions. Case files were named `{case_name}_{year}.json`, which is
   not unique in this corpus: sixteen pairs of the 509 judgments share both name
   and year, most being the same dispute at different court levels (Hamed v R
   [2011] NZSC 101 and [2011] NZSC 27; Tararo v R in the Court of Appeal and the
   Supreme Court; R v Williams in the High Court and the Court of Appeal). The
   second of each pair silently overwrote the first, so the per-case directory
   could never exceed 493 files.

   The master all_cases.json appends rather than keying by filename, so nothing
   was lost from it. Every case can therefore be recovered from the master and
   written back out under a unique name.

2. Duplicate entries in the master. Because the master appends unconditionally, a
   case processed twice - after a crash, or via a retry pass - appears twice.

Usage
-----
    python repair_run.py --run data/v2_sonnet45          # report only
    python repair_run.py --run data/v2_sonnet45 --apply  # write the repairs
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List


def case_key(case: Dict[str, Any]) -> str:
    """Identity of a case: neutral citation where present, else name + year."""
    ci = case.get("case_identification") or {}
    cit = str(ci.get("citation") or "")
    m = re.search(r"\[(\d{4})\]\s*(NZ(?:DC|HC|CA|SC))\s*(\d+)", cit)
    if m:
        return f"{m.group(1)}{m.group(2).upper()}{int(m.group(3))}"
    name = re.sub(r"[^A-Za-z0-9]+", "_", str(ci.get("case_name") or "")).strip("_")
    return f"{name}_{ci.get('year')}"


def filename_for(case: Dict[str, Any]) -> str:
    ci = case.get("case_identification") or {}
    clean = "".join(c for c in str(ci.get("case_name") or "unknown")
                    if c.isalnum() or c in " -_").strip().replace(" ", "_")
    return f"{case_key(case)}__{clean}.json"


def processed_at(case: Dict[str, Any]) -> str:
    return str((case.get("analysis_metadata") or {}).get("processed_date") or "")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run", required=True, type=Path, help="run folder, e.g. data/v2_sonnet45")
    ap.add_argument("--apply", action="store_true", help="write changes (default: report only)")
    args = ap.parse_args()

    master_path = args.run / "all_cases.json"
    cases_dir = args.run / "cases"

    data = json.loads(master_path.read_text(encoding="utf-8"))
    cases: List[Dict[str, Any]] = data["cases"] if isinstance(data, dict) else data
    print(f"master:      {len(cases)} entries")
    print(f"case files:  {len(list(cases_dir.glob('*.json'))) if cases_dir.is_dir() else 0}")

    # --- deduplicate, keeping the most recently processed copy of each case ---
    by_key: Dict[str, Dict[str, Any]] = {}
    dupes = Counter()
    for c in cases:
        k = case_key(c)
        if k in by_key:
            dupes[k] += 1
            if processed_at(c) >= processed_at(by_key[k]):
                by_key[k] = c
        else:
            by_key[k] = c

    print(f"\ndistinct cases: {len(by_key)}")
    if dupes:
        print(f"duplicate entries removed: {sum(dupes.values())}")
        for k, n in dupes.most_common(10):
            ci = by_key[k].get("case_identification") or {}
            print(f"    {n+1}x  {k}  {ci.get('case_name')}")
    else:
        print("duplicate entries: none")

    # --- filename collisions under the old scheme ---
    old_names = Counter()
    for c in by_key.values():
        ci = c.get("case_identification") or {}
        clean = "".join(x for x in str(ci.get("case_name") or "") if x.isalnum() or x in " -_")
        old_names[f"{clean.strip().replace(' ', '_')}_{ci.get('year')}.json"] += 1
    collided = {a: b for a, b in old_names.items() if b > 1}
    new_names = Counter(filename_for(c) for c in by_key.values())
    still = {a: b for a, b in new_names.items() if b > 1}

    print(f"\nold naming: {len(old_names)} filenames for {len(by_key)} cases "
          f"({sum(collided.values()) - len(collided)} lost to collision)")
    print(f"new naming: {len(new_names)} filenames for {len(by_key)} cases "
          f"({len(still)} collisions remaining)")
    for a, b in list(still.items())[:5]:
        print(f"    ! {b}x  {a}")

    if not args.apply:
        print("\nReport only. Re-run with --apply to write the repairs.")
        return

    # --- write ---
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = args.run / f"all_cases_before_repair_{stamp}.json"
    shutil.copy2(master_path, backup)
    print(f"\nbacked up master to {backup.name}")

    repaired = sorted(by_key.values(), key=case_key)
    out = {"cases": repaired,
           "metadata": {"last_updated": datetime.now().isoformat(),
                        "total_cases": len(repaired),
                        "repaired": stamp}}
    master_path.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"master rewritten: {len(repaired)} cases")

    fixed_dir = args.run / "cases_repaired"
    fixed_dir.mkdir(parents=True, exist_ok=True)
    for c in repaired:
        (fixed_dir / filename_for(c)).write_text(
            json.dumps(c, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"per-case files written to {fixed_dir} ({len(repaired)} files)")
    print("\nThe original cases/ directory is left untouched. Once you have checked")
    print("cases_repaired/, it can replace it.")


if __name__ == "__main__":
    main()
