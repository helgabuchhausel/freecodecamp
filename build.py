"""Build script for packaging fcc_solutions and exporting the Marimo WASM site."""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PYTHON_DIR = ROOT / "python"
DIST_DIR = ROOT / "dist"
SHOWCASE_APP = ROOT / "showcase" / "app.py"
SHOWCASE_PUBLIC = ROOT / "showcase" / "public"
WHEELS_DIR = SHOWCASE_PUBLIC / "wheels"
WHEEL_NAME = "fcc_showcase-0.1.0-py3-none-any.whl"

_SLUG_RE = re.compile(r"^[a-zA-Z_][a-zA-Z0-9_]*$")
_REQUIRED_WHEEL_FILES = (
    "fcc_solutions/polygon_area.py",
    "fcc_solutions/polygon_area.md",
    "showcase_core/registry.py",
)


def validate_solution_filenames() -> None:
    """Ensure every Python module in python/ has a valid Python identifier stem."""
    if not PYTHON_DIR.is_dir():
        raise FileNotFoundError(f"Expected solutions directory at {PYTHON_DIR}")

    for py_file in sorted(PYTHON_DIR.glob("*.py")):
        if not _SLUG_RE.fullmatch(py_file.stem):
            raise ValueError(
                f"Invalid solution module filename {py_file.name!r}: "
                "stem must be a valid Python identifier."
            )


def _run(cmd: list[str], cwd: Path = ROOT) -> None:
    print(f"+ {' '.join(cmd)}", flush=True)
    subprocess.run(cmd, cwd=cwd, check=True)


def build_wheel() -> Path:
    """Build the pure-Python wheel into showcase/public/wheels/ and verify contents."""
    if WHEELS_DIR.exists():
        shutil.rmtree(WHEELS_DIR)
    WHEELS_DIR.mkdir(parents=True, exist_ok=True)

    _run(["uv", "build", "--wheel", "--out-dir", str(WHEELS_DIR)])

    wheel_path = WHEELS_DIR / WHEEL_NAME
    if not wheel_path.is_file():
        raise FileNotFoundError(f"Expected built wheel at {wheel_path}")

    with zipfile.ZipFile(wheel_path, "r") as zf:
        names = set(zf.namelist())

    missing = [item for item in _REQUIRED_WHEEL_FILES if item not in names]
    if missing:
        raise RuntimeError(
            f"Built wheel {wheel_path.name} is missing expected files: {missing}"
        )
    return wheel_path


def export_wasm(wheel_path: Path) -> None:
    """Export the Marimo app to dist/ and ensure public/wheels is present."""
    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)

    # Run from showcase/ because Marimo's WASM exporter resolves css_file and
    # html_head_file relative to the process CWD rather than app.py's directory.
    _run(
        [
            sys.executable,
            "-m",
            "marimo",
            "export",
            "html-wasm",
            SHOWCASE_APP.name,
            "-o",
            str(DIST_DIR),
            "--mode",
            "run",
            "--no-show-code",
            "--force",
        ],
        cwd=SHOWCASE_APP.parent,
    )

    dist_wheel = DIST_DIR / "public" / "wheels" / wheel_path.name
    if not dist_wheel.is_file():
        dist_public = DIST_DIR / "public"
        if dist_public.exists():
            shutil.rmtree(dist_public)
        shutil.copytree(SHOWCASE_PUBLIC, dist_public)

    index_html = DIST_DIR / "index.html"
    if not index_html.is_file():
        raise FileNotFoundError(f"Marimo export did not produce {index_html}")
    if not dist_wheel.is_file():
        raise FileNotFoundError(f"Exported site is missing wheel at {dist_wheel}")


def main() -> int:
    validate_solution_filenames()
    wheel_path = build_wheel()
    export_wasm(wheel_path)
    print(f"Build complete: {DIST_DIR / 'index.html'} + {wheel_path.name}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"Build failed: {exc}", file=sys.stderr)
        raise SystemExit(1)
