# Validation Test Cases — Synthetic Datasets

These test cases were used to validate the correctness of both the apriori-like and patient-oriented algorithm implementations against manually verified results. All tests use `minSup=65%`, `minConf=75%`.

The synthetic datasets are in `tests/data/`. The commands below reference the prototype scripts (`obtain_rules.py`, `obtain_rules_interval.py`) used during development; the production equivalents are `src/apriori_like.py` and `src/patient_oriented.py`.

---

## Test Cases

| Test | Steps (p) | Time constraint | Dataset | Command |
|------|-----------|----------------|---------|---------|
| 1 | 2 | t=10 (exact) | dataset_1 | `obtain_rules_interval.py 0.65 0.75 'synthetic_dataset_1.json' '(10,10),'` |
| 2 | 2 | t=5 (exact) | dataset_1 | `obtain_rules_interval.py 0.65 0.75 'synthetic_dataset_1.json' '(5,5),'` |
| 3 | 2 | t=15 (exact) | dataset_1 | `obtain_rules_interval.py 0.65 0.75 'synthetic_dataset_1.json' '(15,15),'` |
| 4 | 3 | t=(10,10) exact | dataset_1 | `obtain_rules_interval.py 0.65 0.75 'synthetic_dataset_1.json' '(10,10),(10,10)'` |
| 5 | 3 | t=(5,5) exact | dataset_1 | `obtain_rules_interval.py 0.65 0.75 'synthetic_dataset_1.json' '(5,5),(5,5)'` |
| 6 | 3 | t=(5,10) exact | dataset_1 | `obtain_rules_interval.py 0.65 0.75 'synthetic_dataset_1.json' '(5,5),(10,10)'` |
| 7 | 3 | t=(10,5) exact | dataset_1 | `obtain_rules_interval.py 0.65 0.75 'synthetic_dataset_1.json' '(10,10),(5,5)'` |
| 8 | 3 | T=[5,10] interval | dataset_1 | `obtain_rules_interval.py 0.65 0.75 'synthetic_dataset_1.json' '(5,10),'` |
| 8.2 | 3 | T=[5,10] interval (n=12) | dataset_2 | `obtain_rules_interval.py 0.65 0.75 'synthetic_dataset_2.json' '(5,10),'` |
| 9 | 3 | T=[5,15] interval | dataset_1 | `obtain_rules_interval.py 0.65 0.75 'synthetic_dataset_1.json' '(5,15),'` |
| 10 | 3 | T=[5,10],[5,10] | dataset_1 | `obtain_rules_interval.py 0.65 0.75 'synthetic_dataset_1.json' '(5,10),(5,10)'` |
| 11 | 4 | t=(10,10,10) exact | dataset_1 | `obtain_rules_interval.py 0.65 0.75 'synthetic_dataset_1.json' '(10,10),(10,10),(10,10)'` |
| 12 | 4 | T=[9,10],[9,10],[9,10] | dataset_1 | `obtain_rules_interval.py 0.65 0.75 'synthetic_dataset_1.json' '(9,10),(9,10),(9,10)'` |
| 13 | 4 | T=[9,10],[9,10],[5,10] | dataset_1 | `obtain_rules_interval.py 0.65 0.75 'synthetic_dataset_1.json' '(9,10),(9,10),(5,10)'` |
| 14 | 5 | t=(2,1,2,1) exact | dataset_3 | `obtain_rules_interval.py 0.65 0.75 'synthetic_dataset_3.json' '(2,2),(1,1),(2,2),(1,1)'` |
| 15 | 5 | T=[1,1],[1,2],[1,3],[1,2] | dataset_3 | `obtain_rules_interval.py 0.65 0.75 'synthetic_dataset_3.json' '(1,1),(1,2),(1,3),(1,2)'` |
