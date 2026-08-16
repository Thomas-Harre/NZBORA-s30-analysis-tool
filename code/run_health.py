#!/usr/bin/env python3
"""Health check on an extraction run, safe to use while the run is still going.

Reads `all_cases.json`, which the processor updates incrementally, so it can be
run mid-flight. Read-only; it will not disturb the run.

The point is to catch a systematic problem early rather than at case 509 - and
before the same money is spent again on a second model. Specifically it looks for
the failure modes schema 2.0 exists to prevent:

  - a factor marked engaged with no supporting quote
  - a factor marked NOT engaged that nonetheless carries a direction, meaning the
    model inferred a conclusion the judgment does not state
  - truncated responses (stop_reason = max_tokens)
  - engagement rates so low or so high that the model is plainly not reading the
    judgment, e.g. every factor false on every case

Usage
-----
    python run_health.py --run data/v2_sonnet45/all_cases.json
"""
from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run", required=True, type=Path)
    args = ap.parse_args()

    data = json.loads(args.run.read_text(encoding="utf-8"))
    cases = data["cases"] if isinstance(data, dict) and "cases" in data else data
    n = len(cases)
    print(f"Cases so far: {n}\n")
    if not n:
        return

    stops, models, schemas = Counter(), Counter(), Counter()
    conf, comp = [], []
    engaged = defaultdict(int)
    no_quote, ghost_direction, quote_lens = Counter(), Counter(), []
    dispositions, improper = Counter(), Counter()
    warn_types = Counter()
    zero_engaged = 0

    for c in cases:
        m = c.get("analysis_metadata") or {}
        stops[m.get("stop_reason")] += 1
        models[m.get("model_used")] += 1
        schemas[str(c.get("schema_version") or m.get("schema_version"))] += 1
        if isinstance(m.get("model_reported_confidence"), (int, float)):
            conf.append(m["model_reported_confidence"])
        if isinstance(m.get("completeness_score"), (int, float)):
            comp.append(m["completeness_score"])
        for w in (c.get("validation_metadata") or {}).get("warnings") or []:
            warn_types[w.split(":")[0][:60]] += 1

        factors = c.get("s30_3_factors") or {}
        blocks = [(k, v) for k, v in factors.items() if isinstance(v, dict)]
        b2 = (c.get("s30_2b_balance") or {}).get("effective_credible_justice")
        if isinstance(b2, dict):
            blocks.append(("s30_2b.effective_credible_justice", b2))
        n_eng = 0
        for k, v in blocks:
            q = str(v.get("quote") or "").strip()
            if v.get("engaged"):
                engaged[k] += 1
                n_eng += 1
                quote_lens.append(len(q))
                if len(q) < 10:
                    no_quote[k] += 1
            elif v.get("direction"):
                ghost_direction[k] += 1
        if n_eng == 0:
            zero_engaged += 1

        dispositions[(c.get("outcome") or {}).get("case_level_disposition")] += 1
        improper[(c.get("s30_2a_impropriety_finding") or {}).get("improperly_obtained")] += 1

    def pct(x): return f"{100.0*x/n:.1f}%"

    print("RUN")
    print("  model     :", dict(models))
    print("  schema    :", dict(schemas))
    print("  stop_reason:", dict(stops),
          "   <-- any max_tokens means truncation" if stops.get("max_tokens") else "")
    if conf:
        print(f"  model confidence: mean {sum(conf)/len(conf):.3f}  min {min(conf):.2f}  "
              f"exactly 1.0 on {conf.count(1.0)} cases ({pct(conf.count(1.0))})")
    if comp:
        print(f"  completeness    : mean {sum(comp)/len(comp):.3f}")

    print("\nINTEGRITY  (these are the failures schema 2.0 exists to catch)")
    tot_ghost = sum(ghost_direction.values())
    tot_noq = sum(no_quote.values())
    print(f"  not engaged but a direction recorded : {tot_ghost}"
          + ("   <-- INVESTIGATE" if tot_ghost else "   (clean)"))
    for k, v in ghost_direction.most_common(5):
        print(f"        {v:>4}  {k}")
    print(f"  engaged but no usable quote          : {tot_noq}"
          + ("   <-- INVESTIGATE" if tot_noq else "   (clean)"))
    for k, v in no_quote.most_common(5):
        print(f"        {v:>4}  {k}")
    if quote_lens:
        quote_lens.sort()
        print(f"  quote length: median {quote_lens[len(quote_lens)//2]}ch  "
              f"min {quote_lens[0]}  max {quote_lens[-1]}")
    print(f"  cases with ZERO factors engaged      : {zero_engaged} ({pct(zero_engaged)})")
    print("        (legitimate where the court never reached the s30(2)(b) balance,")
    print("         but a high rate would suggest under-detection)")

    print("\nENGAGEMENT RATE BY FACTOR")
    for k in sorted(engaged, key=lambda x: -engaged[x]):
        print(f"  {engaged[k]:>4}  {pct(engaged[k]):>6}  {k}")
    for k in [x for x in
              ["a_right_importance", "b_nature_of_impropriety", "c_nature_quality_of_evidence",
               "d_seriousness_of_offence", "e_other_investigatory_techniques",
               "f_alternative_remedies", "g_avoid_physical_danger", "h_urgency"]
              if x not in engaged]:
        print(f"     0    0.0%  {k}   <-- never engaged in any case so far")

    print("\nOUTCOMES SO FAR  (indicative only until the run finishes)")
    for k, v in dispositions.most_common():
        print(f"  {str(k):16} {v:>4}  {pct(v)}")
    print("  improperly obtained:", dict(improper))

    if warn_types:
        print("\nTOP VALIDATION WARNINGS")
        for w, v in warn_types.most_common(6):
            print(f"  {v:>4}  {w}")


if __name__ == "__main__":
    main()
