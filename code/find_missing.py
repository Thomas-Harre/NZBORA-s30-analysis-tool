#!/usr/bin/env python3
"""List corpus judgments that a run failed to produce, and stage them for retry.

A long extraction will drop the occasional case - a malformed JSON response, a
transient API error, a PDF that will not parse. The processor logs each failure
and moves on, which is the right behaviour, but it means the finished dataset is
quietly short and nothing says by how much.

This compares the corpus against a run's output and reports the gap. With
--stage it also copies the missing PDFs into a folder so they can be re-run in
one pass, writing into the same run tag as the original.

Usage
-----
    python find_missing.py --run data/v2_sonnet45/all_cases.json \\
                           --corpus data/corpus_final

    python find_missing.py --run data/v2_sonnet45/all_cases.json \\
                           --corpus data/corpus_final --stage data/retry

then:

    python main.py process --pdf-dir data/retry --model claude-sonnet-4-5-20250929 \\
        --schema 2.0 --run-tag v2_sonnet45
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
from pathlib import Path
from collections import defaultdict
from typing import Dict, List, Set


def norm_name(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", str(s or "").lower())


def citation_stem(case: Dict) -> str:
    cit = str((case.get("case_identification") or {}).get("citation") or "")
    m = re.search(r"\[(\d{4})\]\s*(NZ(?:DC|HC|CA|SC))\s*(\d+)", cit)
    return f"{m.group(1)}{m.group(2).upper()}{int(m.group(3))}" if m else ""


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run", required=True, type=Path)
    ap.add_argument("--corpus", required=True, type=Path)
    ap.add_argument("--stage", type=Path, default=None,
                    help="copy the missing PDFs into this folder for a retry pass")
    args = ap.parse_args()

    # --run may be all_cases.json OR the per-case `cases/` directory. After a
    # crash the master file can be truncated mid-write, whereas the individual
    # case files are written one at a time and are almost always intact. If the
    # master will not parse, fall back to the directory beside it automatically.
    cases = []
    if args.run.is_dir():
        for f in sorted(args.run.glob("*.json")):
            try:
                cases.append(json.loads(f.read_text(encoding="utf-8")))
            except Exception as e:
                print(f"  ! skipping unreadable {f.name}: {e}")
        print(f"Loaded {len(cases)} case files from {args.run}")
    else:
        try:
            data = json.loads(args.run.read_text(encoding="utf-8"))
            cases = data["cases"] if isinstance(data, dict) and "cases" in data else data
        except Exception as e:
            fallback = args.run.parent / "cases"
            print(f"! {args.run.name} could not be parsed ({e})")
            if fallback.is_dir():
                print(f"! falling back to per-case files in {fallback}")
                for f in sorted(fallback.glob("*.json")):
                    try:
                        cases.append(json.loads(f.read_text(encoding="utf-8")))
                    except Exception:
                        print(f"  ! skipping unreadable {f.name}")
                print(f"  recovered {len(cases)} cases")
            else:
                raise

    # One-to-one matching. A set membership test is wrong here: 34 case names
    # recur across the corpus (four cases are called "R v R"), so if one "R v
    # Ulyatt" was extracted and the other was not, a set test marks both as done
    # and the gap is invisible. Each extracted case may therefore be claimed by
    # exactly one PDF.
    by_stem: Dict[str, List[int]] = defaultdict(list)
    by_name: Dict[str, List[int]] = defaultdict(list)
    for i, c in enumerate(cases):
        st = citation_stem(c)
        if st:
            by_stem[st.upper()].append(i)
        by_name[norm_name((c.get("case_identification") or {}).get("case_name"))].append(i)

    claimed: Set[int] = set()
    pdfs = sorted(args.corpus.glob("*.pdf"))
    missing = []
    for p in pdfs:
        stem, _, tail = p.stem.partition("__")
        idx = next((i for i in by_stem.get(stem.upper(), []) if i not in claimed), None)
        if idx is None:
            key = norm_name(tail.replace("_", " "))
            idx = next((i for i in by_name.get(key, []) if i not in claimed), None)
        if idx is None:
            missing.append(p)
        else:
            claimed.add(idx)

    unclaimed = [i for i in range(len(cases)) if i not in claimed]

    print(f"Corpus:      {len(pdfs)} judgments")
    print(f"Extracted:   {len(cases)} cases")
    print(f"Matched:     {len(claimed)}")
    print(f"Missing:     {len(missing)}")
    if pdfs:
        print(f"Coverage:    {100.0 * len(claimed) / len(pdfs):.1f}%")
    print()
    for p in missing:
        print(f"  {p.name}")

    if unclaimed:
        # Extracted cases that no PDF claimed: usually a duplicate left over from
        # a retry pass, or a case whose extracted name/citation does not match the
        # corpus filename. Either way it needs looking at before the analysis.
        print(f"\nExtracted cases not matched to any PDF: {len(unclaimed)}")
        for i in unclaimed[:20]:
            ci = cases[i].get("case_identification") or {}
            print(f"  {str(ci.get('citation')):24} {ci.get('case_name')}")

    if args.stage and missing:
        args.stage.mkdir(parents=True, exist_ok=True)
        n = 0
        for p in missing:
            d = args.stage / p.name
            if not d.exists():
                shutil.copy2(p, d)
                n += 1
        print(f"\nStaged {n} PDFs into {args.stage}")
        print("Re-run them into the SAME run tag so they join the main dataset:")
        print(f'  python main.py process --pdf-dir "{args.stage}" '
              f'--model <same model> --schema 2.0 --run-tag <same tag>')

    if missing:
        print("\nNote: any case that still fails after a retry must be reported as a")
        print("known gap. A dataset described as 509 judgments needs to say so if it")
        print("is in fact 507.")


if __name__ == "__main__":
    main()
