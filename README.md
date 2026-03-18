# Extended Temporal Association Rules for Multimorbid Patients

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![License](https://img.shields.io/badge/License-MIT-green)
[![Thesis](https://img.shields.io/badge/Thesis-PDF-red)](docs/thesis.pdf)
[![Presentation](https://img.shields.io/badge/Slides-PDF-orange)](docs/presentation.pdf)
[![Paper](https://img.shields.io/badge/Paper-BMC%20Medical%20Informatics-brightgreen)](https://doi.org/10.1186/s12911-023-02287-0)

Patients with multiple chronic conditions generate complex, longitudinal clinical histories that standard association rules fail to capture, since they treat each visit in isolation and ignore the temporal order of clinical events. This project mines **sequential clinical patterns** from primary care EHR data, finding rules of the form:

> X₁ ⟹ X₂ ⟹ ... ⟹ Xₙ

where each Xᵢ is a set of clinical events (diagnoses, drugs, symptoms, body findings) and each arrow enforces a configurable time interval between visits. Two formulations are provided, built on the Apriori framework extended with a temporal dimension ([Zhan Li et al.](https://doi.org/10.1109/FSKD.2017.8392995)), and validated on coded EHR data (CIM-10, ATC-7, CIAP-2, SNOMED) from a Catalan primary care cohort.

Master's Thesis — Universitat Politècnica de Catalunya (UPC), 2022
**Author**: Marcel Pons Cloquells · **Supervisors**: Alicia Ageno & Neus Català

---

## Publications & Documents

| | |
|--|--|
| **Journal Article** | Ageno A., Català N. & Pons M. — [*Acquisition of temporal patterns from electronic health records: an application to multimorbid patients*](https://doi.org/10.1186/s12911-023-02287-0) — **BMC Medical Informatics and Decision Making**, 2023, 23:189 |
| **Master's Thesis** | Pons M. — *Acquisition of Medical Patterns (II)* — UPC, 2022 — [PDF](docs/thesis.pdf) |
| **Presentation** | Defense slides — [PDF](docs/presentation.pdf) |

---

## Algorithms

The two formulations differ in **what counts as one occurrence of a rule**, which has major practical implications when patients have very different visit frequencies.

|  | Apriori-Like | Patient-Oriented |
|--|--|--|
| **Counting unit** | Each visit pair matching the rule | Each patient matching the rule (at most once) |
| **Support** | occurrences(rule) / total eligible visit gaps | patients(rule) / total patients meeting temporal condition |
| **Concrete example** | Patient A shows A→B across 10 visits → counts as **10** | Same patient A → counts as **1** |
| **Best for** | Measuring how *frequently* a pattern recurs | Measuring how *prevalent* a pattern is across the population |
| **Risk** | Results dominated by high-frequency patients | Lower sensitivity on small datasets |

Both support:
- Variable number of temporal steps (X₁ ⟹ X₂, X₁ ⟹ X₂ ⟹ X₃, ...)
- Configurable time intervals per step (exact gap or range `[min, max]` in days)
- Adjustable generalization level of medical codes (CIM-10, ATC-7)
- Filtering of rules by clinical category (short-term, mid-term, long-term conditions)

---

## Installation

```bash
pip install -r requirements.txt
```

---

## Usage

Run from the `src/` directory:

```bash
cd src/

# Apriori-Like
python apriori_like.py <minSup> <minConf> '<dataset_path>' '<time_constraint>'

# Patient-Oriented
python patient_oriented.py <minSup> <minConf> '<dataset_path>' '<time_constraint>'
```

### Parameters

| Parameter | Type | Range | Description |
|-----------|------|-------|-------------|
| `minSup` | float | [0, 1] | Minimum support threshold |
| `minConf` | float | [0, 1] | Minimum confidence threshold |
| `dataset_path` | str | — | Path to input CSV (see [data/README.md](data/README.md) for format) |
| `time_constraint` | str | — | Time intervals as a tuple string (see examples below) |

**Time constraint format:**
- Single step, exact gap: `'(10,)'` → gap must be exactly 10 days
- Single step, interval: `'(5,15),'` → gap must be between 5 and 15 days
- Multiple steps: `'(5,10),(1,30)'` → step 1: 5–10 days, step 2: 1–30 days

### Examples

```bash
# 2-step rules: gap between 1 and 10 days; minSup=30%, minConf=30%
python apriori_like.py 0.3 0.3 '../data/datasets/input.csv' '(1,10),'

# 3-step rules: two intervals of 1–10 days each
python apriori_like.py 0.3 0.3 '../data/datasets/input.csv' '(1,10),(1,10)'

# Patient-oriented, 2-step, interval 5–20 days; minSup=50%, minConf=65%
python patient_oriented.py 0.5 0.65 '../data/datasets/input.csv' '(5,20),'
```

### Optional Flags

Filter rules to only those with a specific CIM-10 diagnosis as the final consequent:

```bash
python apriori_like.py 0.3 0.3 '../data/datasets/input.csv' '(1,10),' -longTerm
python apriori_like.py 0.3 0.3 '../data/datasets/input.csv' '(1,10),' -midTerm
python apriori_like.py 0.3 0.3 '../data/datasets/input.csv' '(1,10),' -shortTerm
python apriori_like.py -h  # full help
```

---

## Output Format

Results are saved as CSV to `src/apriori_like_outputs/` or `src/patient_oriented_outputs/`, named by parameters (e.g., `0.3-0.3-((1, 10),).csv`).

| Column | Description |
|--------|-------------|
| `rule` | Rule in coded form: `cim10:I10 -> atc7:C09A -> cim10:E11` |
| `rule_translated` | Human-readable: `Essential hypertension -> ACE inhibitors -> Type 2 diabetes` |
| `support` | Fraction of eligible occurrences/patients matching the full rule |
| `confidence` | P(consequent \| antecedent, time constraint) |
| `lift` | Support / (support_antecedent × support_consequent) |
| `leverage` | Observed co-occurrence minus expected under independence |
| `ruleRespectConsequent` | P(rule \| consequent occurs) — recall-like metric |
| `average_gap` | Mean observed time gap between steps (days) |

---

## Data & Privacy

The algorithms were validated on the **IDIAP Jordi Gol** primary care dataset: 320 multimorbid patients with ~14,000 primary care visits in Catalonia, Spain.

**This dataset is not included in this repository.** It is subject to GDPR and a data governance agreement with IDIAP Jordi Gol. In the research, all patient identifiers were pseudonymized — each patient is represented by an anonymous integer ID — and no directly identifying information (name, address, date of birth) was used at any stage. The algorithms operate solely on coded clinical events (CIM-10, ATC-7, CIAP-2, SNOMED) and relative time deltas between visits.

See [data/README.md](data/README.md) for the expected input format and how to reproduce results using the included synthetic datasets.

---

## Validation

- **Synthetic datasets**: 15 test cases with manually verified results (`tests/test_cases.md`)
- **Physician evaluation**: 3 physicians evaluated selected multi-step rules for correctness and clinical relevance
- **Inter-rater agreement**: Fleiss' Kappa computed via `src/fleiss_kappa.py` — run as:
  ```bash
  python src/fleiss_kappa.py path/to/evaluation.xlsx
  ```
- **Results summary**: Apriori-like achieved 66% correct, 63% clinically relevant rules in physician consensus

---

## Repository Structure

```
.
├── src/                        # Production algorithms
│   ├── apriori_like.py         # Algorithm 1: frequency-based
│   ├── patient_oriented.py     # Algorithm 2: prevalence-based
│   ├── fleiss_kappa.py         # Inter-rater agreement (Fleiss' Kappa)
│   ├── interesting_diagnoses.txt  # CIM-10 codes by clinical horizon
│   ├── mappings/               # Medical code → readable text translations
│   ├── apriori_like_outputs/   # Runtime output directory (gitignored CSVs)
│   └── patient_oriented_outputs/
├── data/                       # Data directory (patient CSVs not committed)
│   ├── README.md               # Data format and access instructions
│   └── datasets/               # Place input CSVs here (gitignored)
├── tests/
│   ├── test_cases.md           # 15 validated test cases on synthetic data
│   ├── support_refact_paper.py # Reference support metric from source paper
│   └── data/                   # Public synthetic datasets (safe to use)
├── notebooks/
│   ├── 01-eda-preprocessing.ipynb
│   └── 02-eda-transformation.ipynb
├── docs/
│   ├── thesis.pdf              # Full Master's Thesis (UPC, 2022)
│   └── presentation.pdf        # Defense presentation slides
└── requirements.txt
```

---

## Citation

If you use this work, please cite the journal article:

```bibtex
@article{ageno2023temporal,
  author  = {Ageno, Alicia and Català, Neus and Pons, Marcel},
  title   = {Acquisition of temporal patterns from electronic health records:
             an application to multimorbid patients},
  journal = {BMC Medical Informatics and Decision Making},
  year    = {2023},
  volume  = {23},
  number  = {189},
  doi     = {10.1186/s12911-023-02287-0},
  url     = {https://doi.org/10.1186/s12911-023-02287-0}
}
```

The underlying Master's Thesis:

```bibtex
@mastersthesis{pons2022temporal,
  author  = {Pons Cloquells, Marcel},
  title   = {Acquisition of Medical Patterns (II)},
  school  = {Universitat Politècnica de Catalunya},
  year    = {2022},
  type    = {Master's Thesis in Data Science},
  note    = {Supervisors: Alicia Ageno and Neus Català}
}
```

---

## License

This project is licensed under the MIT License — see [LICENSE](LICENSE).
