"""Share of products sold to schools that California's ultra-processed food law could reach.

    python scripts/school_upf_count.py raw/FoodData_Central_branded_food_csv_2026-10-29

The folder needs branded_food.csv, food.csv and food_nutrient.csv. The law (AB 1264, chapter 467 of 2025) calls a
food ultra-processed if it has both of these:

1. An added substance that works as an emulsifier, stabilizer, thickener, aerating gas, color, flavoring, flavor enhancer
   or low-calorie sweetener. Salt, listed spices and natural colors do not count by themselves.
2. 10% or more of calories from saturated fat or from added sugars, at least 1 mg of sodium per calorie, or a
   low-calorie sweetener or sugar alcohol.

So a company can escape in two ways: take out every such substance, or get under all three nutrient lines. The script
finds the easier one. State regulations due by June 1, 2028 will decide which of these foods schools must drop.

It prints counts only, with no product or company names.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from reformcost.params import load
from reformcost.upf import find_triggers

NUTRIENTS = {"1008": "kcal", "1093": "sodium", "1235": "sugar", "1258": "fat"}  # per 100 g: kcal, mg, g, g
# What the law counts. Preservatives, sugar, plain starch and spices are not on its list. Whether "natural flavors" are
# is a question for the state: the exception covers "spices and other natural seasonings and flavorings as listed in
# Section 182.10", which is a list of herbs and spices.
COUNTED = {"with natural flavors": {"color", "sweetener", "flavor", "texture", "natural_flavor"},
           "without natural flavors": {"color", "sweetener", "flavor", "texture"}}
ALCOHOLS = r"sorbitol|erythritol|hydrogenated starch hydrolysate|isomalt|lactitol|maltitol|xylitol"
# The first match wins.
GROUPS = [
    ("Milk", r"^(?:(?!shake|cheese|yogurt|cream|cereal|bar|chocolate chip|dry|powder).)*\bmilk\b", "Milk"),
    ("Yogurt", "yogurt|parfait", "Yogurt"),
    ("Frozen desserts", r"ice cream|sherbet|sorbet|frozen dessert|fudge bar|popsicle|juice bar|italian ice|frozen yogurt", "Ice Cream|Frozen Dessert"),
    ("Breaded meat, fish and cheese", r"(?<!un)(?<!un-)(?<!non-)(?<!non )breaded|nugget|corn ?dog|popcorn chicken|chicken fries|tempura|egg ?roll|battered|taquito|tender", None),
    ("Pizza, burritos, sandwiches and other meals", r"pizza|burrito|taco|sandwich|quesadilla|enchilada|calzone|lasagna|ravioli|macaroni and cheese|mac (?:and|&|n) cheese|pocket|stuffed|"
     r"bosco|cheese stick|pretzel dog|tamale|empanada|uncrustable|breakfast bites?|chow mein|lo mein|bowl|entree", "Pizza|Entree|Sandwich|Dinner|Prepared (?:Meals|Pasta)|Ready-Made"),
    ("Other meat and eggs", r"chicken|beef|turkey|sausage|pork|ham\b|bacon|hot dog|frank|meatball|egg|pepperoni|bologna|fish|pollock|tuna", "Meat|Poultry|Sausage|Bacon|Egg"),
    ("Cheese", "cheese", "Cheese"),
    ("Chips and similar snacks", r"chips?\b(?! cook)|puffs?\b|popcorn|tortilla chip|pretzel|snack mix|crisps", "Chips|Popcorn|Pretzel"),
    ("Grain foods", r"bread|bun\b|buns\b|roll|bagel|biscuit|muffin|cookie|brownie|cake|waffle|pancake|french toast|cereal|granola|cracker|graham|tortilla|pasta|dough|crust|"
     r"toast|donut|doughnut|cinnamon|croissant|oatmeal|pastr|bar\b|bars\b|rice|noodle|pop-?tart", "Bread|Bakery|Cereal|Biscuit|Pasta|Dough|Grain|Cake|Cookie|Pastr|Cracker"),
    ("Juice and other drinks", r"juice|drink|beverage|water|lemonade|tea\b|smoothie|slush", "Juice|Drink|Beverage|Water|Tea"),
    ("Dressings, sauces and condiments", r"sauce|dressing|ketchup|catsup|mustard|mayo|syrup|gravy|salsa|dip\b|relish|jelly|spread|ranch|seasoning|mix\b|base\b", "Sauce|Dressing|Condiment|Ketchup|Syrup|Dip|Gravy|Seasoning|Jam|Salsa"),
    ("Potatoes and other vegetables", r"potato|fries|fry\b|tater|vegetable|corn\b|bean|carrot|broccoli|tomato|pea\b|peas\b|pickle|hummus", "Vegetable|Potato|Pickles|Bean|French Fries|Tomato"),
    ("Fruit", r"fruit|apple|peach|pear|orange|berr|raisin|craisin|mango|pineapple|cranberr", "Fruit"),
]


def products(folder: str) -> pd.DataFrame:
    """The latest entry for each barcode tagged for child nutrition programs and still sold, with nutrients per 100 g."""
    import polars as pl  # only needed to read the files

    folder = Path(folder)
    names = pl.scan_csv(folder / "food.csv", infer_schema=False).select("fdc_id", "description")
    t = (pl.scan_csv(folder / "branded_food.csv", infer_schema=False)
         .filter(pl.col("trade_channel").fill_null("").str.contains("CHILD_NUTR"))
         .join(names, on="fdc_id", how="left").collect()
         .with_columns(code=pl.col("gtin_upc").str.strip_chars_start("0"), name=pl.col("description").fill_null("").str.to_lowercase(),
                       text=pl.col("ingredients").fill_null("").str.to_lowercase())
         .sort("available_date", "fdc_id").unique("code", keep="last"))
    n = (pl.scan_csv(folder / "food_nutrient.csv", infer_schema=False)
         .filter(pl.col("nutrient_id").is_in(list(NUTRIENTS)) & pl.col("fdc_id").is_in(t["fdc_id"].to_list()))
         .select("fdc_id", "nutrient_id", pl.col("amount").cast(float)).collect()
         .group_by("fdc_id", "nutrient_id").agg(pl.col("amount").first()).pivot(on="nutrient_id", index="fdc_id", values="amount"))
    t = t.join(n, on="fdc_id", how="left").sort("fdc_id").to_pandas().rename(columns=NUTRIENTS)
    gone = (t["discontinued_date"].fillna("") != "") | t["name"].str.contains("inactive|closeout")
    return t[~gone].copy()


def groups(t: pd.DataFrame) -> pd.Series:
    kind = pd.Series("Other", index=t.index)
    shelf = t["branded_food_category"].fillna("")
    for by_name in (True, False):
        for label, words, category in GROUPS:
            found = re.compile(words if by_name else category or "^$").search
            hit = (t["name"] if by_name else shelf).map(lambda x: bool(found(x)))
            kind[(kind == "Other") & hit] = label
    return kind


def cuts(t: pd.DataFrame) -> pd.DataFrame:
    """Share of each nutrient that must come out to get under the law's lines. Calories fall with what is taken out."""
    kcal = t["kcal"].where(t["kcal"] > 0)
    out = {}
    for name, per_gram, share in (("fat", 9, 0.10), ("sugar", 4, 0.10)):
        energy = t[name] * per_gram
        # After taking out a share x with nothing in its place, (1 - x)e / (k - xe) = share.
        out[name] = ((energy - share * kcal) / (energy * (1 - share))).where(energy >= share * kcal, 0.0)
    out["sodium"] = (1 - kcal / t["sodium"]).where(t["sodium"] >= kcal, 0.0)
    return pd.DataFrame(out).clip(lower=0)


def main(folder: str) -> None:
    t = products(folder)
    t["group"] = groups(t)
    t["reasons"] = t["text"].map(find_triggers)
    usable = (t["kcal"] > 0) & (t["text"].str.len() > 3) & t[["fat", "sugar", "sodium"]].notna().all(axis=1)
    print(f"{len(t):,} products still sold, {usable.sum():,} with ingredients, calories and all three nutrients. "
          f"{(t['group'] == 'Other').sum():,} could not be placed in a group")
    t = t[usable].copy()
    cut, size = cuts(t), load()["nutrient_cut"]
    most = {"fat": "saturated_fat_g", "sugar": "added_sugars_g", "sodium": "sodium_mg"}
    level = pd.DataFrame({k: np.select([cut[k] <= 1e-9, cut[k] <= size["easy_up_to"], cut[k] <= size["functional_up_to"][most[k]]], [0, 1, 2], 3)
                          for k in cut}, index=t.index).max(axis=1)
    sweet = t["reasons"].map(lambda r: "sweetener" in r) | t["text"].str.contains(ALCOHOLS)
    for reading, counted in COUNTED.items():
        found = t["reasons"].map(lambda r: r & counted)
        upf = (found.map(len) > 0) & ((level > 0) | sweet)
        # Taking out one kind of substance is a functional change, and several is a major one. A sweetener has to go either way.
        by_recipe = found.map(len).map(lambda n: 2 if n == 1 else 3)
        by_recipe[sweet] = 3
        by_nutrient = level.where(~sweet, 3)
        easiest = np.minimum(by_recipe, by_nutrient)
        r = t.assign(upf=upf, easy=upf & (easiest == 1), functional=upf & (easiest == 2), major=upf & (easiest == 3),
                     sweet=upf & sweet, by_cut=upf & (by_nutrient < by_recipe))
        s = r.groupby("group")[["upf", "easy", "functional", "major", "sweet", "by_cut"]].mean().round(2)
        hit = r[r["upf"]]
        s.insert(0, "products", r.groupby("group").size())
        s["recipes_per_product"] = (hit.groupby("group").apply(lambda g: g.groupby(["brand_owner", "text"]).ngroups / len(g), include_groups=False)).round(2)
        print(f"\nReading {reading}: {upf.mean():.0%} of products are ultra-processed under the law\n{s.to_string()}")
        reasons = hit["reasons"].map(lambda x: x & counted).explode().value_counts(normalize=False) / len(hit)
        print("Reasons, share of them:", reasons.round(2).to_dict(), "| nutrients over the line:", {k: round(float((cut.loc[hit.index, k] > 0).mean()), 2) for k in cut})


if __name__ == "__main__":
    main(sys.argv[1])
