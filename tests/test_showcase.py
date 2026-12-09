"""Unit and build-artifact tests for the freeCodeCamp Marimo showcase."""

from __future__ import annotations

import importlib.resources
import re
import zipfile
from pathlib import Path
from unittest.mock import patch

import pytest

from showcase_core.adapters import apply_config_action, run_polygon_demo
from showcase_core.registry import (
    REGISTRY,
    discover_solutions,
    load_solution_markdown,
    load_solution_module,
    validate_slug,
)

ROOT = Path(__file__).resolve().parent.parent
PYTHON_DIR = ROOT / "python"
DIST_DIR = ROOT / "dist"
WHEEL_NAME = "fcc_showcase-0.1.0-py3-none-any.whl"
_SLUG_RE = re.compile(r"^[a-zA-Z_][a-zA-Z0-9_]*$")


def test_all_solution_filenames_are_valid_identifiers():
    py_files = list(PYTHON_DIR.glob("*.py"))
    assert py_files, "Expected at least one Python file in python/"
    for py_file in py_files:
        assert _SLUG_RE.fullmatch(py_file.stem), (
            f"Invalid Python module filename: {py_file.name}"
        )


def test_discover_solutions_includes_known_and_extra_modules():
    entries = discover_solutions()
    slugs = {e.slug: e.status for e in entries}
    assert slugs["polygon_area"] == "ready"
    assert slugs["user_configuration_manager"] == "ready"
    assert slugs["budget_app"] == "wip"
    assert slugs["hash_table"] == "wip"
    assert slugs["tower_of_hanoi"] == "wip"
    assert len(entries) >= len(REGISTRY)

    class _FakeResource:
        def __init__(self, name: str):
            self.name = name

    class _FakePkgRoot:
        def iterdir(self):
            return [
                _FakeResource("__init__.py"),
                _FakeResource("_helper.py"),
                _FakeResource("polygon_area.py"),
                _FakeResource("new_puzzle.py"),
                _FakeResource("bad name.py"),
                _FakeResource("new_puzzle.md"),
            ]

    with patch.object(importlib.resources, "files", return_value=_FakePkgRoot()):
        discovered = discover_solutions()

    extra = [e for e in discovered if e.slug == "new_puzzle"]
    assert len(extra) == 1
    assert extra[0].status == "unregistered"
    assert extra[0].title == "New Puzzle"
    assert all(e.slug != "bad name" for e in discovered)
    assert all(e.slug != "_helper" for e in discovered)


@pytest.mark.parametrize(
    "bad_slug",
    ["", "../secret", "budget app", "123invalid", "a.b", "polygon-area"],
)
def test_validate_slug_rejects_invalid_inputs(bad_slug: str):
    with pytest.raises(ValueError):
        validate_slug(bad_slug)
    with pytest.raises(ValueError):
        load_solution_module(bad_slug)
    with pytest.raises(ValueError):
        load_solution_markdown(bad_slug)


def test_load_solution_markdown_fallback_for_missing_spec():
    msg = load_solution_markdown("nonexistent_solution_xyz")
    assert "No specification document found" in msg


def test_run_polygon_demo_rectangle_and_square():
    rect_res = run_polygon_demo("Rectangle", 10, 5, 3, 2)
    assert rect_res["label"] == "Rectangle(width=10, height=5)"
    assert rect_res["area"] == 50
    assert rect_res["perimeter"] == 30
    assert rect_res["diagonal"] == pytest.approx((10**2 + 5**2) ** 0.5)
    assert rect_res["amount_inside"] == 6
    assert rect_res["picture"].count("*") == 50
    assert "<svg" in rect_res["svg"]
    assert "#051424" in rect_res["svg"]
    assert "#22d3ee" in rect_res["svg"]
    assert "#ec4899" in rect_res["svg"]
    assert "Fitted: 6" in rect_res["svg"]

    sq_res = run_polygon_demo("Square", 4, 99, 2, 2)
    assert sq_res["label"] == "Square(side=4)"
    assert sq_res["area"] == 16
    assert sq_res["perimeter"] == 16
    assert sq_res["amount_inside"] == 4


def test_run_polygon_demo_boundary_and_validation():
    big_res = run_polygon_demo("Rectangle", 51, 10, 5, 5)
    assert big_res["picture"] == "Too big for picture."

    with pytest.raises(ValueError):
        run_polygon_demo("Triangle", 5, 5, 1, 1)
    with pytest.raises(ValueError):
        run_polygon_demo("Rectangle", 0, 5, 1, 1)
    with pytest.raises(ValueError):
        run_polygon_demo("Rectangle", 10, 101, 1, 1)
    with pytest.raises(ValueError):
        run_polygon_demo("Rectangle", True, 5, 1, 1)  # type: ignore[arg-type]


def test_apply_config_action_lifecycle_and_immutability():
    initial = {"theme": "light"}

    after_add, msg_add, view_add = apply_config_action(initial, "add", "VOLUME", "HIGH")
    assert initial == {"theme": "light"}  # Input dict not mutated
    assert after_add == {"theme": "light", "volume": "high"}
    assert msg_add == "Setting 'volume' added with value 'high' successfully!"
    assert "Theme: light" in view_add
    assert "Volume: high" in view_add

    # Duplicate add
    _, msg_dup, _ = apply_config_action(after_add, "add", "Theme", "dark")
    assert "already exists" in msg_dup

    # Update existing & missing
    after_upd, msg_upd, _ = apply_config_action(after_add, "update", "THEME", "DARK")
    assert after_upd["theme"] == "dark"
    assert msg_upd == "Setting 'theme' updated to 'dark' successfully!"

    _, msg_missing_upd, _ = apply_config_action(after_upd, "update", "font", "mono")
    assert "does not exist" in msg_missing_upd

    # Delete existing & missing
    after_del, msg_del, _ = apply_config_action(after_upd, "delete", "VOLUME")
    assert "volume" not in after_del
    assert msg_del == "Setting 'volume' deleted successfully!"

    _, msg_missing_del, _ = apply_config_action(after_del, "delete", "volume")
    assert msg_missing_del == "Setting not found!"

    # Delete last setting -> empty view message
    empty_cfg, _, view_empty = apply_config_action(after_del, "delete", "theme")
    assert empty_cfg == {}
    assert view_empty == "No settings available."

    # Validation for blank fields
    same, msg_blank_key, _ = apply_config_action(after_del, "add", "   ", "dark")
    assert same == after_del
    assert "enter a setting name" in msg_blank_key.lower()

    same2, msg_blank_val, _ = apply_config_action(after_del, "update", "theme", "  ")
    assert same2 == after_del
    assert "enter a setting value" in msg_blank_val.lower()

    # Reset
    reset_cfg, msg_reset, _ = apply_config_action({}, "reset")
    assert reset_cfg["theme"] == "light"
    assert "reset" in msg_reset.lower()

    with pytest.raises(ValueError):
        apply_config_action({}, "invalid_action")


def test_telemetry_theme_assets_exist():
    showcase_dir = ROOT / "showcase"
    assert (showcase_dir / "telemetry.css").is_file()
    assert (showcase_dir / "head.html").is_file()


def test_dist_artifacts_if_built():
    if not DIST_DIR.exists():
        pytest.skip("dist/ has not been built yet")

    index_html = DIST_DIR / "index.html"
    dist_wheel = DIST_DIR / "public" / "wheels" / WHEEL_NAME
    assert index_html.is_file()
    assert dist_wheel.is_file()

    html_text = index_html.read_text(encoding="utf-8")
    assert "Plus Jakarta Sans" in html_text
    assert "#051424" in html_text
    assert "tm-kpi-grid" in html_text

    with zipfile.ZipFile(dist_wheel, "r") as zf:
        names = set(zf.namelist())
    assert "fcc_solutions/polygon_area.py" in names
    assert "fcc_solutions/polygon_area.md" in names
    assert "showcase_core/registry.py" in names
