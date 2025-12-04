"""
Color output utilities for terminal/console output
"""

import sys
from typing import Optional

# ANSI color codes
class Colors:
    """ANSI color codes for terminal output"""
    # Reset
    RESET = '\033[0m'
    
    # Text colors
    BLACK = '\033[30m'
    RED = '\033[31m'
    GREEN = '\033[32m'
    YELLOW = '\033[33m'
    BLUE = '\033[34m'
    MAGENTA = '\033[35m'
    CYAN = '\033[36m'
    WHITE = '\033[37m'
    
    # Bright colors
    BRIGHT_BLACK = '\033[90m'
    BRIGHT_RED = '\033[91m'
    BRIGHT_GREEN = '\033[92m'
    BRIGHT_YELLOW = '\033[93m'
    BRIGHT_BLUE = '\033[94m'
    BRIGHT_MAGENTA = '\033[95m'
    BRIGHT_CYAN = '\033[96m'
    BRIGHT_WHITE = '\033[97m'
    
    # Background colors
    BG_RED = '\033[41m'
    BG_GREEN = '\033[42m'
    BG_YELLOW = '\033[43m'
    BG_BLUE = '\033[44m'
    
    # Styles
    BOLD = '\033[1m'
    DIM = '\033[2m'
    UNDERLINE = '\033[4m'


def colorize(text: str, color: str, bold: bool = False) -> str:
    """
    Colorize text for terminal output.
    
    Args:
        text: Text to colorize
        color: Color code (use Colors class constants)
        bold: Whether to make text bold
        
    Returns:
        Colorized text string
    """
    if not sys.stdout.isatty():
        # Not a terminal, return plain text
        return text
    
    result = color
    if bold:
        result += Colors.BOLD
    result += str(text) + Colors.RESET
    return result


def print_error(text: str, bold: bool = True):
    """Print error message in red"""
    print(colorize(text, Colors.RED, bold=bold))


def print_warning(text: str, bold: bool = False):
    """Print warning message in yellow"""
    print(colorize(text, Colors.YELLOW, bold=bold))


def print_success(text: str, bold: bool = False):
    """Print success message in green"""
    print(colorize(text, Colors.GREEN, bold=bold))


def print_info(text: str, bold: bool = False):
    """Print info message in blue"""
    print(colorize(text, Colors.BLUE, bold=bold))


def print_highlight(text: str, bold: bool = True):
    """Print highlighted message in cyan"""
    print(colorize(text, Colors.CYAN, bold=bold))


def format_issue(text: str) -> str:
    """Format issue text in red"""
    return colorize(text, Colors.RED, bold=True)


def format_warning(text: str) -> str:
    """Format warning text in yellow"""
    return colorize(text, Colors.YELLOW, bold=False)


def format_success(text: str) -> str:
    """Format success text in green"""
    return colorize(text, Colors.GREEN, bold=False)


def format_info(text: str) -> str:
    """Format info text in blue"""
    return colorize(text, Colors.BLUE, bold=False)


def format_highlight(text: str) -> str:
    """Format highlight text in cyan"""
    return colorize(text, Colors.CYAN, bold=True)

