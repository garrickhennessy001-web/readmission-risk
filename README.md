# Readmission Risk — Diabetic Inpatients

Predicting **30-day readmission** at the point of discharge to prioritise enrolment in the
**Care Transitions programme**.

## Problem

The Director of Care Transitions needs a statistically sound, interpretable risk model that scores every
diabetic inpatient **at discharge, using only information available at that moment**. The model must:

1. **Rank** patients well enough to fill a programme with **fixed capacity**;
2. **Beat the current rule of thumb**;
3. Give a **human-readable reason** for every flag;
4. Be shown **not to work materially worse for any demographic group**.

Deliverables: a classification model, an enrolment recommendation given capacity, and advice on the
factors that drive readmission risk and what the hospital should do about them.

## Data

[UCI — Diabetes 130-US Hospitals for years 1999–2008](https://archive.ics.uci.edu/dataset/296/diabetes+130-us+hospitals+for+years+1999-2008):
101,766 encounters from 130 US hospitals, 50 columns. Target: `readmitted == "<30"`.

Raw data is **not committed**. Fetch it with `scripts/download_data.py` (see below).

## Approach

*To be completed as the project progresses.* Outline:

- [ ] Data audit: missingness, duplicates, multiple encounters per patient
- [ ] Leakage control: features available at discharge only; patient-grouped train/test split
- [ ] Baselines: majority class and the current rule of thumb
- [ ] Models: logistic regression → tree ensembles; cross-validated tuning
- [ ] Calibration and operating point at programme capacity
- [ ] Interpretability: global drivers and per-patient reasons
- [ ] Fairness audit across race, gender and age

## Results

*To be completed.* Headline metrics vs. the rule of thumb, precision/recall at capacity, fairness summary.
See [`reports/model_card.md`](reports/model_card.md) and `reports/executive_summary.pdf`.

## Repository structure

```
readmission-risk/
├── README.md                  # problem, approach, results, how to run
├── requirements.txt           # pinned versions
├── .gitignore
├── data/
│   ├── raw/                   # diabetic_data.csv, IDS_mapping.csv · never edited
│   └── processed/             # anything we write out
├── notebooks/
│   └── readmission_risk.ipynb # main analysis notebook
├── src/                       # functions promoted out of the notebook
├── reports/
│   ├── figures/
│   ├── executive_summary.pdf  # (to be produced)
│   └── model_card.md
└── scripts/
    └── download_data.py       # fetches and unzips the UCI file
```

## How to run

```bash
# 1. Create and activate a virtual environment
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS / Linux

# 2. Install pinned dependencies
python -m pip install -r requirements.txt

# 3. Download the data into data/raw/
python scripts/download_data.py

# 4. Open the notebook
jupyter lab notebooks/readmission_risk.ipynb
```
