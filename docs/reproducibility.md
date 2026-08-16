# Reproducibility

What can be re-run, what cannot, and why.

---

## The failure

The first version of this study reported an extraction performed in September 2025 using `claude-sonnet-4-20250514`.

On **30 July 2026** that model identifier returned `404 not_found_error`. It had been retired.

**The September 2025 extraction cannot be reproduced.** Nor can any comparison between that dataset and the current one hold the model constant, so the effect of the schema corrections cannot be separated from the effect of the model change. That confound is permanent and no design would have removed it after the fact.

This is not a defect that better practice would have avoided. It is a property of building research on a commercial product. Kristensen-McLachlan and colleagues identify it in the abstract of their evaluation: closed-source models create difficulties for "transparency, reproducibility, cost, and data protection".[^1] What this project adds is a dated instance rather than a warning. An empirical legal study became irreproducible **eleven months** after it was conducted, through no act of its author.

## A related failure

The committed JSON validation schema did not match 292 of the 509 records. It required fields present only in records produced under a later prompt revision, and the earlier records were never re-validated against it. The `is_valid` flags stored in the dataset were therefore produced by a schema version no longer in the repository.

Repairing the schema to accept both record shapes reproduces the original result exactly — 507 valid, 2 invalid — which confirms the diagnosis. But for a period the study's own data-quality metadata could not be reproduced from the code said to have produced it.

## What has been done about it

**Model identifiers are pinned to dated builds.** `claude-sonnet-4-5-20250929`, not `claude-sonnet-4-5` and not `latest`. A floating alias reproduces the failure silently, at a moment of the vendor's choosing rather than the researcher's.

**The extracted dataset is treated as the citable artefact, not the process.** The process cannot be guaranteed to run again; the dataset can be archived. This inverts the usual preference in computational research for publishing code over data, and the inversion is correct wherever the code depends on a service the researcher does not control.

**The instrument is published.** `schema/extraction_prompt_v2.txt` and `schema/case_schema_v2.json` let a reader evaluate the instrument even if they cannot re-run it. That is weaker than reproducibility, but it is what remains available.

## What has not been done

**An open-weight replication.** Running the same corpus through a model whose weights can be downloaded and archived is the only route to a version of this study that remains reproducible indefinitely. It would also answer the corporate-secrecy limb of the black-box objection by inspection rather than by disclosure. I think it is the piece of methodological work most worth doing next.

## Practical note

`code/` will run against a current model and will produce a dataset. It will not produce *this* dataset, and it will not produce the September 2025 dataset. Between 2% and 10% of codings differ between two runs of the same model on the same input at temperature 0 — see `../validation/determinism_floor.md`. A re-run is a new observation, not a check.

[^1]: Ross Deans Kristensen-McLachlan and others "Are Chatbots Reliable Text Annotators? Sometimes" (2025) 4 PNAS Nexus pgaf069.