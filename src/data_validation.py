"""
Module 1 - Data Validation
===========================
Validates the cleaned inventory dataset against business-logic constraints
and produces an audit-ready validation report.

Validation Rules (13 in total):
    Demand_PCS            >= 0
    Order_Qty_PCS         >= 0
    Opening_Stock_PCS     >= 0
    Received_Qty_PCS      >= 0
    Closing_Stock_PCS     >= 0
    Lead_Time_Days        >  0    (strictly positive)
    Safety_Stock_PCS      >= 0
    Stockout_Qty_PCS      >= 0
    Service_Level_Percent between 0 and 100 (inclusive)
    Holding_Cost          >= 0
    Ordering_Cost         >= 0
    Stockout_Cost         >= 0
    Total_Cost            >= 0

Reusable across Module 1 and future modules.
"""

import pandas as pd
from typing import Dict, Tuple


# ---------------------------------------------------------------------------
# Rule definitions
# ---------------------------------------------------------------------------
def define_validation_rules() -> Dict:
    """
    Return the validation rule dictionary.
    Rule tuple = (min_value, max_value, inclusive_min, inclusive_max).
    Use None for unconstrained upper/lower bounds.
    """
    return {
        'Demand_PCS':            (0,   None, True,  False),
        'Order_Qty_PCS':         (0,   None, True,  False),
        'Opening_Stock_PCS':     (0,   None, True,  False),
        'Received_Qty_PCS':      (0,   None, True,  False),
        'Closing_Stock_PCS':     (0,   None, True,  False),
        'Lead_Time_Days':        (0,   None, False, False),
        'Safety_Stock_PCS':      (0,   None, True,  False),
        'Stockout_Qty_PCS':      (0,   None, True,  False),
        'Service_Level_Percent': (0,   100,  True,  True),
        'Holding_Cost':          (0,   None, True,  False),
        'Ordering_Cost':         (0,   None, True,  False),
        'Stockout_Cost':         (0,   None, True,  False),
        'Total_Cost':            (0,   None, True,  False),
    }


def _validate_single_column(series: pd.Series, rule: Tuple) -> pd.Series:
    """
    Return a boolean Series (True = valid) for one column against one rule.
    """
    min_val, max_val, inc_min, inc_max = rule
    numeric = pd.to_numeric(series, errors='coerce')
    valid = ~numeric.isna()
    if min_val is not None:
        valid &= (numeric >= min_val) if inc_min else (numeric > min_val)
    if max_val is not None:
        valid &= (numeric <= max_val) if inc_max else (numeric < max_val)
    return valid


# ---------------------------------------------------------------------------
# Core validation entry-point
# ---------------------------------------------------------------------------
def validate_dataset(df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Apply every rule to the dataset.

    Returns
    -------
    df_with_valid : same as df with extra boolean column `_Valid`
    invalid_counts: DataFrame [Column, Invalid_Count]
    """
    rules = define_validation_rules()
    per_col_counts = []
    overall_valid = pd.Series(True, index=df.index)

    for col, rule in rules.items():
        if col not in df.columns:
            per_col_counts.append({'Column': col, 'Invalid_Count': -1})
            continue
        col_ok = _validate_single_column(df[col], rule)
        n_bad = int((~col_ok).sum())
        per_col_counts.append({'Column': col, 'Invalid_Count': n_bad})
        overall_valid &= col_ok

    df_out = df.copy()
    df_out['_Valid'] = overall_valid
    return df_out, pd.DataFrame(per_col_counts)


# ---------------------------------------------------------------------------
# Helper counters
# ---------------------------------------------------------------------------
def count_missing_values(df: pd.DataFrame) -> pd.DataFrame:
    """Return DataFrame of [Column, Missing_Count]."""
    counts = df.isnull().sum().reset_index()
    counts.columns = ['Column', 'Missing_Count']
    return counts


def count_duplicates(df: pd.DataFrame, subset=None) -> int:
    """Count duplicate rows (optionally over a key subset)."""
    return int(df.duplicated(subset=subset).sum())


# ---------------------------------------------------------------------------
# Report assembly + printer
# ---------------------------------------------------------------------------
def generate_validation_report(
    df_raw: pd.DataFrame,
    df_cleaned: pd.DataFrame,
    invalid_counts: pd.DataFrame,
    missing_counts: pd.DataFrame,
    duplicates_found: int,
) -> Dict:
    """Assemble the aggregate validation metrics dict."""
    total_clean = len(df_cleaned)
    if '_Valid' in df_cleaned.columns:
        valid_count = int(df_cleaned['_Valid'].sum())
    else:
        valid_count = total_clean
    invalid_count = total_clean - valid_count
    total_missing = int(missing_counts['Missing_Count'].sum())
    bad_mask = invalid_counts['Invalid_Count'] >= 0
    total_invalid_vals = int(invalid_counts.loc[bad_mask, 'Invalid_Count'].sum())
    return {
        'Total_Records_Loaded':     len(df_raw),
        'Total_Records_Cleaned':    total_clean,
        'Valid_Records':            valid_count,
        'Invalid_Records':          invalid_count,
        'Total_Missing_Values':     total_missing,
        'Duplicates_Found_Removed': duplicates_found,
        'Total_Invalid_Values':     total_invalid_vals,
        'Invalid_Values_Per_Column': invalid_counts,
        'Missing_Values_Per_Column': missing_counts,
    }


def print_validation_report(report: Dict) -> None:
    """Pretty-print the validation report to console."""
    print("=" * 60)
    print("           DATA VALIDATION REPORT")
    print("=" * 60)
    print(f"Records Loaded          : {report['Total_Records_Loaded']}")
    print(f"Records After Cleaning  : {report['Total_Records_Cleaned']}")
    print(f"Valid Records           : {report['Valid_Records']}")
    print(f"Invalid Records         : {report['Invalid_Records']}")
    print(f"Duplicates Removed      : {report['Duplicates_Found_Removed']}")
    print(f"Total Missing Values    : {report['Total_Missing_Values']}")
    print(f"Total Invalid Values    : {report['Total_Invalid_Values']}")
    print("-" * 60)
    print("Invalid Values per Column:")
    print(report['Invalid_Values_Per_Column'].to_string(index=False))
    print("-" * 60)
    print("Missing Values per Column:")
    print(report['Missing_Values_Per_Column'].to_string(index=False))
    print("=" * 60)
