"""
Main Data QC Engine for Monthly Snapshots
"""

import pandas as pd
import numpy as np
from typing import List, Dict, Optional, Tuple
from pathlib import Path
import warnings
from datetime import datetime

from .utils import (
    detect_feature_type,
    calculate_psi,
    get_cardinality,
    load_monthly_snapshot
)


class DataQCEngine:
    """
    Data Quality Control Engine for Monthly Snapshots.
    
    Performs QC checks on monthly data snapshots including:
    - Feature type validation
    - Cardinality checks
    - Distribution stability (PSI)
    - Account ID tracking (new/disappeared)
    """
    
    def __init__(
        self,
        features_under_check: List[str],
        rc_account_id_col: str = 'rc_account_id',
        benchmark_months: int = 3
    ):
        """
        Initialize the QC Engine.
        
        Args:
            features_under_check: List of feature names to check
            rc_account_id_col: Name of the account ID column
            benchmark_months: Number of months to use as benchmark (default: 3)
        """
        self.features_under_check = features_under_check
        self.rc_account_id_col = rc_account_id_col
        self.benchmark_months = benchmark_months
        self.benchmark_data: Optional[pd.DataFrame] = None
        self.benchmark_account_ids: Optional[pd.Series] = None
        self.last_month_data: Optional[pd.DataFrame] = None
        self.last_month_account_ids: Optional[pd.Series] = None
        
    def load_benchmark_data(self, file_paths: List[str]) -> None:
        """
        Load benchmark data from the last N months.
        
        Args:
            file_paths: List of file paths for benchmark months (should be sorted by date)
        """
        if len(file_paths) != self.benchmark_months:
            raise ValueError(
                f"Expected {self.benchmark_months} benchmark files, "
                f"got {len(file_paths)}"
            )
        
        dfs = []
        all_account_ids = set()
        
        for file_path in file_paths:
            df = load_monthly_snapshot(file_path, self.rc_account_id_col)
            dfs.append(df)
            all_account_ids.update(df[self.rc_account_id_col].unique())
        
        # Combine all benchmark data
        self.benchmark_data = pd.concat(dfs, ignore_index=True)
        self.benchmark_account_ids = pd.Series(list(all_account_ids))
        
        # Store last month's data separately for comparison
        self.last_month_data = dfs[-1].copy()
        self.last_month_account_ids = self.last_month_data[self.rc_account_id_col].unique()
        
        print(f"Loaded {len(file_paths)} benchmark months")
        print(f"Total benchmark records: {len(self.benchmark_data)}")
        print(f"Unique account IDs in benchmark: {len(self.benchmark_account_ids)}")
    
    def load_current_month(self, file_path: str) -> pd.DataFrame:
        """
        Load current month's snapshot.
        
        Args:
            file_path: Path to current month's data file
            
        Returns:
            DataFrame with current month's data
        """
        df = load_monthly_snapshot(file_path, self.rc_account_id_col)
        return df
    
    def check_feature_type_mismatch(
        self,
        feature: str,
        current_data: pd.DataFrame
    ) -> Tuple[bool, str, str]:
        """
        Check if feature type matches benchmark.
        
        Returns:
            (is_mismatch, benchmark_type, current_type)
        """
        if feature not in self.benchmark_data.columns:
            return True, "missing", "missing"
        
        if feature not in current_data.columns:
            return True, "present", "missing"
        
        benchmark_type = detect_feature_type(self.benchmark_data[feature])
        current_type = detect_feature_type(current_data[feature])
        
        is_mismatch = benchmark_type != current_type
        
        return is_mismatch, benchmark_type, current_type
    
    def get_cardinality_info(
        self,
        feature: str,
        current_data: pd.DataFrame
    ) -> Optional[int]:
        """
        Get cardinality (unique values) if less than 100.
        
        Returns:
            Cardinality if < 100, None otherwise
        """
        if feature not in current_data.columns:
            return None
        
        cardinality = get_cardinality(current_data[feature])
        
        if cardinality < 100:
            return cardinality
        return None
    
    def check_cardinality_change(
        self,
        feature: str,
        current_data: pd.DataFrame,
        threshold_pct: float = 0.5
    ) -> Tuple[bool, Optional[int], Optional[int], Optional[float]]:
        """
        Check if cardinality has changed significantly between benchmark and current month.
        
        Args:
            feature: Feature name to check
            current_data: Current month's DataFrame
            threshold_pct: Percentage change threshold to flag (default: 0.5 = 50%)
            
        Returns:
            Tuple of (has_significant_change, benchmark_cardinality, current_cardinality, pct_change)
        """
        if feature not in self.benchmark_data.columns:
            return False, None, None, None
        
        if feature not in current_data.columns:
            return False, None, None, None
        
        # Calculate cardinality for benchmark (use last month as reference)
        benchmark_cardinality = get_cardinality(self.last_month_data[feature])
        current_cardinality = get_cardinality(current_data[feature])
        
        # Calculate percentage change
        if benchmark_cardinality == 0:
            pct_change = float('inf') if current_cardinality > 0 else 0.0
        else:
            pct_change = abs(current_cardinality - benchmark_cardinality) / benchmark_cardinality
        
        # Flag if change exceeds threshold
        has_significant_change = pct_change >= threshold_pct
        
        return has_significant_change, benchmark_cardinality, current_cardinality, pct_change
    
    def calculate_distribution_psi(
        self,
        feature: str,
        current_data: pd.DataFrame,
        use_last_month_only: bool = False
    ) -> float:
        """
        Calculate PSI between benchmark and current distribution.
        
        Args:
            feature: Feature name to calculate PSI for
            current_data: Current month's DataFrame
            use_last_month_only: If True, compare against only last month of benchmark.
                                If False (default), compare against all benchmark months combined.
                                Using last month only provides a more direct month-over-month comparison.
        
        Returns:
            PSI value, or np.nan if PSI should not be calculated
        """
        if feature not in self.benchmark_data.columns:
            return np.nan
        
        if feature not in current_data.columns:
            return np.nan
        
        # Choose benchmark: all months combined or just last month
        if use_last_month_only and self.last_month_data is not None:
            benchmark_series = self.last_month_data[feature]
        else:
            benchmark_series = self.benchmark_data[feature]
        
        current_series = current_data[feature]
        
        # Check if PSI should be calculated
        # PSI is not meaningful for:
        # 1. Non-numerical features with < 10 cardinalities
        # 2. Very low cardinality features (too few categories for meaningful distribution comparison)
        benchmark_cardinality = get_cardinality(benchmark_series.dropna())
        current_cardinality = get_cardinality(current_series.dropna())
        max_cardinality = max(benchmark_cardinality, current_cardinality)
        
        # Check if numerical
        is_numerical = pd.api.types.is_numeric_dtype(benchmark_series)
        
        # Skip PSI for non-numerical features with < 10 cardinalities
        if not is_numerical and max_cardinality < 10:
            return np.nan  # Will be replaced with "PSI not calculated due to nature"
        
        psi = calculate_psi(benchmark_series, current_series)
        return psi
    
    def calculate_missing_rate(
        self,
        feature: str,
        data: pd.DataFrame
    ) -> float:
        """
        Calculate missing rate (percentage of null/NaN values) for a feature.
        
        Args:
            feature: Feature name
            data: DataFrame containing the feature
            
        Returns:
            Missing rate as a percentage (0.0 to 100.0)
        """
        if feature not in data.columns:
            return np.nan
        
        total = len(data)
        if total == 0:
            return np.nan
        
        missing = data[feature].isna().sum()
        missing_rate = (missing / total) * 100.0
        
        return missing_rate
    
    def track_account_changes(
        self,
        current_data: pd.DataFrame
    ) -> Tuple[int, int]:
        """
        Track new and disappeared account IDs compared to last month.
        
        Returns:
            (num_new_accounts, num_disappeared_accounts)
        """
        current_account_ids = set(current_data[self.rc_account_id_col].unique())
        last_month_account_ids = set(self.last_month_account_ids)
        
        new_accounts = current_account_ids - last_month_account_ids
        disappeared_accounts = last_month_account_ids - current_account_ids
        
        return len(new_accounts), len(disappeared_accounts)
    
    def run_qc(
        self,
        current_month_path: str,
        output_path: Optional[str] = None
    ) -> pd.DataFrame:
        """
        Run complete QC check on current month's data.
        
        Args:
            current_month_path: Path to current month's data file
            output_path: Optional path to save summary CSV
            
        Returns:
            DataFrame with QC summary
        """
        if self.benchmark_data is None:
            raise ValueError("Benchmark data not loaded. Call load_benchmark_data() first.")
        
        print(f"\nLoading current month data from: {current_month_path}")
        current_data = self.load_current_month(current_month_path)
        print(f"Current month records: {len(current_data)}")
        print(f"Unique account IDs in current month: {current_data[self.rc_account_id_col].nunique()}")
        
        # Track account changes
        num_new, num_disappeared = self.track_account_changes(current_data)
        print(f"\nAccount ID Changes:")
        print(f"  New accounts: {num_new}")
        print(f"  Disappeared accounts: {num_disappeared}")
        
        # Run QC checks for each feature
        results = []
        
        print(f"\nRunning QC checks on {len(self.features_under_check)} features...")
        
        for feature in self.features_under_check:
            print(f"  Checking feature: {feature}")
            
            # Feature type check
            is_mismatch, benchmark_type, current_type = self.check_feature_type_mismatch(
                feature, current_data
            )
            
            # Cardinality
            cardinality = self.get_cardinality_info(feature, current_data)
            
            # Cardinality change check
            has_card_change, bench_card, curr_card, pct_change = self.check_cardinality_change(
                feature, current_data, threshold_pct=0.5
            )
            
            # PSI (compare against all benchmark months combined to match direct calculate_psi usage)
            psi = self.calculate_distribution_psi(feature, current_data, use_last_month_only=False)
            
            # Format PSI value
            if np.isnan(psi):
                # Check why PSI is NaN
                benchmark_cardinality = get_cardinality(self.last_month_data[feature].dropna()) if feature in self.last_month_data.columns else 0
                current_cardinality = get_cardinality(current_data[feature].dropna()) if feature in current_data.columns else 0
                max_cardinality = max(benchmark_cardinality, current_cardinality)
                is_numerical = pd.api.types.is_numeric_dtype(self.last_month_data[feature]) if feature in self.last_month_data.columns else False
                
                if not is_numerical and max_cardinality < 10:
                    psi_display = 'PSI not calculated due to nature'
                else:
                    psi_display = 'N/A'
            else:
                psi_display = psi
            
            # Format cardinality change info
            if bench_card is not None and curr_card is not None:
                card_change_info = f"{bench_card} → {curr_card}"
                if has_card_change:
                    card_change_info += f" ({pct_change:.1%} change)"
            else:
                card_change_info = 'N/A'
            
            # Calculate missing rates
            benchmark_missing_rate = self.calculate_missing_rate(feature, self.last_month_data if self.last_month_data is not None else self.benchmark_data)
            current_missing_rate = self.calculate_missing_rate(feature, current_data)
            
            results.append({
                'feature': feature,
                'type_mismatch': is_mismatch,
                'benchmark_type': benchmark_type,
                'current_type': current_type,
                'cardinality': cardinality if cardinality is not None else '>= 100 or N/A',
                'cardinality_change': card_change_info,
                'cardinality_change_flag': has_card_change,
                'psi': psi_display,
                'benchmark_missing_rate_%': benchmark_missing_rate if not np.isnan(benchmark_missing_rate) else 'N/A',
                'current_missing_rate_%': current_missing_rate if not np.isnan(current_missing_rate) else 'N/A'
            })
        
        # Create summary DataFrame
        summary_df = pd.DataFrame(results)
        
        # Save to CSV if output path provided
        if output_path:
            summary_df.to_csv(output_path, index=False)
            print(f"\nQC summary saved to: {output_path}")
        
        return summary_df
    
    def run_qc_from_dataframes(
        self,
        benchmark_dfs: List[pd.DataFrame],
        current_df: pd.DataFrame,
        output_path: Optional[str] = None
    ) -> pd.DataFrame:
        """
        Run QC check using DataFrames directly (alternative to file-based approach).
        
        Args:
            benchmark_dfs: List of DataFrames for benchmark months (sorted by date)
            current_df: Current month's DataFrame
            output_path: Optional path to save summary CSV
            
        Returns:
            DataFrame with QC summary
        """
        if len(benchmark_dfs) != self.benchmark_months:
            raise ValueError(
                f"Expected {self.benchmark_months} benchmark DataFrames, "
                f"got {len(benchmark_dfs)}"
            )
        
        # Set benchmark data
        dfs = []
        all_account_ids = set()
        
        for df in benchmark_dfs:
            if self.rc_account_id_col not in df.columns:
                raise ValueError(f"Column '{self.rc_account_id_col}' not found in benchmark data")
            dfs.append(df)
            all_account_ids.update(df[self.rc_account_id_col].unique())
        
        self.benchmark_data = pd.concat(dfs, ignore_index=True)
        self.benchmark_account_ids = pd.Series(list(all_account_ids))
        
        # Store last month's data
        self.last_month_data = dfs[-1].copy()
        self.last_month_account_ids = self.last_month_data[self.rc_account_id_col].unique()
        
        # Run QC on current data
        num_new, num_disappeared = self.track_account_changes(current_df)
        
        results = []
        for feature in self.features_under_check:
            is_mismatch, benchmark_type, current_type = self.check_feature_type_mismatch(
                feature, current_df
            )
            cardinality = self.get_cardinality_info(feature, current_df)
            
            # Cardinality change check
            has_card_change, bench_card, curr_card, pct_change = self.check_cardinality_change(
                feature, current_df, threshold_pct=0.5
            )
            
            # PSI (compare against all benchmark months combined to match direct calculate_psi usage)
            psi = self.calculate_distribution_psi(feature, current_df, use_last_month_only=False)
            
            # Format PSI value
            if np.isnan(psi):
                # Check why PSI is NaN
                benchmark_cardinality = get_cardinality(self.last_month_data[feature].dropna()) if feature in self.last_month_data.columns else 0
                current_cardinality = get_cardinality(current_df[feature].dropna()) if feature in current_df.columns else 0
                max_cardinality = max(benchmark_cardinality, current_cardinality)
                is_numerical = pd.api.types.is_numeric_dtype(self.last_month_data[feature]) if feature in self.last_month_data.columns else False
                
                if not is_numerical and max_cardinality < 10:
                    psi_display = 'PSI not calculated due to nature'
                else:
                    psi_display = 'N/A'
            else:
                psi_display = psi
            
            # Format cardinality change info
            if bench_card is not None and curr_card is not None:
                card_change_info = f"{bench_card} → {curr_card}"
                if has_card_change:
                    card_change_info += f" ({pct_change:.1%} change)"
            else:
                card_change_info = 'N/A'
            
            # Calculate missing rates
            benchmark_missing_rate = self.calculate_missing_rate(feature, self.last_month_data if self.last_month_data is not None else self.benchmark_data)
            current_missing_rate = self.calculate_missing_rate(feature, current_df)
            
            results.append({
                'feature': feature,
                'type_mismatch': is_mismatch,
                'benchmark_type': benchmark_type,
                'current_type': current_type,
                'cardinality': cardinality if cardinality is not None else '>= 100 or N/A',
                'cardinality_change': card_change_info,
                'cardinality_change_flag': has_card_change,
                'psi': psi_display,
                'benchmark_missing_rate_%': benchmark_missing_rate if not np.isnan(benchmark_missing_rate) else 'N/A',
                'current_missing_rate_%': current_missing_rate if not np.isnan(current_missing_rate) else 'N/A'
            })
        
        summary_df = pd.DataFrame(results)
        
        if output_path:
            summary_df.to_csv(output_path, index=False)
        
        return summary_df

