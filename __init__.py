"""
guardprint — Smart Debug Print & Variable Inspector

A drop-in replacement for print() with automatic context, pretty-printing,
and change tracking.

Features:
    - Smart print with auto variable name detection
    - File, line, function, timestamp context
    - Pretty printing for complex objects
    - Change detection between calls
    - Call stack tracing
    - Object diffing
    - Performance timing
    - ANSI color support
    - Zero external dependencies

Quick Start:
    >>> from guardprint import gprint
    >>> x = 42
    >>> gprint(x)
    [script.py:3 | <module>] 14:23:45.123
    x = 42

Example with change detection:
    >>> x = 10
    >>> gprint(x)
    >>> x = 20
    >>> gprint(x)
    ✎ CHANGED: 10 → 20

Author: Your Name
License: MIT
Repository: https://github.com/soumyapriyagoswami/guardprint.git
"""

__version__ = "1.0.0"
__author__ = "Soumyapriya Goswami"
__author_email__ = "soumyapriya.goswami.it2023@kgec.ac.in"
__license__ = "MIT"
__url__ = "https://github.com/soumyapriyagoswami/guardprint.git"
__description__ = "Smart Debug Print & Variable Inspector"

# Import all public classes and functions
from .core import (
    GuardPrint,
    gprint,
    trace,
    diff,
    timer,
    config,
    clear_history,
)

# Public API
__all__ = [
    # Version info
    "__version__",
    "__author__",
    "__author_email__",
    "__license__",
    "__url__",
    "__description__",
    # Main class
    "GuardPrint",
    # Global functions
    "gprint",
    "trace",
    "diff",
    "timer",
    "config",
    "clear_history",
]

# Metadata
__copyright__ = "Copyright 2024 guardprint contributors"

# Set up convenient namespace
_default_instance = None


def __getattr__(name):
    """Lazy initialization of default instance."""
    global _default_instance
    if name == "_default_instance":
        if _default_instance is None:
            _default_instance = GuardPrint()
        return _default_instance
    raise AttributeError(f"module '{__name__}' has no attribute '{name}'")