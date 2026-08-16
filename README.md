# What a method can see

### Measuring s 30 of the Evidence Act 2006, and what went wrong doing it

**Thomas Harré** · [thomas@thomasharre.com](mailto:thomas@thomasharre.com) · [https://orcid.org/0000-0002-8450-0058](https://orcid.org/0000-0002-8450-0058)

---

This repository holds the data behind an empirical study of every reported New Zealand judgment applying **s 30 of the Evidence Act 2006** — the provision governing improperly obtained evidence, and the principal remedy for a breach of the New Zealand Bill of Rights Act 1990 in criminal proceedings. **509 judgments, 2007 to 2025, across the hierarchy.**

The findings are published separately.[1] This is the other half: how the corpus was built, how the extraction was checked, and what went wrong. It is written more as an essay rather than an appendix because three of the things I found are, I think, of interest beyond s 30 — and because a reader who is given only the findings has no basis on which to judge how much weight they bear.

The three are these.

**Two researchers, looking for the same thing, assembled samples that overlap by 55%** — not because either search failed, but because one was qualitative and the other quantitative. What is visible in a body of case law is in part a property of the method used to look at it.

**The model that produced the first version of this dataset was retired eleven months later.** That extraction cannot be reproduced by anyone. It is a small, dated instance of a problem the field is going to meet repeatedly.

**Twenty-one defects, of which eleven were in the tools I wrote to check the other ten.** Two were introduced by repairing something else. One inverted the study's central validation result, in the direction of making the method look worse than it was.

---

## Part one — what is visible is a property of the query

### The search

I searched Westlaw New Zealand for judgments delivered between 1 January 2007 and 1 September 2025 citing s 30, refined by the presence of the string `New Zealand Bill of Rights Act`. That produced 606 judgments. Manual review removed 97 in which s 30 was mentioned only incidentally — most often via s 30(5) without substantive analysis — or in which the proceeding was not criminal. The dataset is **509 judgments**.

The strategy was designed for replicability. A second researcher with access to the same database can run the same query and get the same result set, which is a property hand-assembled samples in this field generally do not have. That design choice turned out to matter in a way I did not anticipate.

Full protocol: `[docs/retrieval-protocol.md](docs/retrieval-protocol.md)`.

### The comparison

The appellant's submissions in *Tamiefuna v R* annex a table of Court of Appeal rulings applying s 30 to search and seizure, compiled by hand by counsel. It is an independent retrieval of overlapping material by an experienced practitioner, prepared for a different purpose — the kind of comparator empirical legal research almost never has.

Of 147 cases in that appendix, my search returned 81.


|                                                         | n   | %       |
| ------------------------------------------------------- | --- | ------- |
| Returned by the search                                  | 81  | **55%** |
| Never returned; retrieved separately for the comparison | 59  | 40%     |
| Not located                                             | 7   | 5%      |
| Excluded by my manual refinement                        | 0   | **0%**  |


The entire divergence occurred at retrieval. Not one of counsel's cases was removed by my refinement.

### Why the sets diverge

My first description of this was as a coverage failure — cases counsel found that my search should have found and missed. That is wrong, and getting it right changes what the finding is about.

Counsel assembled their sample **qualitatively**, in the traditional way: locating candidate material and reading each judgment to decide whether it belonged. A judgment applying s 30 to a s 21 breach while referring only to "the Bill of Rights", or "NZBORA", or just the section number, is caught by that method, because the researcher reads it and recognises what it is.

I assembled mine **quantitatively**, because I wanted the retrieval reproducible. A string filter is a blunt instrument by design. That bluntness is the price of a search another person can run and get the same answer.

Neither method failed. They are different instruments and they return different populations.

The evidence for that reading is that **the two agree closely on the cases they both found**. If my retrieval were simply defective — returning a haphazard subset — the coding should diverge too. It does not: on shared cases, agreement on the admissibility outcome is 94.9%, Cohen's κ = 0.832. High agreement on shared cases alongside substantially different inclusion is the signature of two sound methods with different boundaries, not of one going wrong.

*Mawhinney* shows where the boundary sits, and is instructive because it *was* retrieved — both the District Court and Court of Appeal decisions are in the 509, a search warrant challenge with s 21 engaged at both levels. So the query does find appellate search and seizure cases when the string is present. What it misses are judgments that apply s 30 to a s 21 breach without ever writing the Act's full name: *Finau*, *Sellars*, *Wilkie*, *Gaitau*, *Naketoa*, *Capper*, *Beanland*, *Makaea*, *Noor*, *Kalekale*, *Erasmus*, *Duncan*.

A second contributor cannot be excluded: incomplete database coverage of citing references, independent of the search terms. Jochelson and Murchison report a Canadian dataset of 100 cases becoming roughly 300 four years later, with "major discrepancies between *whole population* samples".

### What follows

**Where this was measured matters.** It is the Court of Appeal — the best-reported court in the system, with the most consistent citation practice. Whatever the position at first instance, coverage divergence is not confined there and is not small.

**And the point is upstream of the one the study began with.** The concern motivating the substantive paper is that the visible universe of reported judgments is a biased sample of the true universe of rights breaches. This comparison shows something prior: **the visible universe is not a stable object.**

Empirical legal scholarship does not, as a rule, report retrieval in enough detail for anyone to reconstruct it. Databases searched, date ranges, query syntax, string filters, inclusion criteria and the point at which manual refinement was applied are typically compressed into a sentence. On the evidence here that omission is not minor.

I would put the implication as a suggestion rather than a rule. Where a population is assembled by query, publish the query in a form that can be re-run. Where it is assembled by reading, publish the inclusion criteria and describe the candidate pool. And where a second independent retrieval of the same material happens to exist — as it did here, by accident — comparing against it is worth more than any amount of internal consistency checking.

**What I have not done:** re-run the search without the string filter. That would isolate how much of the divergence one search-term decision accounts for. It is days of work, it is the obvious next step, and it is undone.

---

## Part two — the checks, and the checks on the checks

### What was measured, and how

The full text of each judgment was supplied to a large language model, which extracted structured data against a schema following s 30 directly. Two design features do the work.

**Engagement is recorded separately from conclusion.** For every s 30(3) factor the model records whether the court discussed it at all, and only then which way the court said it pointed.

```json
"d_seriousness_of_offence": {
  "engaged": true,
  "direction": "favours_admission",
  "quote": "…verbatim passage from the judgment…"
}
```

A factor the court never mentioned is a different datum from a factor the court weighed and rejected. The first version of this schema conflated them, and produced two artefacts as a result — including an apparent finding that invoking one consideration was associated with a 73% admission rate and not invoking it with 0%, where the 0% belonged to cases in which the court had considered the point and rejected it.

**Every recorded direction must rest on a verbatim quotation.** If the model cannot find a supporting passage, the factor is recorded as not engaged. This is the decision that makes the whole exercise auditable, because the proportion of quotations that actually appear in the source can then be measured automatically across the entire corpus rather than a sample.

Schema and prompt: `[schema/](schema/)`. Field notes and known defects: `[data/README.md](data/README.md)`.

### Four checks


| Check                                                     | Tests                                                        | Result                                                       |
| --------------------------------------------------------- | ------------------------------------------------------------ | ------------------------------------------------------------ |
| [Quote grounding](validation/quote_verification.md)       | Is the extraction reading the judgment or inventing support? | 93.1% verbatim; 97.4% grounded; **2.6% not in the judgment** |
| [Expert human coding](validation/tamiefuna_comparison.md) | Does it agree with a person?                                 | 94.9%, **κ = 0.832** (n = 137)                               |
| [Determinism floor](validation/determinism_floor.md)      | How much does it disagree with *itself*?                     | **2–10% of codings differ between identical runs**           |
| [Model dependence](validation/model_comparison.md)        | Do the findings depend on the vendor?                        | No detectable effect on the outcome layer                    |


**Start with the determinism floor.** An agreement statistic has no scale without one. Temperature was set to zero, which is often assumed to make extraction deterministic. It does not.

Then read the four together:


| Comparison                                 | κ (case disposition) | n       |
| ------------------------------------------ | -------------------- | ------- |
| Extraction against itself                  | 0.95                 | 50      |
| Extraction against a more capable model    | 0.95                 | 50      |
| Extraction against a cheaper model         | 0.91                 | 50      |
| **Extraction against expert human coding** | **0.832**            | **137** |


The ordering is the correct one, and it is worth dwelling on. Agreement with a human is *lower* than agreement with another model — because the human comparison is the harder test, the only one of the four that speaks to accuracy rather than reproducibility, and computed on nearly three times the sample. A study that reported agreement with a second model and called that validation would be reporting the easiest of the four.

### Why the quote check stops at 97.4%

Of 4,775 quotations:


| Test                                                            | Quotations | %         |
| --------------------------------------------------------------- | ---------- | --------- |
| Contiguous and verbatim, or elisions marked and in source order | 4,445      | **93.1%** |
| + marked elisions appearing out of order                        | 4,483      | 93.9%     |
| + unmarked elisions, all content present and in sequence        | 4,653      | **97.4%** |
| **Content not locatable in the judgment at all**                | **122**    | **2.6%**  |


The obvious question is why the figure is not 100%. It could be, and it should not be.

**Two of the three steps between 93.1% and 97.4% consist of loosening the test until it stops failing.** A figure obtained that way measures the tolerance of the comparison routine, not the fidelity of the extraction. The third step — the residual 2.6% — is a real defect that no adjustment to the check can remove.

A target of 100% would therefore have been reached only by measuring the wrong thing. That route was available, defensible-sounding, easy to implement, and would have gone unremarked. The legitimate route to a higher figure is to change the *instrument* — strengthen the instruction on verbatim capture and re-extract the **whole** corpus. Re-extracting only the failures and keeping whichever result verified better is fitting the corpus to the test.

Twenty of the 122 were then checked by hand. In every one the quoted content is present in the judgment, but drawn from separated passages and joined without an ellipsis — and not in the order the judgment gives them. So the residue is a defect of quotation rather than of grounding: the words are the court's, the sequence is not. That is not a hallucination result, and it is arguably the failure mode that should worry a lawyer more. An invented sentence announces itself the moment anyone looks. A stitched quotation reads as authentic, survives a word-by-word check, and can still reverse the sense of a passage.

### The benchmark is not a gold standard

Counsel's appendix is independent expert coding of overlapping material, which is what the methods literature asks for. It is not error-free, and the reasons generalise to any hand-coded document used as a benchmark.

It was prepared to support a submission by a party. It miscites *R v Ngawhika* as [2016] NZCA 334, which is *Asgedom v R*, the entry immediately above it. Its PDF font mangles ligatures, so extracted text reads "AlamoL" for *Alamoti* and "Alterna1ve" for "Alternative". Its coding is conclusion-laden — the ✓/✗ marks record what the court held about a factor, not whether the factor was discussed. And one judgment it codes is no longer publicly available, the Chief Justice having directed the temporary withdrawal of some 750 decisions pending review for unredacted material.

A hand-coded human benchmark is not error-free, is not cleanly machine-readable, and is not guaranteed to remain available. All three belong in any honest reading of an agreement statistic computed against it.

---

## Part three — twenty-one defects, eleven of them in the checking

This is the part I have not seen reported elsewhere, and I suspect the reason is that it is uncomfortable rather than that it is unusual.

In the course of this work I logged **twenty-one distinct defects** in the analysis pipeline and in the tools written to check it. Seven predated the revision and affected results already presented. **Eleven were in the verification tooling rather than in the pipeline it was written to audit.** Two of the eleven were introduced *by repairing another defect*. One was a check, written after a discovery, that failed to catch the second instance of the very defect it was written for.

**Not one announced itself.** None produced an error at the time. The pipeline reported success throughout.

The full log, entry by entry, is at `[docs/defect-log.md](docs/defect-log.md)`. Five are worth setting out here because the lesson in each transfers.

### The check that passed a corrupted file

After rebuilding the corpus I verified: no zero-byte files, no duplicate checksums, 509 files present. All three passed.

One PDF had been written at exactly 156 KB against a true size of 205 KB — the signature of an interrupted buffered write. It is non-empty and its checksum is unique, so it satisfied every condition I had tested. It has no trailer dictionary and cannot be opened. I found it when the extraction reached it, hours in.

*A check written specifically to catch corrupted files passed a corrupted file, because it tested for the wrong kind of corruption.*

### The case that vanished because two models disagreed about its name

The three-model comparison reported 49 of 50 cases matched. Nothing failed, nothing errored, nothing was dropped by any run. One judgment was simply absent from the analysis.

*Police v McDonald* was extracted by two models as `HC Nelson CRI-2009-442-11`, year 2009 — the High Court file number — and by the third as `[2010] NZAR 59`, year 2010, the *New Zealand Administrative Reports* citation. The judgment was delivered in 2009 and reported in 2010. **Both extractions are correct descriptions of the same document.** Neither identifier matches the other, on citation or on year, so the case fell out of the intersection.

Compounding it, the matching regex was `\[(\d{4})\]\s*(NZ[A-Z]{2})\s*(\d+)` — which treats `NZAR`, and `NZLR`, as though "AR" and "LR" were courts.

*Any multi-run extraction must match on an externally assigned identifier, never on one the model produces. A model can extract a document perfectly and still disagree about what it is called.*

### The repair that reintroduced the defect it was repairing

I fixed that by giving each case several candidate identities — source filename, neutral citation, name plus year — and matching on any shared one. Name-plus-year was included because 88 pre-2005 judgments have no other common identifier.

But name-plus-year is precisely the key that is **not** unique. Sixteen pairs in this corpus share it, most being the same dispute at different court levels. The comparison merged each pair and reported the 509-case run as **493 cases**.

Caught within minutes, and only because 493 was a number already familiar from the defect I had just repaired. Had the collision count been three rather than sixteen, the total would have looked unremarkable.

*A weak identifier is safe to match on and unsafe to merge on. And repairing one defect introduced another of the same kind, within the hour, by someone who had documented why it was wrong earlier the same day.*

### The parser that inverted the validation result

With the corpus complete, the comparison against counsel's coding returned **κ = 0.568** — a figure that would have been reported as the extraction disagreeing materially with an expert.

It was wrong. The dominant error was fourteen cases where counsel appeared to record evidence as excluded and the extraction recorded it as admitted. Reading four of them showed the extraction was plainly right.

The cause was column misalignment. The parser identified cells by counting ✓/✗/NA tokens along a row, expecting fourteen. But counsel annotate cells inline — `✓ low`, `✓ neutral` — and words like "low" and "neutral" are themselves valid values in the intrusion column, so the tokeniser counted them. Rows carrying an annotation produced fifteen tokens; truncating to the first fourteen dropped the last column, and **every column to the right of an annotation shifted by one.** Fifty-two of 157 rows carry such annotations.

Anchoring the outcome column from the *right* corrects it. The parse then reproduces counsel's own stated total of 22 exclusions — arithmetic agreement with a figure I was not fitting to — and returns **κ = 0.832**.

*The failure was invisible in aggregate: 82.5% agreement and κ = 0.568 are unremarkable numbers. It was found only by reading the disagreements. And the error ran **against** the extraction — had it been accepted, the study would have reported its own method as substantially less accurate than it is. An error in the direction of false modesty is the one least likely to prompt anyone to look again.*

### The check that was too narrow to catch the second instance

The quote-grounding check does a second job: a case in which *every* quotation fails is almost never wholesale fabrication, it is a case paired with the wrong source document. That test found the two *R v Williams* judgments, cross-paired during the corpus rebuild.

It missed the second instance. The two *R v Cameron* judgments were cross-paired the same way, from the same cause, and failed 13 of 15 and 14 of 16 quotations — obviously wrong on inspection, below a threshold set at "every". A rule calibrated on a single example generalised badly.

The replacement does not depend on a threshold: for every file whose name carries a neutral citation, confirm that the judgment text names the court that citation belongs to. Run across the corpus it finds the *Cameron* mis-pairing and nothing else.

*Correcting the pairing moved the headline grounding figure from 92.5% to 93.1%.*

### What the log is evidence of

**Aggregate quality metrics detect none of this.** Not one of the twenty-one would have been caught by a higher confidence threshold, a larger manual sample, or a better model. They are defects of structure rather than of content. The vanished case is the sharpest: the extraction was correct, the judgment was correct, both identifiers were correct, and the case still disappeared.

**Five were found only by checking arithmetic by hand.** "Missing: 0" printed beside "Extracted: 507 of 509". 49 matched out of 50. 493 cases in a 509-case run. 95 rulings parsed from an appendix stating 186. In each the tooling printed a self-contradiction and carried on — and each was caught only because a familiar number happened to look wrong. **Reconciliation totals should be asserted in code, not read by a human hoping to notice.**

**Three separate defects sat in a single parser**, and between them misreported the retrieval-divergence figure, the validation figure, and the composition of two retrieval lists. A component trusted because it has produced sensible output before is a component that has not been tested.

**And the checks need checking.** Eleven of twenty-one were in the verification tooling. That is not an embarrassment to be omitted; it is the strongest part of the argument. Verification code is written quickly, under the assumption that its output will be reassuring, and is rarely tested against a case where it ought to fail.

---

## Part four — what cannot be reproduced

The first version of this study used `claude-sonnet-4-20250514`, in September 2025.

On **30 July 2026** that identifier returned `404 not_found_error`. The model had been retired.

That extraction cannot be reproduced. Not by me, not by a reviewer, not by anyone. Nor can any comparison between that dataset and this one hold the model constant, so the effect of the schema corrections is permanently confounded with the effect of the model change.

This is not a defect better practice would have avoided. It is a property of building research on a commercial product. What I can add to the literature warning about it is a dated instance: **an empirical legal study became irreproducible eleven months after it was conducted, through no act of its author.**

Three responses, all adopted:

- **Pin dated model identifiers.** `claude-sonnet-4-5-20250929`, never a floating alias. An alias reproduces the failure silently, at a moment of the vendor's choosing.
- **Treat the dataset as the citable artefact, not the process.** This inverts the usual preference for publishing code over data, and the inversion is right wherever the code depends on a service you do not control.
- **Publish the instrument.** Weaker than reproducibility. It is what remains available.

A fourth is worth naming although I have not done it: replication against an **open-weight model**, whose weights can be downloaded and archived. That is the only route to a version of this study that stays reproducible indefinitely, and it would answer the corporate-secrecy limb of the black-box objection by inspection rather than by disclosure.

Detail: `[docs/reproducibility.md](docs/reproducibility.md)`.

---

## Part five — results reported here rather than in the paper

Four results are descriptive rather than argumentative, and belong with the data.

### Which factors courts engage, and which way they point

Across the 249 judgments in which the balancing exercise arose:


| s 30(3) factor                                    | Engaged | Of those: favours admission | Neutral | Favours exclusion |
| ------------------------------------------------- | ------- | --------------------------- | ------- | ----------------- |
| (b) nature of the impropriety                     | 90.0%   | 53.1%                       | 8.5%    | 38.4%             |
| (a) importance of right, seriousness of intrusion | 89.2%   | 14.4%                       | 1.4%    | 84.2%             |
| (d) seriousness of the offence                    | 83.5%   | 72.6%                       | 14.9%   | 12.5%             |
| (c) nature and quality of the evidence            | 82.3%   | 87.3%                       | 2.9%    | 9.8%              |
| (e) other investigatory techniques                | 66.3%   | 30.3%                       | 21.8%   | 47.3%             |
| (h) urgency                                       | 57.0%   | 23.9%                       | 35.9%   | 39.4%             |
| (f) alternative remedies                          | 52.6%   | 13.0%                       | 28.2%   | 58.0%             |
| (g) avoiding physical danger                      | 43.8%   | 20.2%                       | 52.3%   | 26.6%             |


**The denominator matters.** Computed across all 509 judgments these engagement rates are roughly 25 points lower, because half the corpus consists of judgments in which no impropriety was found and so no factor could be engaged. That is the kind of thing that should be stated rather than assumed.

The two most consistently addressed factors point in opposite directions. And (c) is the most one-directional provision in the statute: where courts engage it, they hold it favours admission in 179 of 205 cases — the mechanism by which the reliability of evidence becomes a reason to admit it. Worth reading against the legislative history, in which the select committee deleted from that paragraph the words directing attention to whether the evidence was "central to the case of the prosecution", on the express footing that centrality should weigh the other way.

### No trend over time


| Period    | n   | Excluded (strict) |
| --------- | --- | ----------------- |
| 2007–2011 | 58  | 56.9%             |
| 2012–2016 | 81  | 56.8%             |
| 2017–2021 | 70  | 51.4%             |
| 2022–2025 | 40  | 57.5%             |


Annual figures range between 25.0% and 70.6% with no direction, on ten to twenty determinate judgments a year — within what the determinism floor alone would produce. An earlier claim that constitutional protection had strengthened over the period is withdrawn.

The absence is useful. The corpus spans three datable interventions — the Criminal Disclosure Act 2008, the legal aid changes of 2011 to 2013, and the commencement of the Criminal Procedure Act in 2013 — and none produces a visible discontinuity.

### Geography

Court location is recorded for **220 of 220 High Court and 82 of 82 District Court judgments** — every first-instance judgment in the corpus. The Court of Appeal and Supreme Court are single national courts whose judgments carry a file number rather than a registry, so the field does not apply to the other 207. The correct denominator is 302, not 509.


| High Court registry                                 | n      | %         |
| --------------------------------------------------- | ------ | --------- |
| Auckland                                            | 100    | **45.5%** |
| Wellington                                          | 27     | 12.3%     |
| Christchurch                                        | 23     | 10.5%     |
| Rotorua                                             | 9      | 4.1%      |
| Tauranga / Palmerston North                         | 8 each | 3.6%      |
| Dunedin / Timaru / Hamilton                         | 7 each | 3.2%      |
| Nelson                                              | 6      | 2.7%      |
| Whangārei                                           | 5      | 2.3%      |
| Invercargill / Whanganui                            | 4 each | 1.8%      |
| Blenheim, Masterton, Napier, Gisborne, New Plymouth | 1 each | 0.5%      |


Auckland accounts for 45.5% of reported High Court s 30 judgments against roughly a third of the population.

The District Court inverts it — Wellington 18.3%, Auckland 15.9%, then a long tail across 28 registries. Manukau and Waitākere together account for eight reported judgments across nineteen years, which is not a plausible description of the volume of contested admissibility argument in those courts. That is a fact about which District Court judgments reach the databases, not about where applications are made.

Read together: in the court that reports comprehensively, s 30 litigation is concentrated in Auckland well beyond Auckland's population share. In the court that does not, the distribution is flat and thin in exactly the registries where the criminal volume is greatest.

### Precedent networks — withdrawn

An earlier version of the paper included a "precedent velocity" metric: total citations divided by years to first citation. Since almost every significant authority is cited within a year, the denominator was invariably one, and the measure was a citation count presented as a rate. The associated categorisation used keyword matching rather than the extracted fields — the technique this project criticises elsewhere. 

---

## The repository

```
data/
  cases/                509 JSON records, one per judgment (schema 2.0)
  cases.csv             flattened, one row per judgment
  rulings.csv           one row per admissibility ruling (775)
  corpus_manifest.csv   the 509 judgments and their source documents
  README.md             data dictionary, counting conventions, known defects
schema/                 extraction prompt, JSON Schema, what changed and why
validation/             the four checks, in full
code/                   pipeline and verification tooling
docs/                   defect log · retrieval protocol · reproducibility
```

**Before computing anything**, read `[data/README.md](data/README.md)`. Four things matter: the two-layer distinction between what courts decided and what they said; that engagement is recorded separately from direction; that the denominator is 249 and not 251 or 509; and that mixed outcomes move the headline by sixteen points depending on the counting rule you adopt.

### What is not here

**The judgments.** The corpus came from Westlaw New Zealand and the PDFs are subject to the publisher's terms. `[data/corpus_manifest.csv](data/corpus_manifest.csv)` identifies every judgment by citation, name, court and year, so anyone with database access can retrieve the same 509. The extracted records quote from the judgments, which is fair dealing for research and criticism; republishing the documents is a different thing and is not done here.

**An API key.** `[code/.env.example](code/.env.example)` shows the variable name. 

**The September 2025 extraction.** It cannot be published because it cannot be regenerated.

### Provenance


|                                       |                                      |
| ------------------------------------- | ------------------------------------ |
| Model                                 | `claude-sonnet-4-5-20250929`, pinned |
| Temperature                           | 0                                    |
| Schema                                | 2.0                                  |
| Run                                   | 30 July 2026                         |
| Judgments                             | 509                                  |
| Quotations extracted                  | 4,775                                |
| Located verbatim                      | 4,445 (93.1%)                        |
| Grounded in source                    | 4,653 (97.4%)                        |
| Agreement with expert human coding    | 94.9%, κ = 0.832 (n = 137)           |
| Run-to-run variation at temperature 0 | 2% – 10% by field                    |


### Citing

> Thomas Harré, *What a method can see: measuring s 30 of the Evidence Act 2006* (2026). GitHub repository. <[https://github.com/Thomas-Harre/NZBORA-s30-analysis-tool](https://github.com/Thomas-Harre/NZBORA-s30-analysis-tool)>.

A `[CITATION.cff](CITATION.cff)` file is included for automated citation.

### Licence

Code under [MIT](LICENSE-CODE). Data, schema and documentation under [CC BY 4.0](LICENSE-DATA). Quotations from judgments are reproduced for research and criticism; judgments of the New Zealand courts are Crown copyright material which may be reproduced for those purposes.

---

## A closing note

I do not offer any of this as a reason for pessimism about computational methods in legal research. I offer it because the alternative — reporting the findings and not the failures — leaves a reader unable to judge how much weight the findings bear.

The judgment I have formed of these tools in research is the same one I have formed of them in practice. A capable model does work of the standard of a good junior: quick, competent, and requiring supervision by someone who already knows roughly what the answer should look like. It is not yet at the standard of a lead researcher. Twenty-one defects in the course of one careful revision is what that supervision looks like when it is done and written down rather than assumed.

If, as I suspect, you find a twenty-second (or twenty-third), please let me know.

---

[1] Thomas Harré "Unseen breaches, unseen remedies: measuring the exclusionary rule in New Zealand" (forthcoming) Canterbury Law Review.