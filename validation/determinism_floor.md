# Inter-extraction agreement

- **sonnet45_run1** — `data/v2_sonnet45/all_cases.json` — 509 cases, schema 2.x
- **sonnet45_run2** — `data/floor_b/all_cases.json` — 50 cases, schema 2.x
- **matched across all runs: 50**

## Agreement by field

`not_engaged` means the extraction recorded the factor as not discussed by
the court — value `na` in schema 1.0, `engaged: false` in 2.0.

| field | sonnet45_run1 vs sonnet45_run2 |
|---|---|
| case disposition | 98% / κ=0.95 |
| s30(3)(b) nature of impropriety | 92% / κ=0.86 |
| s30(3)(a) importance of right | 94% / κ=0.90 |
| s30(3)(d) seriousness of offence | 92% / κ=0.87 |
| s30(3)(e) other investigatory techniques | 98% / κ=0.97 |
| s30(3)(f) alternative remedies | 96% / κ=0.90 |
| s30(3)(g) avoid physical danger | 94% / κ=0.87 |
| s30(3)(h) urgency | 96% / κ=0.91 |
| s30(2)(b) effective and credible justice | 90% / κ=0.79 |
| s30(3)(c) nature and quality of evidence | 94% / κ=0.90 |

## Principal disagreements

**s30(2)(b) effective and credible justice** — sonnet45_run1 vs sonnet45_run2
       4  sonnet45_run1=favours_admission  ->  sonnet45_run2=not_engaged
       1  sonnet45_run1=not_engaged  ->  sonnet45_run2=favours_admission

**s30(3)(b) nature of impropriety** — sonnet45_run1 vs sonnet45_run2
       2  sonnet45_run1=inadvertent  ->  sonnet45_run2=not_characterised
       2  sonnet45_run1=not_characterised  ->  sonnet45_run2=inadvertent

**s30(3)(d) seriousness of offence** — sonnet45_run1 vs sonnet45_run2
       2  sonnet45_run1=neutral  ->  sonnet45_run2=favours_admission
       1  sonnet45_run1=favours_admission  ->  sonnet45_run2=not_engaged
       1  sonnet45_run1=neutral  ->  sonnet45_run2=favours_exclusion

**s30(3)(a) importance of right** — sonnet45_run1 vs sonnet45_run2
       1  sonnet45_run1=favours_exclusion  ->  sonnet45_run2=not_engaged
       1  sonnet45_run1=favours_exclusion  ->  sonnet45_run2=neutral
       1  sonnet45_run1=not_engaged  ->  sonnet45_run2=favours_exclusion

**s30(3)(g) avoid physical danger** — sonnet45_run1 vs sonnet45_run2
       1  sonnet45_run1=neutral  ->  sonnet45_run2=favours_admission
       1  sonnet45_run1=favours_exclusion  ->  sonnet45_run2=neutral
       1  sonnet45_run1=favours_admission  ->  sonnet45_run2=not_engaged

**s30(3)(c) nature and quality of evidence** — sonnet45_run1 vs sonnet45_run2
       1  sonnet45_run1=favours_admission  ->  sonnet45_run2=not_engaged
       1  sonnet45_run1=not_engaged  ->  sonnet45_run2=favours_admission
       1  sonnet45_run1=favours_admission  ->  sonnet45_run2=favours_exclusion

**s30(3)(f) alternative remedies** — sonnet45_run1 vs sonnet45_run2
       1  sonnet45_run1=favours_admission  ->  sonnet45_run2=favours_exclusion
       1  sonnet45_run1=favours_exclusion  ->  sonnet45_run2=neutral

**s30(3)(h) urgency** — sonnet45_run1 vs sonnet45_run2
       1  sonnet45_run1=not_engaged  ->  sonnet45_run2=favours_admission
       1  sonnet45_run1=favours_exclusion  ->  sonnet45_run2=neutral

**case disposition** — sonnet45_run1 vs sonnet45_run2
       1  sonnet45_run1=all_admitted  ->  sonnet45_run2=mixed

**s30(3)(e) other investigatory techniques** — sonnet45_run1 vs sonnet45_run2
       1  sonnet45_run1=neutral  ->  sonnet45_run2=not_engaged

## Reading this

These figures measure **reproducibility**, not correctness. Two runs can
agree and both be wrong; Ziems et al (2024) find LLM errors cluster in
confident predictions and that models show high internal agreement even
when inaccurate. A high kappa supports a claim that the extraction is
stable, not that it is right. Accuracy requires the random-sample human
audit, reported separately.

Where three runs are supplied as v1/model-A, v2/model-A and v2/model-B,
the v2-A vs v1-A column isolates the **schema** effect and the v2-B vs
v2-A column isolates the **model** effect. Read them together: a large
schema effect beside a small model effect means the corrected coding
definitions, not the model upgrade, are what moved the findings.

s30(3)(c) has no schema 1.0 counterpart — it was absent from the original
extraction entirely — so any column involving a v1 run shows no data for it.