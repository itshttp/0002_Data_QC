"""
Test script to verify float32 detection
"""

import pandas as pd
import numpy as np
from data_qc.utils import detect_feature_type

# Test 1: float32 dtype
print("Test 1: float32 dtype")
df1 = pd.DataFrame({
    'use_conf_mins_diff': np.array([1.5, 2.3, 3.7, 4.1, 5.9], dtype=np.float32)
})
print(f"  dtype: {df1['use_conf_mins_diff'].dtype}")
print(f"  detected type: {detect_feature_type(df1['use_conf_mins_diff'])}")
print()

# Test 2: float32 with NaN values
print("Test 2: float32 with NaN values")
df2 = pd.DataFrame({
    'use_conf_mins_diff': np.array([1.5, np.nan, 3.7, np.nan, 5.9], dtype=np.float32)
})
print(f"  dtype: {df2['use_conf_mins_diff'].dtype}")
print(f"  detected type: {detect_feature_type(df2['use_conf_mins_diff'])}")
print()

# Test 3: float32 all NaN
print("Test 3: float32 all NaN")
df3 = pd.DataFrame({
    'use_conf_mins_diff': np.array([np.nan, np.nan, np.nan], dtype=np.float32)
})
print(f"  dtype: {df3['use_conf_mins_diff'].dtype}")
print(f"  detected type: {detect_feature_type(df3['use_conf_mins_diff'])}")
print()

# Test 4: Multiple float32 columns
print("Test 4: Multiple float32 columns")
df4 = pd.DataFrame({
    'use_conf_mins_diff': np.array([1.5, 2.3, 3.7], dtype=np.float32),
    'use_conf_calls_diff': np.array([10.0, 20.0, 30.0], dtype=np.float32),
    'num_resolved_support_cases': np.array([5.0, 6.0, 7.0], dtype=np.float32),
    'total_cases': np.array([100.0, 200.0, 300.0], dtype=np.float32)
})

for col in df4.columns:
    detected = detect_feature_type(df4[col])
    print(f"  {col}: dtype={df4[col].dtype}, detected={detected}")

print("\nAll tests completed!")

