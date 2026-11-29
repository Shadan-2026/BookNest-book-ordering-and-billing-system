import unittest
from app.models.book import Book
from app.models.cart import Cart
from app.exceptions.copies_unavailable_error import CopiesUnavailableError


class TestCalculations(unittest.TestCase):
    def test_line_total_calculation(self):
        book = Book("T01", "Python Programming", "Textbooks", 450.0, 12)
        self.assertEqual(book.line_total(3), 1350.00)

    def test_multiple_items_subtotal_calculation(self):
        cart = Cart()
        b1 = Book("T01", "Python Programming", "Textbooks", 450.0, 12)
        b2 = Book("N01", "The Alchemist", "Novels", 299.0, 10)
        cart.add_item(b1, 2)
        cart.add_item(b2, 1)
        self.assertEqual(cart.subtotal, 1199.00)

    def test_bulk_discount_ten_percent_calculation(self):
        cart = Cart()
        b1 = Book("B01", "Ruled Notebook 200pg", "Notebooks", 60.0, 40)
        b2 = Book("N01", "The Alchemist", "Novels", 299.0, 10)
        cart.add_item(b1, 4)
        cart.add_item(b2, 1)
        self.assertEqual(cart.discount, 53.90)

    def test_no_discount_below_threshold(self):
        cart = Cart()
        b1 = Book("B01", "Ruled Notebook 200pg", "Notebooks", 60.0, 40)
        cart.add_item(b1, 4)
        self.assertEqual(cart.discount, 0.00)

    def test_grand_total_calculation(self):
        cart = Cart()
        b1 = Book("B01", "Ruled Notebook 200pg", "Notebooks", 60.0, 40)
        b2 = Book("N01", "The Alchemist", "Novels", 299.0, 10)
        cart.add_item(b1, 4)
        cart.add_item(b2, 1)
        self.assertEqual(cart.grand_total, 485.10)

    def test_totals_tuple_calculation(self):
        cart = Cart()
        b1 = Book("B01", "Ruled Notebook 200pg", "Notebooks", 60.0, 40)
        b2 = Book("N01", "The Alchemist", "Novels", 299.0, 10)
        cart.add_item(b1, 4)
        cart.add_item(b2, 1)
        self.assertEqual(cart.totals(), (539.00, 53.90, 485.10))

    def test_decimal_rounding_calculations(self):
        cart = Cart()
        b1 = Book("T03", "Algorithms", "Textbooks", 33.33, 10)
        cart.add_item(b1, 5)
        self.assertEqual(cart.subtotal, 166.65)
        self.assertEqual(cart.discount, 16.67)
        self.assertEqual(cart.grand_total, 149.98)

    def test_repeated_item_addition_quantity_and_subtotal(self):
        cart = Cart()
        b1 = Book("T01", "Python Programming", "Textbooks", 450.0, 12)
        cart.add_item(b1, 2)
        cart.add_item(b1, 2)
        self.assertEqual(cart.items["T01"][1], 4)
        self.assertEqual(cart.subtotal, 1800.00)

    def test_cart_item_removal_subtotal_update(self):
        cart = Cart()
        b1 = Book("T01", "Python Programming", "Textbooks", 450.0, 12)
        b2 = Book("N01", "The Alchemist", "Novels", 299.0, 10)
        cart.add_item(b1, 1)
        cart.add_item(b2, 1)
        self.assertTrue(cart.remove_item("T01"))
        self.assertEqual(cart.subtotal, 299.00)

    def test_stock_reduction_calculation(self):
        book = Book("R01", "Oxford Dictionary", "Reference", 650.0, 3)
        book.reduce_stock(2)
        self.assertEqual(book.stock, 1)

    def test_copies_unavailable_error_on_exceeded_quantity(self):
        cart = Cart()
        book = Book("R01", "Oxford Dictionary", "Reference", 650.0, 3)
        with self.assertRaises(CopiesUnavailableError):
            cart.add_item(book, 4)


if __name__ == "__main__":
    unittest.main()