"""
Simple JSON data loader for CloudPilot AI.

Provides straightforward functions to load the synthetic dataset files
and the pricing catalog files. No repository pattern, no abstract interfaces —
just file reading with clear error messages.

Usage:
    from data.loader import load_billing, load_resources, load_account, load_utilization

    billing    = load_billing()      # list of daily cost records
    resources  = load_resources()    # list of cloud resource records
    account    = load_account()      # single account dict
    utilization = load_utilization() # list of CPU/network metric records

The loader resolves file paths relative to this file's own location, so it works
regardless of which directory the application is started from.
"""

import json
from pathlib import Path
from typing import Any

# Absolute path to the data/ directory, derived from this file's location.
# This means the loader works whether you run from backend/, from the repo root,
# or from inside a Docker container.
_DATA_DIR = Path(__file__).parent


def load_dataset(filename: str) -> Any:
    """Load any JSON file from the datasets directory.

    Args:
        filename: JSON filename, e.g. "billing.json". Must be in data/datasets/.

    Returns:
        Parsed JSON content — a list or dict depending on the file.

    Raises:
        FileNotFoundError: If the file does not exist.
        ValueError: If the file contains invalid JSON.
    """
    path = _DATA_DIR / "datasets" / filename
    return _read_json(path)


def load_pricing(filename: str) -> dict:
    """Load a pricing catalog JSON file from the pricing directory.

    Args:
        filename: JSON filename, e.g. "ec2_pricing.json". Must be in data/pricing/.

    Returns:
        Parsed catalog dict.

    Raises:
        FileNotFoundError: If the file does not exist.
        ValueError: If the file contains invalid JSON.
    """
    path = _DATA_DIR / "pricing" / filename
    return _read_json(path)


def load_account() -> dict:
    """Return the single demo account record.

    Returns:
        Account dict with keys: account_id, account_name, provider, region, etc.
    """
    return load_dataset("account.json")


def load_resources() -> list[dict]:
    """Return all cloud resource records.

    Returns:
        List of resource dicts. Each has: resource_id, account_id, name,
        service, type, region, monthly_cost_usd, is_synthetic.
    """
    return load_dataset("resources.json")


def load_billing() -> list[dict]:
    """Return all daily billing records.

    Returns:
        List of billing dicts sorted by date ascending. Each has:
        billing_id, account_id, resource_id, service, date, amount_usd, is_synthetic.
    """
    return load_dataset("billing.json")


def load_utilization() -> list[dict]:
    """Return all daily utilization metric records.

    Returns:
        List of utilization dicts. Each has: util_id, account_id, resource_id,
        service, date, is_synthetic, and optionally cpu_percent, network_in_mbps.
    """
    return load_dataset("utilization.json")


# ── Internal helper ────────────────────────────────────────────────────────────

def _read_json(path: Path) -> Any:
    """Read and parse a JSON file.

    Args:
        path: Absolute path to the JSON file.

    Returns:
        Parsed JSON content.

    Raises:
        FileNotFoundError: With a descriptive message including the full path.
        ValueError: If JSON is malformed, with the original parse error.
    """
    if not path.exists():
        raise FileNotFoundError(
            f"Data file not found: {path}\n"
            f"Make sure the file exists and the path is correct."
        )

    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"Invalid JSON in file: {path}\n"
            f"JSON error: {exc}"
        ) from exc
