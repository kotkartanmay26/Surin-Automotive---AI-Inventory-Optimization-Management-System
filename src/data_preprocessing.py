"""
Module 1 - Data Collection, Cleaning, Validation & EDA
======================================================
Main entry-point for Module 1 of the Risk-Aware DRL Inventory project.

Run:
    python src/data_preprocessing.py

Pipeline:
    1. Load dataset from data/ folder (Excel)
    2. Clean (missings, duplicates, type conversions, safe imputation)
    3. Validate (13 business rules per data_validation.py)
    4. Engineer 6 derived features for future DRL work
    5. Generate 10 EDA charts via eda.py -> results/charts/
    6. Compute 14 summary statistics -> module1_summary.csv
    7. Save cleaned dataset -> cleaned_inventory_data.csv + .xlsx
    8. Print MODULE 1 COMPLETED banner with KPIs
"""

import os
import sys
import warnings
warnings.filterwarnings('ignore')

# Force UTF-8 output on Windows to avoid cp1252 charmap errors with unicode.
if sys.platform.startswith('win'):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except Exception:
        pass

import pandas as pd
import numpy as np

# Allow `python src/data_preprocessing.py` to import sibling modules
SCRIPT_DIR  = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from data_validation import (
    validate_dataset,
    count_missing_values,
    count_duplicates,
    generate_validation_report,
    print_validation_report,
)
from eda import generate_all_eda_charts


# ---------------------------------------------------------------------------
# Configurable paths (no hard-coded row counts)
# ---------------------------------------------------------------------------
DEFAULT_DATA_PATH  = os.path.join(PROJECT_ROOT, 'data',
                                  'Surin_Automotive_DRL_Demo_Dataset_550_Rows.xlsx')
CLEANED_CSV_PATH   = os.path.join(PROJECT_ROOT, 'results', 'cleaned_data',
                                  'cleaned_inventory_data.csv')
CLEANED_XLSX_PATH  = os.path.join(PROJECT_ROOT, 'results', 'cleaned_data',
                                  'cleaned_inventory_data.xlsx')
SUMMARY_CSV_PATH   = os.path.join(PROJECT_ROOT, 'results', 'cleaned_data',
                                  'module1_summary.csv')
CHARTS_OUTPUT_DIR  = os.path.join(PROJECT_ROOT, 'results', 'charts')

NUMERIC_COLUMNS = [
    'Order_Qty_PCS', 'Demand_PCS', 'Opening_Stock_PCS',
    'Received_Qty_PCS', 'Closing_Stock_PCS', 'Lead_Time_Days',
    'Pending_Order_PCS', 'Safety_Stock_PCS', 'Stockout_Qty_PCS',
    'Holding_Cost', 'Ordering_Cost', 'Stockout_Cost', 'Total_Cost',
    'Service_Level_Percent',
]


# ===========================================================================
# STEP 1 — DATA LOADING
# ===========================================================================
def load_dataset(file_path: str = DEFAULT_DATA_PATH) -> pd.DataFrame:
    print("=" * 60)
    print("           MODULE 1 : STEP 1 - DATA LOADING")
    print("=" * 60)
    if not os.path.exists(file_path):
        raise FileNotFoundError(
            f"Dataset file not found: {file_path}\n"
            f"Place the Excel dataset in the data/ folder or pass --data <path>."
        )
    try:
        df = pd.read_excel(file_path, engine='openpyxl')
    except Exception as e:
        raise RuntimeError(f"Failed to read Excel file: {e}")

    print(f"Dataset loaded:")
    print(f"  Path   : {file_path}")
    print(f"  Shape  : {df.shape[0]} rows x {df.shape[1]} columns")
    print(f"  Columns ({len(df.columns)}):")
    for i, c in enumerate(df.columns, 1):
        print(f"    {i:2d}. {c}")
    print("\nFirst 10 records:")
    print(df.head(10).to_string())
    print()
    return df


# ===========================================================================
# STEP 2 — DATA CLEANING
# ===========================================================================
def clean_dataset(df: pd.DataFrame):
    print("=" * 60)
    print("           MODULE 1 : STEP 2 - DATA CLEANING")
    print("=" * 60)
    summary = {}
    n_initial = len(df)

    # Missings BEFORE
    miss_before = df.isnull().sum()
    total_miss_before = int(miss_before.sum())
    summary['missing_before'] = miss_before
    summary['total_missing_before'] = total_miss_before
    print(f"Missing values (before cleaning): {total_miss_before}")
    if total_miss_before > 0:
        print(miss_before[miss_before > 0].to_string())
    print()

    # Duplicates
    n_dup = count_duplicates(df)
    summary['duplicates_found'] = n_dup
    print(f"Duplicate rows detected: {n_dup}")
    if n_dup > 0:
        df = df.drop_duplicates(keep='first').reset_index(drop=True)
        print(f"  Dropped {n_dup} duplicates. Rows now: {len(df)}")
    print()

    # Date conversion
    print("Converting 'Date' column to datetime ...")
    df['Date'] = pd.to_datetime(df['Date'], errors='coerce')
    bad_dates = int(df['Date'].isnull().sum())
    if bad_dates > 0:
        print(f"  {bad_dates} bad dates -> interpolating.")
        df['Date'] = df['Date'].interpolate(method='time')
        df['Date'] = df['Date'].ffill().bfill()
    print(f"  Date range: {df['Date'].min().date()} to {df['Date'].max().date()}")
    print()

    # Numeric coercion (safe — no silent drops, imputes later)
    print("Converting numerical columns to numeric type ...")
    bad_rows = set()
    for col in NUMERIC_COLUMNS:
        if col not in df.columns:
            continue
        orig = df[col].copy()
        conv = pd.to_numeric(df[col], errors='coerce')
        n_bad = int((conv.isna() & orig.notna()).sum())
        if n_bad > 0:
            print(f"  {col}: {n_bad} non-numeric -> NaN (will impute)")
            bad_rows.update(set(df.index[conv.isna() & orig.notna()]))
        df[col] = conv
    summary['invalid_numeric_cells'] = len(bad_rows)
    print()

    # Safe missing-value imputation (column mean)
    miss_after_coercion = int(df[NUMERIC_COLUMNS].isnull().sum().sum())
    if miss_after_coercion > 0:
        print(f"Imputing {miss_after_coercion} missing numeric cells with column means:")
        for col in NUMERIC_COLUMNS:
            if col not in df.columns:
                continue
            nm = int(df[col].isnull().sum())
            if nm == 0:
                continue
            mean_val = float(df[col].mean())
            df[col] = df[col].fillna(mean_val)
            print(f"  {col}: {nm} cells filled with mean = {mean_val:.2f}")
    summary['total_missing_after'] = int(df.isnull().sum().sum())
    print(f"Missing values remaining: {summary['total_missing_after']}")
    print()

    summary['rows_before']  = n_initial
    summary['rows_after']   = len(df)
    summary['rows_removed'] = n_initial - len(df)
    print("---- Cleaning Summary ----")
    print(f"Rows before        : {n_initial}")
    print(f"Rows after         : {len(df)}")
    print(f"Rows removed       : {summary['rows_removed']}")
    print(f"Duplicates removed : {summary['duplicates_found']}")
    print(f"Missing before     : {summary['total_missing_before']}")
    print(f"Missing after      : {summary['total_missing_after']}")
    print("=" * 60)
    return df, summary


# ===========================================================================
# STEP 4 — DERIVED FEATURES (6 features for future DRL work)
# ===========================================================================
def create_derived_features(df: pd.DataFrame) -> pd.DataFrame:
    print("\n" + "=" * 60)
    print("           MODULE 1 : STEP 4 - DERIVED FEATURES")
    print("=" * 60)
    df = df.copy().sort_values(['Product_Name', 'Date']).reset_index(drop=True)

    # (1) Inventory_Gap_PCS - signed distance from closing stock to safety stock
    df['Inventory_Gap_PCS'] = df['Closing_Stock_PCS'] - df['Safety_Stock_PCS']
    print(f"  1. Inventory_Gap_PCS     = Closing_Stock - Safety_Stock")

    # (2) Demand_Variability - per-product 7-day rolling CoV (std/mean)
    def _rolling_cv(series, window=7):
        s = series.astype(float)
        r_std  = s.rolling(window, min_periods=3).std()
        r_mean = s.rolling(window, min_periods=3).mean()
        return (r_std / r_mean.replace(0, np.nan)).fillna(0.0)

    df['Demand_Variability'] = (
        df.groupby('Product_Name')['Demand_PCS']
          .transform(lambda s: _rolling_cv(s, 7))
    )
    print(f"  2. Demand_Variability    = per-product 7-day rolling CoV")

    # (3) Lead_Time_Risk - 1/2/3 tercile risk score
    q33, q66 = df['Lead_Time_Days'].quantile([0.33, 0.66])
    def _lt_risk(v):
        return 1 if v <= q33 else (2 if v <= q66 else 3)
    df['Lead_Time_Risk'] = df['Lead_Time_Days'].apply(_lt_risk).astype(int)
    print(f"  3. Lead_Time_Risk        = terciles (<={q33:.1f}=1, <={q66:.1f}=2, 3=high)")

    # (4) Inventory_Status - Low / Normal / High
    def _inv_status(row):
        ss = max(float(row['Safety_Stock_PCS']), 1.0)
        ratio = float(row['Closing_Stock_PCS']) / ss
        if ratio < 0.75:   return 'Low'
        elif ratio <= 1.5: return 'Normal'
        return 'High'
    df['Inventory_Status'] = df.apply(_inv_status, axis=1)
    print(f"  4. Inventory_Status      = Low(<75pct SS) - Normal(75-150pct SS) - High(>150pct SS)")

    # (5) Stockout_Flag - binary 1=stockout occurred
    df['Stockout_Flag'] = (df['Stockout_Qty_PCS'] > 0).astype(int)
    print(f"  5. Stockout_Flag         = 1 if Stockout_Qty > 0 else 0")

    # (6) High_Demand_Flag - 1 if demand > dataset-level 75th percentile
    p75 = float(df['Demand_PCS'].quantile(0.75))
    df['High_Demand_Flag'] = (df['Demand_PCS'] > p75).astype(int)
    print(f"  6. High_Demand_Flag      = 1 if Demand > 75th percentile ({p75:.1f})")

    print(f"\nTotal columns now: {len(df.columns)}  (20 original + 6 derived)")
    print("=" * 60)
    return df


# ===========================================================================
# STEP 6 — SUMMARY STATISTICS (14 KPIs)
# ===========================================================================
def compute_summary_statistics(df: pd.DataFrame) -> pd.DataFrame:
    print("\n" + "=" * 60)
    print("           MODULE 1 : STEP 6 - SUMMARY STATISTICS")
    print("=" * 60)
    d = {
        'Total_Orders_PCS':              int(df['Order_Qty_PCS'].sum()),
        'Total_Demand_PCS':              int(df['Demand_PCS'].sum()),
        'Average_Demand_PCS':            round(float(df['Demand_PCS'].mean()), 2),
        'Average_Lead_Time_Days':        round(float(df['Lead_Time_Days'].mean()), 2),
        'Maximum_Lead_Time_Days':        int(df['Lead_Time_Days'].max()),
        'Average_Inventory_PCS':         round(float(
            ((df['Opening_Stock_PCS'] + df['Closing_Stock_PCS']) / 2).mean()), 2),
        'Total_Stockout_Qty_PCS':        int(df['Stockout_Qty_PCS'].sum()),
        'Average_Safety_Stock_PCS':      round(float(df['Safety_Stock_PCS'].mean()), 2),
        'Average_Service_Level_Percent': round(float(df['Service_Level_Percent'].mean()), 2),
        'Stockout_Rate_Percent':         round(float(
            (df['Stockout_Flag'].sum() / len(df)) * 100.0
            if 'Stockout_Flag' in df.columns else
            ((df['Stockout_Qty_PCS'] > 0).sum() / len(df)) * 100.0), 2),
        'Total_Holding_Cost':            round(float(df['Holding_Cost'].sum()), 2),
        'Total_Ordering_Cost':           round(float(df['Ordering_Cost'].sum()), 2),
        'Total_Stockout_Cost':           round(float(df['Stockout_Cost'].sum()), 2),
        'Total_Cost':                    round(float(df['Total_Cost'].sum()), 2),
    }
    for k, v in d.items():
        print(f"  {k:35s} : {v:>15}")
    print("=" * 60)
    return pd.DataFrame([d])


# ===========================================================================
# STEP 7 — SAVE OUTPUTS (CSV + XLSX cleaned data, CSV summary)
# ===========================================================================
def save_outputs(df_cleaned: pd.DataFrame, summary_df: pd.DataFrame):
    print("\n" + "=" * 60)
    print("           MODULE 1 : STEP 7 - SAVING OUTPUTS")
    print("=" * 60)
    for p in (CLEANED_CSV_PATH, CLEANED_XLSX_PATH, SUMMARY_CSV_PATH):
        os.makedirs(os.path.dirname(p), exist_ok=True)
    saved = {}
    df_save = df_cleaned.drop(columns=['_Valid'], errors='ignore')

    df_save.to_csv(CLEANED_CSV_PATH, index=False)
    saved['cleaned_csv'] = CLEANED_CSV_PATH
    print(f"  [OK] {CLEANED_CSV_PATH}")

    try:
        df_save.to_excel(CLEANED_XLSX_PATH, index=False, engine='openpyxl')
        saved['cleaned_xlsx'] = CLEANED_XLSX_PATH
        print(f"  [OK] {CLEANED_XLSX_PATH}")
    except Exception as e:
        print(f"  [WARN] XLSX save failed: {e}")

    summary_df.to_csv(SUMMARY_CSV_PATH, index=False)
    saved['summary_csv'] = SUMMARY_CSV_PATH
    print(f"  [OK] {SUMMARY_CSV_PATH}")
    print("=" * 60)
    return saved


# ===========================================================================
# FINAL — MODULE 1 COMPLETED Banner
# ===========================================================================
def print_completion_report(loaded, cleaned, dups, missing, invalid, summary_df):
    s = summary_df.iloc[0]
    print("\n" + "#" * 60)
    print("#" + " " * 58 + "#")
    print("#" + "MODULE 1 COMPLETED".center(58) + "#")
    print("#" + " " * 58 + "#")
    print("#" * 60)
    print(f"  Records Loaded          : {loaded}")
    print(f"  Records After Cleaning  : {cleaned}")
    print(f"  Duplicates Removed      : {dups}")
    print(f"  Missing Values          : {missing}")
    print(f"  Invalid Records         : {invalid}")
    print(f"  Average Demand          : {s['Average_Demand_PCS']}")
    print(f"  Average Lead Time       : {s['Average_Lead_Time_Days']} days")
    print(f"  Average Safety Stock    : {s['Average_Safety_Stock_PCS']} PCS")
    print(f"  Stockout Rate           : {s['Stockout_Rate_Percent']}%")
    print(f"  Average Service Level   : {s['Average_Service_Level_Percent']}%")
    print()
    print("  Output Files:")
    print("    - cleaned_inventory_data.csv")
    print("    - cleaned_inventory_data.xlsx")
    print("    - module1_summary.csv")
    print("    - EDA charts (10 charts in results/charts/)")
    print("#" * 60)


# ===========================================================================
# MAIN — Run Module 1 pipeline end-to-end
# ===========================================================================
def run_module1(data_path: str = DEFAULT_DATA_PATH):
    # Step 1: Load
    df_raw = load_dataset(data_path)

    # Step 2: Clean
    df_cleaned, cleaning_summary = clean_dataset(df_raw)

    # Step 3: Validate
    print("\n" + "=" * 60)
    print("           MODULE 1 : STEP 3 - DATA VALIDATION")
    print("=" * 60)
    df_valid, invalid_counts = validate_dataset(df_cleaned)
    missing_counts = count_missing_values(df_cleaned)
    val_report = generate_validation_report(
        df_raw=df_raw, df_cleaned=df_valid,
        invalid_counts=invalid_counts, missing_counts=missing_counts,
        duplicates_found=cleaning_summary['duplicates_found'],
    )
    print_validation_report(val_report)

    # Step 4: Derived features (drop internal _Valid column temporarily)
    df_fe = create_derived_features(
        df_valid.drop(columns=['_Valid'], errors='ignore')
    )
    df_fe['_Valid'] = df_valid['_Valid'].values  # keep for step 6 auditability

    # Step 5: EDA charts (drop internal _Valid flag for charts)
    df_for_eda = df_fe.drop(columns=['_Valid'], errors='ignore')
    generate_all_eda_charts(df_for_eda, CHARTS_OUTPUT_DIR)

    # Step 6: Summary
    summary_df = compute_summary_statistics(df_for_eda)

    # Step 7: Save everything to results/cleaned_data + results/charts
    saved_paths = save_outputs(df_fe, summary_df)

    # Final banner
    print_completion_report(
        loaded   = len(df_raw),
        cleaned  = len(df_fe),
        dups     = cleaning_summary['duplicates_found'],
        missing  = cleaning_summary['total_missing_after'],
        invalid  = val_report['Invalid_Records'],
        summary_df = summary_df,
    )

    return {
        'df_raw': df_raw,
        'df_cleaned': df_fe,
        'cleaning_summary': cleaning_summary,
        'validation_report': val_report,
        'summary_df': summary_df,
        'saved_paths': saved_paths,
    }


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser(description="Module 1 — Data Collection, Cleaning, Validation, EDA")
    ap.add_argument('--data', type=str, default=DEFAULT_DATA_PATH,
                    help='Path to input Excel dataset (default: data/*.xlsx)')
    args = ap.parse_args()
    try:
        run_module1(data_path=args.data)
    except Exception as exc:
        print(f"\n[FATAL ERROR] Module 1 failed: {exc}")
        import traceback; traceback.print_exc()
        sys.exit(1)
