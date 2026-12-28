# Source data

All records are synthetic. Names, addresses, phone numbers and ID numbers (all starting 999) are invented.

| File in `raw/history/` | One row per | Rows |
| --- | --- | --- |
| patients.csv | patient record | 5,060 |
| encounters.csv | visit | 40,943 |
| conditions.csv | diagnosis | 14,501 |
| medications.csv | prescription | 13,124 |
| procedures.csv | procedure | 12,281 |
| observations.csv | lab or vital sign | 81,812 |
| claims.csv | claim | 40,943 |
| organizations.csv | facility | 15 |
| providers.csv | clinician | 120 |
| payers.csv | insurer | 9 |

| Other folders | Contents |
| --- | --- |
| `raw/daily_encounters/` | 14 daily visit files, 1 to 14 December 2026, 254 rows. Start and stop are in local time (US Central). |
| `raw/pharmacy_parquet/` | 1,976 pharmacy fills for 2026 in Parquet, one folder per month. Files from July add `days_supply`. |
| `raw/clinical_notes/` | 600 discharge notes, one JSON object per line |
| `raw/lab_feed_fhir/v1/` | Daily FHIR lab files, 1 to 9 December |
| `raw/lab_feed_fhir/v2/` | Daily FHIR lab files, 10 to 14 December, after a layout change |

Timestamps in the history files are UTC. Diagnoses use SNOMED CT or ICD-10-CM, drugs use RxNorm, and labs use LOINC.

`python data/generate.py` then `python data/generate_pharmacy.py` rebuilds the source data. `python data/scale_up.py` makes large tables in `data/large/` for performance work.
