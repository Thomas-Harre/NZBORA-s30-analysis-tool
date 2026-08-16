# Code

The extraction pipeline and the verification tooling.

> **Read `../docs/reproducibility.md` before running anything.** This code will produce *a* dataset. It will not produce *this* dataset, and it cannot produce the September 2025 dataset, because the model that generated it has been retired.

---

## Layout

| | |
|---|---|
| `src/ai_analyzer.py` | The model call, JSON repair, retry logic, metadata capture |
| `src/case_processor.py` | Orchestration, filenames, resume logic |
| `src/data_validator.py` | Schema validation, version-aware; quote and citation checks |
| `src/pdf_extractor.py` | Text extraction from source PDFs |
| `src/export_tools.py` | Flattening to tabular form |
| `src/cli.py`, `main.py`, `config.py` | Entry points and configuration |
| `verify_quotes.py` | The quote-grounding check |
| `compare_extractions.py` | N-way agreement, κ, the determinism floor and model comparison |
| `rebuild_corpus.py` | Reconstructing the PDF corpus from archives against the manifest |
| `find_missing.py`, `repair_run.py`, `run_health.py` | Reconciliation and mid-run diagnostics |

## Running it

```bash
pip install -r requirements.txt
cp .env.example .env      # add your own key
python main.py analyze-batch --input <pdf-dir> --output <run-dir>
python verify_quotes.py --run <run-dir>/all_cases.json --corpus <pdf-dir>
python compare_extractions.py --runs <run-a> <run-b>
```

The source PDFs are not in this repository. `../data/corpus_manifest.csv` identifies all 509 judgments so they can be retrieved from a legal database.

---

## What to distrust in this code

Eleven of the twenty-one defects logged in `../docs/defect-log.md` were in the verification tooling rather than in the pipeline it audits. That is not a historical remark. It is a warning about the code in this directory.

Specific things worth knowing before you rely on any of it:

**`compare_extractions.py` must reconcile on an externally assigned identifier.** It once matched on the citation the model extracted, and silently dropped a case because two models correctly extracted the same judgment under two different correct identifiers — the High Court file number and the reported citation (D4). The repair for that then merged on name-plus-year, which is not unique across this corpus, and shrank a 509-case run to 493 (D5). It now reconciles on `analysis_metadata.source_file`, which the pipeline records rather than predicts.

**Resume logic must test what happened, not predict what a filename should be.** `case_processor.py` once globbed for a predicted output name; the pattern could never match, and square brackets in judgment filenames were parsed as glob character classes, so `[2014]` matched one of `2`, `0`, `1`, `4` (D7). It now tests the recorded source file.

**Integrity checks must test the property that matters.** The corpus check verified non-empty files with unique checksums and passed a half-written PDF with no xref table (D1, D2).

**Threshold-based detectors calibrated on one example generalise badly.** The mis-pairing detector required *every* quotation in a case to fail; the second instance of the defect failed 13 of 15 and walked through (D11). It now checks that the judgment text names the court its citation belongs to, with no threshold.

**Reconciliation totals should be asserted, not printed.** Five of the twenty-one were caught only because I noticed that a printed total contradicted another printed total on the same screen — "Missing: 0" beside "Extracted: 507 of 509", 49 matched out of 50, 493 cases in a 509-case run. Assert them.

---

## What is not here

`analyze_citation_network.py` and the precedent-velocity analysis are omitted. The metric divided total citations by years to first citation, and since almost every significant authority is cited within a year the denominator was invariably one — a citation count presented as a rate. The associated categorisation used keyword matching rather than the extracted fields. 
