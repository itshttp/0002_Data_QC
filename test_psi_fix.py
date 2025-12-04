"""
Test the fix for PSI penalty on numerical features with cardinality collapse
"""

import pandas as pd
import numpy as np
from data_qc.utils import calculate_psi, detect_feature_type

print("="*80)
print("Testing PSI Fix: Penalty for Numerical Features with Cardinality Collapse")
print("="*80)

# Simulate n_mailbox scenario: numerical feature, 1836 -> 1 collapse
np.random.seed(42)
n_samples = 10000

# Create benchmark with 1836 unique numerical values
# Most values are in a wide range, but one value might be common
unique_values = list(range(1, 1837))  # 1 to 1836

# Scenario: One value (e.g., 1) is very common (90% of data)
common_value = 1
benchmark_data = [common_value] * 9000
benchmark_data.extend(np.random.choice(unique_values[1:], size=1000))
benchmark_series = pd.Series(benchmark_data)

print(f"\nBenchmark (September):")
print(f"  Total samples: {len(benchmark_series)}")
print(f"  Unique values: {benchmark_series.nunique()}")
print(f"  Feature type: {detect_feature_type(benchmark_series)}")
print(f"  Most common value: {benchmark_series.value_counts().index[0]}")
print(f"  Most common value frequency: {benchmark_series.value_counts().iloc[0] / len(benchmark_series):.2%}")

# Current: Only one value remains
current_series = pd.Series([common_value] * n_samples)

print(f"\nCurrent Month (October):")
print(f"  Total samples: {len(current_series)}")
print(f"  Unique values: {current_series.nunique()}")

# Calculate PSI
psi = calculate_psi(benchmark_series, current_series)

print(f"\nPSI Result: {psi:.10f}")
print(f"\nInterpretation:")
if psi < 0.1:
    print(f"  ⚠️  PSI < 0.1: Still low (but should have penalty applied)")
elif psi < 0.25:
    print(f"  ⚠️  PSI 0.1-0.25: Moderate shift")
else:
    print(f"  ✓ PSI > 0.25: Significant shift detected (GOOD!)")

# Calculate expected penalty
expected_unique = len(benchmark_series.unique())
actual_unique = len(current_series.unique())
cardinality_ratio = actual_unique / expected_unique
penalty = -np.log(max(cardinality_ratio, 0.01))

print(f"\nCardinality Analysis:")
print(f"  Expected unique values: {expected_unique}")
print(f"  Actual unique values: {actual_unique}")
print(f"  Cardinality ratio: {cardinality_ratio:.6f}")
print(f"  Expected penalty: {penalty:.4f}")
print(f"  Penalty should be added to base PSI")

# Test with different common value frequencies
print("\n" + "="*80)
print("Testing with Different Common Value Frequencies")
print("="*80)

for freq in [0.50, 0.70, 0.90, 0.95, 0.99]:
    benchmark_test = [common_value] * int(n_samples * freq)
    benchmark_test.extend(np.random.choice(unique_values[1:], size=n_samples - int(n_samples * freq)))
    benchmark_test_series = pd.Series(benchmark_test)
    
    current_test = pd.Series([common_value] * n_samples)
    
    psi_test = calculate_psi(benchmark_test_series, current_test)
    
    print(f"\nCommon value frequency: {freq:.0%}")
    print(f"  PSI: {psi_test:.6f}")
    if psi_test < 0.001:
        print(f"  ⚠️  PSI is extremely low - penalty may not be enough")
    elif psi_test > 0.25:
        print(f"  ✓ PSI correctly flags the issue")

print("\n" + "="*80)
print("CONCLUSION")
print("="*80)
print("""
The fix now applies cardinality collapse penalty to BOTH numerical and categorical features.

However, if the base PSI is very low/negative (e.g., when the remaining value was
already very common), the final PSI might still be misleadingly low.

This is why the cardinality_change_flag is CRITICAL - it will catch this issue
regardless of PSI value!
""")

