import csv
import os
from typing import Dict, List, Optional
from app.models.book import Book


class Bookstore:
    """Manages the catalogue, search lookups, and CSV data persistence."""

    def __init__(self, csv_filepath: str = "books.csv"):
        self.csv_filepath = csv_filepath
        self._books: Dict[str, Book] = {}
        self.load()

    def load(self) -> None:
        """Loads books from books.csv into memory; warns if file is missing."""
        self._books.clear()
        if not os.path.exists(self.csv_filepath):
            print(f"[Notice] '{self.csv_filepath}' not found. Starting with an empty book list.")
            return

        try:
            with open(self.csv_filepath, mode="r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if not row:
                        continue
                    try:
                        book = Book(
                            code=row["code"],
                            name=row["name"],
                            category=row["category"],
                            price=float(row["price"]),
                            stock=int(row["stock"]),
                        )
                        self._books[book.code] = book
                    except (ValueError, KeyError) as e:
                        print(f"[Warning] Skipping invalid row {row}: {e}")
        except FileNotFoundError:
            print(f"[Notice] '{self.csv_filepath}' not found. Starting with an empty book list.")
        except Exception as e:
            print(f"[Error] Failed to read '{self.csv_filepath}': {e}")

    def save(self) -> None:
        """Saves current inventory state to books.csv immediately."""
        fieldnames = ["code", "name", "category", "price", "stock"]
        try:
            with open(self.csv_filepath, mode="w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                for book in self._books.values():
                    writer.writerow({
                        "code": book.code,
                        "name": book.name,
                        "category": book.category,
                        "price": int(book.price) if book.price.is_integer() else f"{book.price:.2f}",
                        "stock": book.stock,
                    })
        except Exception as e:
            print(f"[Error] Failed to save to '{self.csv_filepath}': {e}")

    def get_book(self, code: str) -> Optional[Book]:
        """Finds a book by its item code (case-insensitive)."""
        return self._books.get(code.strip().upper())

    def list_all(self) -> List[Book]:
        """Returns all books in the inventory."""
        return list(self._books.values())

    def search_by_name(self, query: str) -> List[Book]:
        """Performs case-insensitive partial substring search on book titles."""
        term = query.strip().lower()
        return [b for b in self._books.values() if term in b.name.lower()]

    def add_book(self, book: Book) -> bool:
        """Adds a new unique book and saves."""
        if book.code in self._books:
            return False
        self._books[book.code] = book
        self.save()
        return True

    def update_book(self, code: str, price: Optional[float] = None, stock: Optional[int] = None) -> bool:
        """Updates the price or stock of an existing book and saves."""
        book = self.get_book(code)
        if not book:
            return False
        if price is not None:
            if price <= 0:
                raise ValueError("Price must be greater than zero.")
            book.price = float(price)
        if stock is not None:
            if stock < 0:
                raise ValueError("Stock cannot be negative.")
            book.stock = int(stock)
        self.save()
        return True