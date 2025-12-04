"""
Explanation of PSI Calculation and Why It Might Be Low

This script explains how PSI is calculated and why you might see low PSI values.
"""

import pandas as pd
import numpy as np
from data_qc.utils import calculate_psi

print("="*80)
print("HOW PSI IS CALCULATED")
print("="*80)

print("""
PSI (Population Stability Index) Formula:
  PSI = Σ (Actual_Prob - Expected_Prob) × ln(Actual_Prob / Expected_Prob)

Where:
  - Expected_Prob = frequency of each value/category in benchmark data
  - Actual_Prob = frequency of each value/category in current data

Interpretation:
  - PSI < 0.1:  Stable distribution (no significant change)
  - PSI 0.1-0.25: Moderate shift (monitor closely)
  - PSI > 0.25: Significant shift (investigation recommended)
""")

print("\n" + "="*80)
print("WHY PSI MIGHT BE LOW (< 0.01)")
print("="*80)

print("""
1. BENCHMARK DATA SIZE:
   - Current implementation uses ALL benchmark months combined (e.g., 3 months)
   - This creates a much larger sample size in benchmark vs current month
   - Larger sample sizes can make distributions appear more stable
   - SOLUTION: Compare against last month only (month-over-month comparison)

2. DISTRIBUTION SIMILARITY:
   - If distributions are genuinely similar, PSI will be low
   - This is actually GOOD - it means your data is stable!

3. EPSILON SMOOTHING:
   - Very small probabilities are smoothed with epsilon (1e-6)
   - This prevents log(0) errors but can slightly reduce PSI sensitivity

4. NUMERICAL FEATURES WITH BINS:
   - Numerical features use 10 bins by default
   - If values are spread across bins similarly, PSI will be low
   - This indicates stable distribution across value ranges
""")

print("\n" + "="*80)
print("EXAMPLE: PSI Calculation")
print("="*80)

# Example 1: Similar distributions (low PSI)
print("\nExample 1: Similar Distributions (Should have LOW PSI)")
benchmark1 = pd.Series(['A', 'A', 'B', 'B', 'C', 'C', 'C', 'C'])
current1 = pd.Series(['A', 'A', 'B', 'B', 'C', 'C', 'C', 'C'])
psi1 = calculate_psi(benchmark1, current1)
print(f"Benchmark: {benchmark1.value_counts().to_dict()}")
print(f"Current:   {current1.value_counts().to_dict()}")
print(f"PSI: {psi1:.6f} (Low = Stable)")

# Example 2: Different distributions (high PSI)
print("\nExample 2: Different Distributions (Should have HIGH PSI)")
benchmark2 = pd.Series(['A', 'A', 'A', 'A', 'B', 'B', 'C', 'C'])
current2 = pd.Series(['C', 'C', 'C', 'C', 'B', 'B', 'A', 'A'])
psi2 = calculate_psi(benchmark2, current2)
print(f"Benchmark: {benchmark2.value_counts().to_dict()}")
print(f"Current:   {current2.value_counts().to_dict()}")
print(f"PSI: {psi2:.6f} (High = Significant shift)")

# Example 3: Large benchmark vs small current
print("\nExample 3: Large Benchmark vs Small Current (Can have LOW PSI)")
benchmark3 = pd.Series(['A'] * 1000 + ['B'] * 1000 + ['C'] * 1000)  # 3000 samples
current3 = pd.Series(['A'] * 10 + ['B'] * 10 + ['C'] * 10)  # 30 samples
psi3 = calculate_psi(benchmark3, current3)
print(f"Benchmark: {len(benchmark3)} samples, {benchmark3.value_counts().to_dict()}")
print(f"Current:   {len(current3)} samples, {current3.value_counts().to_dict()}")
print(f"PSI: {psi3:.6f} (Low even though sample sizes differ)")

print("\n" + "="*80)
print("RECOMMENDATION")
print("="*80)

print("""
For month-over-month comparison, the QC engine now compares:
  - Last month of benchmark (not all benchmark months combined)
  - vs Current month

This provides a more direct and fair comparison.

If you want to compare against ALL benchmark months (aggregated baseline):
  - Set use_last_month_only=False in calculate_distribution_psi()
  - This gives you a comparison against the overall historical baseline

If PSI is consistently low (< 0.01) for all features:
  - This might indicate your data is genuinely stable month-over-month
  - Check cardinality changes and type mismatches for other issues
  - Low PSI is not necessarily a problem - it means distributions are stable!
""")

