"""
Debug why PSI is 0.0007 for cardinality collapse 1836 -> 1
"""

import pandas as pd
import numpy as np
from data_qc.utils import calculate_psi, detect_feature_type

print("="*80)
print("Debugging PSI = 0.0007 for 1836 -> 1 collapse")
print("="*80)

# Test scenario: What if the remaining value was VERY common in benchmark?
# This would explain the low PSI

np.random.seed(42)
n_samples = 10000

# Scenario 1: Remaining value was 90% of benchmark data
print("\nScenario 1: Remaining value was 90% of benchmark")
unique_values = [f'value_{i}' for i in range(1836)]
common_value = 'value_0'

benchmark_90 = [common_value] * 9000
benchmark_90.extend(np.random.choice(unique_values[1:], size=1000))
benchmark_series_90 = pd.Series(benchmark_90)

current_series = pd.Series([common_value] * n_samples)

print(f"  Benchmark: {len(benchmark_series_90)} samples, {benchmark_series_90.nunique()} unique")
print(f"  Common value frequency: {benchmark_series_90.value_counts().iloc[0] / len(benchmark_series_90):.2%}")
print(f"  Feature type: {detect_feature_type(benchmark_series_90)}")

psi_90 = calculate_psi(benchmark_series_90, current_series)
print(f"  PSI: {psi_90:.10f}")

# Scenario 2: Remaining value was 95% of benchmark data
print("\nScenario 2: Remaining value was 95% of benchmark")
benchmark_95 = [common_value] * 9500
benchmark_95.extend(np.random.choice(unique_values[1:], size=500))
benchmark_series_95 = pd.Series(benchmark_95)

print(f"  Benchmark: {len(benchmark_series_95)} samples, {benchmark_series_95.nunique()} unique")
print(f"  Common value frequency: {benchmark_series_95.value_counts().iloc[0] / len(benchmark_series_95):.2%}")

psi_95 = calculate_psi(benchmark_series_95, current_series)
print(f"  PSI: {psi_95:.10f}")

# Scenario 3: Remaining value was 99% of benchmark data
print("\nScenario 3: Remaining value was 99% of benchmark")
benchmark_99 = [common_value] * 9900
benchmark_99.extend(np.random.choice(unique_values[1:], size=100))
benchmark_series_99 = pd.Series(benchmark_99)

print(f"  Benchmark: {len(benchmark_series_99)} samples, {benchmark_series_99.nunique()} unique")
print(f"  Common value frequency: {benchmark_series_99.value_counts().iloc[0] / len(benchmark_series_99):.2%}")

psi_99 = calculate_psi(benchmark_series_99, current_series)
print(f"  PSI: {psi_99:.10f}")

# Scenario 4: Check if feature might be detected as numerical
print("\n" + "="*80)
print("Checking if feature type detection affects PSI")
print("="*80)

# Test with numerical-like values
print("\nIf n_mailbox contains numerical values:")
numerical_benchmark = pd.Series([1.0] * 9000 + list(range(2, 1837)) * 5 + [1836] * 100)
numerical_current = pd.Series([1.0] * n_samples)

print(f"  Benchmark: {len(numerical_benchmark)} samples, {numerical_benchmark.nunique()} unique")
print(f"  Feature type: {detect_feature_type(numerical_benchmark)}")
print(f"  Most common value frequency: {numerical_benchmark.value_counts().iloc[0] / len(numerical_benchmark):.2%}")

psi_numerical = calculate_psi(numerical_benchmark, numerical_current)
print(f"  PSI (if numerical, uses bins): {psi_numerical:.10f}")

# Test with integer values that might be treated as categorical
print("\nIf n_mailbox contains integer values (might be categorical):")
int_benchmark = pd.Series([1] * 9000 + list(range(2, 1837)) * 5 + [1836] * 100)
int_current = pd.Series([1] * n_samples)

print(f"  Benchmark: {len(int_benchmark)} samples, {int_benchmark.nunique()} unique")
print(f"  Feature type: {detect_feature_type(int_benchmark)}")
print(f"  Most common value frequency: {int_benchmark.value_counts().iloc[0] / len(int_benchmark):.2%}")

psi_int = calculate_psi(int_benchmark, int_current)
print(f"  PSI (if categorical, uses unique values): {psi_int:.10f}")

print("\n" + "="*80)
print("CONCLUSION")
print("="*80)
print("""
For PSI to be 0.0007 with 1836 -> 1 collapse, the remaining value must have been:
- VERY common in benchmark (>95% frequency), OR
- The feature is detected as NUMERICAL (uses bins, not unique values)

If numerical:
- PSI uses 10 bins by default
- If most values fall in the same bin, PSI will be very low
- This is a MAJOR limitation for high-cardinality numerical features

RECOMMENDATION:
1. Check what the most common value in September was
2. Check if n_mailbox is detected as numerical or categorical
3. The cardinality_change_flag should still catch this issue!
""")

