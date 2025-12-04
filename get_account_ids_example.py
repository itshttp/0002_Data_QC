"""
Example: Get new and disappeared account IDs as lists

This script demonstrates how to get the actual account IDs (not just counts)
that newly appeared or disappeared between two monthly snapshots.
"""

import pandas as pd
from data_qc import get_new_account_ids, get_disappeared_account_ids


def main():
    """
    Example: Get account IDs as lists
    """
    # ============================================================================
    # Load your data
    # ============================================================================
    # Replace this with your actual data loading
    # df = pd.read_csv('your_data.csv')
    
    # Example: Create sample data
    import numpy as np
    np.random.seed(42)
    
    # Create two months of data
    month1_accounts = [f'RC_{i:06d}' for i in range(1, 1001)]  # 1000 accounts
    month2_accounts = [f'RC_{i:06d}' for i in range(1, 1001)]  # Same 1000
    month2_accounts.extend([f'RC_{i:06d}' for i in range(1001, 1051)])  # Add 50 new
    month2_accounts.remove('RC_000050')  # Remove 1 account
    
    df1 = pd.DataFrame({
        'year_month': '2024-09',
        'rc_account_id': month1_accounts,
        'feature1': np.random.choice(['A', 'B', 'C'], len(month1_accounts))
    })
    
    df2 = pd.DataFrame({
        'year_month': '2024-10',
        'rc_account_id': month2_accounts,
        'feature1': np.random.choice(['A', 'B', 'C'], len(month2_accounts))
    })
    
    df = pd.concat([df1, df2], ignore_index=True)
    
    # ============================================================================
    # Get account IDs
    # ============================================================================
    # Get two most recent months
    unique_months = sorted(df['year_month'].unique())
    last_month = unique_months[-2]
    current_month = unique_months[-1]
    
    print(f"Comparing: {last_month} → {current_month}\n")
    
    # Extract data
    last_month_df = df[df['year_month'] == last_month]
    current_month_df = df[df['year_month'] == current_month]
    
    # Get account IDs as lists
    new_account_ids = get_new_account_ids(
        last_month_df, 
        current_month_df, 
        rc_account_id_col='rc_account_id'
    )
    
    disappeared_account_ids = get_disappeared_account_ids(
        last_month_df, 
        current_month_df, 
        rc_account_id_col='rc_account_id'
    )
    
    # ============================================================================
    # Display results
    # ============================================================================
    print("="*80)
    print("ACCOUNT ID CHANGES")
    print("="*80)
    
    print(f"\nNew Account IDs ({len(new_account_ids)}):")
    if len(new_account_ids) > 0:
        print(f"  First 10: {new_account_ids[:10]}")
        if len(new_account_ids) > 10:
            print(f"  ... and {len(new_account_ids) - 10} more")
        print(f"  Last 10: {new_account_ids[-10:]}")
        
        # Save to file
        pd.Series(new_account_ids, name='rc_account_id').to_csv(
            'new_account_ids.csv', index=False, header=True
        )
        print(f"\n  → Saved to: new_account_ids.csv")
    else:
        print("  None")
    
    print(f"\nDisappeared Account IDs ({len(disappeared_account_ids)}):")
    if len(disappeared_account_ids) > 0:
        print(f"  IDs: {disappeared_account_ids}")
        
        # Save to file
        pd.Series(disappeared_account_ids, name='rc_account_id').to_csv(
            'disappeared_account_ids.csv', index=False, header=True
        )
        print(f"\n  → Saved to: disappeared_account_ids.csv")
    else:
        print("  None")
    
    # ============================================================================
    # Usage in your notebook
    # ============================================================================
    print("\n" + "="*80)
    print("QUICK USAGE IN NOTEBOOK")
    print("="*80)
    print("""
# Get account IDs as lists
from data_qc import get_new_account_ids, get_disappeared_account_ids

# Your data
unique_months = sorted(df['year_month'].unique())
last_month_df = df[df['year_month'] == unique_months[-2]]
current_month_df = df[df['year_month'] == unique_months[-1]]

# Get lists of account IDs
new_ids = get_new_account_ids(last_month_df, current_month_df, 'rc_account_id')
disappeared_ids = get_disappeared_account_ids(last_month_df, current_month_df, 'rc_account_id')

# Use them
print(f"New accounts: {len(new_ids)}")
print(f"New account IDs: {new_ids}")

# Save to CSV
pd.Series(new_ids, name='rc_account_id').to_csv('new_accounts.csv', index=False)
""")


if __name__ == '__main__':
    main()

