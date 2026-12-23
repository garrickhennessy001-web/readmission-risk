"""Cohort rules: who is in the study and what the target is."""
import pandas as pd

EXCLUDE_DISPOSITIONS = [11, 19, 20, 21,   # expired (died)
                        13, 14]           # hospice

UNKNOWN_CODES = {                          # codes that mean NULL / Not Mapped / Unknown
    "admission_type_id":        [5, 6, 8],
    "discharge_disposition_id": [18, 25, 26],
    "admission_source_id":      [9, 15, 17, 20, 21],
}


def build_cohort(raw_df: pd.DataFrame):
    """Apply the cohort rules and return (X, y, groups).

    - removes encounters that cannot be readmitted (expired / hospice)
    - drops the 3 gender == 'Unknown/Invalid' rows
    - turns disguised-unknown ID codes into real missing values (NaN)
    - drops weight; fills race / payer_code / medical_specialty with 'Missing'
    - y = 1 if readmitted within 30 days, else 0
    - groups = patient_nbr (used for splitting, never as a feature)
    """
    df = raw_df.copy()

    df = df[~df["discharge_disposition_id"].isin(EXCLUDE_DISPOSITIONS)]
    df = df[df["gender"] != "Unknown/Invalid"]

    for col, codes in UNKNOWN_CODES.items():
        df[col] = df[col].mask(df[col].isin(codes))

    df = df.drop(columns=["weight"])
    for col in ["race", "payer_code", "medical_specialty"]:
        df[col] = df[col].fillna("Missing")

    y = (df["readmitted"] == "<30").astype(int)
    groups = df["patient_nbr"]
    X = df.drop(columns=["readmitted", "patient_nbr", "encounter_id"])
    return X, y, groups
