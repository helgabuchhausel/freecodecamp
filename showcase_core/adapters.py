"""Defensive UI adapters calling the unmodified fcc_solutions modules."""

from __future__ import annotations

import html
from typing import Any

from showcase_core.registry import load_solution_module

_VALID_SHAPES = frozenset({"Rectangle", "Square"})
_VALID_CONFIG_ACTIONS = frozenset({"add", "update", "delete", "reset"})
_MAX_DIM = 100
_DEFAULT_SETTINGS: dict[str, str] = {
    "theme": "light",
    "language": "english",
    "notifications": "enabled",
}


def _validate_positive_int(value: Any, name: str, max_value: int = _MAX_DIM) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} must be an integer.")
    if value < 1 or value > max_value:
        raise ValueError(f"{name} must be between 1 and {max_value}.")
    return value


def _build_polygon_svg(
    outer_w: int,
    outer_h: int,
    inner_w: int,
    inner_h: int,
    amount_inside: int,
) -> str:
    """Render a proportional SVG preview of the outer shape and fitted inner tiles."""
    canvas_w = 380
    canvas_h = 260
    pad = 24
    usable_w = canvas_w - 2 * pad
    usable_h = canvas_h - 2 * pad

    scale = min(usable_w / outer_w, usable_h / outer_h)
    draw_w = outer_w * scale
    draw_h = outer_h * scale
    origin_x = (canvas_w - draw_w) / 2
    origin_y = (canvas_h - draw_h) / 2

    tile_w = inner_w * scale
    tile_h = inner_h * scale
    cols = outer_w // inner_w
    rows = outer_h // inner_h

    # Cap rendered inner rects so extreme aspect ratios stay fast in DOM.
    max_rendered_tiles = 400
    tiles: list[str] = []
    if amount_inside > 0 and cols > 0 and rows > 0:
        count = 0
        for row in range(rows):
            for col in range(cols):
                if count >= max_rendered_tiles:
                    break
                tx = origin_x + col * tile_w + 1
                ty = origin_y + row * tile_h + 1
                tw = max(tile_w - 2, 1.0)
                th = max(tile_h - 2, 1.0)
                tiles.append(
                    f'<rect x="{tx:.1f}" y="{ty:.1f}" width="{tw:.1f}" height="{th:.1f}" '
                    'rx="2" fill="#ec4899" fill-opacity="0.24" stroke="#f472b6" stroke-width="1" />'
                )
                count += 1
            if count >= max_rendered_tiles:
                break

    label = html.escape(f"{outer_w} × {outer_h}")
    tile_html = "\n    ".join(tiles)
    return (
        f'<svg viewBox="0 0 {canvas_w} {canvas_h}" width="100%" '
        'style="max-width:420px;background:#051424;border:1px solid rgba(255,255,255,0.10);border-radius:10px;" '
        'role="img" aria-label="Polygon visualization">'
        f'\n  <rect x="{origin_x:.1f}" y="{origin_y:.1f}" width="{draw_w:.1f}" height="{draw_h:.1f}" '
        'rx="4" fill="#0d1c2d" stroke="#22d3ee" stroke-width="2" />'
        f"\n    {tile_html}"
        f'\n  <text x="{canvas_w / 2:.1f}" y="{canvas_h - 6}" text-anchor="middle" '
        'font-family="\'JetBrains Mono\',monospace" font-size="12" fill="#94a3b8">'
        f"Outer: {label} · Fitted: {amount_inside}</text>"
        "\n</svg>"
    )


def run_polygon_demo(
    shape_type: str,
    width: int,
    height: int,
    inner_width: int,
    inner_height: int,
) -> dict[str, Any]:
    """Execute the Polygon Area Calculator solution with bounded inputs."""
    if shape_type not in _VALID_SHAPES:
        raise ValueError(f"Unsupported shape_type: {shape_type!r}")

    safe_w = _validate_positive_int(width, "width")
    safe_h = _validate_positive_int(height, "height")
    safe_iw = _validate_positive_int(inner_width, "inner_width")
    safe_ih = _validate_positive_int(inner_height, "inner_height")

    mod = load_solution_module("polygon_area")
    if shape_type == "Square":
        outer = mod.Square(safe_w)
        effective_h = safe_w
    else:
        outer = mod.Rectangle(safe_w, safe_h)
        effective_h = safe_h

    inner = mod.Rectangle(safe_iw, safe_ih)
    amount_inside = outer.get_amount_inside(inner)

    return {
        "label": str(outer),
        "area": outer.get_area(),
        "perimeter": outer.get_perimeter(),
        "diagonal": outer.get_diagonal(),
        "picture": outer.get_picture(),
        "amount_inside": amount_inside,
        "svg": _build_polygon_svg(safe_w, effective_h, safe_iw, safe_ih, amount_inside),
    }


def apply_config_action(
    current: dict[str, str] | None,
    action: str,
    key: str = "",
    value: str = "",
) -> tuple[dict[str, str], str, str]:
    """Run User Configuration Manager actions without mutating the caller's dict."""
    if action not in _VALID_CONFIG_ACTIONS:
        raise ValueError(f"Unsupported action: {action!r}")

    mod = load_solution_module("user_configuration_manager")

    if action == "reset":
        next_settings = dict(_DEFAULT_SETTINGS)
        return (
            next_settings,
            "Settings reset to defaults.",
            mod.view_settings(next_settings),
        )

    base = dict(current) if isinstance(current, dict) else {}
    # Normalize existing keys to lowercase so lookups match user_configuration_manager invariants.
    normalized: dict[str, str] = {
        str(k).lower(): str(v).lower() for k, v in base.items()
    }

    clean_key = key.strip() if isinstance(key, str) else ""
    clean_value = value.strip() if isinstance(value, str) else ""

    if not clean_key:
        return (
            normalized,
            "Please enter a setting name before running that action.",
            mod.view_settings(normalized),
        )

    if action in {"add", "update"}:
        if not clean_value:
            return (
                normalized,
                "Please enter a setting value.",
                mod.view_settings(normalized),
            )
        fn = mod.add_setting if action == "add" else mod.update_setting
        message = fn(normalized, (clean_key, clean_value))
    else:
        message = mod.delete_setting(normalized, clean_key)

    return normalized, message, mod.view_settings(normalized)
