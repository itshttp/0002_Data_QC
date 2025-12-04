"""
Example: Check Cardinality Changes Across Months

This script demonstrates how to identify significant cardinality changes,
like when n_mailbox drops from 1836 to 1.
"""

import pandas as pd
from data_qc.utils import check_cardinality_by_month


def main():
    """
    Example: Check cardinality changes for a feature
    """
    # ============================================================================
    # Load your data
    # ============================================================================
    # Replace this with your actual data loading
    # df = pd.read_csv('your_data.csv')
    
    # Example: Create sample data that mimics your issue
    import numpy as np
    
    data = []
    months = ['2025-07-01', '2025-08-01', '2025-09-01', '2025-10-01']
    cardinalities = [1802, 1827, 1836, 1]  # Your actual data
    
    for month, card in zip(months, cardinalities):
        # Create data with the specified cardinality
        n_accounts = 2000
        account_ids = [f'RC_{i:06d}' for i in range(1, n_accounts + 1)]
        
        # For the last month, create only 1 unique value
        if card == 1:
            mailbox_values = ['value_1'] * n_accounts
        else:
            mailbox_values = [f'mailbox_{i}' for i in range(card)]
            # Repeat values to fill all accounts
            mailbox_values = (mailbox_values * (n_accounts // card + 1))[:n_accounts]
        
        month_data = pd.DataFrame({
            'year_month': pd.to_datetime(month),
            'rc_account_id': account_ids,
            'n_mailbox': mailbox_values,
        })
        data.append(month_data)
    
    df = pd.concat(data, ignore_index=True)
    
    # ============================================================================
    # Check cardinality changes
    # ============================================================================
    print("="*80)
    print("CARDINALITY CHANGE ANALYSIS")
    print("="*80)
    
    result = check_cardinality_by_month(
        df,
        feature='n_mailbox',
        year_month_col='year_month',
        threshold_pct=0.5  # Flag changes >= 50%
    )
    
    print("\nCardinality by Month:")
    print(result.to_string(index=False))
    
    # ============================================================================
    # Identify issues
    # ============================================================================
    print("\n" + "="*80)
    print("SIGNIFICANT CHANGES DETECTED")
    print("="*80)
    
    significant_changes = result[result['significant_change'] == True]
    
    if len(significant_changes) > 0:
        print(f"\nFound {len(significant_changes)} month(s) with significant cardinality changes:")
        for _, row in significant_changes.iterrows():
            print(f"\n  Month: {row['year_month']}")
            print(f"  Change: {row['change_description']}")
            print(f"  Percentage Change: {row['pct_change']:.1%}")
    else:
        print("\nNo significant cardinality changes detected.")
    
    # ============================================================================
    # Quick check: Direct cardinality calculation
    # ============================================================================
    print("\n" + "="*80)
    print("DIRECT CARDINALITY CHECK (Your Original Method)")
    print("="*80)
    
    cardinality_by_month = df.groupby('year_month')['n_mailbox'].nunique()
    print(cardinality_by_month)
    
    # Calculate changes
    print("\nMonth-over-Month Changes:")
    prev_card = None
    for month, card in cardinality_by_month.items():
        if prev_card is not None:
            change = card - prev_card
            pct_change = abs(change) / prev_card if prev_card > 0 else 0
            status = "⚠️ SIGNIFICANT" if pct_change >= 0.5 else "OK"
            print(f"  {month}: {card} (change: {change:+d}, {pct_change:.1%}) {status}")
        else:
            print(f"  {month}: {card} (baseline)")
        prev_card = card


if __name__ == '__main__':
    main()

