"""Test data loading utilities.

Reads JSON and YAML data files from the ``data/`` directory and returns
them as Python objects for use with ``pytest.mark.parametrize``.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import yaml

_DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_json(filename: str) -> Any:
    """Load and return parsed JSON from ``data/<filename>``."""
    path = _DATA_DIR / filename
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def load_yaml(filename: str) -> Any:
    """Load and return parsed YAML from ``data/<filename>``."""
    path = _DATA_DIR / filename
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_test_cases(filename: str, key: str = "test_cases") -> list[dict]:
    """Load a list of test-case dicts from a JSON file.

    The file should have a top-level key (default ``"test_cases"``) whose
    value is a list of objects, each representing one parameterized case.
    """
    data = load_json(filename)
    cases = data.get(key, data) if isinstance(data, dict) else data
    if not isinstance(cases, list):
        raise ValueError(f"Expected a list under key '{key}', got {type(cases).__name__}")
    return cases
