"""
Test script to verify CategoricalDtype detection
"""

import pandas as pd
from data_qc.utils import detect_feature_type

# Create a test series with CategoricalDtype
categories = ['Canceled', 'Disabled', 'Free', 'Initial', 'Not Confirmed', 
              'Paid', 'Suspended', 'Trial (other)']

# Test 1: Explicit CategoricalDtype
df1 = pd.DataFrame({
    'acct_status': pd.Categorical(['Paid', 'Free', 'Trial (other)', 'Paid', 'Canceled'], 
                                   categories=categories)
})

print("Test 1: Explicit CategoricalDtype")
print(f"  dtype: {df1['acct_status'].dtype}")
print(f"  detected type: {detect_feature_type(df1['acct_status'])}")
print()

# Test 2: Convert to categorical
df2 = pd.DataFrame({
    'acct_status': ['Paid', 'Free', 'Trial (other)', 'Paid', 'Canceled']
})
df2['acct_status'] = df2['acct_status'].astype('category')

print("Test 2: Converted to categorical")
print(f"  dtype: {df2['acct_status'].dtype}")
print(f"  detected type: {detect_feature_type(df2['acct_status'])}")
print()

# Test 3: Object dtype (should also be categorical)
df3 = pd.DataFrame({
    'acct_status': ['Paid', 'Free', 'Trial (other)', 'Paid', 'Canceled']
})

print("Test 3: Object dtype")
print(f"  dtype: {df3['acct_status'].dtype}")
print(f"  detected type: {detect_feature_type(df3['acct_status'])}")
print()

# Test 4: Your actual case
print("Test 4: Your actual case")
print("  If your series has CategoricalDtype, it should now be detected as 'categorical'")
print("  Run: detect_feature_type(your_series)")

