from pathlib import Path

HISTORY = Path(__file__).parents[1] / "data" / "raw" / "history"


def test_patient_extract_is_complete(spark):
    patients = spark.read.csv(str(HISTORY / "patients.csv"), header=True)
    assert patients.count() == 5060
    assert patients.select("id").distinct().count() == 5000
