# 🏗️ Smart ETL Pipeline — System Architecture

## Overview

This document describes the architecture of the Smart ETL Pipeline. The system follows a **Bronze → Silver → Gold** data lake pattern commonly used in enterprise data engineering.

## Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                        SMART ETL PIPELINE                          │
│                                                                     │
│   ┌──────────────┐    ┌───────────────┐    ┌──────────────────┐    │
│   │ BRONZE LAYER │    │ SILVER LAYER  │    │   GOLD LAYER     │    │
│   │              │    │               │    │                  │    │
│   │ data/landing/│───>│ transform.py  │───>│ etl_database.db  │    │
│   │              │    │               │    │ (SQLite)         │    │
│   │ Raw CSVs:    │    │ Operations:   │    │                  │    │
│   │ - good_data  │    │ - Drop nulls  │    │ Table:           │    │
│   │ - bad_data   │    │ - Drop dupes  │    │ - sales_data     │    │
│   │ - drift_data │    │ - Fix types   │    │                  │    │
│   │              │    │ - Validate $  │    └────────┬─────────┘    │
│   └──────────────┘    │               │             │              │
│                       │   ┌───────┐   │             ▼              │
│                       │   │REJECT │   │    ┌──────────────────┐    │
│                       │   └───┬───┘   │    │  visualize.py    │    │
│                       └───────┼───────┘    │  (Reports &      │    │
│                               │            │   Charts)        │    │
│                               ▼            └──────────────────┘    │
│                       ┌───────────────┐                            │
│                       │ data/rejected/│                            │
│                       │ (Bad rows CSV)│                            │
│                       └───────────────┘                            │
│                                                                     │
│   ┌──────────────────────────────────────────────────────────────┐  │
│   │                    LOGGING (logs/pipeline.log)                │  │
│   └──────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────┘
```

## Layer Descriptions

### Bronze Layer (Raw Data)
- **Location:** `data/landing/`
- **Purpose:** Landing zone for raw, untouched CSV files
- **Files:** Any `.csv` file dropped here will be picked up by the pipeline

### Silver Layer (Cleaned Data)
- **Component:** `src/transform.py`
- **Purpose:** Validates, cleans, and transforms raw data
- **Operations:**
  - Remove rows with missing critical fields (name, email, signup_date)
  - Remove duplicate entries
  - Convert data types (dates, prices)
  - Reject rows with invalid data (negative prices, future dates)
- **Output:** Two DataFrames — `clean_df` (valid) and `rejected_df` (invalid)

### Gold Layer (Database)
- **Component:** `src/db.py` + SQLite (`etl_database.db`)
- **Purpose:** Stores production-ready clean data
- **Table:** `sales_data` — append-only for historical tracking

### Rejected Data
- **Location:** `data/rejected/`
- **Purpose:** Quarantine zone for bad rows with rejection reasons
- **Format:** CSV files prefixed with `rejected_`

## Components

| Component       | File                | Responsibility                        |
|-----------------|---------------------|---------------------------------------|
| Orchestrator    | `src/main.py`       | Coordinates the full ETL workflow     |
| Transformer     | `src/transform.py`  | Data cleaning & validation logic      |
| DB Connector    | `src/db.py`         | SQLAlchemy engine to SQLite           |
| Visualizer      | `src/visualize.py`  | Generates charts from Gold Layer data |

## Technology Choices

| Technology  | Why                                                   |
|-------------|-------------------------------------------------------|
| SQLite      | Zero-config, file-based DB — perfect for local dev    |
| SQLAlchemy  | ORM abstraction — easy to swap to PostgreSQL later    |
| Pandas      | Industry standard for tabular data in Python          |
| Matplotlib  | Simple, reliable charting library                     |
