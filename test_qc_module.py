"""
Test script to verify the data_qc module works correctly
"""

import pandas as pd
import numpy as np
from pathlib import Path
from data_qc import DataQCEngine


def create_sample_data(n_accounts=1000, month_suffix='01'):
    """Create sample monthly snapshot data for testing"""
    np.random.seed(42)
    
    # Generate account IDs
    account_ids = [f'RC_{i:06d}' for i in range(1, n_accounts + 1)]
    
    # Create sample features
    data = {
        'rc_account_id': account_ids,
        'feature1': np.random.choice(['A', 'B', 'C'], n_accounts),  # Categorical
        'feature2': np.random.randint(1, 100, n_accounts),  # Numerical
        'feature3': np.random.normal(50, 10, n_accounts),  # Numerical continuous
        'feature4': pd.date_range('2024-01-01', periods=n_accounts, freq='D')[:n_accounts],  # Date
    }
    
    df = pd.DataFrame(data)
    return df


def main():
    print("Creating sample data...")
    
    # Create sample benchmark data (3 months)
    benchmark_dfs = []
    for i in range(1, 4):
        df = create_sample_data(n_accounts=1000 + i * 10, month_suffix=f'{i:02d}')
        benchmark_dfs.append(df)
        print(f"  Created benchmark month {i}: {len(df)} records")
    
    # Create current month data (slightly different)
    current_df = create_sample_data(n_accounts=1050, month_suffix='04')
    # Introduce some changes for testing
    current_df.loc[0:50, 'feature1'] = 'D'  # New category
    current_df.loc[100:150, 'feature2'] = 999  # Outlier values
    print(f"  Created current month: {len(current_df)} records")
    
    # Define features to check
    features_under_check = ['feature1', 'feature2', 'feature3', 'feature4']
    
    # Initialize QC Engine
    print("\nInitializing QC Engine...")
    qc_engine = DataQCEngine(
        features_under_check=features_under_check,
        rc_account_id_col='rc_account_id',
        benchmark_months=3
    )
    
    # Run QC
    print("\nRunning QC checks...")
    summary_df = qc_engine.run_qc_from_dataframes(
        benchmark_dfs=benchmark_dfs,
        current_df=current_df,
        output_path='test_qc_summary.csv'
    )
    
    # Display results
    print("\n" + "="*80)
    print("QC SUMMARY RESULTS")
    print("="*80)
    print(summary_df.to_string(index=False))
    print("\n" + "="*80)
    
    print("\nTest completed successfully!")
    print("Check 'test_qc_summary.csv' for the detailed summary.")


if __name__ == '__main__':
    main()

