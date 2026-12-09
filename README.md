# freeCodeCamp Projects & Labs

This directory contains implementations and problem specifications for various freeCodeCamp coding challenges, labs, and projects, paired with an interactive Marimo WebAssembly (WASM) showcase configured for Netlify deployment.

## Project Structure

```text
freecodecamp/
├── build.py                            # Packages python/ wheel & exports Marimo WASM to dist/
├── netlify.toml                        # Netlify build & static publish configuration
├── pyproject.toml                      # Package mapping (python/ -> fcc_solutions) & Marimo config
├── python/
│   ├── __init__.py                     # Marks python/ as a regular Python package
│   ├── budget_app.py                   # Budget App implementation (WIP)
│   ├── budget_app.md                   # Budget App requirements & specification
│   ├── hash_table.py                   # Hash Table implementation (WIP)
│   ├── hash_table.md                   # Hash Table requirements & specification
│   ├── polygon_area.py                 # Polygon Area Calculator implementation
│   ├── polygon_area.md                 # Polygon Area Calculator requirements & specification
│   ├── tower_of_hanoi.py               # Tower of Hanoi solver (WIP)
│   ├── tower_of_hanoi.md               # Tower of Hanoi requirements & specification
│   ├── user_configuration_manager.py   # User Configuration Manager implementation
│   └── user_configuration_manager.md   # User Configuration Manager requirements & specification
├── showcase/
│   ├── app.py                          # Marimo WASM UI (Telemetry dark theme)
│   ├── telemetry.css                   # Custom Telemetry UI theme styles
│   └── head.html                       # Google Fonts head tags
├── showcase_core/
│   ├── __init__.py
│   ├── registry.py                     # Solution discovery, slug validation & spec loading
│   └── adapters.py                     # Input-validated UI adapters calling fcc_solutions
└── tests/
    └── test_showcase.py                # Unit & build-artifact verification tests
```

## Projects Overview

### 1. Budget App (`Coming Soon`)
- **Files**: [`python/budget_app.py`](python/budget_app.py), [`python/budget_app.md`](python/budget_app.md)
- **Description**: Implements a `Category` class for managing financial ledgers (deposits, withdrawals, balances, and transfers) and a standalone `create_spend_chart` function to visualize spending percentages.

### 2. Hash Table (`Coming Soon`)
- **Files**: [`python/hash_table.py`](python/hash_table.py), [`python/hash_table.md`](python/hash_table.md)
- **Description**: Builds a hash table data structure from scratch in Python, implementing custom string hashing based on ASCII/Unicode character sums alongside `add`, `remove`, and `lookup` operations.

### 3. Polygon Area Calculator (`Ready`)
- **Files**: [`python/polygon_area.py`](python/polygon_area.py), [`python/polygon_area.md`](python/polygon_area.md)
- **Description**: Uses Object-Oriented Programming (OOP) to define `Rectangle` and `Square` classes (with `Square` inheriting from `Rectangle`). Includes methods to calculate area, perimeter, diagonal length, ASCII picture representation, and shape fitting capability.

### 4. Tower of Hanoi Algorithm (`Coming Soon`)
- **Files**: [`python/tower_of_hanoi.py`](python/tower_of_hanoi.py), [`python/tower_of_hanoi.md`](python/tower_of_hanoi.md)
- **Description**: Solves the classic mathematical puzzle recursively/iteratively in $2^n - 1$ moves and formats step-by-step state representations of the three rods.

### 5. User Configuration Manager (`Ready`)
- **Files**: [`python/user_configuration_manager.py`](python/user_configuration_manager.py), [`python/user_configuration_manager.md`](python/user_configuration_manager.md)
- **Description**: Manages user setting dictionaries with case-insensitive key/value operations (`add_setting`, `update_setting`, `delete_setting`, and formatted output via `view_settings`).

---

## Interactive Web Showcase (Marimo WASM + Netlify)

The `showcase/` app lets non-technical users try solutions directly in the browser via WebAssembly (Pyodide) with **zero code duplication**—at build time, `python/` is packaged as `fcc_solutions` inside a local wheel and loaded dynamically by [`showcase/app.py`](showcase/app.py), styled with the Telemetry dark theme ([`showcase/telemetry.css`](showcase/telemetry.css) and [`showcase/head.html`](showcase/head.html)).

### Run Locally (Interactive)

```bash
uv sync
uv run marimo run showcase/app.py
```

### Build & Preview the Static WASM Site Locally

```bash
uv run python build.py
python -m http.server --bind 127.0.0.1 --directory dist 8123
```

Then open `http://127.0.0.1:8123` in your browser.

### Deploy to Netlify

1. Push this repository to GitHub/GitLab/Bitbucket.
2. In Netlify, choose **Add new site → Import an existing project** and select the repo.
3. Netlify automatically reads [`netlify.toml`](netlify.toml) (`uv sync --frozen && uv run python build.py`, publishing `dist/`).

### Adding New Solutions (Zero Duplication)

1. Add `python/<slug>.py` and `python/<slug>.md` (use a valid Python identifier for `<slug>`).
2. Keep any example `print(...)` calls inside `if __name__ == "__main__":` so importing the module has no side effects.
3. Add a `SolutionEntry` in [`showcase_core/registry.py`](showcase_core/registry.py) (and an adapter in [`showcase_core/adapters.py`](showcase_core/adapters.py) + UI view in [`showcase/app.py`](showcase/app.py) when ready). Any un-registered `.py` file in `python/` is still auto-discovered as **Coming Soon**.

### Run Tests

```bash
uv run pytest -v
```
