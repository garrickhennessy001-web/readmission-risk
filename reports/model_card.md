# Model Card — 30-day Readmission Risk (Diabetic Inpatients)

> Fill in each section as the project progresses. Remove the guidance text in *italics* when done.

## 1. Model details
- **Owner / contact:** *name, team*
- **Version / date:** *v0.1, YYYY-MM-DD*
- **Model type:** *e.g. logistic regression / gradient boosting, with calibration*
- **Training code:** `notebooks/readmission_risk.ipynb`

## 2. Intended use
- **Primary use:** score every diabetic inpatient **at the point of discharge** so the highest-risk
  patients can be enrolled in the Care Transitions programme (fixed capacity).
- **Users:** Director of Care Transitions and discharge teams.
- **Out of scope:** *e.g. clinical diagnosis, non-diabetic patients, use after discharge with post-discharge data.*

## 3. Data
- **Source:** UCI *Diabetes 130-US Hospitals for years 1999–2008* (101,766 encounters, 130 hospitals).
- **Target:** `readmitted == "<30"` → 1, otherwise 0.
- **Unit of analysis / leakage controls:** *patient-grouped splits, removal of expired / hospice discharges,
  only features known at discharge, ...*
- **Preprocessing:** *missing values, ICD-9 grouping, encodings, ...*

## 4. Evaluation
| Metric | Rule of thumb | Model | Notes |
|---|---|---|---|
| ROC AUC | | | |
| Average precision (PR AUC) | | | |
| Precision @ capacity | | | |
| Recall @ capacity | | | |
| Brier score (calibration) | | | |

*State the test set, how it was split, and the confidence intervals.*

## 5. Operating point
- **Programme capacity:** *N patients / X % of discharges*
- **Threshold / top-k rule:** *...*
- **Expected readmissions captured per enrolment:** *...*

## 6. Interpretability
- **Global drivers:** *top features and direction of effect*
- **Per-patient reasons:** *how each flag is explained (e.g. top contributing features)*

## 7. Fairness
*Performance (AUC, recall/precision at the operating point, calibration) by race, gender and age band,
with the largest gaps and whether they are material.*

| Group | n | Prevalence | AUC | Recall @ capacity | Precision @ capacity |
|---|---|---|---|---|---|

## 8. Limitations & risks
*Data age (1999–2008), coding practices, missingness (e.g. weight, payer code), unmeasured social factors, ...*

## 9. Recommendations / monitoring
*Retraining cadence, drift checks, subgroup monitoring, human review of flags.*
