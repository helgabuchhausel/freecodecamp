# freeCodeCamp Projects & Labs

This directory contains implementations and problem specifications for various freeCodeCamp coding challenges, labs, and projects.

## Project Structure

```text
freecodecamp/
└── python/
    ├── budget_app.py                   # Budget App implementation
    ├── budget_app.md                   # Budget App requirements & specification
    ├── hash_table.py                   # Hash Table implementation from scratch
    ├── hash_table.md                   # Hash Table requirements & specification
    ├── polygon_area.py                 # Polygon Area Calculator implementation
    ├── polygon_area.md                 # Polygon Area Calculator requirements & specification
    ├── tower_of_hanoi.py               # Tower of Hanoi solver implementation
    ├── tower_of_hanoi.md               # Tower of Hanoi requirements & specification
    ├── user_configuration_manager.py   # User Configuration Manager implementation
    └── user_configuration_manager.md   # User Configuration Manager requirements & specification
```

## Projects Overview

### 1. Budget App
- **Files**: [`python/budget_app.py`](python/budget_app.py), [`python/budget_app.md`](python/budget_app.md)
- **Description**: Implements a `Category` class for managing financial ledgers (deposits, withdrawals, balances, and transfers) and a standalone `create_spend_chart` function to visualize spending percentages.

### 2. Hash Table
- **Files**: [`python/hash_table.py`](python/hash_table.py), [`python/hash_table.md`](python/hash_table.md)
- **Description**: Builds a hash table data structure from scratch in Python, implementing custom string hashing based on ASCII/Unicode character sums alongside `add`, `remove`, and `lookup` operations.

### 3. Polygon Area Calculator
- **Files**: [`python/polygon_area.py`](python/polygon_area.py), [`python/polygon_area.md`](python/polygon_area.md)
- **Description**: Uses Object-Oriented Programming (OOP) to define `Rectangle` and `Square` classes (with `Square` inheriting from `Rectangle`). Includes methods to calculate area, perimeter, diagonal length, ASCII picture representation, and shape fitting capability.

### 4. Tower of Hanoi Algorithm
- **Files**: [`python/tower_of_hanoi.py`](python/tower_of_hanoi.py), [`python/tower_of_hanoi.md`](python/tower_of_hanoi.md)
- **Description**: Solves the classic mathematical puzzle recursively/iteratively in $2^n - 1$ moves and formats step-by-step state representations of the three rods.

### 5. User Configuration Manager
- **Files**: [`python/user_configuration_manager.py`](python/user_configuration_manager.py), [`python/user_configuration_manager.md`](python/user_configuration_manager.md)
- **Description**: Manages user setting dictionaries with case-insensitive key/value operations (`add_setting`, `update_setting`, `delete_setting`, and formatted output via `view_settings`).
