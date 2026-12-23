# Who needs help after discharge? Predicting 30-day readmission for diabetic patients

A hospital network can offer a post-discharge support programme (nurse follow-up calls, medication review) to only **20% of discharged diabetic patients**. This project builds a model that decides **who gets those places**, and tests whether it does better than the rule the hospital already uses.

**Result:** on a locked test set of 19,773 hospital stays, the model catches **40% of 30-day readmissions** within the 20% capacity, compared with **35%** for the current rule. That is **≈ 6 more readmissions caught per 1,000 discharges** (95% CI 4–8) with the same number of nurses, and an estimated **≈ $430k a year** more net benefit at 20,000 discharges.

![Recall vs programme capacity](reports/fig_recall_vs_capacity.png)

---

## The problem

- **Client question:** "We can enrol 1 in 5 discharged diabetic patients. Who should they be?"
- **Target:** readmitted within 30 days of discharge (`readmitted == "<30"`). 11.4% of stays.
- **Current rule (the incumbent):** rank patients by number of hospital stays in the past year.
- **Success metric:** **recall at 20% capacity**, the share of all readmissions that land in the top 20% of scores. Accuracy is useless here: a model that predicts "nobody" is 89% accurate.

## Data

[Diabetes 130-US Hospitals for Years 1999–2008](https://archive.ics.uci.edu/dataset/296/diabetes+130-us+hospitals+for+years+1999-2008), UCI Machine Learning Repository. Licence **CC BY 4.0**.

> Strack, B. et al. (2014). *Impact of HbA1c Measurement on Hospital Readmission Rates: Analysis of 70,000 Clinical Database Patient Records.* BioMed Research International, 781670.

- 101,766 encounters → **99,340 in the cohort** from 69,987 patients. Patients who died or went to a hospice were removed, because they cannot be readmitted.
- The data is **not** in this repository. `scripts/download_data.py` fetches it.

## Approach

| Step | What and why |
|---|---|
| Cohort rules | Remove impossible cases; turn disguised "unknown" codes into real missing values |
| Features | ICD-9 codes → 9 clinical groups; prior-visit counts; age band → number; medication counts and dose changes |
| **Patient-grouped split** | 80/20 by **patient**, so no person is in both train and test. Test set locked until the very end |
| Validation | 5-fold `StratifiedGroupKFold` (again grouped by patient) |
| Models | Baselines → logistic regression → decision tree → random forest → **gradient boosting** (chosen) |
| Tuning | Randomised search over 5 folds. No measurable gain over defaults, so the simpler model was kept |
| Calibration | Already well calibrated (Brier 0.096): scores can be read as probabilities |
| Decision | Cost model: $15,000 per readmission, $600 per enrolled patient, 25% effectiveness → break-even risk 0.16. Sensitivity tested over cost $400–900 and effectiveness 10–40% |
| Explainability | Permutation importance, partial dependence, per-patient "reason codes" for nurses |
| Fairness | Recall and calibration by race, gender, age band and prior-stay history, with bootstrap intervals |

## Results (locked test set, scored once)

| Metric | Model | Current rule |
|---|---|---|
| **Recall at 20% capacity** | **0.40** (0.38–0.42) | 0.35 (0.33–0.37) |
| Precision at 20% capacity | 0.23 | 0.20 |
| PR-AUC | 0.25 | 0.18 |
| ROC-AUC | 0.68 | 0.61 |
| Readmissions caught per 1,000 discharges | **≈ 46** | ≈ 40 |

Test results match cross-validation (recall 0.39), so there is no sign of overfitting or leakage.

![Net benefit vs share enrolled](reports/fig_net_benefit.png)

## What drives the score

1. **Prior inpatient stays.** Risk roughly doubles from 0 to 5 stays in the past year.
2. **Discharge destination.** Transfers to rehab or another facility raise risk.
3. Then total hospital contacts, insurance type, specialty, main diagnosis, ER visits and age.

**Blind spot:** half of all readmissions are patients with **no prior stays**, and the model catches only ~15% of them. Better data (frailty, social support, follow-up booking) is the next lever, not a fancier algorithm.

## Fairness

Race is never a model input. **There is no meaningful gap by race or gender**, and calibration is within ±0.01 in every group. There **is** an age gap: recall is 0.32 for patients aged 90+ vs 0.39 overall. It comes from the model's reliance on hospital history, not from the age column (removing age changes nothing). The model still beats the current rule in every race, gender and adult age group. Verdict: **acceptable with quarterly monitoring.** Details are in the [model card](reports/model_card.md).

![Recall by group](reports/fig_fairness_recall.png)

## Deliverables

- 📄 [Executive summary (2 pages, for the client)](reports/executive_summary.pdf)
- 🗂️ [Model card (performance, fairness, limitations, monitoring)](reports/model_card.md)
- 📓 [Full analysis notebook](notebooks/readmission_risk.ipynb)

## How to run

```bash
git clone https://github.com/garrickhennessy001-web/readmission-risk.git
cd readmission-risk
python -m venv .venv
.venv\Scripts\activate          # Windows  (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
python scripts/download_data.py # downloads the UCI data into data/raw/
pytest -q                       # 15 tests
```

Then open `notebooks/readmission_risk.ipynb` and run all cells. The hyperparameter search (Stage 11) takes about 13 minutes. Set `RUN_SEARCH = True` in the config cell the first time, then `False` to reuse the saved result.

## Repository map

```
readmission-risk/
├── notebooks/readmission_risk.ipynb   # the full analysis, Stage 01–15
├── src/
│   ├── cohort.py                      # cohort rules and target
│   ├── features.py                    # ICD-9 grouping and feature engineering
│   └── metrics.py                     # recall / precision at capacity
├── tests/                             # pytest tests for src/
├── scripts/download_data.py           # fetches the UCI data
├── reports/                           # executive summary, model card, charts, experiment log
├── requirements.txt
└── README.md
```

## Limitations and next steps

- Data is from 1999–2008 US hospitals and uses ICD-9 codes. The model must be re-validated on current, local data before any real use.
- Programme effectiveness drives the business case. Measure it in a pilot, then re-run the cost model.
- Add frailty, social support, follow-up booking and discharge labs to reach low-history patients.

---

*Built by Garrick Hennessy as a portfolio project. Data © the original authors, used under CC BY 4.0.*
