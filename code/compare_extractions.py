#!/usr/bin/env python3
"""Compare two or more extraction runs and report inter-extraction agreement.

Purpose
-------
Independent extractions of the same 509 judgments can be treated as independent
coders, which yields the reliability statistic the original study lacked:

  Grimmer & Stewart (2013) 21 Political Analysis 267 at 275 - validation means
    comparison against coding on a representative sample.
  Weinshall & Epstein (2020) 17 JELS 416 at 429 - blinded double-coding of a
    random sample, agreement reported, disagreements cured by refining the
    protocol.
  Ziems et al (2024) 50 Computational Linguistics - errors cluster in confident
    predictions, so a confidence-triggered review cannot substitute for this.

Decomposing schema effects from model effects
---------------------------------------------
With three runs the two variables can be separated, which a single re-run cannot
do:

    v1 schema / sonnet-4    (the September 2025 run)
    v2 schema / sonnet-4
    v2 schema / opus-5

  v2-sonnet  vs  v1-sonnet   -> SCHEMA effect  (model held constant)
  v2-opus    vs  v2-sonnet   -> MODEL effect   (schema held constant)

That is a stronger design than a bare before-and-after, and it answers the
obvious reviewer question - whether the numbers moved because the coding was
corrected or merely because the model changed - with evidence rather than
assertion.

Usage
-----
    python compare_extractions.py \\
        --run "v1-sonnet4=data-backup/cleaned_dataset.json" \\
        --run "v2-sonnet4=data/v2_sonnet4/all_cases.json" \\
        --run "v2-opus5=data/v2_opus5/all_cases.json" \\
        --out data/exports/agreement_report.md

Two runs may also be given with the older --v1 / --v2 flags.
"""
from __future__ import annotations

import argparse
import itertools
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


# --------------------------------------------------------------------------
# Loading and matching
# --------------------------------------------------------------------------

def load_cases(path: Path) -> List[Dict[str, Any]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, dict):
        for key in ("cases", "data", "records"):
            if isinstance(data.get(key), list):
                return data[key]
        raise ValueError(f"{path}: dict with no recognisable case list")
    if isinstance(data, list):
        return data
    raise ValueError(f"{path}: unexpected top-level type {type(data)}")


def match_key(case: Dict[str, Any]) -> str:
    """Stable identity across runs.

    Preference order:

      1. The source PDF filename, where recorded. This is assigned by the
         pipeline, is identical in every run over the same corpus, and is immune
         to the models disagreeing about what a case is called or cited as.
      2. Neutral citation.
      3. Case name plus year.

    Runs made before source_file was recorded fall through to 2 and 3, which is
    where the trouble lies: models legitimately differ on which citation a case
    "has". Police v McDonald came back as "HC Nelson CRI-2009-442-11" (2009) from
    two models and "[2010] NZAR 59" (2010) from a third - file number versus law
    report series, delivered one year and reported the next. Neither key matches
    the other and the case silently drops out of the comparison.

    Note also that 88 of the 509 rows carry a synthetic "[1840] NZxx nnn"
    placeholder rather than a real citation. Those are unique within the dataset
    so they still work as keys.
    """
    keys = candidate_keys(case)
    return keys[0] if keys else "?"


def candidate_keys(case: Dict[str, Any]) -> List[str]:
    """All identities a case may be known by, best first.

    A single key is not enough, because runs made at different times record
    different things. Runs from before source_file was added key on citation;
    later runs key on the filename. If each case offers only its best key the two
    can never meet, and every case falls out of the comparison - which is exactly
    what happened when the determinism floor run was first compared against the
    main Sonnet run, matching 39 of 50 by a name fallback and 0 by anything else.

    Emitting every identity a case has, and matching on any shared one, makes the
    comparison robust to runs recording different subsets of them.
    """
    out: List[str] = []
    src = str((case.get("analysis_metadata") or {}).get("source_file") or "").strip()
    if src:
        out.append("SRC:" + re.sub(r"\.pdf$", "", src, flags=re.I).upper())

    ident = case.get("case_identification") or {}
    cit = str(ident.get("citation") or "").strip()
    m = re.search(r"\[(\d{4})\]\s*(NZ(?:DC|HC|CA|SC))\s*(\d+)", cit)
    if m:
        out.append(f"CIT:{m.group(1)}-{m.group(2)}-{int(m.group(3))}".upper())

    name = re.sub(r"\s+", " ", re.sub(r"[^a-z ]", "", str(ident.get("case_name") or "").lower())).strip()
    if name:
        out.append(f"NY:{name}|{ident.get('year') or ''}")
    return out


def reconcile(loaded: Dict[str, Dict[str, Dict]]) -> int:
    """Rescue cases that failed to match only because their keys disagree.

    Where a case name is unique within every run but its key differs between
    them, the runs are describing the same judgment under different identifiers.
    Re-key those on the name so they join the comparison instead of vanishing.
    Names that are ambiguous in any run are left alone.
    """
    labels = list(loaded)
    common = set.intersection(*(set(v) for v in loaded.values()))
    rescued = 0

    def name_of(c):
        n = re.sub(r"[^a-z ]", "", str((c.get("case_identification") or {}).get("case_name") or "").lower())
        return re.sub(r"\s+", " ", n).strip()

    unmatched = {lb: {k: v for k, v in loaded[lb].items() if k not in common} for lb in labels}
    by_name = {lb: defaultdict(list) for lb in labels}
    for lb in labels:
        for k, c in unmatched[lb].items():
            by_name[lb][name_of(c)].append(k)

    for nm in set(by_name[labels[0]]):
        if not all(len(by_name[lb].get(nm, [])) == 1 for lb in labels):
            continue
        new_key = "NAME:" + nm
        for lb in labels:
            old = by_name[lb][nm][0]
            loaded[lb][new_key] = loaded[lb].pop(old)
        rescued += 1
    return rescued


def schema_of(case: Dict[str, Any]) -> str:
    v = str(case.get("schema_version")
            or (case.get("analysis_metadata") or {}).get("schema_version") or "1.0")
    return "2" if v.startswith("2") else "1"


# --------------------------------------------------------------------------
# Unified accessors - each detects the schema and returns a comparable label
# --------------------------------------------------------------------------

DIRECTION_FROM_V1 = {
    "tick": "favours_admission",
    "cross": "favours_exclusion",
    "na": "not_engaged",
}

# label -> (v1 group, v1 field, v2 path)
FACTOR_SPECS: List[Tuple[str, Optional[str], Optional[str], List[str]]] = [
    ("s30(3)(a) importance of right", "s30_3a_rights_intrusion", "right_important",
     ["s30_3_factors", "a_right_importance"]),
    ("s30(3)(d) seriousness of offence", "s30_3c_h_factors", "seriousness_favors_admissibility",
     ["s30_3_factors", "d_seriousness_of_offence"]),
    ("s30(3)(e) other investigatory techniques", "s30_3c_h_factors", "other_investigatory_techniques",
     ["s30_3_factors", "e_other_investigatory_techniques"]),
    ("s30(3)(f) alternative remedies", "s30_3c_h_factors", "alternative_remedies",
     ["s30_3_factors", "f_alternative_remedies"]),
    ("s30(3)(g) avoid physical danger", "s30_3c_h_factors", "breach_avoid_danger",
     ["s30_3_factors", "g_avoid_physical_danger"]),
    ("s30(3)(h) urgency", "s30_3c_h_factors", "urgent",
     ["s30_3_factors", "h_urgency"]),
    ("s30(2)(b) effective and credible justice", "s30_3c_h_factors", "effective_credible_justice",
     ["s30_2b_balance", "effective_credible_justice"]),
    # No v1 counterpart: s30(3)(c) was absent from the original schema entirely.
    ("s30(3)(c) nature and quality of evidence", None, None,
     ["s30_3_factors", "c_nature_quality_of_evidence"]),
]


def _dig(case: Dict[str, Any], path: List[str]) -> Any:
    node: Any = case
    for p in path:
        node = node.get(p) if isinstance(node, dict) else None
    return node


def get_factor(case: Dict[str, Any], spec) -> Optional[str]:
    _, v1_group, v1_field, v2_path = spec
    if schema_of(case) == "2":
        node = _dig(case, v2_path)
        if not isinstance(node, dict):
            return None
        if not node.get("engaged"):
            return "not_engaged"
        d = node.get("direction")
        return d if d in ("favours_admission", "favours_exclusion", "neutral") else None
    if not v1_group:
        return None                      # field did not exist in schema 1.0
    raw = (case.get(v1_group) or {}).get(v1_field)
    return DIRECTION_FROM_V1.get(str(raw).strip().lower()) if raw is not None else None


def get_disposition(case: Dict[str, Any]) -> Optional[str]:
    out = case.get("outcome") or {}
    d = out.get("case_level_disposition")
    if d in ("all_admitted", "all_excluded", "mixed"):
        return d
    if "admissible" in out and isinstance(out.get("admissible"), bool):
        return "all_admitted" if out["admissible"] else "all_excluded"
    rulings = [r for r in (out.get("admissibility_rulings") or [])
               if isinstance(r, dict) and isinstance(r.get("admissible"), bool)]
    if not rulings:
        return None
    vals = {r["admissible"] for r in rulings}
    return "all_admitted" if vals == {True} else ("all_excluded" if vals == {False} else "mixed")


def get_breach_character(case: Dict[str, Any]) -> Optional[str]:
    if schema_of(case) == "2":
        node = _dig(case, ["s30_3_factors", "b_nature_of_impropriety"]) or {}
        if not node.get("engaged"):
            return "not_characterised"
        c = node.get("characterisation")
        return "inadvertent" if c in ("negligent", "technical") else (c or None)
    g = case.get("s30_3b_nature_breach") or {}
    for key, label in (("bad_faith", "bad_faith"), ("deliberate", "deliberate"),
                       ("reckless", "reckless"), ("inadvertent_mistake", "inadvertent")):
        if str(g.get(key, "")).strip().lower() == "tick":
            return label
    if any(str(g.get(k, "")).strip().lower() == "cross"
           for k in ("deliberate", "reckless", "bad_faith", "inadvertent_mistake")):
        return "not_characterised"
    return None


def build_fields():
    fields = [("case disposition", get_disposition),
              ("s30(3)(b) nature of impropriety", get_breach_character)]
    for spec in FACTOR_SPECS:
        fields.append((spec[0], (lambda s: (lambda c: get_factor(c, s)))(spec)))
    return fields


# --------------------------------------------------------------------------
# Statistics
# --------------------------------------------------------------------------

def cohens_kappa(pairs: List[Tuple[str, str]]) -> Optional[float]:
    n = len(pairs)
    if n == 0:
        return None
    labels = sorted({a for a, _ in pairs} | {b for _, b in pairs})
    if len(labels) < 2:
        return None
    observed = sum(1 for a, b in pairs if a == b) / n
    ca, cb = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    expected = sum((ca[l] / n) * (cb[l] / n) for l in labels)
    if expected >= 1.0:
        return None
    return (observed - expected) / (1 - expected)


def interpret(k: Optional[float]) -> str:
    if k is None:
        return "n/a"
    for lim, word in ((0.0, "worse than chance"), (0.20, "slight"), (0.40, "fair"),
                      (0.60, "moderate"), (0.80, "substantial")):
        if k < lim:
            return word
    return "almost perfect"


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------

def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run", action="append", default=[], metavar="LABEL=PATH",
                    help="a run to compare; repeat for more than two")
    ap.add_argument("--v1", type=Path, help="(legacy) schema 1.0 dataset")
    ap.add_argument("--v2", type=Path, help="(legacy) schema 2.0 dataset")
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args()

    runs: List[Tuple[str, Path]] = []
    for spec in args.run:
        if "=" not in spec:
            raise SystemExit(f"--run expects LABEL=PATH, got {spec!r}")
        label, path = spec.split("=", 1)
        runs.append((label.strip(), Path(path.strip())))
    if args.v1:
        runs.insert(0, ("v1", args.v1))
    if args.v2:
        runs.append(("v2", args.v2))
    if len(runs) < 2:
        raise SystemExit("need at least two runs to compare")

    # Index every case under all of its candidate identities, then align runs on
    # any shared identity. The canonical key for a case is the first identity of
    # the first run it appears in, so the same judgment lands under one label
    # however each run chose to describe it.
    raw: Dict[str, List[Dict]] = {}
    for label, path in runs:
        cases = load_cases(path)
        raw[label] = cases
        schemas = Counter(schema_of(c) for c in cases)
        print(f"{label}: {len(cases)} cases from {path} (schema mix: {dict(schemas)})")

    canonical: Dict[str, str] = {}          # any identity -> canonical key
    loaded: Dict[str, Dict[str, Dict]] = {label: {} for label, _ in runs}
    merged_warn = Counter()
    for label, _ in runs:
        for c in raw[label]:
            ids = candidate_keys(c)
            if not ids:
                continue
            hit = next((canonical[i] for i in ids if i in canonical), None)
            key = hit or ids[0]

            # The name+year identity is NOT unique: sixteen pairs of the 509 share
            # both, most of them the same dispute at different court levels. If a
            # key is already taken within this run, these are different cases that
            # merely look alike, so give this one a distinct key rather than
            # overwriting - otherwise the run silently shrinks from 509 to 493.
            if key in loaded[label]:
                merged_warn[label] += 1
                strong = next((i for i in ids if i.startswith(("SRC:", "CIT:"))), None)
                key = strong if strong and strong not in loaded[label] else f"{key}#{len(loaded[label])}"

            for i in ids:
                canonical.setdefault(i, key)
            loaded[label][key] = c

    for label, n in merged_warn.items():
        print(f"  note: {label} had {n} case(s) sharing a weak identity; kept separate")

    rescued = reconcile(loaded)
    if rescued:
        print(f"reconciled {rescued} case(s) whose identifiers differed between runs")

    shared = sorted(set.intersection(*(set(v) for v in loaded.values())))
    fields = build_fields()

    L: List[str] = []
    out = L.append
    out("# Inter-extraction agreement\n")
    for label, path in runs:
        n = len(loaded[label])
        sample = next(iter(loaded[label].values()), {})
        out(f"- **{label}** — `{path}` — {n} cases, schema {schema_of(sample)}.x")
    out(f"- **matched across all runs: {len(shared)}**\n")

    if not shared:
        out("No cases matched across every run.")
        report = "\n".join(L)
        print(report)
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(report, encoding="utf-8")
        return

    pairs = list(itertools.combinations([r[0] for r in runs], 2))

    out("## Agreement by field\n")
    out("`not_engaged` means the extraction recorded the factor as not discussed by")
    out("the court — value `na` in schema 1.0, `engaged: false` in 2.0.\n")
    header = "| field | " + " | ".join(f"{a} vs {b}" for a, b in pairs) + " |"
    out(header)
    out("|---" * (len(pairs) + 1) + "|")

    disagreements: Dict[Tuple[str, str, str], Counter] = defaultdict(Counter)
    for label, fn in fields:
        cells = []
        for a, b in pairs:
            data = []
            for k in shared:
                va, vb = fn(loaded[a][k]), fn(loaded[b][k])
                if va is None or vb is None:
                    continue
                data.append((va, vb))
                if va != vb:
                    disagreements[(label, a, b)][(va, vb)] += 1
            if not data:
                cells.append("—")
                continue
            kap = cohens_kappa(data)
            agree = 100.0 * sum(1 for x, y in data if x == y) / len(data)
            cells.append(f"{agree:.0f}% / κ={kap:.2f}" if kap is not None else f"{agree:.0f}% / κ n/a")
        out(f"| {label} | " + " | ".join(cells) + " |")

    out("\n## Principal disagreements\n")
    for (label, a, b), conf in sorted(disagreements.items(), key=lambda kv: -sum(kv[1].values()))[:10]:
        top = conf.most_common(4)
        out(f"**{label}** — {a} vs {b}")
        for (va, vb), n in top:
            out(f"    {n:>4}  {a}={va}  ->  {b}={vb}")
        out("")

    out("## Reading this\n")
    out("These figures measure **reproducibility**, not correctness. Two runs can")
    out("agree and both be wrong; Ziems et al (2024) find LLM errors cluster in")
    out("confident predictions and that models show high internal agreement even")
    out("when inaccurate. A high kappa supports a claim that the extraction is")
    out("stable, not that it is right. Accuracy requires the random-sample human")
    out("audit, reported separately.\n")
    out("Where three runs are supplied as v1/model-A, v2/model-A and v2/model-B,")
    out("the v2-A vs v1-A column isolates the **schema** effect and the v2-B vs")
    out("v2-A column isolates the **model** effect. Read them together: a large")
    out("schema effect beside a small model effect means the corrected coding")
    out("definitions, not the model upgrade, are what moved the findings.\n")
    out("s30(3)(c) has no schema 1.0 counterpart — it was absent from the original")
    out("extraction entirely — so any column involving a v1 run shows no data for it.")

    report = "\n".join(L)
    print("\n" + report)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(report, encoding="utf-8")
        print(f"\nWritten to {args.out}")


if __name__ == "__main__":
    main()
