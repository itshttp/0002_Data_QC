"""
Test why PSI is low (0.0007) when cardinality drops from 1836 to 1
"""

import pandas as pd
import numpy as np
from data_qc.utils import calculate_psi, detect_feature_type

print("="*80)
print("Testing PSI for Cardinality Collapse: 1836 -> 1")
print("="*80)

# Simulate the scenario
np.random.seed(42)
n_samples_benchmark = 10000
n_samples_current = 10000

# Create benchmark data with 1836 unique values
# Simulate realistic distribution where one value might be more common
unique_values = [f'value_{i}' for i in range(1836)]

# Create a distribution where values have varying frequencies
# Most values are rare, but a few are more common
weights = np.random.exponential(scale=0.5, size=1836)
weights = weights / weights.sum()

benchmark_data = np.random.choice(unique_values, size=n_samples_benchmark, p=weights)
benchmark_series = pd.Series(benchmark_data)

print(f"\nBenchmark (September):")
print(f"  Total samples: {len(benchmark_series)}")
print(f"  Unique values: {benchmark_series.nunique()}")
print(f"  Most common value: {benchmark_series.value_counts().index[0]}")
print(f"  Most common value frequency: {benchmark_series.value_counts().iloc[0] / len(benchmark_series):.4%}")

# Check feature type
feature_type = detect_feature_type(benchmark_series)
print(f"  Feature type detected: {feature_type}")

# Create current data with only 1 unique value (the most common one from benchmark)
most_common_value = benchmark_series.value_counts().index[0]
most_common_freq = benchmark_series.value_counts().iloc[0] / len(benchmark_series)

current_data = [most_common_value] * n_samples_current
current_series = pd.Series(current_data)

print(f"\nCurrent Month (October):")
print(f"  Total samples: {len(current_series)}")
print(f"  Unique values: {current_series.nunique()}")
print(f"  Value: {most_common_value}")

# Calculate PSI
psi = calculate_psi(benchmark_series, current_series)

print(f"\nPSI Result: {psi:.10f}")
print(f"\nInterpretation:")
if psi < 0.1:
    print(f"  ⚠️  PSI < 0.1: Considered 'stable' (but this is MISLEADING!)")
    print(f"  ⚠️  Despite 99.95% cardinality collapse (1836 -> 1), PSI is very low!")
elif psi < 0.25:
    print(f"  ⚠️  PSI 0.1-0.25: Moderate shift")
else:
    print(f"  ✓ PSI > 0.25: Significant shift detected")

# Calculate what the penalty should be
expected_unique = len(benchmark_series.unique())
actual_unique = len(current_series.unique())
cardinality_ratio = actual_unique / expected_unique
penalty = -np.log(max(cardinality_ratio, 0.01))

print(f"\nCardinality Analysis:")
print(f"  Expected unique values: {expected_unique}")
print(f"  Actual unique values: {actual_unique}")
print(f"  Cardinality ratio: {cardinality_ratio:.6f}")
print(f"  Expected penalty: {penalty:.4f}")

# Test with different frequencies of the remaining value
print("\n" + "="*80)
print("Testing PSI with Different Frequencies of Remaining Value")
print("="*80)

for target_freq in [0.001, 0.01, 0.05, 0.10, 0.20, 0.50]:
    # Create benchmark where one value has target_freq frequency
    n_common = int(n_samples_benchmark * target_freq)
    n_other = n_samples_benchmark - n_common
    
    benchmark_mixed = [most_common_value] * n_common
    # Fill rest with other unique values
    other_values = [v for v in unique_values if v != most_common_value]
    benchmark_mixed.extend(np.random.choice(other_values, size=n_other))
    benchmark_test = pd.Series(benchmark_mixed)
    
    current_test = pd.Series([most_common_value] * n_samples_current)
    
    psi_test = calculate_psi(benchmark_test, current_test)
    
    print(f"\nIf remaining value was {target_freq:.1%} in benchmark:")
    print(f"  PSI: {psi_test:.6f}")
    if psi_test < 0.001:
        print(f"  ⚠️  PSI is extremely low despite 99.95% cardinality collapse!")

print("\n" + "="*80)
print("CONCLUSION")
print("="*80)
print("""
PSI measures DISTRIBUTION SHIFT, not CARDINALITY COLLAPSE.

If the single remaining value was already common in the benchmark:
- The distribution shift might be small (e.g., 10% -> 100%)
- PSI will be low even though cardinality collapsed 99.95%

This is why:
1. The cardinality_change_flag is CRITICAL - it will catch this issue
2. PSI alone is not sufficient for detecting cardinality problems
3. Always check both PSI AND cardinality changes together

The penalty in calculate_psi() helps, but if the base PSI is very low/negative,
the final PSI might still be misleadingly low.
""")

