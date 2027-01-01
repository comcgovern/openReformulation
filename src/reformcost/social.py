"""What society gives up, as opposed to what companies pay. A first, rough version.

The model's own total answers "what does this cost the food industry to comply?" Here the same
draws are regrouped. Money that only changes hands is set apart, and a loss to shoppers is added.
Benefits are not estimated. Instead, `summary` says how large they must be to cover the cost.
Nothing in this module changes the cost to industry.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .engine import Result, _annuity, _bounds, _triangular
from .params import load
from .states import populations

ITEMS = {
    "work": "Recipe, label and checking work",
    "ingredients_shoppers": "Costlier recipes and handling, paid by buyers through prices",
    "ingredients_companies": "Costlier recipes and handling, paid by companies",
    "profit": "Profit on dropped products that no rival wins",
    "shoppers": "What shoppers lose when products disappear",
    "government": "Government costs you entered",
}
MOVED = {
    "won_by_rivals": "Profit on dropped products that rivals win",
    "label_shift": "Profit that labeled products lose, mostly to unlabeled ones",
}


def can_estimate(result: Result) -> bool:
    """Only the expanded method has products dropped and yearly costs, and the figures per person are for the US."""
    return result.method == "expanded" and result.policy.products_on_market is None and result.policy.market_size == 1


def yearly(result: Result, rate: float = 0.07, years: int = 10, government: float = 0.0) -> pd.DataFrame:
    """Draws of each item as a level yearly amount over `years`. The columns of ITEMS add up to `total`; those of MOVED are apart.

    `government` is a yearly cost in dollars, added as given. No public figure was found for any case.
    """
    if not can_estimate(result):
        raise ValueError("Social cost needs the expanded method and a US policy")
    if government < 0:
        raise ValueError("government cannot be negative")
    d, n = result.draws, len(result.draws)
    spread = _annuity(rate, years)

    def level(once: pd.Series | float = 0.0, ongoing: pd.Series | float = 0.0, later: pd.Series | float | None = None) -> np.ndarray:
        """Put a one-time and a yearly amount on the same footing, with the timing that Result.annualized uses."""
        frame = pd.DataFrame({"total": once + np.zeros(n), "ongoing": ongoing + np.zeros(n)}, index=d.index)
        frame["ongoing_year_10"] = frame["ongoing"] if later is None else later
        return (result._discounted(frame, rate, years) / spread).to_numpy()

    numbers = load()["social"]
    passed = _triangular(np.random.default_rng([0, 11]), _bounds(load()["ongoing"]["pass_through"]), n)
    loss = _triangular(np.random.default_rng([0, 12]), _bounds(numbers["shopper_loss"]), n)
    ingredients = level(ongoing=d["ongoing"], later=d["ongoing_year_10"])
    out = pd.DataFrame({
        "work": level(d["total"] - d["lost_products"]),
        "ingredients_shoppers": ingredients * passed, "ingredients_companies": ingredients * (1 - passed),
        "profit": level(d["lost_products"])})
    store_sales = result.prices.get("sales_ended", 0.0) / load()["exit"]["manufacturer_share"]["value"]
    if result.policy.bought_by_shoppers:
        # Sales would have shrunk anyway, so the loss does too. It starts when the rule takes effect.
        start = result.policy.compliance_months / 12
        t = np.arange(1, max(years, 1) + 1)
        in_force = np.clip(t - start, 0, 1)
        kept = (1 - numbers["sales_decline"]["value"]) ** np.clip(t - 1 - start, 0, None)
        factor = float((in_force * kept * (1 + rate) ** -t.astype(float)).sum() / spread)
        out["shoppers"] = store_sales * loss * factor
    else:
        out["shoppers"] = 0.0
    out["government"] = float(government)
    out["total"] = out[list(ITEMS)].sum(axis=1)
    for key in MOVED:
        out[key] = level(d[key])
    return out


def table(result: Result, rate: float = 0.07, years: int = 10, government: float = 0.0) -> pd.DataFrame:
    """A row for each item: 5th percentile, median and 95th, a year, and whether it is in the total."""
    draws = yearly(result, rate, years, government)
    rows = [{"item": label, "in_total": key not in MOVED, "p5": draws[key].quantile(0.05), "median": draws[key].median(),
             "p95": draws[key].quantile(0.95)} for key, label in (ITEMS | {"total": "Total"} | MOVED).items()
            if key == "total" or draws[key].max() > 0]
    return pd.DataFrame(rows)


def break_even(result: Result, rate: float = 0.07, years: int = 10, government: float = 0.0) -> dict[str, float]:
    """Yearly benefits that would cover the cost, in all and for each US resident. OMB calls this threshold analysis."""
    total = yearly(result, rate, years, government)["total"]
    people = populations().sum()
    return {"yearly": total.median(), "p5": total.quantile(0.05), "p95": total.quantile(0.95), "per_person": total.median() / people}
