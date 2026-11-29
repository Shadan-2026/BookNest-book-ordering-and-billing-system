<div align="center">

# 📚 BookNest
### Modular Console Book Ordering, Bulk-Discount & Inventory System

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Dependencies](https://img.shields.io/badge/Dependencies-Standard_Library_Only-16A34A?style=for-the-badge)](#quickstart)
[![Architecture](https://img.shields.io/badge/Architecture-Modular_OOP-0F4761?style=for-the-badge)](#architecture)
[![Unit Tests](https://img.shields.io/badge/Unit_Tests-10%2F10_Passing-15803D?style=for-the-badge)](#testing)

*A fast, crash-proof Python CLI application for bookstore counter operations — combining role-based inventory management, real-time CSV persistence, and automated 10% bulk discounting.*

</div>

---

## ✨ Key Features

| Module | Capabilities |
| :--- | :--- |
| **🔐 Staff Administration** | Single-attempt password gate (`admin123`), live stock inspection (`Out of stock` indicator at `0`), unique book registration, and instant price/stock updates. |
| **🛒 Customer Shopping Cart** | Case-insensitive partial title/author search, duplicate-item quantity merging, item removal, and stock overflow protection via `CopiesUnavailableError`. |
| **💸 Smart Bulk Discounting** | Automatically applies a **10% bulk discount** whenever total cart quantity reaches **5 or more items**, with 2-decimal currency rounding. |
| **💾 Zero-Loss CSV Persistence** | Loads catalogue state from `books.csv` on startup (with graceful missing-file recovery) and writes every stock or catalogue update immediately to disk. |
| **🛡️ Crash-Proof Input Layer** | Dedicated validation helpers (`prompt_str`, `prompt_int`, `prompt_float`, `prompt_yes_no`) eliminate `ValueError` crashes on invalid counter keystrokes. |

---

## 🏗️ Architecture

BookNest isolates domain entities, custom exceptions, CSV storage, and console presentation into clean single-responsibility modules:

```mermaid
flowchart TD
    Main["app/main.py<br/>Entry Point & Main Loop"] --> UI["app/ui.py<br/>Console Menus & Input Helpers"]
    UI --> Store["app/bookstore.py<br/>BookStore Catalogue & Search"]
    UI --> Cart["app/models/cart.py<br/>Cart & 10% Bulk Discount Engine"]
    Store <--> CSV[("books.csv<br/>Persistent Storage")]
    Store --> Book["app/models/book.py<br/>Book Entity & Stock Deduction"]
    Cart --> Book
    Cart -.->|raises| Err["app/exceptions/copies_unavailable_error.py<br/>CopiesUnavailableError"]
```

### Project Structure

```text
booknest-book-ordering-and-billing-system/
├── app/
│   ├── exceptions/
│   │   └── copies_unavailable_error.py   # Custom exception when requested qty > stock
│   ├── models/
│   │   ├── book.py                       # Book model (code, title, category, price, stock)
│   │   └── cart.py                       # Cart aggregation, 10% bulk discount & totals()
│   ├── bookstore.py                      # In-memory catalogue, search & CSV persistence
│   ├── ui.py                             # Defensive input prompts, Staff/Customer flows & bill printer
│   └── main.py                           # Application lifecycle & graceful exit handler
├── tests/
│   └── test_calculations.py              # 10 automated unittest cases (totals, discount, rounding, stock)
├── books.csv                             # Persistent CSV book inventory
├── requirements.txt                      # Standard library manifest (zero external packages)
└── start.sh                              # Convenience launch script
```

---

## 🖥️ Sample Checkout & Bulk Discount Receipt

When a customer adds **5 or more books**, BookNest automatically calculates the **10% bulk discount**, deducts purchased copies from `books.csv`, and prints an itemized counter bill:

```text
------ BookNest Bill ------
Order No: 1001
Ruled Notebook 200pg      4 x 60.00        240.00
The Alchemist             1 x 299.00       299.00
-------------------------------------------------
Subtotal                                   539.00
Bulk Discount (10% for 5+ books)           -53.90
-------------------------------------------------
Grand Total                                485.10
-------------------------------------------------
Thank you for shopping at BookNest!
```

---

## 🚀 Quickstart

1. **Clone the repository**
   ```bash
   git clone [https://github.com/Shadan-2026/BookNest-book-ordering-and-billing-system.git](https://github.com/Shadan-2026/BookNest-book-ordering-and-billing-system.git)
   cd BookNest-book-ordering-and-billing-system
   ```

2. **Run the application** *(Python 3.10+ required — no external `pip` packages needed)*
   ```bash
   python -m app.main
   ```

---

## 🧪 Testing

Run the automated `unittest` suite covering line totals, subtotals, 10% bulk discount thresholds, rounding precision, item removal, and stock limits:

```bash
python -m unittest discover -s tests -t . -v
```

```text
----------------------------------------------------------------------
Ran 10 tests in 0.003s

OK
```
