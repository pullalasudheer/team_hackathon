# src/transform.py
import pandas as pd
import logging
import os

class DataProcessor:
    """The Logic Engine -- cleans, validates, and splits data into clean and rejected DataFrames."""

    def __init__(self):
        self.expected_columns = ['name', 'email', 'signup_date', 'subscription_price']

    def ingest_csv(self, file_path):
        """Read a CSV file and return a DataFrame."""
        try:
            df = pd.read_csv(file_path)
            logging.info(f"Ingested {len(df)} rows from {file_path}")
            return df
        except Exception as e:
            logging.error(f"Failed to read {file_path}: {e}")
            return None

    def clean_and_validate(self, df):
        """
        Clean and validate the DataFrame.
        Returns a tuple: (clean_df, rejected_df)
        """
        # Track rejection reasons
        df = df.copy()
        df['rejection_reason'] = ''

        # --- Step 1: Handle extra columns (schema drift) ---
        extra_cols = [col for col in df.columns if col not in self.expected_columns and col != 'rejection_reason']
        if extra_cols:
            logging.warning(f"Schema drift detected! Extra columns: {extra_cols}")
            df.drop(columns=extra_cols, inplace=True)

        # --- Step 2: Flag rows with missing critical fields ---
        critical_fields = ['name', 'email', 'signup_date']
        for field in critical_fields:
            if field in df.columns:
                mask = df[field].isna() | (df[field].astype(str).str.strip() == '')
                df.loc[mask, 'rejection_reason'] += f'Missing {field}; '

        # --- Step 3: Remove duplicates (keep first, flag rest) ---
        duplicate_mask = df.duplicated(subset=[col for col in self.expected_columns if col in df.columns], keep='first')
        df.loc[duplicate_mask, 'rejection_reason'] += 'Duplicate row; '

        # --- Step 4: Validate & convert subscription_price ---
        if 'subscription_price' in df.columns:
            df['subscription_price'] = pd.to_numeric(df['subscription_price'], errors='coerce')
            # Flag negative prices
            neg_mask = df['subscription_price'] < 0
            df.loc[neg_mask, 'rejection_reason'] += 'Negative price; '
            # Flag zero prices
            zero_mask = df['subscription_price'] == 0
            df.loc[zero_mask, 'rejection_reason'] += 'Zero price; '
            # Flag NaN prices (non-numeric input)
            nan_mask = df['subscription_price'].isna()
            df.loc[nan_mask, 'rejection_reason'] += 'Invalid price; '

        # --- Step 5: Validate & convert signup_date ---
        if 'signup_date' in df.columns:
            df['signup_date'] = pd.to_datetime(df['signup_date'], errors='coerce')
            # Flag invalid dates
            nat_mask = df['signup_date'].isna()
            df.loc[nat_mask & ~df['rejection_reason'].str.contains('Missing signup_date'), 'rejection_reason'] += 'Invalid date; '
            # Flag future dates
            future_mask = df['signup_date'] > pd.Timestamp.now()
            df.loc[future_mask, 'rejection_reason'] += 'Future date; '

        # --- Split into clean and rejected ---
        rejected_df = df[df['rejection_reason'].str.strip() != ''].copy()
        clean_df = df[df['rejection_reason'].str.strip() == ''].copy()

        # Drop the helper column from clean data
        clean_df.drop(columns=['rejection_reason'], inplace=True)

        logging.info(f"Validation complete: {len(clean_df)} clean, {len(rejected_df)} rejected")

        return clean_df, rejected_df

    def save_rejected(self, rejected_df, source_file_name):
        """Save rejected rows to data/rejected/ with the source filename."""
        rejected_dir = 'data/rejected'
        os.makedirs(rejected_dir, exist_ok=True)
        output_path = os.path.join(rejected_dir, f'rejected_{source_file_name}')
        rejected_df.to_csv(output_path, index=False)
        logging.info(f"Saved {len(rejected_df)} rejected rows to {output_path}")
