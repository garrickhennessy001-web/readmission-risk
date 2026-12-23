"""Feature engineering. Fixed rules only: nothing is learned from the data."""
import pandas as pd

MED_COLS = ["metformin", "repaglinide", "nateglinide", "chlorpropamide", "glimepiride",
            "acetohexamide", "glipizide", "glyburide", "tolbutamide", "pioglitazone",
            "rosiglitazone", "acarbose", "miglitol", "troglitazone", "tolazamide", "examide",
            "citoglipton", "insulin", "glyburide-metformin", "glipizide-metformin",
            "glimepiride-pioglitazone", "metformin-rosiglitazone", "metformin-pioglitazone"]
KEEP_MEDS = ["insulin", "metformin", "glipizide", "glyburide", "pioglitazone",
             "rosiglitazone", "glimepiride", "repaglinide"]
DROP_MEDS = [c for c in MED_COLS if c not in KEEP_MEDS]


def icd9_group(code) -> str:
    """'428' -> 'Circulatory', '250.83' -> 'Diabetes', 'V57' -> 'Other', NaN -> 'Missing'."""
    if pd.isna(code):
        return "Missing"
    code = str(code)
    if code.startswith(("V", "E")):
        return "Other"
    if code.startswith("250"):
        return "Diabetes"
    n = float(code)
    if 390 <= n < 460 or int(n) == 785:
        return "Circulatory"
    if 460 <= n < 520 or int(n) == 786:
        return "Respiratory"
    if 520 <= n < 580 or int(n) == 787:
        return "Digestive"
    if 800 <= n < 1000:
        return "Injury"
    if 710 <= n < 740:
        return "Musculoskeletal"
    if 580 <= n < 630 or int(n) == 788:
        return "Genitourinary"
    if 140 <= n < 240:
        return "Neoplasms"
    return "Other"


def make_features(X: pd.DataFrame) -> pd.DataFrame:
    """Build engineered features from the cohort."""
    X = X.copy()

    # Diagnoses -> clinical groups
    for col in ["diag_1", "diag_2", "diag_3"]:
        X[f"{col}_group"] = X[col].map(icd9_group)
    X = X.drop(columns=["diag_1", "diag_2", "diag_3"])

    # Prior visits
    X["total_visits"] = X[["number_outpatient", "number_emergency", "number_inpatient"]].sum(axis=1)
    X["any_inpatient"] = (X["number_inpatient"] > 0).astype(int)
    X["any_emergency"] = (X["number_emergency"] > 0).astype(int)

    # Age band -> number
    X["age_num"] = X["age"].str.extract(r"\[(\d+)", expand=False).astype(int) + 5
    X = X.drop(columns=["age"])

    # Medications
    X["n_diabetes_meds"] = (X[MED_COLS] != "No").sum(axis=1)
    X["n_dose_changes"] = X[MED_COLS].isin(["Up", "Down"]).sum(axis=1)
    X["on_insulin"] = (X["insulin"] != "No").astype(int)
    X = X.drop(columns=DROP_MEDS)

    return X
