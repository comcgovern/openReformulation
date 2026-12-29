"""Load model parameters and convert between dollar years."""
from __future__ import annotations

from functools import lru_cache
from importlib import resources
from typing import Any

import yaml


@lru_cache(maxsize=1)
def load() -> dict[str, Any]:
    text = resources.files("reformcost").joinpath("data/parameters.yaml").read_text(encoding="utf-8")
    return yaml.safe_load(text)


def inflate(amount: float, from_year: int, to_year: int) -> float:
    index = load()["deflator"]["values"]
    try:
        return amount * index[to_year] / index[from_year]
    except KeyError as err:
        raise ValueError(f"No deflator for {err}; have {min(index)}-{max(index)}") from None
