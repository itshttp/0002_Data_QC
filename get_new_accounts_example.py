"""
Example: Get number of new accounts in recent monthly snapshot

This script demonstrates different ways to get the count of new accounts.
"""

import pandas as pd
from data_qc import DataQCEngine, get_new_accounts_count, get_disappeared_accounts_count


def main():
    """
    Example: Get new accounts count
    """
    # ============================================================================
    # Method 1: Using the QC Engine (returns counts in summary)
    # ============================================================================
    print("="*80)
    print("Method 1: Using QC Engine")
    print("="*80)
    
    # Initialize QC Engine
    qc_engine = DataQCEngine(
        features_under_check=['feature1', 'feature2'],
        rc_account_id_col='rc_account_id',
        benchmark_months=3
    )
    
    # Load benchmark data
    # qc_engine.load_benchmark_data([...])
    # summary_df = qc_engine.run_qc(...)
    
    # The summary DataFrame contains new_accounts and disappeared_accounts columns
    # new_count = summary_df['new_accounts'].iloc[0]
    # disappeared_count = summary_df['disappeared_accounts'].iloc[0]
    
    print("After running qc_engine.run_qc(), check:")
    print("  summary_df['new_accounts'].iloc[0]  # Number of new accounts")
    print("  summary_df['disappeared_accounts'].iloc[0]  # Number of disappeared accounts")
    
    # ============================================================================
    # Method 2: Using standalone utility function (recommended for quick checks)
    # ============================================================================
    print("\n" + "="*80)
    print("Method 2: Using Standalone Utility Function")
    print("="*80)
    
    # Example: Load your data
    # df = pd.read_csv('your_data.csv')
    
    # Get unique months
    # unique_months = sorted(df['year_month'].unique())
    # last_month = unique_months[-2]
    # current_month = unique_months[-1]
    
    # Extract data
    # last_month_df = df[df['year_month'] == last_month]
    # current_month_df = df[df['year_month'] == current_month]
    
    # Get counts
    # new_count = get_new_accounts_count(
    #     last_month_df, 
    #     current_month_df, 
    #     rc_account_id_col='rc_account_id'
    # )
    # disappeared_count = get_disappeared_accounts_count(
    #     last_month_df, 
    #     current_month_df, 
    #     rc_account_id_col='rc_account_id'
    # )
    
    # print(f"New accounts: {new_count}")
    # print(f"Disappeared accounts: {disappeared_count}")
    
    print("\nUsage:")
    print("  from data_qc import get_new_accounts_count")
    print("  ")
    print("  new_count = get_new_accounts_count(")
    print("      last_month_df, ")
    print("      current_month_df, ")
    print("      rc_account_id_col='rc_account_id'")
    print("  )")
    print("  print(f'New accounts: {new_count}')")
    
    # ============================================================================
    # Method 3: Using QC Engine's track_account_changes method
    # ============================================================================
    print("\n" + "="*80)
    print("Method 3: Using QC Engine's track_account_changes Method")
    print("="*80)
    
    print("After loading benchmark data:")
    print("  num_new, num_disappeared = qc_engine.track_account_changes(current_data)")
    print("  print(f'New accounts: {num_new}')")
    print("  print(f'Disappeared accounts: {num_disappeared}')")


if __name__ == '__main__':
    main()

