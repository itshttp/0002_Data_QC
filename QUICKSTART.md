# Quick Start Guide

## Setup (Windows)

1. **Create and activate virtual environment:**
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

   Or use the setup script:
   ```bash
   setup_venv.bat
   ```

## Basic Usage

```python
from data_qc import DataQCEngine

# 1. Define which features to check
features_under_check = [
    'feature1',
    'feature2',
    'feature3',
    # Add all features you want to monitor
]

# 2. Initialize the QC engine
qc_engine = DataQCEngine(
    features_under_check=features_under_check,
    rc_account_id_col='rc_account_id',  # Your account ID column name
    benchmark_months=3  # Use last 3 months as benchmark
)

# 3. Load benchmark data (last 3 months, sorted chronologically)
benchmark_files = [
    'data/month_2024_01.csv',  # 3 months ago
    'data/month_2024_02.csv',  # 2 months ago
    'data/month_2024_03.csv',  # 1 month ago (last month)
]
qc_engine.load_benchmark_data(benchmark_files)

# 4. Run QC on current month
summary_df = qc_engine.run_qc(
    current_month_path='data/month_2024_04.csv',
    output_path='qc_summary_2024_04.csv'
)

# 5. Review the summary
print(summary_df)
```

## Test the Module

Run the test script to verify everything works:

```bash
python test_qc_module.py
```

This will create sample data and run QC checks, generating `test_qc_summary.csv`.

## Understanding the Output

The QC summary CSV contains:

- **feature**: Feature name
- **type_mismatch**: `True` if feature type changed (e.g., categorical → numerical)
- **benchmark_type**: Type in benchmark (categorical/numerical/date/unknown)
- **current_type**: Type in current month
- **cardinality**: Number of unique values (only shown if < 100)
- **psi**: Population Stability Index
  - < 0.1: Stable
  - 0.1-0.25: Moderate shift
  - > 0.25: Significant shift
- **new_accounts**: Count of new account IDs vs last month
- **disappeared_accounts**: Count of disappeared account IDs vs last month

## File Formats Supported

- CSV files (`.csv`)
- Parquet files (`.parquet`)

## Next Steps

1. Update `features_under_check` with your actual feature names
2. Point to your actual data files
3. Run QC checks monthly
4. Review summary CSV for any issues

