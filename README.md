# 🚀 Smart ETL Pipeline

An **Enterprise-Grade Automated ETL (Extract, Transform, Load) Pipeline** built with Python. This project demonstrates how to ingest messy CSV data, clean and validate it, load it into a SQLite database, and generate visual reports — all automatically.

## 📋 Problem Statement

Companies deal with messy data (CSVs) containing errors like:
- Negative prices
- Missing dates
- Duplicate entries
- Invalid data types

Manual fixing is error-prone and time-consuming.

## 💡 Solution

An **Automated Smart ETL Pipeline** that:
1. **Extracts** raw CSV files from a landing zone
2. **Transforms** data by cleaning, validating, and rejecting bad rows
3. **Loads** clean data into a SQLite database (Gold Layer)
4. **Generates** visual reports from the database

## 🏗️ Architecture

```
Bronze Layer (Raw)      Silver Layer (Clean)     Gold Layer (Database)
┌──────────────┐       ┌──────────────────┐     ┌──────────────────┐
│ data/landing │──────>│ src/transform.py │────>│ etl_database.db  │
│  (CSV Files) │       │  (Validation)    │     │  (SQLite)        │
└──────────────┘       └──────────────────┘     └──────────────────┘
                              │
                              ▼ (Rejected Rows)
                       ┌──────────────────┐
                       │ data/rejected/   │
                       │  (Bad Data CSVs) │
                       └──────────────────┘
```

## 📁 Folder Structure

```
Etl_pipeline/
├── data/
│   ├── landing/         # Drop raw CSV files here (Bronze Layer)
│   └── rejected/        # Bad rows saved here automatically
├── src/
│   ├── db.py            # Database connector (SQLAlchemy + SQLite)
│   ├── transform.py     # Data cleaning & validation engine
│   ├── main.py          # Pipeline orchestrator
│   └── visualize.py     # Report/chart generator
├── logs/
│   └── pipeline.log     # Execution logs
├── docs/
│   ├── architecture.md  # System design document
│   └── sales_report.png # Generated chart
├── README.md
└── etl_database.db      # SQLite database (auto-created)
```

## 🚀 How to Run

### 1. Install Dependencies
```bash
pip install pandas sqlalchemy pytest openpyxl matplotlib
```

### 2. Run the ETL Pipeline
```bash
python src/main.py
```

### 3. Generate Report
```bash
python src/visualize.py
```

## ✅ Verification

After running `main.py`, check:
- `logs/pipeline.log` — should show "Loaded X rows to DB"
- `data/rejected/` — contains rejected bad data CSVs
- `etl_database.db` — SQLite database with clean data

After running `visualize.py`, check:
- `docs/sales_report.png` — bar chart of daily sales revenue

## 🛠️ Tech Stack

| Tool          | Purpose                     |
|---------------|-----------------------------|
| Python 3.x    | Core language               |
| Pandas         | Data manipulation           |
| SQLAlchemy     | Database ORM                |
| SQLite         | Lightweight database        |
| Matplotlib     | Data visualization          |
| Pytest         | Testing framework           |
