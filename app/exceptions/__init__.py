"""
exceptions/__init__.py
Exports the custom exceptions package.
"""

from app.exceptions.copies_unavailable_error import CopiesUnavailableError

__all__ = ["CopiesUnavailableError"]
