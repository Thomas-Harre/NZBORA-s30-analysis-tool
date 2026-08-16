# Retrieval protocol

The search, in enough detail to be re-run. This is published because the study's central methodological finding is that two competent retrievals of the same material overlapped by 55%, and a finding of that kind is worthless unless the retrieval it describes can be inspected.

---

## The query

| | |
|---|---|
| Database | Westlaw New Zealand |
| Method | Citing references to s 30, Evidence Act 2006 |
| Date range | 1 January 2007 – 1 September 2025 |
| Courts | District Court, High Court, Court of Appeal, Supreme Court |
| Refinement | Results filtered on the presence of the string `New Zealand Bill of Rights Act` |
| Returned | 606 judgments |
| Removed on manual review | 97 |
| **Final corpus** | **509 judgments** |

Section 30 of the Evidence Act 2006 commenced on 1 August 2007. The range begins on 1 January 2007 to capture any judgment applying the provision before commencement or discussing it in transition.

## Manual refinement

Ninety-seven judgments were removed after reading. The criteria:

- **s 30 mentioned only incidentally** — most often a reference to s 30(5) in passing, or a citation of s 30 in a list of provisions, without any admissibility analysis.
- **Proceeding not criminal** — s 30 applies to a "criminal proceeding" (s 30(1)); civil matters in which the provision was discussed by analogy were excluded.

No judgment was removed because of its outcome, its court, or its date.

## What the query does not return

The string filter is the design decision that makes the query reproducible, and it is also the decision that determines the boundary of the corpus. A judgment can apply s 30 to a s 21 breach while referring only to "the Bill of Rights", or "NZBORA", or simply to the section number. Such a judgment is not returned.

The scale of this was measured against an independent retrieval — appendix A to the appellant's submissions in *Tamiefuna v R* SC 40/2024, a table of Court of Appeal rulings applying s 30 to search and seizure, compiled by hand by counsel.

| | n | % |
|---|---:|---:|
| Counsel's cases returned by this query | 81 | 55% |
| Never returned; retrieved separately for the comparison | 59 | 40% |
| Not located | 7 | 5% |
| Excluded by manual refinement | **0** | **0%** |

The entire divergence occurred at retrieval. None of counsel's cases was removed by the refinement described above.

Cases in counsel's appendix that this query did not return include *Finau v R*, *Sellars v R*, *Wilkie v R*, *Gaitau v R*, *Naketoa v R*, *Capper v R*, *Beanland v R*, *Makaea v R*, *Noor v R*, *Kalekale v R*, *Erasmus v R* and *Duncan v R*.

## Why the sets diverge

Counsel assembled their sample **qualitatively** — locating candidate material and reading each judgment to decide whether it met the inclusion criteria. This corpus was assembled **quantitatively**, so that the query could be reproduced exactly by a second researcher.

Neither method failed. They are different instruments and they return different populations. The evidence for that reading is that the two agree closely on the cases they both found: on the shared cases, agreement on the admissibility outcome is 94.9% at κ = 0.832. High agreement on shared cases alongside substantially different inclusion is the signature of two sound methods with different boundaries, not of one search going wrong.

*Mawhinney* illustrates where the boundary sits, and is instructive because it *was* returned: both the District Court and Court of Appeal decisions are in the corpus.[^1] So the query does find appellate search and seizure cases when the string is present.

A second contributor cannot be excluded: incomplete database coverage of citing references, independent of the search terms. Jochelson and Murchison report a Canadian dataset of 100 cases becoming roughly 300 four years later, with "major discrepancies between *whole population* samples".[^2]

## Not done

The search has **not** been re-run without the string filter. Doing so would isolate how much of the divergence a single search-term decision accounts for, and it is the obvious next step. It is recorded here as undone rather than as a limitation, because it is remediable and cheap.

Nor has the search been run across a second database.

[^1]: *Auckland Council v Mawhinney* [2019] NZDC 2004; *Mawhinney v Auckland Council* [2019] NZCA 313.
[^2]: Richard Jochelson and Melanie Janelle Murchison (2016) 58 Can J Crim & Crim Just 110 at 114.
