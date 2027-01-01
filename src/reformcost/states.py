"""State laws: what several states with one rule would cost, and what they change about a national law.

Nothing here is switched on by default. Which state laws will be enforced is often before the courts, so the user
names the states. Every state named is taken to have the same rule as the policy, due on the same date.
"""
from __future__ import annotations

from dataclasses import replace
from functools import lru_cache
from importlib import resources

import pandas as pd

from .engine import Policy, estimate


@lru_cache
def populations() -> pd.Series:
    """Residents by state, July 2025 (Census Bureau)."""
    with resources.files("reformcost").joinpath("data/state_population.csv").open() as f:
        return pd.read_csv(f).set_index("state")["population"]


def share(states: list[str]) -> float:
    """Share of US residents in these states. Sales are assumed to follow population."""
    unknown = set(states) - set(populations().index)
    if unknown:
        raise ValueError(f"Not a state: {', '.join(sorted(unknown))}")
    return float(populations()[list(dict.fromkeys(states))].sum() / populations().sum())


def can_add_states(policy: Policy) -> bool:
    return not (policy.product_groups or policy.definition or policy.allergen)


def after_state_laws(policy: Policy, states: list[str], **options) -> dict[str, float]:
    """One-time cost a national law adds when these states already have the same rule.

    `options` go to `estimate`. Recipes and labels changed for the states are not paid for twice. For a product
    dropped nationally, the profit lost in those states already happened. Both runs use the same random draws.
    """
    if not can_add_states(policy) or policy.market_share < 1 or options.get("method", "expanded") != "expanded":
        raise ValueError("Needs the expanded method and a national ingredient ban or nutrient limit without its own product groups")
    covered = share(states)
    national = estimate(policy, **options).draws
    if not 0 < covered < 1:
        raise ValueError("Name at least one state, and not all of them")
    alone = estimate(replace(policy, market_share=covered), **options).draws
    paid = alone["reformulation"] + alone["labeling"] + covered * national["lost_products"]
    left = national["total"] - paid
    low, middle, high = left.quantile([0.05, 0.5, 0.95])
    yearly = (national["ongoing"] - alone["ongoing"]).median()
    return {"yearly_left": yearly, "yearly_national": national["ongoing"].median(), "share": covered, "national": national["total"].median(), "states_alone": alone["total"].median(), "paid": paid.median(),
            "left": middle, "p5": low, "p95": high}


def spread(policy: Policy, shares: tuple[float, ...] = (0.005, 0.02, 0.05, 0.1, 0.2, 0.3, 0.5, 0.75, 1.0), **options) -> pd.DataFrame:
    """The same rule in a growing part of the country: cost, and the share of affected products and sales by response."""
    if not can_add_states(policy):
        raise ValueError("Needs an ingredient ban or nutrient limit without its own product groups")
    rows = []
    for covered in shares:
        result = estimate(replace(policy, market_share=covered), **options)
        answer = result.by_response.set_index("response")
        row = {"share": covered, "total": result.summary().loc["total", "median"], "ongoing": result.summary().loc["ongoing", "median"]}
        for name, label in (("everywhere", "Reformulated everywhere"), ("separate", "Separate version for the regulated market"),
                            ("left", "Taken off the regulated market")):
            for measure in ("products", "sales"):
                row[f"{name}_{measure}"] = answer[f"share_of_{measure}"].get(label, float("nan"))
        rows.append(row)
    return pd.DataFrame(rows)
