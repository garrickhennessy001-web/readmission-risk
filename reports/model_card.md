# Model Card – 30-Day Readmission Risk (Diabetic Inpatients)

*Format follows Mitchell et al. (2019), "Model Cards for Model Reporting".*

## 1. Model details
| | |
|---|---|
| **Model** | Gradient boosting classifier (scikit-learn `HistGradientBoostingClassifier`, learning rate 0.05, early stopping), inside a preprocessing pipeline (median imputation, one-hot encoding with rare categories grouped) |
| **Version / date** | v1.0 – December 2026 |
| **Owner** | Garrick Hennessy – portfolio project |
| **Output** | A risk score between 0 and 1: the estimated probability of readmission within 30 days of discharge |
| **Decision rule** | Enrol the top 20% of discharged patients by score (on historical data: score ≥ 0.15) |
| **Training data period** | US hospital encounters, 1999–2008 |

## 2. Intended use
- **Primary use:** rank diabetic inpatients at discharge so that a limited post-discharge support programme (20% capacity) reaches the patients most likely to be readmitted within 30 days.
- **Users:** care-transitions nurses and programme managers. The score **supports** clinical judgement; it does not replace it.
- **Out of scope:** denying or rationing care, insurance pricing, staff performance assessment, any population other than adult diabetic inpatients, or any use where a low score is read as "safe".

## 3. Data
- **Source:** UCI Machine Learning Repository, *Diabetes 130-US Hospitals for Years 1999–2008* (Strack et al., 2014, *BioMed Research International*). Licence: CC BY 4.0.
- **Cohort:** 99,340 encounters from 69,987 patients after removing patients who died or were discharged to hospice (they cannot be readmitted). Positive rate: 11.4% readmitted within 30 days.
- **Split:** patient-grouped – 79,567 training / 19,773 test encounters, no patient in both. The test set was locked until the final evaluation.
- **Known gaps:** 1999–2008 data (care has changed since); US only; ICD-9 diagnosis codes (now ICD-10); no data on frailty, social support, follow-up appointments or discharge labs; ~40% of insurance codes and ~97% of weights missing; race recorded inconsistently across hospitals.

## 4. Performance (locked test set, scored once)
| Metric | Model | Current rule (rank by prior stays) |
|---|---|---|
| Recall at 20% capacity | **0.40** (95% CI 0.38–0.42) | 0.35 (0.33–0.37) |
| Precision at 20% capacity | 0.23 | 0.20 |
| PR-AUC | 0.25 (0.22–0.27) | 0.18 |
| ROC-AUC | 0.68 | 0.61 |
| Readmissions caught per 1,000 discharges | **≈ 46** | ≈ 40 |

- **Gain over the current rule:** +0.05 recall (0.035–0.069), i.e. **≈ 6 (4–8) extra readmissions caught per 1,000 discharges** at the same nurse capacity.
- **Test agrees with cross-validation** (CV recall 0.39, PR-AUC 0.23): no sign of overfitting or leakage.
- **Calibration:** mean predicted risk 0.113 vs actual 0.113 (Brier 0.095); scores can be read as probabilities.
- **Economics (base case: $600 programme cost, 25% effectiveness, $15,000 per readmission):** break-even risk 0.16; ≈ $21,600 more net benefit per 1,000 discharges than the current rule (≈ $430k/year at 20,000 discharges). Highly sensitive to programme effectiveness.

## 5. Fairness
Audited on out-of-fold predictions using **equal recall** as the main criterion (the harm is *missing* a patient who needs help). Race is never a model input. No meaningful gap by race (Caucasian 0.39 vs African American 0.41, overlapping intervals) or gender; calibration within ±0.01 in every group. A **real age gap** exists: patients aged 90+ have recall 0.32 vs 0.39 overall, caused by the model's reliance on prior hospital use rather than by the age column (removing age changes nothing). The model **outperforms the current rule in every race, gender and adult age group**, including 90+ (0.32 vs 0.28), and for patients with no prior stays (0.15 vs 0.00). Two exceptions: the very small 10–20 age band (32 readmissions; 0.16 vs 0.41), and patients with 1+ prior stays (0.64 vs 0.69), because the model moves some places from repeat patients to first-time patients. Small groups (e.g. Asian patients) are too small for firm conclusions; unknown race reflects hospital recording practice and is not audited as a group.

## 6. Explanations
- **Global:** permutation importance on unseen patients. The two dominant drivers are **number of prior inpatient stays** and **discharge destination** (rehab and nursing facilities raise risk); then total hospital contacts, insurance type, specialty, main diagnosis, ER visits and age.
- **Per patient:** reason codes are produced by resetting one feature at a time to a typical patient's value and measuring the change in score; the top 3–5 are shown as a sentence, e.g. *"Flagged because: 8 hospital stays in the past year, transferred to another hospital, …"*.
- Explanations describe what the model **uses**, not what **causes** readmission.

## 7. Limitations
- **Low-history blind spot:** half of all readmissions are patients with no prior stays; the model catches only ~15% of them (vs ~64% for patients with a history).
- **Transfers** between hospitals push scores up strongly and cause some false alarms; nurses should check whether a transfer was planned.
- **Data age and setting:** trained on 1999–2008 US data; must be re-validated on local, current data before any real use.
- **Proxies:** insurance type carries age information; "missing insurance" acts as a marker for certain hospitals/years.
- Tuning gave no measurable gain; performance is limited by the available features, not the algorithm.

## 8. Monitoring and maintenance
- **Quarterly:** recall at 20%, share flagged at the 0.15 cut-off (expected ≈ 20%), calibration (mean score vs actual rate), and the fairness table (race, gender, age band, prior stays) with intervals.
- **Retrain / recalibrate if:** share flagged drifts outside 17–23%, calibration gap exceeds ±0.02, recall drops below the current rule, any group's recall interval falls below the current rule's, or coding/recording practice changes (e.g. ICD-10, insurance capture).
- **Re-run the cost model** once the programme's real effectiveness and cost are measured.
- **Next improvements:** add frailty, social support, follow-up booking and discharge labs; consider a light-touch follow-up call for low-history patients.
