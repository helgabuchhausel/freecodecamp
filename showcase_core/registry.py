"""Solution discovery, validation, and dynamic module/spec loading."""

from __future__ import annotations

import importlib
import importlib.resources
import re
from dataclasses import dataclass
from types import ModuleType
from typing import Literal

SolutionStatus = Literal["ready", "wip", "unregistered"]

_SLUG_RE = re.compile(r"^[a-zA-Z_][a-zA-Z0-9_]*$")


@dataclass(frozen=True)
class SolutionEntry:
    """Metadata describing a showcaseable freeCodeCamp solution."""

    slug: str
    title: str
    summary: str
    status: SolutionStatus
    category: str = "Python"


REGISTRY: tuple[SolutionEntry, ...] = (
    SolutionEntry(
        slug="polygon_area",
        title="Polygon Area Calculator",
        summary=(
            "Calculate area, perimeter, diagonal, ASCII previews, and how many "
            "smaller shapes fit inside a rectangle or square."
        ),
        status="ready",
    ),
    SolutionEntry(
        slug="user_configuration_manager",
        title="User Configuration Manager",
        summary=(
            "Add, update, delete, and view user settings with automatic "
            "case-insensitive formatting."
        ),
        status="ready",
    ),
    SolutionEntry(
        slug="budget_app",
        title="Budget App",
        summary=(
            "Track category deposits, withdrawals, transfers, and relative "
            "spending charts."
        ),
        status="wip",
    ),
    SolutionEntry(
        slug="hash_table",
        title="Hash Table",
        summary=(
            "Custom hash table storing key-value pairs using Unicode character "
            "sum hashing."
        ),
        status="wip",
    ),
    SolutionEntry(
        slug="tower_of_hanoi",
        title="Tower of Hanoi",
        summary=(
            "Step-by-step solver for moving disks across three rods in 2^n - 1 moves."
        ),
        status="wip",
    ),
)


def validate_slug(slug: str) -> str:
    """Validate that a solution slug is a safe Python module identifier."""
    if not isinstance(slug, str) or not _SLUG_RE.fullmatch(slug):
        raise ValueError(f"Invalid solution slug: {slug!r}")
    return slug


def _format_title(slug: str) -> str:
    return " ".join(part.capitalize() for part in slug.split("_") if part)


def discover_solutions() -> list[SolutionEntry]:
    """Return explicit registry entries plus auto-discovered fcc_solutions modules."""
    entries = list(REGISTRY)
    known = {entry.slug for entry in entries}

    try:
        pkg_root = importlib.resources.files("fcc_solutions")
    except ModuleNotFoundError:
        return entries

    discovered: list[str] = []
    for item in pkg_root.iterdir():
        name = item.name
        if not name.endswith(".py"):
            continue
        stem = name[:-3]
        if stem.startswith("_") or stem in known:
            continue
        if _SLUG_RE.fullmatch(stem):
            discovered.append(stem)

    for stem in sorted(discovered):
        entries.append(
            SolutionEntry(
                slug=stem,
                title=_format_title(stem),
                summary="Auto-discovered Python solution (no interactive demo registered yet).",
                status="unregistered",
            )
        )

    return entries


def get_solution_entry(slug: str) -> SolutionEntry | None:
    """Look up a solution entry by slug after validation."""
    safe_slug = validate_slug(slug)
    for entry in discover_solutions():
        if entry.slug == safe_slug:
            return entry
    return None


def load_solution_module(slug: str) -> ModuleType:
    """Import and return the solution module from fcc_solutions."""
    safe_slug = validate_slug(slug)
    return importlib.import_module(f"fcc_solutions.{safe_slug}")


def load_solution_markdown(slug: str) -> str:
    """Load the specification Markdown bundled with a solution, or a friendly fallback."""
    safe_slug = validate_slug(slug)
    try:
        spec_resource = importlib.resources.files("fcc_solutions").joinpath(
            f"{safe_slug}.md"
        )
        if spec_resource.is_file():
            return spec_resource.read_text(encoding="utf-8")
    except (ModuleNotFoundError, FileNotFoundError, OSError):
        pass
    return f"No specification document found for `{safe_slug}`."
