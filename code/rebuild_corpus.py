#!/usr/bin/env python3
"""Rebuild the 509-judgment PDF corpus from the original Westlaw export archives.

Why this exists
---------------
The source PDFs were mislaid. The zip archives hold the full Westlaw exports
(roughly 620 judgments), but the analysed dataset is a manually refined subset of
509 - anomalies having been removed by hand during the original study. The
archives are therefore NOT one-to-one with the dataset, and the refinement
decisions exist only as the contents of the analysis workbook.

This script reconstructs the corpus by treating the workbook as the manifest of
record and matching archive PDFs to it on neutral citation, which is unique and
appears in 508 of the 509 rows. Case names are not reliable on their own: 34
names recur across 72 rows (four cases are called "R v R").

The audit trail it writes is itself part of the methodology. Weinshall & Epstein
(2020) 17 JELS 416 at 428 require every observation to trace back to the document
that generated it; a corpus reassembled by opaque filename guessing would not
satisfy that, and the unmatched lists below are what makes the reconstruction
checkable by someone else.

Usage
-----
    python rebuild_corpus.py \\
        --manifest "path/to/nzbora_cases_analysis_20250904_113856.xlsx" \\
        --zips     "path/to/folder/of/zips" \\
        --out      "data/corpus_509" \\
        --report   "data/exports/corpus_rebuild_report.md"

Requires `pdftotext` (poppler-utils) on PATH.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Tuple

CITATION_RE = re.compile(r"\[(\d{4})\]\s*(NZDC|NZHC|NZCA|NZSC)\s*(\d+)", re.I)
CRN_RE = re.compile(r"\bCRN\s*([0-9]{6,})", re.I)

# The original study replaced non-neutral citations with sequential placeholders
# using 1840 as a sentinel year ("[1840] NZDC 001" upward). 88 of the 509 rows
# carry one. They match nothing in the archives, because the PDFs contain the
# real citations, so they must fall through to name+year matching.
SYNTHETIC_YEAR = "1840"


def is_synthetic(citation: str) -> bool:
    return f"[{SYNTHETIC_YEAR}]" in str(citation or "")


# --------------------------------------------------------------------------
# Keys
# --------------------------------------------------------------------------

def citation_key(text: str) -> Optional[str]:
    m = CITATION_RE.search(text or "")
    if m:
        return f"[{m.group(1)}] {m.group(2).upper()} {int(m.group(3))}"
    m = CRN_RE.search(text or "")
    if m:
        return f"CRN{m.group(1)}"
    return None


def name_key(name: str, year=None) -> str:
    n = re.sub(r"[^a-z ]", " ", str(name or "").lower())
    n = re.sub(r"\b(ltd|limited|inc|the)\b", " ", n)
    n = re.sub(r"\s+", " ", n).strip()
    try:
        y = int(float(year))
    except (TypeError, ValueError):
        y = ""
    return f"{n}|{y}"


# --------------------------------------------------------------------------
# Manifest
# --------------------------------------------------------------------------

def load_manifest(path: Path) -> List[Dict[str, str]]:
    try:
        import pandas as pd
    except ImportError:
        sys.exit("pandas is required to read the manifest workbook")

    if path.suffix.lower() in (".xlsx", ".xlsm", ".xls"):
        df = pd.read_excel(path, sheet_name="All Cases")
    else:
        df = pd.read_csv(path)

    cols = {c.lower(): c for c in df.columns}

    def pick(*cands):
        for c in cands:
            if c in cols:
                return cols[c]
        raise KeyError(f"none of {cands} in manifest; found {list(df.columns)[:8]}")

    c_name = pick("case_identification_case_name", "case_name", "case")
    c_cit = pick("case_identification_citation", "citation")
    c_year = pick("case_identification_year", "year")
    c_court = pick("case_identification_court", "court")

    rows = []
    for i, r in df.iterrows():
        cit = str(r[c_cit]).strip()
        synthetic = is_synthetic(cit)
        rows.append({
            "row": i,
            "case_name": str(r[c_name]).strip(),
            "citation": cit,
            "year": r[c_year],
            "court": str(r[c_court]).strip(),
            "synthetic": synthetic,
            # A synthetic placeholder must not be used as a match key.
            "cit_key": "" if synthetic else (citation_key(cit) or ""),
            "name_key": name_key(r[c_name], r[c_year]),
        })
    return rows


# --------------------------------------------------------------------------
# Archives
# --------------------------------------------------------------------------

def extract_zips(zip_dir: Path, work: Path) -> List[Path]:
    work.mkdir(parents=True, exist_ok=True)
    pdfs: List[Path] = []
    archives = sorted(zip_dir.glob("*.zip"))
    if not archives:
        sys.exit(f"no .zip archives found in {zip_dir}")
    for z in archives:
        dest = work / z.stem
        dest.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(z) as zf:
            for member in zf.namelist():
                if member.lower().endswith(".pdf"):
                    zf.extract(member, dest)
        found = list(dest.rglob("*.pdf"))
        print(f"  {z.name}: {len(found)} pdfs")
        pdfs.extend(found)
    return pdfs


def pdf_head_text(pdf: Path, pages: int = 3) -> str:
    try:
        out = subprocess.run(
            ["pdftotext", "-l", str(pages), "-layout", str(pdf), "-"],
            capture_output=True, timeout=60,
        )
        return out.stdout.decode("utf-8", errors="ignore")
    except Exception:
        return ""


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------

def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--manifest", required=True, type=Path)
    ap.add_argument("--zips", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--report", type=Path, default=None)
    ap.add_argument("--work", type=Path, default=None)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    manifest = load_manifest(args.manifest)
    print(f"Manifest: {len(manifest)} cases")

    work = args.work or Path(tempfile.mkdtemp(prefix="corpus_"))
    print(f"Extracting archives to {work}")
    pdfs = extract_zips(args.zips, work)
    print(f"Total PDFs in archives: {len(pdfs)}")

    # Index the archive PDFs. Reading 600+ PDFs takes a while, so the index is
    # cached and written incrementally: an interrupted run resumes rather than
    # starting over.
    index_path = work / "pdf_index.json"
    cache: Dict[str, Dict[str, str]] = {}
    if index_path.exists():
        try:
            cache = json.loads(index_path.read_text(encoding="utf-8"))
            print(f"Resuming from cached index ({len(cache)} PDFs already read)")
        except Exception:
            cache = {}

    print("Reading citations from PDFs...")
    by_cit: Dict[str, List[Path]] = defaultdict(list)
    by_name: Dict[str, List[Path]] = defaultdict(list)
    pdf_meta: Dict[Path, Dict[str, str]] = {}
    # Court implied by the archive the PDF came from, used to reject a citation
    # that belongs to an authority cited in the judgment rather than to the
    # judgment itself. Westlaw exports are foldered by court.
    def expected_court(p: Path) -> Optional[str]:
        s = str(p).upper()
        for tag, court in (("/DC", "NZDC"), ("/HC", "NZHC"), ("/CA", "NZCA"), ("/SC", "NZSC")):
            if tag in s.replace("\\", "/"):
                return court
        return None

    for i, p in enumerate(pdfs, 1):
        if i % 50 == 0:
            print(f"  {i}/{len(pdfs)}")
            index_path.write_text(json.dumps(cache), encoding="utf-8")

        hit = cache.get(str(p))
        if hit:
            pdf_meta[p] = hit
            if hit.get("cit_key"):
                by_cit[hit["cit_key"]].append(p)
            by_name[hit["name_key"]].append(p)
            continue

        text = pdf_head_text(p)
        want = expected_court(p)

        # A judgment states its own neutral citation in the header. Look there
        # first; only widen if nothing is found. Where the source archive tells
        # us the court, require the citation to agree with it, so that the first
        # authority cited in the body is not mistaken for the case itself.
        ck = ""
        for window in (text[:1500], text):
            for m in CITATION_RE.finditer(window or ""):
                cand = f"[{m.group(1)}] {m.group(2).upper()} {int(m.group(3))}"
                if want is None or m.group(2).upper() == want:
                    ck = cand
                    break
            if ck:
                break
        if not ck and want is None:
            # Only guess when the archive gives no court hint. Where a hint
            # exists and nothing matching it was found, the judgment predates
            # neutral citation and simply has none of its own. Falling back to
            # the first citation in the text would silently key the case to an
            # authority it cites - which is how "Police v Ngatai" came to
            # compete for "[2009] NZCA 127". No key is better than a wrong one.
            ck = citation_key(text) or ""
        # Westlaw export filenames look like "01 - R v Mohebbi.pdf"
        stem = re.sub(r"^\s*\d+\s*-\s*", "", p.stem).strip()
        ym = re.search(r"\[(\d{4})\]", text)
        nk = name_key(stem, ym.group(1) if ym else None)
        # Year of the judgment itself, taken from a delivery date ("21 October
        # 2009"), not from a bracketed citation year - which for pre-2005
        # judgments belongs to whatever authority they cite first. Used to
        # separate same-named cases in pass 3.
        dm = re.search(
            r"\b\d{1,2}\s+(?:January|February|March|April|May|June|July|August|"
            r"September|October|November|December)\s+((?:19|20)\d{2})\b", text)
        doc_year = dm.group(1) if dm else ""

        meta = {"cit_key": ck, "name_key": nk, "stem": stem, "doc_year": doc_year}
        pdf_meta[p] = meta
        cache[str(p)] = meta
        if ck:
            by_cit[ck].append(p)
        by_name[nk].append(p)

    index_path.write_text(json.dumps(cache), encoding="utf-8")
    print(f"Index complete ({len(cache)} PDFs).")

    args.out.mkdir(parents=True, exist_ok=True)
    matched: List[Tuple[Dict, Path, str]] = []
    unmatched_manifest: List[Dict] = []
    ambiguous: List[Tuple[Dict, List[Path]]] = []
    used: set = set()

    # Name-only index, for the third pass.
    by_bare_name: Dict[str, List[Path]] = defaultdict(list)
    for p, meta in pdf_meta.items():
        by_bare_name[meta["name_key"].split("|")[0]].append(p)

    def manifest_court(row) -> Optional[str]:
        s = str(row.get("court", "")).lower()
        if "district" in s:
            return "NZDC"
        if "high" in s:
            return "NZHC"
        if "appeal" in s:
            return "NZCA"
        if "supreme" in s:
            return "NZSC"
        return None

    deferred: List[Dict] = []

    # Pass 1: neutral citation. Pass 2: name + year.
    for row in manifest:
        cands = by_cit.get(row["cit_key"], []) if row["cit_key"] else []
        how = "citation"
        if not cands:
            cands = by_name.get(row["name_key"], [])
            how = "name+year"
        free = [c for c in cands if c not in used]
        if not free:
            deferred.append(row)
            continue
        if len(free) > 1:
            # Defer rather than give up. Pass 3 has the court and delivery-date
            # constraints that separate same-named cases, and by then the other
            # rows sharing this name may have claimed their own PDFs.
            deferred.append(row)
            continue
        pick = free[0]
        used.add(pick)
        matched.append((row, pick, how))

    # Pass 3: name only, constrained by court.
    #
    # Judgments predating neutral citation (2007-2014 in this corpus, the same
    # rows the study gave synthetic placeholders) carry no "[YYYY] NZxx n" of
    # their own, so the year scraped from their text belongs to whichever
    # authority they cite first. Matching on name plus that year fails for all
    # of them. Name alone is safe here provided the court agrees and exactly one
    # unused candidate remains; anything else is reported as ambiguous rather
    # than guessed.
    for row in deferred:
        bare = row["name_key"].split("|")[0]
        want = manifest_court(row)
        cands = [p for p in by_bare_name.get(bare, []) if p not in used]
        if want:
            court_ok = [p for p in cands if expected_court(p) in (None, want)]
            if court_ok:
                cands = court_ok
        if len(cands) > 1:
            # Same name, same court: separate on the judgment's delivery year.
            try:
                yr = str(int(float(row["year"])))
            except (TypeError, ValueError):
                yr = ""
            if yr:
                dated = [p for p in cands if pdf_meta[p].get("doc_year") == yr]
                if len(dated) == 1:
                    cands = dated
        if not cands:
            unmatched_manifest.append(row)
        elif len(cands) > 1:
            ambiguous.append((row, cands))
        else:
            used.add(cands[0])
            matched.append((row, cands[0], "name+court"))

    # Copy
    if not args.dry_run:
        for row, src, _ in matched:
            safe = re.sub(r"[^A-Za-z0-9]+", "_", row["case_name"]).strip("_")[:60]
            if row["cit_key"]:
                stem = re.sub(r"[^A-Za-z0-9]+", "", row["cit_key"])
            else:
                # Synthetic or unparsed citation: fall back to year + row index,
                # which is stable and does not propagate the 1840 placeholder
                # into filenames.
                try:
                    yr = int(float(row["year"]))
                except (TypeError, ValueError):
                    yr = 0
                stem = f"{yr}_row{row['row']:04d}"
            dest = args.out / f"{stem}__{safe}.pdf"
            if not dest.exists():
                shutil.copy2(src, dest)

    leftover = [p for p in pdfs if p not in used]

    # Structural check on what was written. An interrupted copy leaves a file
    # that is non-empty and has a unique checksum, so neither of those tests
    # catches it - but the PDF has no trailer or xref table and will not open.
    # One file was lost this way in the original rebuild and was only discovered
    # when the extraction reached it, hours later.
    truncated: List[Path] = []
    if not args.dry_run:
        for f in sorted(args.out.glob("*.pdf")):
            b = f.read_bytes()
            if not b.startswith(b"%PDF") or b"%%EOF" not in b[-2048:]:
                truncated.append(f)
        for f in truncated:
            print(f"  ! TRUNCATED, re-copying: {f.name}")
            match = next((s for r, s, _ in matched
                          if re.sub(r"[^A-Za-z0-9]+", "_", r["case_name"]).strip("_")[:60]
                          in f.name), None)
            if match:
                shutil.copy2(match, f)

    # ---- report -------------------------------------------------------
    by_how = Counter(h for _, _, h in matched)
    L: List[str] = []
    L.append("# Corpus rebuild report\n")
    L.append(f"- Manifest cases: **{len(manifest)}**")
    L.append(f"- PDFs in archives: **{len(pdfs)}**")
    L.append(f"- Matched: **{len(matched)}** "
             f"(by citation {by_how.get('citation', 0)}, "
             f"by name+year {by_how.get('name+year', 0)}, "
             f"by name+court {by_how.get('name+court', 0)})")
    L.append(f"- Manifest cases with no PDF found: **{len(unmatched_manifest)}**")
    L.append(f"- Ambiguous: **{len(ambiguous)}**")
    L.append(f"- Archive PDFs not in the manifest: **{len(leftover)}** "
             f"(expected - these are the cases removed in manual refinement)")
    n_syn = sum(1 for r in manifest if r.get("synthetic"))
    syn_matched = sum(1 for r, _, _ in matched if r.get("synthetic"))
    L.append(f"- Manifest rows carrying a synthetic `[1840]` placeholder citation: "
             f"**{n_syn}** ({100.0 * n_syn / len(manifest):.1f}%), of which "
             f"**{syn_matched}** were matched by name and year")
    L.append(f"- Files found truncated after copying and re-copied: **{len(truncated)}**\n")

    if unmatched_manifest:
        L.append("## Manifest cases with no matching PDF\n")
        L.append("These need locating before the re-run, or the corpus is not the 509.\n")
        for r in unmatched_manifest[:60]:
            L.append(f"- {r['citation']} — {r['case_name']} ({r['court']})")
        if len(unmatched_manifest) > 60:
            L.append(f"- …and {len(unmatched_manifest) - 60} more")
        L.append("")

    if ambiguous:
        L.append("## Ambiguous matches — resolve by hand\n")
        for r, cands in ambiguous[:40]:
            row = r[0] if isinstance(r, tuple) else r
            L.append(f"- {row['citation']} — {row['case_name']}")
            for c in (cands if isinstance(cands, list) else []):
                L.append(f"    - candidate: `{c.name}`")
        L.append("")

    if leftover:
        L.append("## Archive PDFs excluded from the 509\n")
        L.append("Cross-check a sample against the original refinement decisions.\n")
        for p in leftover[:40]:
            L.append(f"- `{p.name}`  (citation read: {pdf_meta[p]['cit_key'] or 'none found'})")
        if len(leftover) > 40:
            L.append(f"- …and {len(leftover) - 40} more")
        L.append("")

    report = "\n".join(L)
    print("\n" + report[:2500])
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(report, encoding="utf-8")
        print(f"\nReport: {args.report}")

    audit = args.out.parent / "corpus_manifest.csv"
    with audit.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["citation", "case_name", "year", "court", "matched_by", "source_pdf"])
        for row, src, how in matched:
            w.writerow([row["citation"], row["case_name"], row["year"],
                        row["court"], how, src.name])
        for r in unmatched_manifest:
            w.writerow([r["citation"], r["case_name"], r["year"], r["court"], "NOT FOUND", ""])
        # Ambiguous rows belong in the audit too - otherwise a case that needs a
        # human decision simply disappears from the record.
        for r, cands in ambiguous:
            row = r[0] if isinstance(r, tuple) else r
            names = "; ".join(sorted(c.name for c in cands)) if isinstance(cands, list) else ""
            w.writerow([row["citation"], row["case_name"], row["year"],
                        row["court"], "AMBIGUOUS", names])
    print(f"Audit CSV: {audit}")


if __name__ == "__main__":
    main()
