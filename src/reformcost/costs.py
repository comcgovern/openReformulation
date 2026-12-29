"""Unit costs: one formula reformulated, one label changed."""
from __future__ import annotations

import math

import numpy as np

from .params import inflate, load

ROLES = ("minor_nonfunctional", "minor_functional", "major")
SIZES = ("small", "medium", "large")
EXPANDED_SIZES = ("small", "lower_medium", "medium", "large")


def category_index(category: str) -> float:
    """Cost of a category relative to the UPC-weighted average category."""
    values = load()["categories"]["values"]
    if category not in values:
        raise ValueError(f"Unknown category {category!r}; expected one of {sorted(values)}")
    total = sum(v["upcs"] for v in values.values())
    average = sum(v["upcs"] * v["major_cost"] for v in values.values()) / total
    return values[category]["major_cost"] / average


def size_shares(split_medium: bool = False) -> dict[str, float]:
    """Share of formulas by firm size, smallest first."""
    p = load()["reformulation"]
    shares = dict(p["size_share"]["values"])
    if not split_medium:
        return {k: shares[k] for k in SIZES}
    shares["lower_medium"] = p["lower_medium"]["share"]
    shares["medium"] -= shares["lower_medium"]
    return {k: shares[k] for k in EXPANDED_SIZES}


def size_factor(role: str, size: str) -> float:
    values = load()["reformulation"]["size_factor"]["values"][role]
    if size == "lower_medium":
        return math.sqrt(values["small"] * values["medium"])
    if size not in values:
        raise ValueError(f"Unknown firm size {size!r}; expected one of {EXPANDED_SIZES}")
    return values[size]


def deadline_multiplier(months: int, size: str) -> float:
    p = load()["reformulation"]["short_deadline"]
    return float(np.interp(months, p["months"], p["values"]["medium" if size == "lower_medium" else size]))


def reformulation_cost(role: str, months: int, dollar_year: int, category: str | None = None,
                       size: str | None = None) -> float:
    """Central one-time cost per formula. With no size, the average over RTI's three firm sizes."""
    p = load()["reformulation"]
    if role not in p["role_factor"]["values"]:
        raise ValueError(f"Unknown ingredient role {role!r}; expected one of {ROLES}")
    if size is None:
        return sum(share * reformulation_cost(role, months, dollar_year, category, k)
                   for k, share in size_shares().items())
    cost = inflate(p["blended_cost"]["value"], p["blended_cost"]["dollar_year"], dollar_year)
    cost *= p["role_factor"]["values"][role]
    if category is not None:
        cost *= category_index(category)
    return cost * size_factor(role, size) * deadline_multiplier(months, size)


def uncoordinated_share(months: int, private_label: bool) -> float:
    """Share of label changes that cannot be folded into a planned redesign."""
    zero_at = load()["labeling"]["uncoordinated_share"]["zero_at_months"]
    end = zero_at["private_label" if private_label else "branded"]
    if months <= 9:
        return 1.0
    return math.sqrt(max(0.0, end - months) / (end - 9))


def label_cost(kind: str, dollar_year: int) -> tuple[float, float, float]:
    """(low, central, high) cost per UPC; kind is 'uncoordinated' or 'coordinated'."""
    p = load()["labeling"][kind]
    return tuple(inflate(p[k], p["dollar_year"], dollar_year) for k in ("low", "value", "high"))


def sales_per_upc(category: str, dollar_year: int, retail: float | None = None) -> float:
    """Average annual manufacturer sales of one product.

    `retail` is yearly retail sales per product where known. Otherwise household
    spending in the category is divided by FDA's count of products.
    """
    p = load()["exit"]
    if retail is None:
        upcs = {c: v["upcs"] for c, v in load()["categories"]["values"].items()}
        direct = p["retail_sales"]["values"]
        if category in direct:
            retail = direct[category] * 1e6 / upcs[category]
        else:
            retail = p["retail_sales"]["pooled"] * 1e6 / sum(n for c, n in upcs.items() if c not in direct)
    return inflate(retail * p["manufacturer_share"]["value"], p["retail_sales"]["dollar_year"], dollar_year)


_GRID = np.linspace(-9, 9, 6001)
_CDF = np.array([0.5 * math.erfc(-x / math.sqrt(2)) for x in _GRID])


def normal_cdf(x: np.ndarray | float) -> np.ndarray:
    return np.interp(x, _GRID, _CDF)


def cost_with_exit(cost_by_tier: list[tuple[float, np.ndarray]], mean_value: np.ndarray,
                   spread: np.ndarray, retired: float = 0.0) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Average cost per product when owners may drop it instead of complying.

    Product value is lognormal with the given mean and log standard deviation.
    `cost_by_tier` lists (share of products, compliance cost), smallest sellers
    first: small firms have the low-selling products and the low costs.
    `retired` is the share due to leave the market anyway, taken to be the lowest
    sellers. They cost nothing and are not counted as dropped.
    Returns per-product averages of (compliance spending, profit lost on dropped
    products) and the share of products dropped.
    """
    mu = np.log(mean_value) - spread**2 / 2
    spending, lost, dropped = np.zeros_like(mean_value), np.zeros_like(mean_value), np.zeros_like(mean_value)
    start = 0.0
    for share, cost in cost_by_tier:
        stop = min(start + share, 1.0)
        if stop <= retired:
            start = stop
            continue
        low, high = np.interp([max(start, retired), stop], _CDF, _GRID)
        breakeven = np.clip((np.log(cost) - mu) / spread, low, high)
        spending += cost * (normal_cdf(high) - normal_cdf(breakeven))
        lost += mean_value * (normal_cdf(breakeven - spread) - normal_cdf(low - spread))
        dropped += normal_cdf(breakeven) - normal_cdf(low)
        start = stop
    return spending, lost, dropped


def triangular_ppf(u: np.ndarray, bounds: tuple[float, float, float]) -> np.ndarray:
    """Turn uniform draws into triangular ones, so several quantities can share a draw."""
    low, mode, high = bounds
    if low == high:
        return np.full(np.shape(u), float(mode))
    split = (mode - low) / (high - low)
    left = low + np.sqrt(u * (high - low) * (mode - low))
    right = high - np.sqrt((1 - u) * (high - low) * (high - mode))
    return np.where(u < split, left, right)
