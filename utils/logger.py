"""
Logger Module
Provides logging and output utilities.
"""

import sys


class Logger:
    """Simple logger for console output."""
    
    def __init__(self, verbose: bool = False):
        """
        Initialize logger.
        
        Args:
            verbose: Enable verbose output
        """
        self.verbose_enabled = verbose
    
    def info(self, message: str):
        """Print info message."""
        print(message)
    
    def error(self, message: str):
        """Print error message to stderr."""
        print(message, file=sys.stderr)
    
    def verbose(self, message: str):
        """Print verbose message if verbose mode is enabled."""
        if self.verbose_enabled:
            print(f"[VERBOSE] {message}")
    
    def success(self, message: str):
        """Print success message."""
        print(f"✓ {message}")
    
    def warning(self, message: str):
        """Print warning message."""
        print(f"⚠ {message}")
