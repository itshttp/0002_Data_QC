"""
Quick Notebook Example: Check Cardinality Changes

Copy this into your Jupyter notebook to check for cardinality changes
like when n_mailbox drops from 1836 to 1.
"""

# ============================================================================
# CELL 1: Import and check cardinality
# ============================================================================
from data_qc.utils import check_cardinality_by_month
import pandas as pd

# Your data (already loaded)
# df = your_dataframe

# Check cardinality changes for a specific feature
result = check_cardinality_by_month(
    df,
    feature='n_mailbox',  # Replace with your feature name
    year_month_col='year_month',  # Replace if your column has different name
    threshold_pct=0.5  # Flag changes >= 50%
)

# Display results
display(result)

# ============================================================================
# CELL 2: Filter significant changes
# ============================================================================
significant_changes = result[result['significant_change'] == True]

if len(significant_changes) > 0:
    print(f"⚠️ Found {len(significant_changes)} significant change(s):")
    display(significant_changes)
else:
    print("✓ No significant cardinality changes detected")

# ============================================================================
# CELL 3: Quick direct check (alternative method)
# ============================================================================
# Direct cardinality calculation (like your original method)
cardinality_by_month = df.groupby('year_month')['n_mailbox'].nunique()
print("\nCardinality by Month:")
print(cardinality_by_month)

# Calculate percentage changes
print("\nMonth-over-Month Changes:")
prev_card = None
for month, card in cardinality_by_month.items():
    if prev_card is not None:
        change = card - prev_card
        pct_change = abs(change) / prev_card if prev_card > 0 else 0
        status = "⚠️" if pct_change >= 0.5 else "✓"
        print(f"  {month}: {card} ({change:+d}, {pct_change:.1%}) {status}")
    else:
        print(f"  {month}: {card} (baseline)")
    prev_card = card

