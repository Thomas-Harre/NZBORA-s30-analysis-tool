# Agreement with expert human coding

Appendix A to the appellant's submissions in *Tamiefuna v R* SC 40/2024 tabulates Court of Appeal rulings applying s 30 to search and seizure, compiled by hand by counsel. Appendix B states the statistics drawn from it, recording that 186 rulings were considered.

It is an independent, expert, hand-coded analysis of overlapping material, prepared for a different purpose and against a coding scheme arrived at separately. Empirical legal research rarely has one.

Every judgment in the appendix which the search had not returned was retrieved and extracted under schema 2.0, and the results compared case by case. **The extraction was blind to counsel's coding throughout.**

---

## The two schemes converge


| Counsel's column                                        | Schema 2.0 field                             |
| ------------------------------------------------------- | -------------------------------------------- |
| Right is important / Intrusion is serious               | `a_right_importance`                         |
| Deliberate / Reckless / Bad faith / Inadvertent mistake | `b_nature_of_impropriety`                    |
| Evidence critical to Crown case / probative             | `c_nature_quality_of_evidence`               |
| Seriousness favours admissibility                       | `d_seriousness_of_offence`                   |
| Other investigatory techniques available                | `e_other_investigatory_techniques`           |
| Alternative remedies available                          | `f_alternative_remedies`                     |
| Breach necessary to avoid danger                        | `g_avoid_physical_danger`                    |
| Urgent                                                  | `h_urgency`                                  |
| Effective and credible                                  | `s30_2b_balance.effective_credible_justice`  |
| Admissible?                                             | `outcome.admissibility_rulings[].admissible` |


Two practitioners working independently from the same statute arrived at substantially the same instrument, which is some evidence that the instrument follows the statute rather than the researcher.

Two things counsel got right that schema 1.0 did not. Counsel captured **s 30(3)(c)**, which the first schema omitted entirely. And counsel coded at the level of the **ruling**, not the case, which the first schema could not represent.

---

## Results

**Outcome layer**, n = 137:

> **94.9% agreement, Cohen's κ = 0.832.**

**Discourse layer** — whether each factor was engaged:


| Factor                                    | n   | Agreement | κ     |
| ----------------------------------------- | --- | --------- | ----- |
| s 30(3)(a) importance of right            | 138 | 95.7%     | 0.808 |
| s 30(3)(f) alternative remedies           | 90  | 92.2%     | 0.842 |
| s 30(3)(d) seriousness of offence         | 90  | 91.1%     | 0.287 |
| s 30(3)(g) avoiding physical danger       | 90  | 90.0%     | 0.780 |
| s 30(3)(h) urgency                        | 90  | 84.4%     | 0.688 |
| s 30(3)(e) other investigatory techniques | 90  | 84.4%     | 0.653 |


The n varies because the factor-level comparison is restricted to rows carrying no inline annotation, where counsel's remaining columns can be read reliably. See the note on D10 below.

### Two figures that need explanation rather than acceptance

**s 30(3)(d) returns 91.1% agreement at κ = 0.287.** This is the kappa paradox: counsel record the factor as engaged in roughly nine cases in ten, so there is almost no variance for a chance-corrected statistic to work with. The raw agreement is the more informative figure here and the low κ should not be read as poor performance.

**s 30(2)(b) is excluded.** Counsel treat the balancing exercise as always in play, which as a matter of law it is, and mark it engaged in 76% of cases; schema 2.0 records whether the court *expressly invoked* the consideration, which it does in 41%. Reported as an agreement statistic this yields κ = 0.078 at 47.1% agreement. That is a definitional incompatibility, not a disagreement, and reporting it as a failure would be a false report.

**Sections 30(3)(b) and (c) are absent** because counsel code them across four and two columns respectively rather than as single flags. Collapsing their structure into this one would be a judgment call made by the party whose instrument is being tested. A field-level comparison against counsel's own structure is possible and is the obvious extension of this validation.

---

## Aggregate comparison at ruling level

Court of Appeal search and seizure rulings only:


|                                      | Schema 2.0 | Counsel          | Schema 1.0  |
| ------------------------------------ | ---------- | ---------------- | ----------- |
| Rulings                              | 191        | 186              | 185 *cases* |
| Improperly obtained                  | 77.5%      | 61% (114/186)    | 73%         |
| **Admitted, of improperly obtained** | **73.2%**  | **81% (92/114)** | 89%         |
| Excluded, of improperly obtained     | 26.8%      | 19% (22/114)     | 11%         |


Schema 2.0 sits 8 points below counsel; schema 1.0 sat 8 points above. Comparable magnitude, opposite direction.

The impropriety rate is the weaker match — 77.5% against 61%, a 16-point gap. Part of that is a filtering artefact: identifying the search-and-seizure subset used keyword matching, which is the technique this project criticises elsewhere. It should be replaced with the extracted `rights_breached` field before the figure is relied on.

An earlier version of this comparison reported 186 counsel *rulings* against 185 schema 1.0 *cases* and described the variance as −1, which read as near-perfect correspondence. It was comparing different units and the agreement was coincidental.

---

## How this figure was nearly published wrong

The comparison first returned **κ = 0.568**, which would have been reported as the extraction disagreeing materially with expert human coding.

The dominant error was fourteen cases where counsel appeared to record evidence as excluded and the extraction recorded it as admitted. Reading four of them showed the extraction was plainly right.

The cause was column misalignment in the appendix parser: counsel annotate cells inline (`✓ low`, `✓ neutral`), the tokeniser counted the annotation words as values, rows with an annotation produced fifteen tokens instead of fourteen, and truncating to the first fourteen shifted every column to the right of the annotation by one — so the s 30(2)(b) value was read as the admissibility outcome. Fifty-two of 157 rows carry such annotations.

Anchoring the outcome column from the right corrects it. The parse then yields 23 exclusions against counsel's own stated 22 — arithmetic agreement with a figure not fitted to — and returns κ = 0.832.

**The error ran against the extraction.** Had it been accepted, the study would have reported its own method as substantially less accurate than it is. That is an error in the direction of false modesty, which is the direction least likely to prompt anyone to look again. See `../docs/defect-log.md` D6, D9 and D10 — three separate defects in the same parser.

---

## Scope

κ = 0.832 on the outcome variable, and κ between 0.65 and 0.84 on four of the five interpretive factors that can be compared. The pin holds for *what the court decided*, and holds better on *why* than an earlier small-sample estimate suggested.

What it cannot speak to: the 45% of counsel's cases that a differently designed retrieval would not have found, and the District Court and High Court material, for which no independent human coding exists at all.