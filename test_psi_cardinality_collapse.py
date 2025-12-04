"""
Test PSI calculation for cardinality collapse scenario

This tests why PSI might be low when cardinality drops from 1800 to 1.
"""

import pandas as pd
import numpy as np
from data_qc.utils import calculate_psi

# Simulate the scenario: 1800 unique values -> 1 unique value
print("="*80)
print("Testing PSI for Cardinality Collapse (1800 -> 1)")
print("="*80)

# Create benchmark data with 1800 unique values
np.random.seed(42)
n_samples = 10000
# Create 1800 unique values with varying frequencies
unique_values = [f'value_{i}' for i in range(1800)]
# Some values more common than others
weights = np.random.exponential(scale=1.0, size=1800)
weights = weights / weights.sum()  # Normalize

benchmark_data = np.random.choice(unique_values, size=n_samples, p=weights)
benchmark_series = pd.Series(benchmark_data)

print(f"\nBenchmark:")
print(f"  Total samples: {len(benchmark_series)}")
print(f"  Unique values: {benchmark_series.nunique()}")
print(f"  Most common value frequency: {benchmark_series.value_counts().iloc[0] / len(benchmark_series):.2%}")

# Create current data with only 1 unique value (the most common one from benchmark)
most_common_value = benchmark_series.value_counts().index[0]
current_data = [most_common_value] * n_samples
current_series = pd.Series(current_data)

print(f"\nCurrent Month:")
print(f"  Total samples: {len(current_series)}")
print(f"  Unique values: {current_series.nunique()}")
print(f"  Value: {most_common_value}")

# Calculate PSI
psi = calculate_psi(benchmark_series, current_series)

print(f"\nPSI Result: {psi:.4f}")
print(f"\nInterpretation:")
if psi < 0.1:
    print("  ⚠️  PSI < 0.1: Considered 'stable' (but this is misleading!)")
elif psi < 0.25:
    print("  ⚠️  PSI 0.1-0.25: Moderate shift")
else:
    print("  ✓ PSI > 0.25: Significant shift detected")

print("\n" + "="*80)
print("Why PSI might be low:")
print("="*80)
print("""
1. If the single remaining value was common in benchmark (e.g., 10% frequency),
   PSI might not reflect the full severity of the collapse.

2. Epsilon smoothing (1e-6) for zero probabilities can dilute the signal when
   many categories disappear.

3. PSI measures distribution shift, not cardinality collapse. A feature can
   have low PSI but still have a cardinality issue.

RECOMMENDATION: Always check the cardinality_change_flag in addition to PSI!
The cardinality change detection should catch this issue even if PSI doesn't.
""")

# Test with different scenarios
print("\n" + "="*80)
print("Testing Different Scenarios")
print("="*80)

scenarios = [
    ("Most common value (10% in benchmark)", 0.10),
    ("Common value (5% in benchmark)", 0.05),
    ("Rare value (0.1% in benchmark)", 0.001),
]

for scenario_name, freq in scenarios:
    # Create benchmark with specific frequency for one value
    n_common = int(n_samples * freq)
    n_other = n_samples - n_common
    
    benchmark_mixed = [most_common_value] * n_common
    benchmark_mixed.extend(np.random.choice(unique_values[1:], size=n_other))
    benchmark_test = pd.Series(benchmark_mixed)
    
    current_test = pd.Series([most_common_value] * n_samples)
    
    psi_test = calculate_psi(benchmark_test, current_test)
    
    print(f"\n{scenario_name}:")
    print(f"  PSI: {psi_test:.4f}")

