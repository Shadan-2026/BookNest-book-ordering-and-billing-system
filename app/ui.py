"""
ui.py
User interface helpers and menu flows for BookNest.

Contains:
  - Input helpers (prompt_int, prompt_float, prompt_non_empty)
  - Display helpers (divider, clear_screen, print_book_table, print_bill)
  - Staff menu and staff flows (FR2, FR3, FR4, FR5)
  - Customer menu and customer flows (FR5, FR6, FR7, FR8, FR9)
  - Main menu dispatcher (FR1)
"""

import os
from app.exceptions import CopiesUnavailableError
from app.models import Book, Cart, VALID_CATEGORIES

STAFF_PASSWORD = "admin123"

# Running order number — starts at 1001 each program run (FR9)
_order_counter = 1000


def _next_order_number():
    """Increment and return the next order number."""
    global _order_counter
    _order_counter += 1
    return _order_counter


# ---------------------------------------------------------------------------
# Input helpers (FR11)
# ---------------------------------------------------------------------------

def prompt_int(prompt_text, allow_blank=False):
    """Prompt for a whole integer. Traps non-integer input and re-prompts."""
    while True:
        val = input(prompt_text).strip()
        if allow_blank and val == "":
            return None
        try:
            return int(val)
        except ValueError:
            print("Please enter a whole number.")


def prompt_float(prompt_text, allow_blank=False):
    """Prompt for a float. Traps non-numeric input and re-prompts."""
    while True:
        val = input(prompt_text).strip()
        if allow_blank and val == "":
            return None
        try:
            return float(val)
        except ValueError:
            print("Please enter a valid number.")


def prompt_non_empty(prompt_text):
    """Prompt for a non-empty string, re-prompting on empty/whitespace submissions."""
    while True:
        val = input(prompt_text).strip()
        if val:
            return val
        print("Input cannot be blank. Please try again.")


# ---------------------------------------------------------------------------
# Display helpers
# ---------------------------------------------------------------------------

def divider(width=46):
    """Print a horizontal divider rule."""
    print("-" * width)


def clear_screen():
    """Clear terminal output."""
    os.system("cls" if os.name == "nt" else "clear")


def print_book_table(books):
    """Print books showing 'Out of stock' when copies are 0 (FR5)."""
    if not books:
        print("No books found.")
        return
    print(f"{'Code':<6} {'Name':<26} {'Category':<14} {'Price':<10} {'Stock':<12}")
    divider(68)
    for b in books:
        stock_str = "Out of stock" if b.stock == 0 else str(b.stock)
        print(f"{b.code:<6} {b.name[:24]:<26} {b.category:<14} {b.price:<10.2f} {stock_str:<12}")


def _print_cart_lines(cart):
    """Print the contents and running subtotal of the cart (FR8)."""
    if cart.is_empty():
        print("Your cart is empty.")
        return
    print(f"{'Code':<6} {'Name':<24} {'Price':<10} {'Qty':<6} {'Line Total':<10}")
    divider(60)
    for code, (book, qty) in cart.items.items():
        line_total = round(book.price * qty, 2)
        print(f"{code:<6} {book.name[:22]:<24} {book.price:<10.2f} {qty:<6} {line_total:<10.2f}")
    divider(60)
    print(f"Total Books : {cart.total_quantity}")
    print(f"Subtotal    : {cart.subtotal:.2f}")


def _print_bill(order_no, cart):
    """Print the exact formatted receipt matching milestone specification (FR9)."""
    print("\n------ BookNest Bill ------")
    print(f"Order No: {order_no}")
    for _, (book, qty) in cart.items.items():
        line_total = round(book.price * qty, 2)
        desc = f"{book.name[:20]:<20} {qty:>2} x {book.price:<8.2f}"
        print(f"{desc:<33} {line_total:>11.2f}")
    divider(46)
    print(f"Subtotal {'':<23} {cart.subtotal:>14.2f}")
    if cart.discount > 0:
        print(f"Bulk discount (10%) {'':<12} -{cart.discount:>13.2f}")
    divider(46)
    print(f"Grand Total {'':<20} {cart.grand_total:>14.2f}")
    divider(46)
    print("Thank you! Happy reading.\n")


# ---------------------------------------------------------------------------
# Staff flows (FR2, FR3, FR4, FR5)
# ---------------------------------------------------------------------------

def staff_login(store):
    """Verify password; exit back to main menu immediately on failure (FR2)."""
    pwd = input("Enter password: ").strip()
    if pwd == STAFF_PASSWORD:
        staff_menu(store)
    else:
        print("Incorrect password.")


def staff_menu(store):
    """Show the staff menu and dispatch each choice until Back is chosen."""
    while True:
        print("\n--- Staff Menu ---")
        print("1. Add a book")
        print("2. Update a book")
        print("3. View all books")
        print("4. Back to main menu")
        choice = input("Enter choice: ").strip()

        if choice == "1":
            add_book_flow(store)
        elif choice == "2":
            update_book_flow(store)
        elif choice == "3":
            view_books_flow(store)
        elif choice == "4":
            break
        else:
            print("  Invalid option. Please enter 1-4.")


def add_book_flow(store):
    """Add a new book enforcing unique code, positive price, valid category (FR3)."""
    code = prompt_non_empty("Enter item code: ").upper()
    if store.get_book(code):
        print(f"Error: A book with item code '{code}' already exists.")
        return

    name = prompt_non_empty("Enter book name: ")

    print(f"Allowed categories: {', '.join(sorted(VALID_CATEGORIES))}")
    while True:
        cat = prompt_non_empty("Enter category: ")
        matched_cat = next((c for c in VALID_CATEGORIES if c.lower() == cat.lower()), None)
        if matched_cat:
            category = matched_cat
            break
        print(f"Category must be one of: {', '.join(sorted(VALID_CATEGORIES))}")

    while True:
        price = prompt_float("Enter price: ")
        if price > 0:
            break
        print("Price must be greater than zero.")

    while True:
        stock = prompt_int("Enter stock: ")
        if stock >= 0:
            break
        print("Stock cannot be negative.")

    book = Book(code, name, category, price, stock)
    store.add_book(book)
    print(f"Book '{name}' added successfully.")


def update_book_flow(store):
    """Update price or stock of an existing book (FR4)."""
    code = prompt_non_empty("Enter item code: ").upper()
    book = store.get_book(code)
    if not book:
        print(f"Book with code '{code}' not found.")
        return

    print(f"Updating '{book.name}' (Current Price: {book.price:.2f}, Stock: {book.stock})")
    print("Leave input blank to keep the current value.")

    while True:
        new_price = prompt_float("Enter new price: ", allow_blank=True)
        if new_price is None or new_price > 0:
            break
        print("Price must be greater than zero.")

    while True:
        new_stock = prompt_int("Enter new stock: ", allow_blank=True)
        if new_stock is None or new_stock >= 0:
            break
        print("Stock cannot be negative.")

    if new_price is None and new_stock is None:
        print("No changes made.")
        return

    store.update_book(code, price=new_price, stock=new_stock)
    print(f"Book '{code}' updated successfully.")


def view_books_flow(store):
    """Display the complete catalogue (FR5)."""
    print("\n--- Book List ---")
    print_book_table(store.list_all())


# ---------------------------------------------------------------------------
# Customer flows (FR5, FR6, FR7, FR8, FR9)
# ---------------------------------------------------------------------------

def customer_menu(store):
    """Show customer menu and dispatch choices until Back is chosen."""
    cart = Cart()

    while True:
        print("\n--- Customer Menu ---")
        print("1. View menu   2. Search   3. Add to cart")
        print("4. View cart   5. Place order   6. Back")
        choice = input("Enter choice: ").strip()

        if choice == "1":
            view_menu_flow(store)
        elif choice == "2":
            search_flow(store)
        elif choice == "3":
            add_to_cart_flow(store, cart)
        elif choice == "4":
            view_cart_flow(cart)
        elif choice == "5":
            if place_order_flow(store, cart):
                break
        elif choice == "6":
            break
        else:
            print("  Invalid option. Please enter 1-6.")


def view_menu_flow(store):
    """Display full book menu to customer."""
    print("\n--- Available Books ---")
    print_book_table(store.list_all())


def search_flow(store):
    """Case-insensitive partial title search (FR6)."""
    query = prompt_non_empty("Enter book name to search: ")
    results = store.search_by_name(query)
    print(f"\n--- Search results for '{query}' ---")
    print_book_table(results)


def add_to_cart_flow(store, cart):
    """Add an item with quantity checking stock (FR7)."""
    code = prompt_non_empty("Item code: ").upper()
    book = store.get_book(code)
    if not book:
        print(f"No book found with code '{code}'.")
        return

    if book.stock == 0:
        print(f"Sorry, {book.name} has no copies left.")
        return

    qty = prompt_int("Quantity: ")
    if qty <= 0:
        print("Quantity must be at least 1.")
        return

    try:
        cart.add_item(book, qty)
        print(f"Added {qty} x {book.name} to your cart.")
    except CopiesUnavailableError as e:
        print(f"Error: {e}")


def view_cart_flow(cart):
    """View cart subtotal and allow removing an item (FR8)."""
    print("\n--- Your Cart ---")
    _print_cart_lines(cart)
    if not cart.is_empty():
        ans = input("\nWould you like to remove an item? (y/n): ").strip().lower()
        if ans == "y":
            code = prompt_non_empty("Enter item code to remove: ").upper()
            if cart.remove_item(code):
                print(f"Item '{code}' removed from cart.")
            else:
                print(f"Item '{code}' is not in your cart.")


def place_order_flow(store, cart):
    """Validate stock, deduct stock, rewrite CSV, and print receipt (FR9, FR10)."""
    if cart.is_empty():
        print("Your cart is empty. Nothing to place.")
        return False

    # Check stock availability
    for code, (book, requested_qty) in cart.items.items():
        live_book = store.get_book(code)
        if not live_book or live_book.stock < requested_qty:
            available = live_book.stock if live_book else 0
            print(f"Cannot checkout: '{book.name}' only has {available} copies left in stock.")
            return False

    # Deduct stock
    for code, (_, requested_qty) in cart.items.items():
        live_book = store.get_book(code)
        live_book.reduce_stock(requested_qty)

    # Persist immediately to books.csv
    store.save()

    # Print bill with order number starting from 1001
    order_no = _next_order_number()
    _print_bill(order_no, cart)

    cart.clear()
    return True


# ---------------------------------------------------------------------------
# Main Menu (FR1)
# ---------------------------------------------------------------------------

def main_menu(store):
    """Display the main menu loop until user exits (FR1)."""
    while True:
        print("\n===== BookNest =====")
        print("1. Staff")
        print("2. Customer")
        print("3. Exit")
        choice = input("Enter choice: ").strip()

        if choice == "1":
            staff_login(store)
        elif choice == "2":
            customer_menu(store)
        elif choice == "3":
            print("Goodbye! See you at BookNest.")
            break
        else:
            print("  Invalid option. Please enter 1, 2 or 3.")