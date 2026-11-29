"""
BookNest - Bookstore Order and Billing System entry point.
"""

import sys
from app.bookstore import Bookstore
from app.ui import main_menu


def main():
    """Start the BookNest console application."""
    bookstore = Bookstore("books.csv")
    try:
        main_menu(bookstore)
    except (KeyboardInterrupt, EOFError):
        print("\nBookNest session ended.")
        sys.exit(0)


if __name__ == "__main__":
    main()
