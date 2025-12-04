"""
Utility functions for data QC module
"""

import pandas as pd
import numpy as np
from typing import List, Dict, Tuple, Optional
from datetime import datetime


def detect_feature_type(series: pd.Series) -> str:
    """
    Detect the type of a feature based on its values.
    
    Returns: 'categorical', 'numerical', 'date', or 'unknown'
    """
    # Check if it's a date-like column (check dtype first, before dropping nulls)
    if pd.api.types.is_datetime64_any_dtype(series):
        return 'date'
    
    # Check if it's a categorical dtype (pandas CategoricalDtype)
    if pd.api.types.is_categorical_dtype(series):
        return 'categorical'
    
    # Check if numerical by dtype (this handles float32, float64, int32, int64, etc.)
    # Check both pandas API and numpy dtype
    if pd.api.types.is_numeric_dtype(series):
        return 'numerical'
    
    # Also check numpy numeric types directly
    if isinstance(series.dtype, (np.integer, np.floating, np.number)):
        return 'numerical'
    
    # Check common numeric dtype strings
    if str(series.dtype).startswith(('int', 'float', 'uint')):
        return 'numerical'
    
    # Remove null values for further type detection
    non_null = series.dropna()
    
    if len(non_null) == 0:
        # If all null but dtype is numeric, still return numerical
        if pd.api.types.is_numeric_dtype(series) or isinstance(series.dtype, (np.integer, np.floating, np.number)):
            return 'numerical'
        return 'unknown'
    
    # Try to convert to datetime (for object types)
    if series.dtype == 'object':
        sample = non_null.head(100)
        try:
            pd.to_datetime(sample, errors='raise')
            return 'date'
        except (ValueError, TypeError):
            pass
    
    # Check if it could be numeric but stored as object
    try:
        pd.to_numeric(non_null, errors='raise')
        return 'numerical'
    except (ValueError, TypeError):
        pass
    
    # Default to categorical for object types
    if series.dtype == 'object':
        return 'categorical'
    
    return 'unknown'


def calculate_psi(expected: pd.Series, actual: pd.Series, bins: int = 10) -> float:
    """
    Calculate Population Stability Index (PSI) between two distributions.
    
    PSI measures how much a distribution has shifted between two time periods.
    Lower PSI (< 0.1) indicates stable distribution.
    
    Args:
        expected: Expected distribution (benchmark)
        actual: Actual distribution (current)
        bins: Number of bins for numerical features
    
    Returns:
        PSI value (float)
    """
    # Handle missing values
    expected_clean = expected.dropna()
    actual_clean = actual.dropna()
    
    if len(expected_clean) == 0 or len(actual_clean) == 0:
        return np.nan
    
    # For numerical features, use bins
    if pd.api.types.is_numeric_dtype(expected_clean):
        # Create bins based on expected distribution
        min_val = min(expected_clean.min(), actual_clean.min())
        max_val = max(expected_clean.max(), actual_clean.max())
        
        if min_val == max_val:
            return 0.0
        
        bin_edges = np.linspace(min_val, max_val, bins + 1)
        bin_edges[0] = -np.inf
        bin_edges[-1] = np.inf
        
        expected_counts, _ = np.histogram(expected_clean, bins=bin_edges)
        actual_counts, _ = np.histogram(actual_clean, bins=bin_edges)
    else:
        # For categorical features, use unique values
        all_values = pd.concat([expected_clean, actual_clean]).unique()
        expected_counts = expected_clean.value_counts().reindex(all_values, fill_value=0).values
        actual_counts = actual_clean.value_counts().reindex(all_values, fill_value=0).values
        
        # Special handling for cardinality collapse (e.g., 1800 -> 1 unique values)
        # If actual has much fewer unique values than expected, this is a major shift
        expected_unique = len(expected_clean.unique())
        actual_unique = len(actual_clean.unique())
        
        # If cardinality dropped dramatically (e.g., >90% reduction), boost PSI
        if expected_unique > 10 and actual_unique < expected_unique * 0.1:
            # This is a significant cardinality collapse
            # Calculate base PSI first, then apply penalty
            pass  # Will calculate below, but this signals the issue
    
    # Normalize to probabilities
    expected_probs = expected_counts / len(expected_clean)
    actual_probs = actual_counts / len(actual_clean)
    
    # Use a smaller epsilon for better sensitivity, but handle log(0) carefully
    # For values that are truly zero, use a very small epsilon relative to sample size
    epsilon = max(1e-6, 1.0 / (len(expected_clean) + len(actual_clean)))
    
    # Only apply epsilon to truly zero probabilities, not to very small ones
    expected_probs = np.where(expected_probs == 0, epsilon, expected_probs)
    actual_probs = np.where(actual_probs == 0, epsilon, actual_probs)
    
    # Calculate PSI
    psi = np.sum((actual_probs - expected_probs) * np.log(actual_probs / expected_probs))
    
    # Apply penalty for cardinality collapse (for both categorical and high-cardinality numerical features)
    expected_unique = len(expected_clean.unique())
    actual_unique = len(actual_clean.unique())
    
    # If cardinality dropped significantly, add penalty to PSI
    # This is critical for detecting issues like 1836 -> 1 collapse
    if expected_unique > 10 and actual_unique < expected_unique:
        cardinality_ratio = actual_unique / max(expected_unique, 1)
        # Penalty: if cardinality dropped by 90%, add significant penalty
        if cardinality_ratio < 0.1:
            # Add penalty proportional to the collapse
            penalty = -np.log(max(cardinality_ratio, 0.01))  # Log penalty for collapse
            psi = psi + penalty
    
    return psi


def get_cardinality(series: pd.Series) -> int:
    """Get the number of unique values in a series."""
    return series.nunique()


def get_new_account_ids(
    last_month_data: pd.DataFrame,
    current_month_data: pd.DataFrame,
    rc_account_id_col: str = 'rc_account_id'
) -> list:
    """
    Get the list of new account IDs that appeared in the current month
    compared to the last month.
    
    Args:
        last_month_data: DataFrame from the previous month
        current_month_data: DataFrame from the current month
        rc_account_id_col: Name of the account ID column
        
    Returns:
        List of new account IDs (sorted)
        
    Example:
        >>> new_account_ids = get_new_account_ids(last_month_df, current_month_df, 'rc_account_id')
        >>> print(f"New accounts: {len(new_account_ids)}")
        >>> print(new_account_ids[:10])  # Show first 10
    """
    if rc_account_id_col not in last_month_data.columns:
        raise ValueError(f"Column '{rc_account_id_col}' not found in last_month_data")
    if rc_account_id_col not in current_month_data.columns:
        raise ValueError(f"Column '{rc_account_id_col}' not found in current_month_data")
    
    last_month_ids = set(last_month_data[rc_account_id_col].unique())
    current_month_ids = set(current_month_data[rc_account_id_col].unique())
    
    new_accounts = current_month_ids - last_month_ids
    return sorted(list(new_accounts))


def get_disappeared_account_ids(
    last_month_data: pd.DataFrame,
    current_month_data: pd.DataFrame,
    rc_account_id_col: str = 'rc_account_id'
) -> list:
    """
    Get the list of account IDs that disappeared in the current month
    compared to the last month.
    
    Args:
        last_month_data: DataFrame from the previous month
        current_month_data: DataFrame from the current month
        rc_account_id_col: Name of the account ID column
        
    Returns:
        List of disappeared account IDs (sorted)
        
    Example:
        >>> disappeared_account_ids = get_disappeared_account_ids(last_month_df, current_month_df)
        >>> print(f"Disappeared accounts: {len(disappeared_account_ids)}")
        >>> print(disappeared_account_ids[:10])  # Show first 10
    """
    if rc_account_id_col not in last_month_data.columns:
        raise ValueError(f"Column '{rc_account_id_col}' not found in last_month_data")
    if rc_account_id_col not in current_month_data.columns:
        raise ValueError(f"Column '{rc_account_id_col}' not found in current_month_data")
    
    last_month_ids = set(last_month_data[rc_account_id_col].unique())
    current_month_ids = set(current_month_data[rc_account_id_col].unique())
    
    disappeared_accounts = last_month_ids - current_month_ids
    return sorted(list(disappeared_accounts))


def get_new_accounts_count(
    last_month_data: pd.DataFrame,
    current_month_data: pd.DataFrame,
    rc_account_id_col: str = 'rc_account_id'
) -> int:
    """
    Get the number of new account IDs that appeared in the current month
    compared to the last month.
    
    Args:
        last_month_data: DataFrame from the previous month
        current_month_data: DataFrame from the current month
        rc_account_id_col: Name of the account ID column
        
    Returns:
        Number of new account IDs
        
    Example:
        >>> new_count = get_new_accounts_count(last_month_df, current_month_df, 'rc_account_id')
        >>> print(f"New accounts: {new_count}")
    """
    new_account_ids = get_new_account_ids(last_month_data, current_month_data, rc_account_id_col)
    return len(new_account_ids)


def get_disappeared_accounts_count(
    last_month_data: pd.DataFrame,
    current_month_data: pd.DataFrame,
    rc_account_id_col: str = 'rc_account_id'
) -> int:
    """
    Get the number of account IDs that disappeared in the current month
    compared to the last month.
    
    Args:
        last_month_data: DataFrame from the previous month
        current_month_data: DataFrame from the current month
        rc_account_id_col: Name of the account ID column
        
    Returns:
        Number of disappeared account IDs
        
    Example:
        >>> disappeared_count = get_disappeared_accounts_count(last_month_df, current_month_df)
        >>> print(f"Disappeared accounts: {disappeared_count}")
    """
    disappeared_account_ids = get_disappeared_account_ids(last_month_data, current_month_data, rc_account_id_col)
    return len(disappeared_account_ids)


def check_cardinality_by_month(
    df: pd.DataFrame,
    feature: str,
    year_month_col: str = 'year_month',
    threshold_pct: float = 0.5
) -> pd.DataFrame:
    """
    Check cardinality changes for a feature across months.
    
    This function helps identify features with significant cardinality changes,
    like the example where n_mailbox dropped from 1836 to 1.
    
    Args:
        df: DataFrame containing all monthly snapshots with 'year_month' column
        feature: Feature name to check
        year_month_col: Column name that identifies the month
        threshold_pct: Percentage change threshold to flag (default: 0.5 = 50%)
        
    Returns:
        DataFrame with cardinality by month and change flags
        
    Example:
        >>> df = pd.read_csv('data.csv')
        >>> result = check_cardinality_by_month(df, 'n_mailbox', 'year_month')
        >>> print(result)
        >>> # Shows cardinality for each month and flags significant changes
    """
    if feature not in df.columns:
        raise ValueError(f"Feature '{feature}' not found in DataFrame")
    
    if year_month_col not in df.columns:
        raise ValueError(f"Column '{year_month_col}' not found in DataFrame")
    
    # Calculate cardinality by month
    cardinality_by_month = df.groupby(year_month_col)[feature].nunique().sort_index()
    
    # Create result DataFrame
    result_df = pd.DataFrame({
        'year_month': cardinality_by_month.index,
        'cardinality': cardinality_by_month.values
    })
    
    # Calculate month-over-month changes
    result_df['prev_cardinality'] = result_df['cardinality'].shift(1)
    result_df['cardinality_change'] = result_df['cardinality'] - result_df['prev_cardinality']
    
    # Calculate percentage change
    result_df['pct_change'] = (
        result_df['cardinality_change'].abs() / result_df['prev_cardinality']
    ).fillna(0)
    
    # Flag significant changes
    result_df['significant_change'] = result_df['pct_change'] >= threshold_pct
    
    # Format change description
    result_df['change_description'] = result_df.apply(
        lambda row: (
            f"{int(row['prev_cardinality'])} → {int(row['cardinality'])} "
            f"({row['pct_change']:.1%} change)" if pd.notna(row['prev_cardinality'])
            else f"{int(row['cardinality'])} (baseline)"
        ),
        axis=1
    )
    
    return result_df[['year_month', 'cardinality', 'change_description', 
                      'significant_change', 'pct_change']]


def load_monthly_snapshot(file_path: str, rc_account_id_col: str = 'rc_account_id') -> pd.DataFrame:
    """
    Load a monthly snapshot from file.
    
    Supports CSV and Parquet formats.
    """
    if file_path.endswith('.parquet'):
        df = pd.read_parquet(file_path)
    elif file_path.endswith('.csv'):
        df = pd.read_csv(file_path)
    else:
        raise ValueError(f"Unsupported file format. Expected .csv or .parquet, got {file_path}")
    
    if rc_account_id_col not in df.columns:
        raise ValueError(f"Column '{rc_account_id_col}' not found in data")
    
    return df

