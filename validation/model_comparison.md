# Inter-extraction agreement

- **sonnet45** — `data\v2_sonnet45\all_cases.json` — 509 cases, schema 2.x
- **haiku45** — `data\smoke_haiku45\all_cases.json` — 50 cases, schema 2.x
- **opus45** — `data\smoke_opus45\all_cases.json` — 50 cases, schema 2.x
- **matched across all runs: 49**

## Agreement by field

`not_engaged` means the extraction recorded the factor as not discussed by
the court — value `na` in schema 1.0, `engaged: false` in 2.0.

| field | sonnet45 vs haiku45 | sonnet45 vs opus45 | haiku45 vs opus45 |
|---|---|---|---|
| case disposition | 96% / κ=0.91 | 98% / κ=0.95 | 94% / κ=0.87 |
| s30(3)(b) nature of impropriety | 63% / κ=0.46 | 80% / κ=0.67 | 78% / κ=0.66 |
| s30(3)(a) importance of right | 67% / κ=0.50 | 84% / κ=0.74 | 61% / κ=0.45 |
| s30(3)(d) seriousness of offence | 80% / κ=0.68 | 94% / κ=0.91 | 76% / κ=0.62 |
| s30(3)(e) other investigatory techniques | 77% / κ=0.65 | 90% / κ=0.83 | 71% / κ=0.57 |
| s30(3)(f) alternative remedies | 81% / κ=0.63 | 92% / κ=0.81 | 88% / κ=0.76 |
| s30(3)(g) avoid physical danger | 88% / κ=0.76 | 81% / κ=0.60 | 79% / κ=0.60 |
| s30(3)(h) urgency | 67% / κ=0.46 | 94% / κ=0.87 | 67% / κ=0.47 |
| s30(2)(b) effective and credible justice | 76% / κ=0.57 | 92% / κ=0.83 | 76% / κ=0.56 |
| s30(3)(c) nature and quality of evidence | 88% / κ=0.79 | 94% / κ=0.90 | 92% / κ=0.87 |

## Principal disagreements

**s30(3)(a) importance of right** — haiku45 vs opus45
       8  haiku45=favours_exclusion  ->  opus45=not_engaged
       5  haiku45=favours_exclusion  ->  opus45=favours_admission
       4  haiku45=favours_admission  ->  opus45=not_engaged
       1  haiku45=neutral  ->  opus45=not_engaged

**s30(3)(b) nature of impropriety** — sonnet45 vs haiku45
      12  sonnet45=not_characterised  ->  haiku45=inadvertent
       1  sonnet45=reckless  ->  haiku45=deliberate
       1  sonnet45=not_characterised  ->  haiku45=deliberate
       1  sonnet45=not_characterised  ->  haiku45=reckless

**s30(3)(a) importance of right** — sonnet45 vs haiku45
       8  sonnet45=not_engaged  ->  haiku45=favours_exclusion
       5  sonnet45=not_engaged  ->  haiku45=favours_admission
       1  sonnet45=not_engaged  ->  haiku45=neutral
       1  sonnet45=favours_admission  ->  haiku45=favours_exclusion

**s30(3)(h) urgency** — sonnet45 vs haiku45
      11  sonnet45=not_engaged  ->  haiku45=favours_admission
       3  sonnet45=favours_exclusion  ->  haiku45=neutral
       2  sonnet45=neutral  ->  haiku45=favours_admission

**s30(3)(h) urgency** — haiku45 vs opus45
      10  haiku45=favours_admission  ->  opus45=not_engaged
       3  haiku45=neutral  ->  opus45=favours_exclusion
       2  haiku45=favours_admission  ->  opus45=neutral
       1  haiku45=not_engaged  ->  opus45=favours_admission

**s30(3)(e) other investigatory techniques** — haiku45 vs opus45
       3  haiku45=favours_admission  ->  opus45=neutral
       3  haiku45=favours_admission  ->  opus45=not_engaged
       2  haiku45=favours_exclusion  ->  opus45=not_engaged
       2  haiku45=favours_exclusion  ->  opus45=neutral

**s30(3)(d) seriousness of offence** — haiku45 vs opus45
       5  haiku45=favours_admission  ->  opus45=not_engaged
       2  haiku45=neutral  ->  opus45=favours_admission
       2  haiku45=favours_admission  ->  opus45=neutral
       2  haiku45=favours_admission  ->  opus45=favours_exclusion

**s30(2)(b) effective and credible justice** — sonnet45 vs haiku45
       7  sonnet45=not_engaged  ->  haiku45=favours_admission
       2  sonnet45=favours_admission  ->  haiku45=not_engaged
       2  sonnet45=not_engaged  ->  haiku45=favours_exclusion
       1  sonnet45=neutral  ->  haiku45=favours_admission

**s30(2)(b) effective and credible justice** — haiku45 vs opus45
       7  haiku45=favours_admission  ->  opus45=not_engaged
       3  haiku45=favours_exclusion  ->  opus45=not_engaged
       1  haiku45=favours_admission  ->  opus45=neutral
       1  haiku45=not_engaged  ->  opus45=favours_admission

**s30(3)(b) nature of impropriety** — haiku45 vs opus45
       6  haiku45=inadvertent  ->  opus45=not_characterised
       1  haiku45=deliberate  ->  opus45=reckless
       1  haiku45=deliberate  ->  opus45=not_characterised
       1  haiku45=negligent|reckless  ->  opus45=reckless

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