# Data

## Source

The clinical dataset used in this research was provided by **IDIAP Jordi Gol** (Institut Universitari d'Investigació en Atenció Primària), Catalonia, Spain.

- **Size**: 320 multimorbid patients, ~14,000 primary care visits
- **Period**: Longitudinal visit records from Catalan primary care centers
- **Codes**: CIM-10 (diagnoses), ATC-7 (drugs), CIAP-2 (reason for visit), SNOMED (body parts/findings)

## Confidentiality

This data is **not included** in the repository. It is subject to GDPR and the data governance agreement with IDIAP Jordi Gol. Access must be requested directly from IDIAP.

## Expected Format

The algorithms expect a CSV file with the following columns:

| Column | Type | Description |
|--------|------|-------------|
| `Patient_ID` | int | Anonymized patient identifier |
| `Delta` | int | Visit timestamp (days since first visit, per patient) |
| `Codes` | str | Comma-separated list of medical codes for the visit (e.g. `cim10:I10, atc7:C09A`) |

Example row:
```
Patient_ID,Delta,Codes
1,0,"cim10:I10, atc7:C09A, ciap2:K86"
1,15,"cim10:I10, cim10:E11, atc7:A10B"
2,0,"cim10:J44.9, ciap2:R95"
```

## Using Synthetic Data

To run the algorithms without access to the real dataset, use the synthetic datasets in [`tests/data/`](../tests/data/). These are small JSON-formatted datasets used for validation (see [`tests/test_cases.md`](../tests/test_cases.md)).

## Generalization Levels

The filenames of the IDIAP datasets encode the generalization level of medical codes:

- `lvl2` — CIM-10 codes truncated to 2 characters (e.g. `I1` for hypertension group)
- `lvl5` — CIM-10 codes truncated to 5 characters
- The trailing number (e.g. `-2`, `-5`) indicates the ATC-7 drug code generalization level
