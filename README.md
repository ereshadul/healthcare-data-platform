# Healthcare Data Platform

A data platform that turns raw hospital records into trusted tables for research on readmissions, length of stay and chronic conditions.

> **About the data:** Pecan Creek Health System is fictional and every record is synthetic. No real patient information is used.

**Status:** in progress. Work is tracked in this repository's issues and project board.

## The problem

A Central Texas health system holds patient, visit, claim and lab data in separate extracts. Records are repeated, dates use mixed formats, some files arrive late, and diagnoses use two code systems. Researchers need answers they can trust without seeing patient identities.

## What the platform is designed to answer

- How often are patients readmitted within 30 days, by county and condition?
- How long do inpatient stays last at each facility?
- Which patients belong in a diabetes research cohort?

## Architecture

```mermaid
flowchart LR
  A[Hospital extracts] --> B[Bronze: raw records]
  C[Daily visits, labs and pharmacy files] --> B
  B --> D[Silver: cleaned and tested]
  D --> E[Gold: facts, dimensions, research tables]
  E --> F[Dashboards and research views]
  G[Orchestration and CI/CD] -.-> B
  G -.-> D
  G -.-> E
```

## Source data

| Source | Format | Delivery |
| --- | --- | --- |
| Hospital history and daily visits | CSV | One-time extract, then daily |
| Partner pharmacy fills | Parquet | Monthly folders |
| Lab results (FHIR) and discharge notes | JSON | Daily, one-time |

Details are in [data/README.md](data/README.md).

## Repository layout

| Folder | Contents |
| --- | --- |
| `data/` | Synthetic source extract and its generator |
| `src/healthcare_platform/` | Pipeline code |
| `notebooks/` | Exploration and pipeline notebooks |
| `sql/` | Catalogs, grants and access policies |
| `dbt/` | Staging, intermediate and mart models |
| `airflow/dags/` | Orchestration |
| `tests/` | Automated tests |
| `docs/` | Design notes, data dictionary and runbook |

## Run the tests

Needs Python 3.12 and Java 17.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest
```

## Tools

Databricks, PySpark, SQL, Delta Lake, dbt Core, Airflow, GitHub Actions
