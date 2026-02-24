# src/visualize.py
import os
import sys
import pandas as pd
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend for Windows
import matplotlib.pyplot as plt

# Add src/ to path so imports work when running from project root
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))

from db import get_db_engine

def generate_report():
    engine = get_db_engine()

    if engine is None:
        print("[ERROR] Failed to connect to database!")
        return

    # Read from DB
    query = "SELECT * FROM sales_data"
    try:
        df = pd.read_sql(query, engine)
    except Exception as e:
        print(f"[ERROR] Error reading from database: {e}")
        print("   Make sure you have run main.py first to populate the database.")
        return

    if df.empty:
        print("No data found in database!")
        return

    # Create a simple bar chart: Sales by Date
    print("[INFO] Generating Sales Report...")
    df['signup_date'] = pd.to_datetime(df['signup_date'])
    daily_sales = df.groupby('signup_date')['subscription_price'].sum()

    plt.figure(figsize=(12, 6))
    ax = daily_sales.plot(kind='bar', color='#4CAF50', edgecolor='#388E3C', alpha=0.85)

    # Style the chart
    plt.title('Daily Sales Revenue (Gold Layer Data)', fontsize=16, fontweight='bold', pad=15)
    plt.xlabel('Date', fontsize=12)
    plt.ylabel('Revenue ($)', fontsize=12)
    plt.xticks(rotation=45, ha='right')
    plt.grid(axis='y', alpha=0.3)

    # Add value labels on bars
    for i, (idx, val) in enumerate(daily_sales.items()):
        ax.text(i, val + 1, f'${val:.2f}', ha='center', va='bottom', fontsize=9, fontweight='bold')

    plt.tight_layout()

    # Save
    os.makedirs('docs', exist_ok=True)
    plt.savefig('docs/sales_report.png', dpi=150)
    print("[OK] Report saved to docs/sales_report.png")

if __name__ == "__main__":
    generate_report()
