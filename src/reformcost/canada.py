"""Canada's front-of-package symbol: which products are "high in" saturated fat, sugars or sodium.

The rule is SOR/2022-168, section B.01.350 of the Food and Drug Regulations. A product needs the
symbol if one serving, or the food's reference amount if that is larger, holds at least the share below.
The model uses the reference amount, because the serving on a US package is not the one a Canadian
package would show.

- 10% of the daily value, for foods with a reference amount of 30 g or mL or less
- 30%, for main dishes with a reference amount of 200 g or more
- 15%, for everything else

Products come from USDA's file, so this asks which US products would need Canada's symbol.
"""
from __future__ import annotations

import re

import numpy as np
import pandas as pd

DAILY_VALUES = {"saturated_fat_g": 20, "total_sugars_g": 100, "sodium_mg": 2300}
SATURATED, SUGARS, SODIUM = DAILY_VALUES
ALL = frozenset(DAILY_VALUES)
FAT, SALT, NONE = frozenset({SATURATED}), frozenset({SODIUM}), frozenset()

# name pattern -> (reference amount in g or mL, nutrients let off, let off sugars if none are added).
# The first match counts. A finer food type is tried before its USDA group. The amounts are Health
# Canada's (October 2024). None means the serving on the package is used: the food is sold dry or
# concentrated, or it has no single amount.
_CHEESE = FAT | SALT  # if the cheese has enough calcium, which nearly all but cream cheese and brie do
RULES: list[tuple[str, float | None, frozenset[str], bool]] = [
    # Finer types
    (r"^(cream cheese|brie cheese)$", 30, NONE, False),
    (r"^plant-based cheese$", 30, NONE, False),
    (r"^cheese spread$", 30, NONE, False),
    (r"^cottage cheese$", 125, _CHEESE, True),
    (r"^unsalted fresh cheese$", 55, _CHEESE, True),
    (r"^hard italian cheese$", 15, _CHEESE, True),
    (r"cheese$|^mozzarella and provolone$|^cheese|^processed cheese", 30, _CHEESE, True),
    (r"^butter$|^margarine|^butter & spread", 10, ALL, False),
    (r"^(white|grain|rye) bread$|garlic and cheese bread", 75, NONE, False),
    (r"^bagels$", 85, NONE, False),
    (r"^(tortillas|croissants|english muffins|biscuits|doughnuts|pastries|cornbread)$", 55, NONE, False),
    (r"^bread crumbs", None, NONE, False),
    (r"^muffins$", 110, NONE, False),
    (r"^cakes$|^cheesecake$", 80, NONE, False),
    (r"^cookies$|^biscuits/cookies|^cookies & biscuits", 30, NONE, False),
    (r"^(pancakes and waffles)$|^frozen pancakes", 75, NONE, False),
    (r"^granola$", 55, NONE, False),
    (r"^ready-to-eat cereal$|^cereal$", 30, NONE, False),
    (r"^snack bars$|granola bars|cereal/muesli bars", 40, NONE, False),
    (r"^nuts and seeds|^nuts/seeds", 50, FAT, True),
    (r"^jerky$|^pork rinds$", 30, NONE, False),
    (r"^crackers$|crackers", 20, NONE, False),
    (r"^(snack mixes|pretzels|popcorn|puffed snacks|grain chips|potato and vegetable chips)|^chips|^popcorn|^other snacks|^snacks$|^wholesome snacks", 50, NONE, False),
    (r"^bacon$|^bacon, sausages", 15, NONE, False),
    (r"sausage|^hot dogs|^deli meat|^salami|^pepperoni", 55, NONE, False),
    (r"breaded$|^frozen patties", 100, NONE, False),
    (r"^pizza|^frozen handheld|sandwich|burrito|^prepared subs", 200, NONE, False),
    (r"^(condensed soup|dry soup|broth)|condensed soup", None, NONE, False),
    (r"soup|^chili & stew", 250, NONE, False),
    (r"^salad dressing", 30, NONE, False),
    (r"^mayonnaise|^ketchup|^asian-style sauces|oriental, mexican", 15, NONE, False),
    (r"^hot sauce$|^mustard", 5, NONE, False),
    (r"^tomato sauces$|^prepared pasta & pizza", 125, NONE, False),
    (r"^cream sauces$", 60, NONE, False),
    (r"^(salsa|hummus|cream dips|mexican-style)|^dips & salsa|sauces/spreads/dips", 30, NONE, False),
    (r"^olives", 15, NONE, False),
    (r"^pickle", 30, NONE, False),
    # USDA groups
    (r"^granulated, brown|^honey|^syrups|^vegetable & cooking oils|^sweeteners", 5, ALL, False),
    (r"^candy|^chocolate|^confectionery", 40, NONE, False),
    (r"^jam,", 15, NONE, False),
    (r"^sweet spreads", 20, NONE, False),
    (r"^chewing gum", 3, NONE, False),
    (r"^ice cream|^other frozen desserts", 125, NONE, False),
    (r"^puddings", 130, NONE, False),
    (r"^yogurt", 115, FAT, True),
    (r"^milk$|^milk/milk", 250, FAT, True),
    (r"^plant based (milk|water)", 250, NONE, True),
    (r"^cream$", 15, NONE, True),
    (r"juice, nectars", 250, NONE, False),
    (r"^soda|^water|^other drinks|^sport drinks|^non alcoholic|^iced & bottle", 375, NONE, False),
    (r"^(powdered drinks|tea bags|coffee|liquid water|milk additives|energy, protein)", None, NONE, False),
    (r"^nut & seed butters", 15, FAT, True),
    (r"^eggs", 100, FAT, True),
    (r"tuna$|seafood$|^fish", 55, FAT, True),
    (r"^canned (vegetables|& bottled beans)|^tomatoes", 125, NONE, True),
    (r"^vegetables - prepared", 125, NONE, True),
    (r"^frozen vegetables|^pre-packaged fruit", 85, NONE, True),
    (r"^canned fruit|^frozen fruit|^fruit - prepared", 140, NONE, True),
    (r"^french fries", 85, NONE, True),
    (r"^meat/poultry|^other meats|^poultry|^cooked & prepared", 100, NONE, False),
    (r"^frozen dinners|^ready-made combination|^pasta/noodles|^vegetable based|^entrees|^dough based", 300, NONE, False),
    (r"^frozen appetizers", 85, NONE, False),
    (r"^deli salads|^other deli|salads$", 100, NONE, False),
    (r"^frozen prepared sides", 140, NONE, False),
    (r"^pasta by shape", 85, NONE, False),
    (r"^croissants, sweet|^sweet bakery|^savoury bakery", 55, NONE, False),
    (r"^breads? ?|^frozen bread & dough", 75, NONE, False),
    (r"^cakes, cup", 80, NONE, False),
]
_RULES = [(re.compile(pattern, re.IGNORECASE), *rest) for pattern, *rest in RULES]
_UNKNOWN = (None, NONE, False)


def rule_for(food: str | None) -> tuple[float | None, frozenset[str], bool] | None:
    """(reference amount, nutrients let off, whether natural sugars are let off) for a food."""
    if not isinstance(food, str):
        return None
    return next((tuple(rest) for pattern, *rest in _RULES if pattern.search(food)), None)


# Large amounts that are drinks or soups, not main dishes.
_NOT_A_MEAL = re.compile(r"soup|chili|milk|juice|soda|water|drink|sport|beverage|tea", re.IGNORECASE)


def required_cuts(table: pd.DataFrame) -> pd.DataFrame:
    """Share of each nutrient a product must lose to avoid the symbol. 0 means it is under the line."""
    pairs = table[["type", "food"]].astype(object).drop_duplicates()
    found = {}
    for kind, food in pairs.itertuples(index=False):
        reference, off, natural = rule_for(kind) or rule_for(food) or _UNKNOWN
        meal = reference is not None and reference >= 200 and not _NOT_A_MEAL.search(food)
        found[(kind if isinstance(kind, str) else "", food)] = (reference, off, natural, meal)
    rules = [found[key] for key in zip(table["type"].astype(object).fillna(""), table["food"].astype(object))]
    reference = np.array([np.nan if r[0] is None else r[0] for r in rules], dtype=float)
    serving = table["serving"].to_numpy(dtype=float)
    basis = np.where(np.isnan(reference), serving, reference)
    meal = np.array([r[3] for r in rules])
    share = np.where(basis <= 30, 0.10, np.where(meal, 0.30, 0.15))
    natural = np.array([r[2] for r in rules]) & (table["added_sugars_g"].to_numpy() <= 0)
    natural &= ~np.array(["sugar" in t for t in table["triggers"]])
    cuts = {}
    for nutrient, daily in DAILY_VALUES.items():
        off = np.array([nutrient in r[1] for r in rules])
        if nutrient == SUGARS:
            off |= natural
        held = table[nutrient].to_numpy(dtype=float) * basis / 100
        with np.errstate(divide="ignore", invalid="ignore"):
            cut = 1 - share * daily / held
        # At the threshold counts as high.
        cuts[nutrient] = np.where(off | ~(held >= share * daily), 0.0, np.maximum(cut, 1e-3))
    return pd.DataFrame(cuts, index=table.index)
