"""How many products does a policy touch?

Three routes:
* `from_ingredients` screens USDA ingredient lists for restricted substances and
  scales the affected share up to FDA's count of products on the market.
* `from_limits` does the same for limits on a nutrient, using USDA label data.
* A policy file can instead state counts directly, for markets such as school
  meals that no open product database covers.
"""
from __future__ import annotations

from collections.abc import Iterable
from functools import lru_cache
from importlib import resources

import numpy as np
import pandas as pd

from .costs import ROLES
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
    # astype(float): with no matches, some pandas versions return the lookup as text.
    out["share_of_category"] = out["upcs"] / out["category"].map(totals).astype(float)
    out["upcs"] = out["share_of_category"] * out["category"].map(universe).astype(float)
    return out


NUTRIENTS = {"sodium_mg": "sodium", "added_sugars_g": "added sugars", "saturated_fat_g": "saturated fat"}
DAILY_VALUES = {"sodium_mg": 2300, "added_sugars_g": 50, "saturated_fat_g": 20}  # 21 CFR 101.9(c)
BASES = ("serving", "100g", "100kcal")


@lru_cache(maxsize=1)
def nutrient_table() -> pd.DataFrame:
    """One row per product posted since 2023. Nutrients are per 100 g, or per 100 mL for liquids."""
    data = resources.files("reformcost").joinpath("data")
    with resources.as_file(data.joinpath("fdc_nutrients.csv.gz")) as path:
        table = pd.read_csv(path, dtype={"food": "category"})
    with data.joinpath("fdc_category_map.csv").open(encoding="utf-8") as handle:
        groups = pd.read_csv(handle).set_index("fdc_category")["model_category"]
    table["category"] = table["food"].astype(str).map(groups)
    table["private_label"] = table["private_label"].astype(bool)
    return table


def required_cut(limits: Iterable[dict]) -> pd.Series:
    """Share of a nutrient each product must lose to meet every limit; the largest one counts.

    0 means it already complies. Products that cannot be judged, because the serving size
    or calories are missing, are treated as complying.
    """
    table = nutrient_table()
    cut = np.zeros(len(table))
    for limit in limits:
        nutrient, per = limit["nutrient"], limit.get("per", "serving")
        if nutrient not in NUTRIENTS:
            raise ValueError(f"Unknown nutrient {nutrient!r}; available: {sorted(NUTRIENTS)}")
        if per not in BASES:
            raise ValueError(f"per must be one of {BASES}")
        if ("max" in limit) == ("max_by_food" in limit):
            raise ValueError("Give each limit either max or max_by_food")
        amount = table[nutrient]
        if per == "serving":
            amount = amount * table["serving"] / 100
        elif per == "100kcal":
            amount = amount / table["kcal"].where(table["kcal"] > 0) * 100
        known = set(table["category"]) | set(table["food"].cat.categories)
        if "max" in limit:
            ceiling = pd.Series(float(limit["max"]), index=table.index)
            foods = set(limit.get("foods") or known)
            ceiling = ceiling.where(table["food"].isin(foods) | table["category"].isin(foods))
        else:
            foods = set(limit["max_by_food"])
            ceiling = table["food"].astype(str).map(limit["max_by_food"]).astype(float)
            ceiling = ceiling.fillna(table["category"].map(limit["max_by_food"]).astype(float))
        if unknown := foods - known:
            raise ValueError(f"Unknown foods {sorted(unknown)}; see data/fdc_category_map.csv")
        if (ceiling < 0).any():
            raise ValueError("Limits cannot be negative")
        cut = np.fmax(cut, (1 - ceiling / amount.where(amount > 0)).to_numpy())
    return pd.Series(cut, index=table.index)


SALT_PER_SODIUM = 2.54


def salt_removed(limits: Iterable[dict]) -> dict[str, float]:
    """Median grams of salt that must come out of a kilogram of food, by kind of change.

    The median, because a few labels carry impossible sodium values.
    """
    limits, table = list(limits), nutrient_table()
    cut, steps = required_cut(limits), load()["nutrient_cut"]
    over = cut > 1e-4
    grams = cut * table["sodium_mg"] / 1000 * SALT_PER_SODIUM * 10
    role = np.select([cut <= steps["easy_up_to"], cut <= steps["functional_up_to"]["sodium_mg"]], ROLES[:2], ROLES[2])
    medians = grams[over].groupby(role[over]).median()
    return {r: float(medians.get(r, 0.0)) for r in ROLES}


def sodium_cost_share(grams: float, role: str) -> tuple[float, float, float]:
    """Added yearly cost of a sodium limit as a share of makers' sales: low, central, high."""
    p = load()["ongoing"]["sodium"]

    def share(end: str) -> float:
        extra = grams / 1000 * p["salt_price"]["value"] * (p["substitute_multiple"][end] - 1)
        return extra / p["food_price"]["value"] + p["other"][end][role]

    return share("low"), share("value"), share("high")


def from_limits(limits: Iterable[dict]) -> pd.DataFrame:
    """UPCs over a nutrient limit, by category, private label and difficulty of the change.

    A product over several limits gets the hardest of the changes it needs.
    """
    table = nutrient_table()
    steps = load()["nutrient_cut"]
    level = np.zeros(len(table), dtype=int)  # 0 means it complies, then one per role
    for limit in limits:
        cut = required_cut([limit])
        # A hundredth of a percent of slack keeps rounded label values at the limit from counting.
        level = np.maximum(level, np.select(
            [cut <= 1e-4, cut <= steps["easy_up_to"], cut <= steps["functional_up_to"][limit["nutrient"]]], [0, 1, 2], 3))
    over = table.loc[level > 0, ["category", "private_label"]]
    over = over.assign(role=np.array(ROLES)[level[level > 0] - 1])
    out = over.groupby(["category", "private_label", "role"], as_index=False).size().rename(columns={"size": "upcs"})
    out["share_of_category"] = out["upcs"] / out["category"].map(table["category"].value_counts()).astype(float)
    universe = {c: v["upcs"] for c, v in load()["categories"]["values"].items()}
    out["upcs"] = out["share_of_category"] * out["category"].map(universe).astype(float)
    return out
