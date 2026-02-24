# src/main.py
import os
import sys
import pandas as pd
import logging

# Add src/ to path so imports work when running from project root
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))

from transform import DataProcessor
from db import get_db_engine

# Setup Logging
os.makedirs('logs', exist_ok=True)
logging.basicConfig(
    filename='logs/pipeline.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def run_pipeline():
    print("=" * 50)
    print("[ETL] SMART ETL PIPELINE -- Starting...")
    print("=" * 50)

    processor = DataProcessor()
    engine = get_db_engine()

    if engine is None:
        print("[ERROR] Failed to connect to database. Exiting.")
        return

    landing_zone = 'data/landing/'

    if not os.path.exists(landing_zone):
        print(f"[ERROR] Landing zone not found: {landing_zone}")
        return

    csv_files = [f for f in os.listdir(landing_zone) if f.endswith('.csv')]

    if not csv_files:
        print("[WARN] No CSV files found in landing zone.")
        return

    total_loaded = 0
    total_rejected = 0

    # Loop through all files in landing zone
    for file_name in csv_files:
        file_path = os.path.join(landing_zone, file_name)
        logging.info(f"Starting pipeline for {file_name}...")
        print(f"\n[FILE] Processing: {file_name}")

        # 1. Ingest
        df = processor.ingest_csv(file_path)

        # 2. Transform & Validate
        if df is not None:
            clean_df, rejected_df = processor.clean_and_validate(df)

            # 3. Load to Database (Gold Layer)
            if not clean_df.empty:
                try:
                    clean_df.to_sql('sales_data', engine, if_exists='append', index=False)
                    logging.info(f"Loaded {len(clean_df)} rows to DB.")
                    print(f"   [OK] Success: {len(clean_df)} rows loaded to database.")
                    total_loaded += len(clean_df)
                except Exception as e:
                    logging.error(f"Load failed for {file_name}: {e}")
                    print(f"   [ERROR] Load failed: {e}")

            # 4. Handle Rejects
            if not rejected_df.empty:
                processor.save_rejected(rejected_df, file_name)
                print(f"   [WARN] {len(rejected_df)} rows rejected -> data/rejected/rejected_{file_name}")
                total_rejected += len(rejected_df)
        else:
            print(f"   [ERROR] Failed to read file.")

    print(f"\n{'=' * 50}")
    print(f"[DONE] PIPELINE COMPLETE")
    print(f"   Total Loaded:   {total_loaded} rows")
    print(f"   Total Rejected: {total_rejected} rows")
    print(f"   Log file:       logs/pipeline.log")
    print(f"   Database:       etl_database.db")
    print(f"{'=' * 50}")

if __name__ == "__main__":
    run_pipeline()
