from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class TaxConfigError(Exception):
    """Raised when tax config cannot be loaded."""


def load_tax_year_config(tax_year: int, config_dir: Path) -> dict[str, Any]:
    file_path = config_dir / f"tax_year_{tax_year}_placeholder.json"
    if not file_path.exists():
        raise TaxConfigError(f"No configuration file found for tax year {tax_year}: {file_path}")

    with file_path.open("r", encoding="utf-8") as f:
        config = json.load(f)

    if config.get("tax_year") != tax_year:
        raise TaxConfigError("Tax year in config does not match requested tax year.")

    return config
