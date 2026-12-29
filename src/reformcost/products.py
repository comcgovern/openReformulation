"""How many products does a policy touch?

Two routes:
* `from_ingredients` screens USDA ingredient lists for restricted substances and
  scales the affected share up to FDA's count of products on the market.
* A policy file can instead state counts directly, for markets such as school
  meals that no open product database covers.
"""
from __future__ import annotations

from collections.abc import Iterable
from functools import lru_cache
from importlib import resources

import pandas as pd

from .ingredients import CERTIFIED_COLORS, SUBSTANCES
from .params import load

PLEDGED_SUBSTANCES = frozenset(CERTIFIED_COLORS.values())  # pledges cover certified colors only


@lru_cache(maxsize=1)
def prevalence_table() -> pd.DataFrame:
    path = resources.files("reformcost").joinpath("data/fdc_prevalence.csv")
    with path.open(encoding="utf-8") as handle:
        table = pd.read_csv(handle, keep_default_na=False)
    table["substances"] = [frozenset(filter(None, s.split(";"))) for s in table["substances"]]
    return table


def from_ingredients(substances: Iterable[str], already_banned: Iterable[str] = (),
                     vintage: str = "2023+") -> pd.DataFrame:
    """Affected UPCs by category, split by private label and voluntary pledge."""
    targets = frozenset(substances)
    unknown = targets - set(SUBSTANCES)
    if unknown:
        raise ValueError(f"Untracked substances {sorted(unknown)}; available: {sorted(SUBSTANCES)}")
    targets -= frozenset(already_banned)

    table = prevalence_table()
    table = table[table["vintage"] == vintage]
    if table.empty:
        raise ValueError(f"No data for vintage {vintage!r}")
    totals = table.groupby("category")["upcs"].sum()
    universe = pd.Series({c: v["upcs"] for c, v in load()["categories"]["values"].items()})

    hits = table[[bool(s & targets) for s in table["substances"]]].copy()
    # A pledge to drop certified colors is baseline only if nothing else restricted remains.
    only_certified = hits["substances"].map(lambda s: (s & targets) <= PLEDGED_SUBSTANCES).astype(bool)
    hits["pledged"] = hits["dye_pledge"] & only_certified
    out = hits.groupby(["category", "private_label", "pledged"], as_index=False)["upcs"].sum()
    out["share_of_category"] = out["upcs"] / out["category"].map(totals)
    out["upcs"] = out["share_of_category"] * out["category"].map(universe)
    return out
