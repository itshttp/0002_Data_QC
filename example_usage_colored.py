"""
Example usage of the Data QC module with colored output

This script demonstrates how to use the DataQCEngine to perform
quality control checks on monthly data snapshots with color-coded output.
"""

import pandas as pd
from data_qc import DataQCEngine
from data_qc.color_output import (
    colorize, Colors, 
    print_error, print_warning, print_success, print_info, print_highlight,
    format_issue, format_warning, format_success, format_info, format_highlight
)
from pathlib import Path


def display_qc_results(summary_df: pd.DataFrame, output_file: str):
    """
    Display QC results with color-coded output highlighting issues and key findings.
    
    Args:
        summary_df: DataFrame with QC summary results
        output_file: Path to output file
    """
    # ============================================================================
    # STEP 6: Display results
    # ============================================================================
    print("\n" + "="*80)
    print_highlight("QC SUMMARY")
    print("="*80)
    print(summary_df.to_string(index=False))
    print("\n" + "="*80)
    
    # ============================================================================
    # STEP 7: Check for issues
    # ============================================================================
    print("\n" + format_issue("ISSUES DETECTED:"))
    
    # Type mismatches - RED (Critical)
    issues = summary_df[summary_df['type_mismatch'] == True]
    if len(issues) > 0:
        print_error(f"  {len(issues)} features with type mismatches:")
        for _, row in issues.iterrows():
            print_error(f"    * {row['feature']}: {row['benchmark_type']} -> {row['current_type']}")
    else:
        print_success("  No type mismatches detected")
    
    # High PSI - YELLOW (Warning)
    high_psi = summary_df[
        (summary_df['psi'] != 'N/A') & 
        (summary_df['psi'] != 'PSI not calculated due to nature') &
        (pd.to_numeric(summary_df['psi'], errors='coerce') > 0.25)
    ]
    if len(high_psi) > 0:
        print_warning(f"  {len(high_psi)} features with high PSI (>0.25, indicating distribution shift):")
        for _, row in high_psi.iterrows():
            psi_val = row['psi']
            if isinstance(psi_val, (int, float)):
                psi_str = f"{psi_val:.3f}"
            else:
                psi_str = str(psi_val)
            print_warning(f"    * {row['feature']}: PSI = {psi_str}")
    else:
        print_success("  No significant distribution shifts detected (PSI < 0.25)")
    
    # Cardinality changes - YELLOW (Warning)
    if 'cardinality_change_flag' in summary_df.columns:
        card_changes = summary_df[summary_df['cardinality_change_flag'] == True]
        if len(card_changes) > 0:
            print_warning(f"  {len(card_changes)} features with significant cardinality changes:")
            for _, row in card_changes.iterrows():
                print_warning(f"    * {row['feature']}: {row['cardinality_change']}")
        else:
            print_success("  No significant cardinality changes detected")
    
    # Missing rates summary
    if 'benchmark_missing_rate_%' in summary_df.columns and 'current_missing_rate_%' in summary_df.columns:
        print_info(f"\n  Missing Rates Summary:")
        high_missing = summary_df[
            (pd.to_numeric(summary_df['benchmark_missing_rate_%'], errors='coerce') > 10) |
            (pd.to_numeric(summary_df['current_missing_rate_%'], errors='coerce') > 10)
        ]
        if len(high_missing) > 0:
            print_warning(f"  {len(high_missing)} features with high missing rates (>10%):")
            for _, row in high_missing.iterrows():
                bench_miss = row['benchmark_missing_rate_%']
                curr_miss = row['current_missing_rate_%']
                print_warning(f"    * {row['feature']}: Benchmark={bench_miss}%, Current={curr_miss}%")
        else:
            print_success("  No features with high missing rates (>10%)")
    
    print_success(f"\nQC summary saved to: {output_file}")


def main():
    # Define features to check
    features_under_check = [
        'feature1',
        'feature2',
        'feature3',
        # Add your feature names here
    ]
    
    # Initialize QC Engine
    qc_engine = DataQCEngine(
        features_under_check=features_under_check,
        rc_account_id_col='rc_account_id',
        benchmark_months=3
    )
    
    # Load benchmark data (last 3 months)
    # Replace these paths with your actual file paths
    benchmark_files = [
        'data/month_2024_01.csv',  # 3 months ago
        'data/month_2024_02.csv',  # 2 months ago
        'data/month_2024_03.csv',  # 1 month ago (last month)
    ]
    
    print("Loading benchmark data...")
    qc_engine.load_benchmark_data(benchmark_files)
    
    # Run QC on current month
    current_month_file = 'data/month_2024_04.csv'  # Current month
    output_file = 'qc_summary_2024_04.csv'
    
    print("\nRunning QC checks...")
    summary_df = qc_engine.run_qc(
        current_month_path=current_month_file,
        output_path=output_file
    )
    
    # Display results with color coding
    display_qc_results(summary_df, output_file)


if __name__ == '__main__':
    main()

