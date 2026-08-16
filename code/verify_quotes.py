#!/usr/bin/env python3
"""Verify that every quote in an extraction run appears verbatim in its source PDF.

Why this matters
----------------
Inter-run agreement measures reproducibility, not correctness: two runs can agree
and both be wrong. Quote verification is different. It is a genuine accuracy
check, it is fully automatable, and it can be run over the entire corpus rather
than a 50-case sample.

Under schema 2.0 every `direction` assigned to a s30(3) factor must rest on a
supporting quote. So the proportion of quotes that actually appear in the source
judgment is a direct measure of whether the extraction is grounded in the text or
inventing support for conclusions. That is the hallucination question, answered
on the specific thing the paper's findings depend on.

Reportable as: "N quotes were extracted across 509 judgments; X% were located
verbatim in the source document; the remainder are listed in full at [appendix]."

Normalisation
-------------
Judgments use curly quotation marks, en- and em-dashes, ligatures and hard line
breaks; PDF text extraction mangles whitespace. A naive string comparison
produces false positives for fabrication. Matching therefore happens on text
reduced to lowercase alphanumerics and single spaces. A quote that fails even
that is genuinely not in the document.

Usage
-----
    python verify_quotes.py --run data/v2_sonnet45/all_cases.json \\
                            --corpus data/corpus_final \\
                            --out data/exports/quote_verification.md
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

_PUNCT = str.maketrans({
    "‘": "'", "’": "'", "“": '"', "”": '"',
    "–": "-", "—": "-", "…": "...", " ": " ",
})


ELLIPSIS = re.compile(r"\s*(?:\.\s*\.\s*\.+|…)\s*")


def normalise(s: str) -> str:
    s = (s or "").translate(_PUNCT)
    s = re.sub(r"\s+", " ", s.lower())
    return re.sub(r"[^a-z0-9 ]", "", s).strip()


def normalise_source(s: str) -> str:
    """Normalise judgment text, removing markers that interrupt quoted passages.

    Court PDFs interleave footnote and paragraph numbers into the body text, so
    a faithfully quoted sentence often cannot be found as a contiguous string:
    "…requires the ultimate sanction of the evidence being ruled inadmissible"
    appears in the extracted text as "…ruled inadmissible 38 nor can the
    evidence…", the 38 being a footnote marker. Stripping bare numeric tokens
    before matching removes that artefact without affecting real content, since
    figures that matter to a quotation are almost always adjacent to words
    (dates, sums, section numbers) rather than standing alone.
    """
    s = normalise(s)
    return re.sub(r"\s+", " ", re.sub(r"\b\d{1,4}\b", " ", s)).strip()


def quote_found(quote: str, source_norm: str) -> bool:
    """Is this quote present in the source, allowing for elision?

    A quote containing an ellipsis is a correct quotation of two or more
    separated passages. Treating it as one contiguous string guarantees a false
    negative. Each segment must appear, and the segments must appear in order.
    """
    segments = [normalise_source(seg) for seg in ELLIPSIS.split(quote or "")]
    segments = [seg for seg in segments if len(seg) >= 12]
    if not segments:
        seg = normalise_source(quote)
        return bool(seg) and seg in source_norm

    pos = 0
    for seg in segments:
        i = source_norm.find(seg, pos)
        if i < 0:
            return False
        pos = i + len(seg)
    return True


def pdf_text(pdf: Path) -> str:
    try:
        out = subprocess.run(["pdftotext", "-layout", str(pdf), "-"],
                             capture_output=True, timeout=120)
        return out.stdout.decode("utf-8", errors="ignore")
    except Exception as e:
        print(f"  ! could not read {pdf.name}: {e}", file=sys.stderr)
        return ""


def build_text_cache(pdfs: List[Path], cache_path: Path) -> Dict[str, str]:
    """Normalised text for every corpus PDF, cached and written incrementally.

    Extracting 500+ judgments takes longer than some execution environments
    allow in one go, so the cache is saved every 25 files and reloaded on the
    next attempt. An interrupted run resumes rather than restarting.
    """
    cache: Dict[str, str] = {}
    if cache_path.exists():
        try:
            cache = json.loads(cache_path.read_text(encoding="utf-8"))
            print(f"resuming text cache ({len(cache)} of {len(pdfs)} already read)")
        except Exception:
            cache = {}

    todo = [p for p in pdfs if p.name not in cache]
    for i, p in enumerate(todo, 1):
        cache[p.name] = normalise_source(pdf_text(p))
        if i % 25 == 0:
            cache_path.write_text(json.dumps(cache), encoding="utf-8")
            print(f"  cached {len(cache)}/{len(pdfs)}")
    cache_path.write_text(json.dumps(cache), encoding="utf-8")
    return cache


def collect_quotes(obj: Any, path: str = "") -> List[Tuple[str, str]]:
    """Every non-empty `quote` field anywhere in the record, with its path."""
    found: List[Tuple[str, str]] = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            p = f"{path}.{k}" if path else k
            if k == "quote" and isinstance(v, str) and v.strip():
                found.append((path or "quote", v))
            else:
                found.extend(collect_quotes(v, p))
    elif isinstance(obj, list):
        for i, x in enumerate(obj):
            found.extend(collect_quotes(x, f"{path}[{i}]"))
    return found


def citation_stem(case: Dict[str, Any]) -> Optional[str]:
    cit = str((case.get("case_identification") or {}).get("citation") or "")
    m = re.search(r"\[(\d{4})\]\s*(NZ(?:DC|HC|CA|SC))\s*(\d+)", cit)
    return f"{m.group(1)}{m.group(2).upper()}{int(m.group(3))}" if m else None


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run", required=True, type=Path, help="all_cases.json for a run")
    ap.add_argument("--corpus", required=True, type=Path, help="folder of source PDFs")
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--limit", type=int, default=0, help="check only the first N cases")
    ap.add_argument("--cache", type=Path, default=Path("/tmp/pdftext_cache.json"))
    args = ap.parse_args()

    data = json.loads(args.run.read_text(encoding="utf-8"))
    cases = data["cases"] if isinstance(data, dict) and "cases" in data else data
    if args.limit:
        cases = cases[: args.limit]

    pdfs = list(args.corpus.glob("*.pdf"))
    by_stem: Dict[str, Path] = {}
    for p in pdfs:
        stem = p.name.split("__")[0]
        by_stem[stem.upper()] = p
    # p.stem, not p.name: using the full filename leaves ".pdf" glued to every
    # key ("rvrampdf"), so the name fallback silently matched nothing and all
    # 108 pre-neutral-citation cases were reported as having no source PDF.
    by_name = {re.sub(r"[^a-z0-9]", "", p.stem.split("__")[-1].lower()): p for p in pdfs}

    text_cache = build_text_cache(sorted(pdfs), args.cache)

    total = verbatim = 0
    unmatched_pdf = 0
    by_field: Dict[str, List[int]] = defaultdict(lambda: [0, 0])   # [checked, verbatim]
    failures: List[Tuple[str, str, str]] = []
    per_case: Dict[str, List[int]] = defaultdict(lambda: [0, 0])   # [failed, total]

    for i, case in enumerate(cases, 1):
        if i % 25 == 0:
            print(f"  {i}/{len(cases)}")
        name = (case.get("case_identification") or {}).get("case_name", "?")
        stem = citation_stem(case)
        pdf = by_stem.get(stem.upper()) if stem else None
        if pdf is None:
            key = re.sub(r"[^a-z0-9]", "", str(name).lower())
            pdf = by_name.get(key)
        quotes = collect_quotes(case)
        if pdf is None:
            unmatched_pdf += 1
            continue
        text = text_cache.get(pdf.name) or normalise_source(pdf_text(pdf))
        for field, q in quotes:
            total += 1
            per_case[name][1] += 1
            key = re.sub(r"\[\d+\]", "[]", field)
            by_field[key][0] += 1
            if quote_found(q, text):
                verbatim += 1
                by_field[key][1] += 1
            else:
                failures.append((name, field, q))
                per_case[name][0] += 1

    pct = (100.0 * verbatim / total) if total else 0.0
    L: List[str] = []
    o = L.append
    o("# Quote verification\n")
    o(f"- Run: `{args.run}`")
    o(f"- Corpus: `{args.corpus}`")
    o(f"- Cases checked: **{len(cases)}**" + (f" (source PDF not found for {unmatched_pdf})"
                                              if unmatched_pdf else ""))
    o(f"- Quotes checked: **{total}**")
    o(f"- Located verbatim in the source judgment: **{verbatim} ({pct:.1f}%)**")
    o(f"- Not located: **{total - verbatim}**\n")

    o("## By field\n")
    o("| field | checked | verbatim | % |")
    o("|---|---:|---:|---:|")
    for f, (c, v) in sorted(by_field.items(), key=lambda kv: -kv[1][0]):
        o(f"| `{f}` | {c} | {v} | {100.0*v/c:.1f}% |" if c else f"| `{f}` | 0 | 0 | — |")
    o("")

    # A case whose quotes ALL fail is almost never a case of wholesale
    # fabrication - it is a case paired with the wrong source document. This
    # check found the two R v Williams judgments swapped in the corpus, the
    # High Court decision sitting under the Court of Appeal's filename and vice
    # versa. Williams is the most-cited authority in the dataset, so the error
    # mattered, and nothing else in the pipeline would have surfaced it.
    allfail = [(n, t) for n, t in per_case.items() if t[0] == t[1] and t[1] >= 3]
    if allfail:
        o("## Cases where EVERY quote failed — check the source pairing\n")
        o("Total failure across a case indicates a mis-paired source document rather")
        o("than fabrication. Verify that the file matched to each of these is the")
        o("judgment it claims to be.\n")
        for n, (f, t) in sorted(allfail, key=lambda kv: -kv[1][1]):
            o(f"- **{n}** — {f} of {t} quotes not located")
        o("")

    if failures:
        o("## Quotes not located in the source\n")
        o("Each is reproduced in full so it can be checked by hand. A quote may fail")
        o("because it was fabricated, because it paraphrases, or because it stitches")
        o("together passages that are separated in the judgment. All three matter.\n")
        for name, field, q in failures[:60]:
            o(f"**{name}** — `{field}`")
            o(f"> {q[:400]}{'…' if len(q) > 400 else ''}")
            o("")
        if len(failures) > 60:
            o(f"…and {len(failures) - 60} more.")

    report = "\n".join(L)
    print("\n" + report[:3000])
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(report, encoding="utf-8")
        print(f"\nWritten to {args.out}")


if __name__ == "__main__":
    main()
