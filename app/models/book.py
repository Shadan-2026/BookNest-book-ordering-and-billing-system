from app.exceptions.copies_unavailable_error import CopiesUnavailableError

VALID_CATEGORIES = {"Textbooks", "Novels", "Notebooks", "Reference"}


class Book:
    """Represents an individual book item in the inventory."""

    def __init__(self, code: str, name: str, category: str, price: float, stock: int):
        price = float(price)
        stock = int(stock)

        if price <= 0:
            raise ValueError("Price must be greater than 0.")
        if stock < 0:
            raise ValueError("Stock cannot be negative.")
        if category not in VALID_CATEGORIES:
            raise ValueError(f"Category must be one of: {', '.join(sorted(VALID_CATEGORIES))}")

        self.code = code.strip().upper()
        self.name = name.strip()
        self.category = category.strip()
        self.price = price
        self.stock = stock

    def line_total(self, quantity: int) -> float:
        """Calculate line total for a given quantity rounded to 2 decimals."""
        if quantity < 0:
            raise ValueError("Quantity cannot be negative.")
        return round(self.price * quantity, 2)

    def reduce_stock(self, quantity: int) -> None:
        """Reduces the in-stock count, raising CopiesUnavailableError if insufficient."""
        if quantity <= 0:
            raise ValueError("Quantity must be positive.")
        if quantity > self.stock:
            raise CopiesUnavailableError(
                f"Requested {quantity} copies, but only {self.stock} are available."
            )
        self.stock -= quantity

    def to_dict(self) -> dict:
        """Converts the Book object to a dictionary for CSV persistence."""
        return {
            "code": self.code,
            "name": self.name,
            "category": self.category,
            "price": f"{self.price:.2f}",
            "stock": str(self.stock),
        }

    def __repr__(self) -> str:
        return f"Book({self.code}, {self.name}, {self.price}, {self.stock})"