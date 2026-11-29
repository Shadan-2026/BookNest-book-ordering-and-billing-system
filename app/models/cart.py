from typing import Dict, List, Tuple
from app.models.book import Book
from app.exceptions.copies_unavailable_error import CopiesUnavailableError


class Cart:
    def __init__(self):
        # Format: {book_code: [Book, quantity]}
        self.items: Dict[str, List] = {}

    def add_item(self, book: Book, quantity: int = 1) -> None:
        """Adds a book or increments its quantity, validating against available stock."""
        if quantity <= 0:
            raise ValueError("Quantity must be greater than 0.")

        current_qty = self.items[book.code][1] if book.code in self.items else 0
        total_requested = current_qty + quantity

        if total_requested > book.stock:
            raise CopiesUnavailableError(
                f"Cannot add {quantity} item(s). In cart: {current_qty}, available stock: {book.stock}."
            )

        if book.code in self.items:
            self.items[book.code][1] += quantity
        else:
            self.items[book.code] = [book, quantity]

    def add(self, book: Book, quantity: int = 1) -> None:
        """Adds a book to the cart."""
        self.add_item(book, quantity)

    def remove_item(self, code) -> bool:
        """Removes an item completely from the cart by code or Book object."""
        raw_code = code.code if hasattr(code, "code") else str(code)
        code_upper = raw_code.strip().upper()
        if code_upper in self.items:
            del self.items[code_upper]
            return True
        return False

    def remove(self, code) -> bool:
        """Removes an item from the cart."""
        return self.remove_item(code)

    def clear(self) -> None:
        """Empties all items from the cart."""
        self.items.clear()

    @property
    def total_quantity(self) -> int:
        return sum(item[1] for item in self.items.values())

    @property
    def subtotal(self) -> float:
        return round(sum(book.price * qty for book, qty in self.items.values()), 2)

    def calculate_subtotal(self) -> float:
        """Returns rounded subtotal before discount."""
        return self.subtotal

    @property
    def discount(self) -> float:
        """10% bulk discount applied when total item count is 5 or more."""
        if self.total_quantity >= 5:
            return round(self.subtotal * 0.10, 2)
        return 0.0

    def calculate_discount(self) -> float:
        """Returns rounded bulk discount amount."""
        return self.discount

    @property
    def grand_total(self) -> float:
        return round(self.subtotal - self.discount, 2)

    def calculate_grand_total(self) -> float:
        """Returns final grand total after discount."""
        return self.grand_total

    def totals(self) -> Tuple[float, float, float]:
        """Returns (subtotal, discount, grand_total) tuple rounded to 2 decimals."""
        return (self.subtotal, self.discount, self.grand_total)

    def calculate_totals(self) -> Tuple[float, float, float]:
        """Alias for totals()."""
        return self.totals()

    def is_empty(self) -> bool:
        return len(self.items) == 0
