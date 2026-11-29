# BookNest - Bookstore Order and Billing System

BookNest is a modular Python 3 console application designed for campus bookstore counter computers. It provides separated workflows for **Staff** (inventory management) and **Customers** (browsing, shopping cart, and order checkout with a 10% bulk discount for 5 or more books), backed by a persistent CSV storage engine.

---

## Architecture & Project Structure

The project follows clean Object-Oriented Programming (OOP) and Single Responsibility principles, maintaining one class per file:

```text
booknest-bookstore-order-and-billing-system-fastapi/
│
├── app/
│   ├── exceptions/
│   │   ├── __init__.py
│   │   └── copies_unavailable_error.py  # Custom CopiesUnavailableError exception
│   ├── models/
│   │   ├── __init__.py
│   │   ├── book.py                      # Book entity (attributes, validation, reduce_stock)
│   │   └── cart.py                      # Cart entity (item aggregation, totals, 10% discount)
│   ├── bookstore.py                     # Bookstore catalogue & CSV persistence manager
│   ├── ui.py                            # Reusable input helpers, CLI menus & screen flows
│   └── main.py                          # Application entry point
│
├── tests/
│   └── test_calculations.py             # Deterministic tests (subtotal, discount, totals, rounding)
│
├── books.csv                            # Persistent CSV data storage for books
└── README.md
```

---

## Behind the Scenes: How It Works

### 1. Console UI & Interaction Flow

The console interface operates on a stateful, non-terminating interaction loop:

- **State & Session Isolation**:
  When the application starts, `main_menu()` manages customer sessions with a fresh `Cart` object and an order counter starting at `1001`. Customers can browse, search, update carts, and complete orders across menus.
- **Hierarchical Routing**:
  - **Main Menu**: Routes to either Staff Flow, Customer Flow, or exits cleanly.
  - **Staff Flow**: Protected by password authentication (`admin123`). If incorrect, the user is immediately routed back to the main menu without retries.
  - **Customer Flow**: Exposes menu actions (View menu, Search, Add to cart, View cart, Place order, Back).
- **Input Validation & Crash Prevention (FR11)**:
  Instead of wrapping raw `input()` in fragmented `try...except` blocks across menus, the UI utilizes reusable input validation loops:
  - `prompt_int(msg)`: Traps non-integer input, displays `"Please enter a whole number."`, and re-prompts until valid.
  - `prompt_float(msg)`: Traps invalid numbers, ensures valid prices, and re-prompts on errors.
  - `prompt_non_empty(msg)`: Prevents empty or whitespace-only submissions.
  - `KeyboardInterrupt` / `EOFError`: Caught gracefully at the entry point to exit cleanly without dumping stack traces.

---

### 2. Business Logic & Domain Models

- **`Book` (`app/models/book.py`)**:
  - Represents an inventory item (`code`, `name`, `category`, `price`, `stock`).
  - Enforces domain constraints: item price must be $> 0$, stock must be $\ge 0$, and category must be valid (`Textbooks`, `Novels`, `Notebooks`, `Reference`).
  - Implements `reduce_stock(qty)`: verifies sufficient stock is available; if not, it raises `CopiesUnavailableError`.
- **`Cart` (`app/models/cart.py`)**:
  - Stores items internally as `{code: [Book, quantity]}`.
  - Adding the same item repeatedly increments the quantity of that existing line rather than duplicating lines.
  - Adding items checks that the total requested quantity in the cart does not exceed available stock.
  - Calculates subtotal (`sum(price * quantity)`), 10% bulk discount when total book count $\ge 5$ (`round(subtotal * 0.10, 2)`), and grand total (`round(subtotal - discount, 2)`), with rounding strictly capped at 2 decimal places.
- **`CopiesUnavailableError` (`app/exceptions/copies_unavailable_error.py`)**:
  - Custom domain exception raised when an order or cart request exceeds available stock.
  - Caught in `add_to_cart_flow()` and `place_order_flow()` in `ui.py` to notify the user with a friendly warning rather than crashing.

---

### 3. Data Persistence & File Handling Logic

BookNest persists its catalogue to `books.csv` in the root project directory:

```csv
code,name,category,price,stock
T01,Python Programming,Textbooks,450,12
T02,Data Structures,Textbooks,520,6
N01,The Alchemist,Novels,299,10
N02,Wings of Fire,Novels,250,0
B01,Ruled Notebook 200pg,Notebooks,60,40
R01,Oxford Dictionary,Reference,650,3
```

#### File Loading Flow (`load`):
1. On startup, `Bookstore.__init__()` invokes `self.load()`.
2. Attempts to open `books.csv` using `csv.DictReader` with UTF-8 encoding.
3. If `books.csv` is missing, the bookstore starts with an empty dictionary `{}` without crashing, and an informative notice is printed.
4. Each row is converted into a `Book` instance and cached in `self._books` dictionary keyed by uppercase item code for $O(1)$ lookups.

#### File Saving Flow (`save`):
Persistence is executed **immediately after every state-changing event**:
1. **Adding a Book**: Saved as soon as staff completes the `Add Book` form.
2. **Updating a Book**: Saved immediately after new price or stock is set.
3. **Placing an Order**: When customer checks out:
   - In-memory stock is verified for all items in the cart.
   - `book.reduce_stock(qty)` decreases the inventory count.
   - `store.save()` rewrites the updated stock counts to `books.csv`.
   - The formatted bill is printed, and the cart is emptied.
- **File Safety**: Uses the Python context manager `with open(..., mode="w", newline="", encoding="utf-8") as f:` to guarantee proper file closing and descriptor flushing even if an unexpected interruption occurs.

---

## How to Run

From the project root directory:

```bash
python -m app.main
```

---

## How to Test

Deterministic calculation scenarios (line totals, cart subtotal, 10% bulk discount calculation, grand total, currency rounding, repeated item additions, item removals, and stock reductions) are verified via `pytest`:

```bash
pytest
```
