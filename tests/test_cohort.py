import pandas as pd

from src.cohort import build_cohort


def _row(**overrides):
    row = {"encounter_id": 1, "patient_nbr": 1, "race": None, "gender": "Female",
           "age": "[60-70)", "weight": "?", "admission_type_id": 1,
           "discharge_disposition_id": 1, "admission_source_id": 7,
           "payer_code": None, "medical_specialty": None, "readmitted": "NO"}
    row.update(overrides)
    return row


def test_build_cohort_rules():
    raw = pd.DataFrame([
        _row(readmitted="<30"),                       # kept, positive
        _row(readmitted=">30"),                       # kept, negative (>30 is not a readmission here)
        _row(discharge_disposition_id=11),            # expired -> removed
        _row(discharge_disposition_id=13),            # hospice -> removed
        _row(gender="Unknown/Invalid"),               # removed
        _row(admission_type_id=6),                    # kept, code 6 becomes NaN
    ])
    X, y, groups = build_cohort(raw)

    assert len(X) == len(y) == len(groups) == 3
    assert y.tolist() == [1, 0, 0]
    assert X["admission_type_id"].isna().sum() == 1
    assert (X["race"] == "Missing").all()
    for col in ["weight", "readmitted", "patient_nbr", "encounter_id"]:
        assert col not in X.columns
