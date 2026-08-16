# Defect log

Twenty-one distinct defects found in the analysis pipeline and in the tools written to check it.

None produced an error at the time it occurred; the pipeline reported success throughout. None was surfaced by a confidence score. Every one was found by a check that had to be deliberately constructed and run.

Eleven were in the verification tooling rather than in the work it was written to audit. Two were introduced by repairing another defect. One was a check, written after a discovery, that failed to catch the second instance of the very defect it was written for.

They are grouped by class, because the classes carry different lessons.


| Class |                                      | n   |
| ----- | ------------------------------------ | --- |
| A     | Defects in the original pipeline     | 7   |
| B     | Infrastructure and environment       | 2   |
| C     | The extraction layer                 | 2   |
| D     | Failures in the verification tooling | 10  |


Two of the Class D entries are also Class E — regressions introduced by repairing something else.

---

## Class A — defects in the original pipeline

These predate the key revision work. Each affected the dataset behind the conference paper and the original journal submission.

### A1. The confidence score was not a confidence score

The pipeline asked the model for a confidence figure, discarded it, and substituted the proportion of populated fields. The metric never involved the model at all. That was a coding error that I missed.

Two consequences. It could not detect a confidently wrong extraction, by construction. And because `"na"` in that earlier version counted as *unfilled*, a judgment that genuinely engaged few s 30(3) factors scored lower and was pulled into manual review — making the review sample non-random and correlated with a substantive variable of the study.

267 of 509 cases scored exactly 1.0. The earlier version reported reviewing 143 cases below a 0.8 threshold; only 60 fall below it.

**Affects findings:** yes - initially. The earlier validation protocol described did not do what it was said to do.

*Fixed:* the model's own figure is preserved as `model_reported_confidence`; the ratio is renamed `completeness_score` and documented as a completeness rather than an accuracy measure.

### A2. Schema drift between extraction runs

The prompt was revised between the District Court run (31 August 2025) and the appellate runs (2 September). District Court cases carry a single `{"admissible": bool}`; appellate cases carry a list of per-evidence `admissibility_rulings`, up to twelve in one Supreme Court judgment.

The unit of analysis therefore differed by court level — the case at first instance, the evidence item on appeal. When the analysis workbook was flattened it found only the flat form, so the outcome field was null for all 185 Court of Appeal and all 22 Supreme Court rows: **217 of 509**.

**Affects findings:** yes, initially, and centrally so. The reported hierarchical inversion compared figures not computed on a common basis.

### A3. The validator's schema did not match 292 of 509 records

The committed JSON schema required fields present only in records produced under the later prompt. The earlier records were never re-validated against it, so the `is_valid` flags stored in the dataset were produced by a schema version no longer in the repository.

Repairing the schema to accept both shapes reproduces the original result exactly (507 valid, 2 invalid), which confirms the diagnosis.

**Affects findings:** indirectly. The data-quality metadata could not be reproduced from the code said to have produced it.

### A4. Filename collisions inadvertently overwrote 16 cases

Case files were named `{case_name}_{year}.json`. Sixteen pairs share both, most being the same dispute at different court levels — *Hamed v R* [2011] NZSC 101 and [2011] NZSC 27; *Tararo v R* in the Court of Appeal and the Supreme Court; *R v Williams* in the High Court and the Court of Appeal. The second of each pair overwrote the first, capping the per-case directory at 493 files however many judgments were processed.

**Affects published findings:** no — the master file appends rather than keying on filename, so the analysis dataset retained all 509. The loss was confined to the per-case files, where it lay in wait for the corpus reconstruction (see A6, D11).

*Fixed:* filenames now lead with the neutral citation. 509 distinct filenames for 509 cases, verified.

### A5. One statutory factor was never captured, and one was misfiled

Section 30(3)(c) — "the nature and quality of the improperly obtained evidence" — was absent from the initial schema entirely, through oversight in coding.

Separately, "the need for an effective and credible system of justice" was misfiled among the s 30(3) factors (again, a coding accident). It is not one; it is a limb of the s 30(2)(b) balancing exercise. It is also the field that produced the artefact by which invoking the consideration appeared associated with a 73% admission rate and not invoking it with 0% — the 0% belonged to 21 cases in which the court held the consideration did *not* favour admission.

**Affects findings:** yes, initially. My preliminary analysis of factors courts weigh was incomplete by one factor and miscategorised on another.

### A6. Synthetic citations destroyed 88 real ones

88 of 509 records (17.3%) carried a sequential placeholder — `[1840] NZDC 001` upward, using the year of the Treaty as a sentinel — in place of the original citation, which had been overwritten during normalisation. All are District and High Court judgments from 2007 to 2014, the pre-neutral-citation era: the stratum on which the study's access-to-justice argument most depends.

The placeholder convention was a deliberate design decision and a defensible one; overwriting rather than adding a field was the defect.

**Affects published findings:** the citation data. The corpus rebuild recovered all 88 by name and court, so the judgments themselves were not lost.

### A7. Uncontrolled category enums split two categories

*Found while preparing this repository for publication, after both papers were drafted.*

`evidence_details.evidence_categories` was not constrained to a fixed vocabulary. Across the corpus, `firearms` (11) and `firearms_physical` (4) are the same category under two labels, as are `biological_forensic` (52) and `forensic` (1).

On the 249-judgment balancing set the effect is confined to one row of one table: the firearms admission rate moves from 75.0% (n = 8) to 63.6% (n = 11). No other reported figure changes, and no argument depends on it.

The reason it is logged rather than quietly corrected is that it is the twenty-first, it was found by a routine that had nothing to do with looking for defects — generating a JSON Schema from the observed data, which surfaced the enum — and it is a category of error the twenty preceding checks were not designed to catch. A schema that permits free text in a categorical field will collect free text.

**Affects published findings:** one figure, marginally. Corrected in the data documentation; users are directed to merge before use.

---

## Class B — infrastructure and environment

### B1. The model used for the original extraction was retired

On 30 July 2026, `claude-sonnet-4-20250514` returned `404 not_found_error`. It produced all 509 extractions in September 2025.

That dataset cannot be reproduced by anyone, and no comparison against it can hold the model constant, so the effect of the schema corrections is permanently confounded with the effect of the model change.

**Affects published findings:** the reproducibility of every one of them. See `reproducibility.md`.

### B2. A truncated PDF passed the corpus integrity check

One file in the rebuilt corpus was written at 159,744 bytes against a true size of 205,211 — exactly 156 KB, the signature of an interrupted buffered write, caused by the rebuild process being killed mid-copy.

The file is non-empty and its checksum is unique, so it passed both post-rebuild integrity checks. It has no trailer dictionary or xref table and cannot be opened. Discovered only when the extraction reached it, hours in.

---

## Class C — the extraction layer

### C1. Unescaped quotation marks broke JSON parsing

*R v Slaimankhel* [2014] NZHC 3056 failed all three attempts with `Expecting ',' delimiter`. The model reproduced a passage containing quotation marks and did not escape them, terminating the JSON string early.

This is specific to schema 2.0, which demands verbatim quotation far more than its predecessor — and judgments are full of quotation marks.

*Fixed:* a repair routine driven by the parser's error position handles unescaped quotes, control characters and trailing commas.

### C2. Retries at temperature 0 were pointless

The retry logic re-sent an identical prompt to a model running at temperature 0, so all three attempts produced identical malformed output. Three API calls to fail the same way.

*Fixed:* retries append a corrective instruction.

---

## Class D — failures in the verification tooling

The most instructive class, and the least comfortable. Ten of the checks written to catch the failures above were themselves wrong.

### D1. The corpus integrity check tested the wrong properties

After rebuilding the corpus I verified: no zero-byte files, no duplicate checksums, 509 files present. All three passed. A half-written PDF satisfies every one of them.

**B2 survived the check written to catch exactly that class of problem.**

### D2. A missing-case detector reported zero missing when two were missing

The fallback matched case names by set membership rather than one-to-one. With 34 names recurring across the corpus — four cases are called *R v R* — a judgment whose extraction was absent still "matched", because a different case of the same name had been extracted.

It reported `Missing: 0` alongside `Extracted: 507 of 509`, a self-contradiction visible only because the arithmetic was checked by hand.

### D3. The quote verification check produced a false positive

In the smoke test, one quotation of five appeared not to exist in the source judgment — the beginning of a fabrication finding. It was verbatim. The judgment uses curly quotation marks; the checker's normalisation handled whitespace but not typography.

Unexamined, it would have produced a false accusation of hallucination against a correct extraction.

### D4. A case was silently excluded because the models disagreed about its identity

The three-model comparison reported 49 of 50 cases matched. Nothing failed, nothing errored, no case was dropped by any run. One judgment was simply absent from the analysis.

*Police v McDonald* was extracted by two models as `HC Nelson CRI-2009-442-11`, year 2009 — the High Court file number — and by the third as `[2010] NZAR 59`, year 2010, the *New Zealand Administrative Reports* citation. The judgment was delivered in 2009 and reported in 2010. **Both extractions are correct descriptions of the same judgment.** Neither identifier matches the other, on citation or on year, so the case fell out of the intersection.

Compounding it, the matching regex was `\[(\d{4})\]\s*(NZ[A-Z]{2})\s*(\d+)`, which treats `NZAR` — and `NZLR` — as though "AR" and "LR" were courts.

**Transferable lesson:** any multi-run extraction must match on an externally assigned identifier, never on one the model produces. Models can extract the same document correctly and still disagree about what it is called, how it is cited, and what year it belongs to.

*Fixed:* the pipeline records the source filename in each record; the comparison reconciles on that.

### D5. The fix for D4 introduced a new defect, which silently shrank a run by sixteen cases *(also Class E)*

D4 was repaired by giving each case several candidate identities — source filename, neutral citation, name plus year — and matching on any shared one. Name plus year was included because 88 pre-neutral-citation judgments have no other common identifier.

But name plus year is precisely the key that is **not** unique: it is A4 again. The comparison merged each of the sixteen colliding pairs into a single entry and reported the 509-case run as **493 cases**, discarding one of each pair from every comparison it performed.

Caught within minutes, and only because 493 was a number already familiar from A4. Had the collision count been three rather than sixteen, the total would have looked unremarkable.

Two lessons, the second more uncomfortable. A weak identifier is safe to *match* on and unsafe to *merge* on. And **repairing one defect introduced another of the same kind within the same hour**, in a different file, by someone who had documented why it was wrong earlier the same day.

### D6. The appendix parser silently discarded 40% of the validation standard

The hand-coded *Tamiefuna* appendix was parsed to serve as the human benchmark. The parser identified data rows by counting ✓/✗/NA tokens and requiring exactly fourteen per row.

Counsel, however, coded the seriousness of intrusion on a **three-level scale** — "High / Moderate / Low" — consistent with their own stated statistics. Every other column is ✓/✗/NA. They also used lowercase `x` in places.

Any row where intrusion read "Moderate" yielded thirteen tokens and was skipped. The parser captured **95 of 155 rulings and reported no error.** Two retrieval lists were built on that basis, the first 40% short.

The corrected parse independently reproduces counsel's own stated total of 92 admitted rulings — an arithmetic agreement not fitted to — which is what confirms it.

### D7. Changing the output naming broke the resume logic *(also Class E)*

Fixing A4 changed output filenames from `{case_name}_{year}.json` to a citation-led form. The function deciding whether a PDF had already been processed still predicted the old name, so on a resumed run **every file was re-extracted**: six hours and a full re-billing on a 509-case corpus.

Two independent defects sat in the same three lines:

1. It globbed for `{pdf basename}*.json`, but output names derive from the extracted citation — `Abercrombie v R [2014] NZCA 132.pdf` produces `2014NZCA132__Abercrombie_v_R.json`. The pattern could never match, whatever the naming scheme.
2. Judgment filenames contain square brackets, and `glob` treats `[2014]` as a **character class** matching one of `2`, `0`, `1`, `4`. The pattern was malformed as a pattern, independently of being wrong about the name.

*Fixed:* the check now tests `analysis_metadata.source_file`, recorded by the pipeline rather than predicted.

### D9. The appendix parser mis-stated a headline finding by six points

After D6 was fixed, the parser still could not follow case names wrapped across three lines. Counsel's appendix renders one case as:

```
Mawhinney v
Auckland Council
[2019] NZCA 313
```

The parser took the first fragment as the name and looked one or two lines ahead for a line *beginning* with "NZCA". Line two is more of the name; line three begins with a bracket. So the case was recorded as "Mawhinney v" with no citation, matched nothing, and was reported as absent from the corpus.

*Mawhinney* was in the corpus throughout — both the District Court and Court of Appeal decisions. It was caught only because the author noticed he held the first-instance decision in the same matter and asked why the appeal was missing.

Only 72 of 148 cases previously yielded a citation; the fixed parser yields 146. **The retrieval-divergence figure moves from 51% to 45%** — a headline finding, restated on the basis of a parser defect. The direction of the finding survives. Its magnitude did not, and would have been published wrong.

### D10. Column misalignment inverted the validation result

With the corpus complete, the comparison was recomputed and returned **κ = 0.568** on admissibility — a figure that would have been reported as the extraction disagreeing materially with expert human coding.

It was wrong. The dominant error was fourteen cases where counsel appeared to record evidence as excluded and the extraction recorded it as admitted. Reading four of them showed the extraction was plainly right: *Dodd v R* [2021] NZCA 101, *Mawhinney v Auckland Council* [2019] NZCA 313, *Ward v R* [2016] NZCA 580 and *Swain v R* [2015] NZCA 216 are all appeals dismissed with the evidence admitted, and the extraction's own reasoning quotes the courts saying exclusion would be disproportionate.

The cause was column misalignment. The parser identified cells by counting ✓/✗/NA tokens along a row, expecting fourteen. But counsel annotate cells inline — `✓ low`, `✓ low end careless`, `✓ neutral` — and words such as "low", "moderate" and "neutral" are themselves valid values in the intrusion column, so the tokeniser counted them. Rows carrying an annotation produced fifteen tokens; the parser truncated to the first fourteen, discarding the final column. **Every column to the right of an annotation shifted by one**, so the s 30(2)(b) value was read as the admissibility outcome. 52 of 157 rows carry such annotations.

Anchoring the outcome column from the *right* rather than the left corrects it. The parse then yields 23 exclusions against counsel's own stated 22 — arithmetic agreement with a figure not fitted to — and the comparison returns **κ = 0.832 at n = 137**.

Three observations, the third the uncomfortable one:

- The failure was invisible in aggregate. 82.5% agreement and κ = 0.568 are unremarkable numbers. Nothing about them says "parser bug".
- It was found only by reading the disagreements. The check that caught it was opening four cases and seeing that the machine was right and the "gold standard" was not.
- **The error ran against the extraction.** Had it been accepted, the study would have reported its own method as substantially less accurate than it is — an error in the direction of false modesty, which is the direction least likely to prompt anyone to look again.

### D11. A second pair of judgments was swapped, and the check written to find the first was too narrow to catch it

The quote-grounding check reported 92.5% of quotations located verbatim. Asked whether that could be driven to 100%, I examined the failures rather than adjusting the matcher, and found a further data error.

*R v Cameron* [2007] NZCA 564 and the High Court judgment in the same matter had been assigned to each other's filenames during the corpus reconstruction — the same failure as the two *R v Williams* judgments, arising from the same cause, the sixteen name-and-year collisions at A4. Both *Cameron* files sat among those sixteen.

**The detector written after the *Williams* discovery did not catch it.** That check flagged cases in which *every* quotation failed, on the reasoning that total failure indicates a mis-paired source. *Cameron* failed 13 of 15 and 14 of 16 — high enough to be obvious on inspection, below the threshold applied. A rule calibrated on a single example generalised badly.

*Fixed:* the check no longer depends on a threshold. For every corpus file whose name carries a neutral citation, it confirms that the judgment text names the court that citation belongs to. Run across the corpus it identifies the *Cameron* mis-pairing and nothing else — though it cannot speak to the 88 files predating neutral citation.

Correcting the pairing moved the grounding figure from 92.5% to 93.1%.

**On the residue.** The remaining failures were classified rather than eliminated:


|                                                                                      | Quotations | Share    |
| ------------------------------------------------------------------------------------ | ---------- | -------- |
| Located verbatim and contiguous, elisions marked and in order                        | 4,445      | 93.1%    |
| Adding quotations whose marked elisions appear in a different order                  | 4,483      | 93.9%    |
| Adding quotations that elide without marking it, all content present and in sequence | 4,653      | 97.4%    |
| **Content not located in the judgment**                                              | **122**    | **2.6%** |


The 122 fall across 70 judgments, each of which was checked and correctly paired.

The movement from 93.1% to 97.4% is **not** a correction. It is a choice about what "verbatim" is taken to mean, and each step relaxes the test. A figure obtained that way measures the tolerance of the comparison routine, not the fidelity of the extraction. The residual 2.6% is not an artefact and cannot be removed by any adjustment to the check.

**A target of 100% would have been reached only by measuring the wrong thing.** Two of the three steps between the reported figure and 100% consist of loosening the test until it stops failing; the third is a real defect that ought to be reported. Setting the target first and finding a route to it afterwards is the practice this log exists to warn against, and it would have been available here — the necessary loosening is defensible-sounding, easy to implement, and would have gone unremarked.

The legitimate route to a higher figure is a change to the instrument rather than to the check: the schema instructs the model to record a factor as not engaged where it cannot locate a supporting passage, and the 122 are cases where that instruction was not followed. Strengthening it and re-extracting **the whole corpus** would raise the number by improving the extraction. Re-extracting only the cases that failed, and keeping whichever result verified better, would not.

### D12. Validator warnings fired on the majority of correct extractions

Two checks generated noise at a rate that made the warning counts useless as a quality signal:

- `Placeholder value detected` fired on 74 of the first 121 cases, because `precedents_cited[].court` offers `"unknown"` in its own enum for authorities whose court cannot be determined — a legitimate, schema-specified value.
- `Citation format may be incorrect` fired on 76 of 121, because it tested only for neutral citation markers, and roughly a sixth of the corpus predates neutral citation.

---

## What this is evidence of

**Every failure was silent.** No exception was raised. The pipeline reported success. The confidence scores stayed high — A1 means they could not have done otherwise.

**The checks themselves need checking.** Eleven of the twenty-one were in the verification tooling. That is not an embarrassment to be omitted; it is the strongest part of the argument. Verification code is written quickly, under the assumption that its output will be reassuring, and it is rarely tested against a case where it ought to fail. D1 is the cleanest instance: a check written specifically to catch corrupted files passed a corrupted file, because it tested for the wrong kind of corruption.

**Repairs introduce defects, and the moment of repair is the moment of greatest risk.** D5 and D7 are both regressions from fixing something else. Knowing about a class of bug does not prevent writing it again. This is the argument for reconciliation assertions that run automatically after every repair, rather than a careful person reading the output and hoping to notice — because a person who has just fixed a bug is, empirically, in a poor position to notice the one they have introduced.

**Aggregate quality metrics detect none of this.** Not one of the twenty-one would have been caught by a higher confidence threshold, a larger manual sample, or a better model. They are defects of structure rather than of content. D4 is the sharpest case: the extraction was correct, the judgment was correct, both identifiers were correct, and the case still disappeared from the analysis.

**Five were found only by checking arithmetic by hand.** D2 reported "Missing: 0" beside "Extracted: 507 of 509". D4 reported 49 matched out of 50. D5 reported 493 cases in a 509-case run. A4 produced 493 case files where 509 were expected. D6 produced 95 rulings from an appendix stating 186. In each the tooling printed a self-contradiction and carried on — and all five were caught only because a familiar number happened to look wrong. Reconciliation totals should be asserted in code, not read by a human hoping to notice.

**Three separate defects sat in a single parser.** D6, D9 and D10 each produced a plausible number, and between them they misreported the retrieval-divergence finding, the validation figure, and the composition of two retrieval lists. A component trusted because it has produced sensible output before is a component that has not been tested.

**The validation standard was itself defective in three ways.** Counsel's appendix miscites *R v Ngawhika* as [2016] NZCA 334, which is *Asgedom*, the entry immediately above it. Its PDF font mangles ligatures, so extracted text reads "AlamoL" for *Alamoti* and "Alterna1ve" for "Alternative". And one coded judgment is no longer retrievable at all, the Chief Justice having directed the temporary removal of roughly 750 decisions from the databases over the risk of unredacted material. A hand-coded human benchmark is not error-free, is not cleanly machine-readable, and is not guaranteed to remain available.

---

If you find a twenty-second, please open an issue.