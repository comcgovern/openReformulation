"""Estimate how many products had any FD&C dye, from store counts of each dye.

    python scripts/dye_count.py raw/FoodData_Central_branded_food_csv_2026-10-29/branded_food.csv raw/dye_counts.csv

Store data give a count for each dye, but a product with three dyes is counted three times. USDA's file
shows which dyes appear together. This reweights its products until every dye matches its store count in
each kind of food, then counts products with at least one dye.

The second file is not included, because the counts come from a copyrighted report (nca2026, Table B3).
To make it, write one row for each kind of food in KINDS plus Other, with these columns:
kind, products (all products of that kind), red_40, red_3, blue_1, blue_2, yellow_5, yellow_6, green_3.

It prints two answers. `closest` changes USDA's file as little as possible beyond a uniform scale.
`separate` starts from all products of that kind, as if each dye had been dropped independently.
"""
from __future__ import annotations

import re
import sys

import numpy as np
import pandas as pd
import polars as pl

from reformcost.ingredients import find_substances

DYES = ["red_40", "red_3", "blue_1", "blue_2", "yellow_5", "yellow_6", "green_3"]
KINDS = [  # USDA's food groups, sorted into the report's. The first match wins.
    ("Sweet", r"ice cream|frozen dessert|frozen yogurt"),
    ("Candy", r"candy|chocolate|gum & mint|confectionery|chewing"),
    ("Savory", r"chips|pretzel|popcorn|other snacks|^snacks$|pickle|olive|wholesome snacks|nuts/seeds|snack mix"),
    ("Baking", r"decoration|mixes/supplies|cake, cookie & cup|dough|crust|baking|pancake mix|muffin mix|seasoning"
               r"|pastry shells|syrups|sugar|topping"),
    ("Beverages", r"soda|drink|juice|water|tea|coffee|beverage|alcohol"),
    ("Sweet", r"cake|cookie|cereal|sweet roll|pastr|gelatin|pudding|dessert|cracker|bars|granola|fruit snack"
              r"|sweet bakery|biscuits|pies"),
    ("Sauces", r"dressing|ketchup|sauce|dip|jam|jelly|marinade|gravy|spread|vinegar|oil|butter|condiment"),
    ("Prepared", r"dinner|entree|pizza|prepared|sushi|soup|frozen app|rice|pasta|deli salad|sandwich|wrap|meal|sides"
                 r"|burrit|breakfast|waffle"),
]


def kind_of(group: str | None) -> str:
    return next((kind for kind, words in KINDS if re.search(words, (group or "").lower())), "Other")


def match(mixes: np.ndarray, start: np.ndarray, target: np.ndarray, rounds: int = 150) -> np.ndarray:
    """Weights closest to `start` that give each dye its target count."""
    weight = start.astype(float).copy()
    for _ in range(rounds):
        for dye, count in enumerate(target):
            has = mixes[:, dye]
            if weight[has].sum() > 0:
                weight[has] *= count / weight[has].sum()
    return weight


def closest(mixes: np.ndarray, listed: np.ndarray, target: np.ndarray) -> float:
    """Pick the uniform scale that leaves the total number of dyed products unchanged by the matching."""
    low, high = -3.0, 4.0
    for _ in range(30):
        middle = (low + high) / 2
        total = match(mixes, listed * np.exp(middle), target).sum()
        low, high = (middle, high) if total > np.exp(middle) * listed.sum() else (low, middle)
    return total


def main(foods: str, counts: str) -> None:
    store = pd.read_csv(counts).set_index("kind")
    table = (
        pl.read_csv(foods, infer_schema=False, columns=["fdc_id", "gtin_upc", "ingredients", "branded_food_category", "available_date", "market_country"])
        .filter(pl.col("market_country").is_in(["United States", "US"]))
        .with_columns(pl.col("gtin_upc").str.strip_chars_start("0"))
        .sort("available_date", "fdc_id").unique("gtin_upc", keep="last")
        .filter((pl.col("available_date") >= "2023") & (pl.col("ingredients").fill_null("") != "")).to_pandas()
    )
    dyes = {text: find_substances(text) for text in table["ingredients"].unique()}
    has = np.array([[dye in dyes[text] for dye in DYES] for text in table["ingredients"]])
    kinds = table["branded_food_category"].map(kind_of).to_numpy()
    rows = {}
    for kind, row in store.iterrows():
        here = kinds == kind
        mixes, listed = np.unique(has[here & has.any(axis=1)], axis=0, return_counts=True)
        target = row[DYES].to_numpy(dtype=float)
        rows[kind] = {"closest": closest(mixes, listed, target),
                      "separate": match(mixes, listed * row["products"] / here.sum(), target).sum()}
    out = pd.DataFrame(rows).T
    print(pd.concat([out, out.sum().rename("All").to_frame().T]).round(-2).astype(int).to_string())


if __name__ == "__main__":
    main(*sys.argv[1:])
