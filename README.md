# Data QC Module

A Python module for performing quality control checks on monthly data snapshots. This module validates feature types, checks cardinality, monitors distribution stability using PSI (Population Stability Index), and tracks account ID changes across monthly snapshots.

## Features

- **Feature Type Validation**: Detects and reports type mismatches between benchmark and current data
- **Cardinality Checks**: Reports unique value counts for features with < 100 unique values
- **Distribution Stability**: Calculates PSI (Population Stability Index) to detect distribution shifts
- **Account ID Tracking**: Monitors new and disappeared account IDs month-over-month
- **Comprehensive Reporting**: Generates CSV summary reports with all QC metrics

## Installation

### 1. Create Virtual Environment

```bash
# On Windows
python -m venv venv
venv\Scripts\activate

# On Linux/Mac
python -m venv venv
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

```python
from data_qc import DataQCEngine

# Define features to check
features_under_check = ['feature1', 'feature2', 'feature3']

# Initialize QC Engine
qc_engine = DataQCEngine(
    features_under_check=features_under_check,
    rc_account_id_col='rc_account_id',
    benchmark_months=3
)

# Load benchmark data (last 3 months)
benchmark_files = [
    'data/month_2024_01.csv',
    'data/month_2024_02.csv',
    'data/month_2024_03.csv',
]
qc_engine.load_benchmark_data(benchmark_files)

# Run QC on current month
summary_df = qc_engine.run_qc(
    current_month_path='data/month_2024_04.csv',
    output_path='qc_summary_2024_04.csv'
)
```

### Using DataFrames Directly

```python
import pandas as pd
from data_qc import DataQCEngine

# Load your data
benchmark_dfs = [
    pd.read_csv('data/month_2024_01.csv'),
    pd.read_csv('data/month_2024_02.csv'),
    pd.read_csv('data/month_2024_03.csv'),
]
current_df = pd.read_csv('data/month_2024_04.csv')

# Initialize and run QC
qc_engine = DataQCEngine(
    features_under_check=['feature1', 'feature2'],
    benchmark_months=3
)

summary_df = qc_engine.run_qc_from_dataframes(
    benchmark_dfs=benchmark_dfs,
    current_df=current_df,
    output_path='qc_summary.csv'
)
```

## Output Format

The QC summary CSV contains the following columns:

1. **feature**: Feature name
2. **type_mismatch**: Boolean indicating if feature type changed
3. **benchmark_type**: Feature type in benchmark data (categorical/numerical/date/unknown)
4. **current_type**: Feature type in current data
5. **cardinality**: Number of unique values (if < 100, otherwise ">= 100 or N/A")
6. **psi**: Population Stability Index value (higher = more distribution shift)
7. **new_accounts**: Number of new account IDs compared to last month
8. **disappeared_accounts**: Number of account IDs that disappeared compared to last month

### PSI Interpretation

- **PSI < 0.1**: Stable distribution (no significant change)
- **PSI 0.1 - 0.25**: Moderate shift (monitor closely)
- **PSI > 0.25**: Significant shift (investigation recommended)

## Data Requirements

- Monthly snapshot files in CSV or Parquet format
- Each file must contain a column with account IDs (default: `rc_account_id`)
- Files should be sorted chronologically (oldest to newest)
- All benchmark files and current file should have the same structure

## Module Structure

```
data_qc/
├── __init__.py          # Module initialization
├── qc_engine.py         # Main QC engine class
└── utils.py             # Utility functions (type detection, PSI calculation)
```

## Example

See `example_usage.py` for a complete working example.

## License

This project is provided as-is for internal use.

