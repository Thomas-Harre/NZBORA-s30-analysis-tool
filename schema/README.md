# Schema

| File | |
|---|---|
| `extraction_prompt_v2.txt` | The prompt supplied to the model with the full text of each judgment. |
| `case_schema_v2.json` | JSON Schema for a case record, with field-level notes and the observed enums. |
| `extraction_prompt_v1_superseded.txt` | The first version, published for comparison. Do not use. |

---

## Two design decisions

**Engagement is recorded separately from conclusion.**

```json
"d_seriousness_of_offence": {
  "engaged": true,
  "direction": "favours_admission",
  "quote": "…verbatim passage from the judgment…",
  "note": null
}
```

`engaged` records whether the court discussed the factor at all. `direction` records which way the court said it pointed, and is null where the factor was not engaged.

A factor the court never mentioned is a different datum from a factor the court weighed and rejected. Version 1 of this schema recorded both on a single three-valued scale, and the conflation produced two artefacts in the earlier version of the study: an apparent finding that invoking the s 30(2)(b) consideration was associated with 73% admission and not invoking it with 0% (the 0% was in fact the rate for cases where the court held the consideration did *not* favour admission), and a "seriousness override" of 77% against 23% which on separation resolves into a weaker and more interesting relationship.

**Every direction must rest on a verbatim quotation.** The model is instructed that where it cannot locate a supporting passage, the factor must be recorded as not engaged. This is the decision that makes the exercise auditable: the proportion of quotations that actually appear in the source can then be measured automatically over the whole corpus rather than a sample. See `../validation/quote_verification.md`.

**The unit of record is the admissibility ruling, not the case.** `outcome.admissibility_rulings` is an array. Appellate judgments frequently rule on several categories of evidence separately — one Supreme Court judgment in this corpus contains twelve rulings. Version 1 forced one verdict per case at first instance, so the 41 mixed judgments had nowhere to go.

---

## What changed from version 1

| | v1 | v2 |
|---|---|---|
| s 30(3)(c) nature and quality of the evidence | **absent** | recorded |
| "Effective and credible system of justice" | filed among the s 30(3) factors | in `s30_2b_balance`, where it belongs |
| Factor coding | one three-valued scale, conflating engagement and direction | `engaged` and `direction` recorded separately |
| Unit of record | one verdict per case at first instance, an array on appeal | an array throughout |
| Procedural posture | not recorded | `is_appeal`, `appellant`, `lower_court_ruling_on_admissibility`, `disposition_of_appeal` |
| s 30(2)(a) threshold finding | not recorded separately | `s30_2a_impropriety_finding`, with the s 30(5) basis |
| Confidence | model's figure discarded and overwritten | model's figure preserved; the completeness ratio renamed and documented |
| Citations | synthetic placeholder could overwrite the original | preserved verbatim |
| max_tokens | 4,000 | 16,000 |
| Temperature | 0.1 | 0 |

Every one of those changes was made because something had gone wrong. See `../docs/defect-log.md` A1–A5.

---

## A note on prompt design

An early version of the prompt gave disproportionate prominence to the s 30(2)(b) requirement to take proper account of "the need for an effective and credible system of justice" — capitalising it and attaching a dedicated explanatory note. Since the frequency with which courts invoke that consideration is one of the things the study measures, a prompt that emphasises it risks producing the finding it is meant to test.

The prompt was revised to restate s 30(2) in the statute's own proportions, and the filing rule for that field was made explicit as carrying no implication about weight or frequency.

The general point transfers. In a conventional coding manual the risk of priming a human coder is well understood. It applies with at least equal force to a prompt, which is a coding manual addressed to a reader who is unusually attentive to emphasis.

---

## Known schema defect

`evidence_details.evidence_categories` and `s30_3_factors.b_nature_of_impropriety.characterisation` were not constrained to a closed vocabulary, and both have collected values outside the intended set. See `../data/README.md` and `../docs/defect-log.md` A7. A schema that permits free text in a categorical field will collect free text.
