# Automated SQL & Data Quality Assurance Pipeline

## Overview
An automated data validation and quarantine framework built with **Python** and **SQL (SQLite)** that ingests raw production order logs, runs automated regression checks for data integrity, and separates valid records from defective rows for downstream reporting.

## Key QA & Technical Concepts Demonstrated
- **Relational Data Ingestion:** Automated CSV parsing and parameterized SQL insertion (`sqlite3`).
- **SQL Defect Detection:** Uses `GROUP BY`, `HAVING`, `NULL` filtering, and domain constraints to isolate duplicate records, missing values, negative quantities, and invalid status codes.
- **Permissive Staging vs. Quarantine Architecture:** Ingests raw data into a permissive staging table so all defects can be audited without aborting ingestion, then routes rows into `output/clean_orders.csv` and `output/quarantined_defects.csv` with root-cause failure tags.
- **Automated Test Execution:** Built on Python's `unittest` framework for CI/CD readiness.

## Project Structure
```text
sql-data-qa-pipeline/
├── data/
│   └── production_orders.csv      # Raw input batch with intentional data defects
├── output/
│   ├── clean_orders.csv           # Validated rows ready for production
│   └── quarantined_defects.csv    # Rejected rows tagged with failure reasons
├── src/
│   ├── db_loader.py               # SQLite schema initialization & CSV ingestion
│   └── export_reports.py          # Automated clean/quarantine CSV report generator
├── tests/
│   └── test_data_quality.py       # Automated SQL QA unittest suite
└── README.md
```

## How to Run
1. Clone the repository:
   ```bash
   git clone https://github.com/j-johns209/sql-data-qa-pipeline
   cd sql-data-qa-pipeline
   ```
2. Run the automated QA test suite (flags planted compliance defects):
   ```bash
   python -m unittest discover -s tests -v
   ```
3. Generate the clean and quarantined CSV reports:
   ```bash
   python src/export_reports.py
   ```
   **Output:**
   ```text
   Export complete: 2 clean orders -> output/clean_orders.csv
   Export complete: 4 quarantined rows -> output/quarantined_defects.csv
   ```
