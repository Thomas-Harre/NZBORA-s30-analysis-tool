# Validation

Four checks. They test different things.


| File                      | Tests                                                                      | Answer                                                   |
| ------------------------- | -------------------------------------------------------------------------- | -------------------------------------------------------- |
| `quote_verification.md`   | **Accuracy.** Is the extraction reading the judgment or inventing support? | 93.1% verbatim; 97.4% grounded; 2.6% not in the judgment |
| `tamiefuna_comparison.md` | **Accuracy against a human.** Does it agree with expert hand coding?       | 94.9% agreement, κ = 0.832 (n = 137)                     |
| `determinism_floor.md`    | **Reproducibility.** How much does the method disagree with itself?        | 2% – 10% of codings differ between identical runs        |
| `model_comparison.md`     | **Robustness.** Do the findings depend on the model?                       | No detectable effect on the outcome layer                |


---

## Read them in this order

**Start with the determinism floor.** An agreement statistic has no scale without it. Temperature was set to 0, which is often assumed to make extraction deterministic. It does not: re-running the same model over the same 50 judgments gives 90% to 98% agreement depending on the field (κ 0.79 – 0.95). Any finding resting on a difference smaller than that floor is not a finding, and none is drawn in either paper.

**Then the four figures together:**


| Comparison                                 | κ (case disposition) | n       |
| ------------------------------------------ | -------------------- | ------- |
| Extraction against itself                  | 0.95                 | 50      |
| Extraction against Opus 4.5                | 0.95                 | 50      |
| Extraction against Haiku 4.5               | 0.91                 | 50      |
| **Extraction against expert human coding** | **0.832**            | **137** |


The ordering is the expected and correct one. Agreement with a human is *lower* than agreement with another model, because the human comparison is the harder test — it is the only one of the four that speaks to accuracy rather than reproducibility, and it is computed on nearly three times the sample. A study that reported agreement with a second model and called it validation would be reporting the easiest of the four.

---

## What the quote check does, and what it does not

Because every recorded direction must carry a supporting quotation, the proportion of quotations that actually appear in the source judgment measures whether the model is reading or inventing. It is fully automated and runs over the whole corpus, not a sample.

Matching allows for **elision** — a quotation containing an ellipsis is correct if each segment appears in order — and for the **paragraph and footnote markers** that court PDFs interleave into body text. Without those two allowances the figure is 76.2%, and the difference is artefactual: the lower number measures the comparison routine, not the extraction.

The tiers are reported separately because the distinction matters:


|                                                          | Quotations | %         |
| -------------------------------------------------------- | ---------- | --------- |
| Contiguous and verbatim, marked elisions in source order | 4,445      | **93.1%** |
| + marked elisions out of order                           | 4,483      | 93.9%     |
| + unmarked elisions, content present and in sequence     | 4,653      | **97.4%** |
| **Not in the judgment at all**                           | **122**    | **2.6%**  |


**The figure was not driven to 100%, and should not be.** Two of the three steps between 93.1% and 97.4% consist of loosening the test until it stops failing, which measures tolerance rather than fidelity. The residual 2.6% is a real defect that no adjustment to the check can remove. The legitimate route to a higher number is to strengthen the instruction on verbatim capture and re-extract the **whole** corpus — re-extracting only the failures and keeping the better result is fitting the corpus to the test. See `../docs/defect-log.md` D11.

---

## What is not validated

**First-instance material.** The human comparison is against counsel's appendix in *Tamiefuna v R*, which covers Court of Appeal search and seizure rulings. There is no independent human coding of District Court or High Court material. Statements about District Court practice rest on 82 judgments and are unvalidated. This is the largest open gap.

**Sections 30(3)(b) and (c) as engagement flags.** Counsel code (b) as four separate culpability columns and (c) as two columns. A single engagement comparison would require collapsing their scheme into this one, and the collapse would be a judgment call made by the party whose instrument is being tested. Not done.

**Section 30(2)(b).** Not comparable at all. Counsel treat the balance as always in play, which as a matter of law it is, and mark it engaged in 76% of cases; this schema records express invocation, which occurs in 41%. Reported as an agreement statistic it yields κ = 0.078, which would be a false report of failure.

---

## On the benchmark itself

Counsel's appendix is not a gold standard, and the reasons generalise to any hand-coded document used as one.

It was prepared to support a submission by a party. It miscites *R v Ngawhika* as [2016] NZCA 334, which is *Asgedom v R*, the entry immediately above it. Its PDF font mangles ligatures. Its coding is conclusion-laden — the ✓/✗ marks record what the court held about a factor rather than whether the factor was discussed. And one coded judgment is no longer publicly available, the Chief Justice having directed the temporary withdrawal of approximately 750 decisions pending review for unredacted material.

A hand-coded human benchmark is not error-free, is not cleanly machine-readable, and is not guaranteed to remain available. What it is — and what the methodological literature asks for — is independent human coding of overlapping material.