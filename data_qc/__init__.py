"""
Data QC Module for Monthly Snapshots

This module provides functionality to perform quality control checks
on monthly data snapshots, including feature type validation, cardinality
checks, distribution analysis (PSI), and account ID tracking.
"""

from .qc_engine import DataQCEngine
from .utils import (
    check_cardinality_by_month,
    get_new_accounts_count,
    get_disappeared_accounts_count,
    get_new_account_ids,
    get_disappeared_account_ids
)
from .color_output import (
    print_error, print_warning, print_success, print_info, print_highlight,
    format_issue, format_warning, format_success, format_info, format_highlight
)

__version__ = "0.1.0"
__all__ = [
    "DataQCEngine", 
    "check_cardinality_by_month",
    "get_new_accounts_count",
    "get_disappeared_accounts_count",
    "get_new_account_ids",
    "get_disappeared_account_ids",
    "print_error", "print_warning", "print_success", "print_info", "print_highlight",
    "format_issue", "format_warning", "format_success", "format_info", "format_highlight"
]

