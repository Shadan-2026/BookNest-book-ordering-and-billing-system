"""
copies_unavailable_error.py
Custom exception raised when a requested quantity exceeds available stock.
"""


class CopiesUnavailableError(Exception):
    """Raised when a customer requests more copies than are in stock."""
    pass
