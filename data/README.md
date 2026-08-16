# Data

509 judgments applying s 30 of the Evidence Act 2006, delivered between 1 January 2007 and 1 September 2025.

| File | Rows | What it is |
|---|---:|---|
| `cases/*.json` | 509 | One record per judgment, full structure. The authoritative form. |
| `cases.csv` | 509 | The same records flattened to one row per judgment. Convenient; lossy. |
| `rulings.csv` | 775 | One row per admissibility ruling. The unit the schema is designed around. |
| `corpus_manifest.csv` | 509 | Judgment identifiers and the source document each record derives from. |

`cases.csv` drops the supporting quotations, the free-text reasoning and the precedent analysis. If a figure matters, compute it from `cases/*.json`.

---

## Counting conventions

**The denominators.**

| | n |
|---|---:|
| Judgments in the corpus | 509 |
| Threshold question determined under s 30(2)(a) | 471 |
| — improperly obtained | **251** |
| — not improperly obtained | 220 |
| Threshold left undetermined | 38 |
| Improperly obtained **and** a determinate admissibility disposition | **249** |

Two different questions are determined in a s 30 judgment and the corpus loses cases at each. The 38 are cases where the court never reached the s 30(2)(a) threshold question. The step from 251 to 249 is a separate loss at the second question: two judgments in which the court found the evidence improperly obtained but recorded no determinate admissibility outcome, the question having been remitted or not arisen. The two losses are not cumulative against the same denominator. Every rate about what happens after a finding of impropriety is computed on 249.

The full cross-tabulation, which is the quickest way to check any figure:

| threshold ↓ / outcome → | all admitted | all excluded | mixed | not determined | **total** |
|---|---:|---:|---:|---:|---:|
| improperly obtained | 111 | 97 | 41 | 2 | **251** |
| not improperly obtained | 208 | 0 | 11 | 1 | **220** |
| threshold not determined | 21 | 5 | 2 | 10 | **38** |
| **total** | 340 | 102 | 54 | 13 | **509** |

Two cells in that table deserve a caveat. Eleven judgments record the threshold as *not* met yet a mixed outcome, and five record the threshold as undetermined yet all evidence excluded. Both arise because the threshold is stored as a single case-level value while outcomes are recorded per item of evidence: a judgment may find one item improperly obtained and another not. Where an analysis turns on the threshold finding for a particular item rather than for the case, read the judgment.

**Mixed outcomes.** Of the 249, 111 admitted all the evidence in issue, 97 excluded all of it, and 41 were mixed. Three conventions are available and they differ by sixteen percentage points:

| Convention | Admitted |
|---|---:|
| Strict — a case counts as an exclusion if any evidence was excluded | 44.6% |
| Lenient — a case counts as an exclusion only if all evidence was excluded | 61.0% |
| Ruling level — each of the 775 rulings is an observation | 57.5% |

**Factor engagement.** Rates in the papers are computed on the 249 judgments in which a balancing exercise arose. Computed across all 509 they are roughly 25 points lower, because half the corpus consists of judgments in which no impropriety was found and so no factor could be engaged. This is not a small difference and it caused a reported artefact in an earlier version of the study.

**Rights.** `rights_breached` in `cases.csv` is a pipe-delimited list of section numbers parsed from the free-text `provision` field. Where a case engages more than one right it appears in more than one category, so the columns do not sum to the total. Analyses in the papers that compare s 21 against s 23 restrict to cases in which a **single** right was in issue, which is why they report n = 133 and n = 47 rather than 149 and 61.

---

## Field notes

**`case_identification.court_location`** is the registry. It is recorded for 220 of 220 High Court and 82 of 82 District Court judgments — every first-instance judgment in the corpus. It is *not applicable* to the Court of Appeal and Supreme Court, which are single national courts whose judgments carry a file number rather than a registry. Five Court of Appeal records carry a location, which on inspection is the venue of the hearing below or of the original prosecution; discard them. The correct denominator for any geographic analysis is 302, not 509.

**`case_identification.citation`** — 88 judgments (17.3%) predate neutral citation and carry a reported citation or court file number instead. These are disproportionately District and High Court judgments from 2007 to 2014. In an earlier version of the dataset these 88 carried a synthetic placeholder that had overwritten the original; the citations here have been restored from the source documents. See `../docs/defect-log.md` A6.

**`s30_3_factors.*.engaged` / `.direction`** — `engaged` is the discourse layer: did the court discuss this factor at all. `direction` is null where `engaged` is false. Every non-null `direction` is supported by a `quote`, which is a verbatim passage from the judgment; where the model could not locate a supporting passage it was instructed to record the factor as not engaged. 2.6% of quotations are nonetheless not locatable in the judgment they are attributed to — see `../validation/quote_verification.md`.

**`s30_2b_balance.effective_credible_justice`** records whether the court **expressly invoked** the need for an effective and credible system of justice. As a matter of law the s 30(2)(b) balance is always in play; this field is not a record of that. Counsel's hand coding in the *Tamiefuna* appendix treats it as always engaged, which is why the two are not comparable and the field is excluded from the agreement table.

**`analysis_metadata.completeness_score`** is the proportion of schema fields populated. It is a completeness measure and **not** an accuracy measure, and it treats `"na"` as unfilled, so a judgment that genuinely engaged few factors scores lower. Do not use it to sample for review; doing so was defect A1.

**`analysis_metadata.model_reported_confidence`** is the model's own stated confidence. It is preserved but was not used for sampling, because a model that hallucinates confidently reports high confidence.

---

## Known defects in this data

Reported here rather than left to be discovered.

**Uncontrolled category enums.** `evidence_details.evidence_categories` was not constrained to a fixed vocabulary, and two categories are split:

| | n (all 509) |
|---|---:|
| `firearms` | 11 |
| `firearms_physical` | 4 |
| `biological_forensic` | 52 |
| `forensic` | 1 |

Merge `firearms_physical` into `firearms` and `forensic` into `biological_forensic` before use. On the 249-judgment balancing set this moves the firearms admission rate from 75.0% (n = 8) to 63.6% (n = 11); no other reported figure is affected. This was found while preparing the data for publication and is recorded as defect A7 in the log.

**Semi-open characterisation field.** `s30_3_factors.b_nature_of_impropriety.characterisation` is mostly a controlled vocabulary (`deliberate`, `reckless`, `negligent`, `inadvertent`, `bad_faith`, `technical`, `not_characterised`) but three records carry free text: `"deliberate|reckless"`, `"not deliberate, not bad faith"`, and `"not deliberate, not reckless, not bad faith"`. Three records out of 509; treat as `not_characterised` or read the judgment.

**The `other` evidence category is large** — 160 records across the corpus, 80 within the balancing set. It is doing more work than a residual category should, and any analysis of evidence type should treat it as unclassified rather than as a class.

**The corpus is not a census.** An independent hand-compiled retrieval by counsel in *Tamiefuna v R* overlaps this corpus by 55%. That is a difference of retrieval method — qualitative reading against a reproducible query — rather than a failure of either search, but it means these 509 are not the whole reported population. See `../docs/retrieval-protocol.md`.

**Validation covers the Court of Appeal only.** There is no independent human coding of first-instance material against which the extraction can be checked. Statements about District Court practice rest on 82 judgments and are unvalidated.
