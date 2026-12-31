"""Count products cured with nitrite in USDA's file, for the two nitrite cases.

    python scripts/nitrite_count.py raw/FoodData_Central_branded_food_csv_2026-10-29

The folder needs branded_food.csv and food.csv. It covers US products posted since 2023, the latest record for
each barcode. Added nitrite means the ingredients name nitrite, sodium or potassium nitrate, or curing salt,
outside phrases such as "no nitrites added". A vegetable source means celery, chard or similar powder or juice.
Celery powder is also a plain seasoning, so it is not counted in breaded foods or foods with no meat or fish.

Products are sorted by name and ingredients. The rules were checked by reading samples, and some products are
still in the wrong group. It prints counts only, with no product or company names.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import pandas as pd

from reformcost.ingredients import company_name, formula_key

ADDED = r"\bnitrites?\b|\b(?:sodium|potassium) nitrate\b|\bsaltpet(?:er|re)\b|\bcuring salt\b|\bpink curing\b|\bprague powder\b"
CLAIM = r"(?:\bno\b|\bnot\b|without|except|free of|other than)[^.;:]{0,60}\bnitr[ai]tes?\b(?:[^.;:]{0,25}\bnitr[ai]tes?\b)?"
VEGETABLE = (r"celery (?:juice |stalk |seed )?(?:powder|juice|extract)|cultured celery|celery \(?cultured|swiss chard powder"
             r"|cultured (?:vegetable|spinach|swiss)")
CURED_WITH = r"cultured celery|celery (?:juice )?powder"
CERTAIN = (r"uncured|no nitr|naturally occurring|cured with|except|(?:cultured|fermented) (?:celery|swiss chard|chard|vegetable)"
           r"|celery juice")
MEAT_GROUP = r"(?i)meat|poultry|sausage|bacon|pepperoni"
MEAT = r"\b(?:pork|beef|turkey|chicken|ham|bison|duck|venison|elk|bacon)\b"
ANY_MEAT = (r"bacon|\bham\b|sausage|pepperoni|salami|prosciutto|pancetta|chorizo|frank|hot dog|cured|smoked|pastrami|corned"
            r"|turkey|chicken|beef|pork")
FISH = r"salmon|trout|tuna|mackerel|sable|whitefish|herring|\bcod\b|cobia|marlin"
JERKY = r"jerky|meat stick|beef stick|snack stick|biltong|meat snack"
STICKS = r"jerky|stick|kippered|steak strip|snack|biltong|bites"
MIXED = (r"kit|lunch|snack ?(?:tray|pack|box)|cheese|cracker|sandwich|pizza|soup|salad|burrito|corn ?dog|wrap|roll-?up|combo"
         r"|bowl|dinner|meal|stuffed|egg|biscuit|pasta|bean|gumbo|charcuterie|tray|platter|croissant|bagel|taco|dip|spread"
         r"|quesadilla|calzone|stromboli|pocket|stock|broth|chowder|tamale|fettuccine|pretzel|nugget|menudo|assortment|hash"
         r"|patties|pinwheel")
MIXED_GROUP = r"Soup|Chili|Pizza|Subs|Entrees|Crackers|Tea|Meals"
MIXED_INGREDIENTS = r"enriched (?:wheat )?flour|cultured (?:pasteurized )?(?:part-skim |skim )?milk|pasteurized (?:cultured )?milk"
BULK = 4  # pounds. Bigger packs of cured meat are for restaurants, schools and other kitchens.
TYPES = {  # for the share of each food that uses nitrite. The first match wins.
    "Jerky and meat sticks": JERKY,
    "Bacon": r"\bbacon\b",
    "Hot dogs": r"hot ?dog|frank|wiener",
    "Dried or fermented meat": r"pepperoni|salami|soppressata|chorizo|summer sausage|prosciutto|genoa|coppa|cervelat",
    "Ham": r"\bhams?\b",
}


def load(folder: str) -> pd.DataFrame:
    import polars as pl  # only needed to read the files

    columns = ["fdc_id", "gtin_upc", "brand_owner", "ingredients", "branded_food_category", "available_date", "market_country",
               "package_weight"]
    names = pl.read_csv(Path(folder) / "food.csv", infer_schema=False, columns=["fdc_id", "description"])
    return (
        pl.read_csv(Path(folder) / "branded_food.csv", infer_schema=False, columns=columns)
        .filter(pl.col("market_country").is_in(["United States", "US"]))
        .with_columns(pl.col("gtin_upc").str.strip_chars_start("0"))
        .sort("available_date", "fdc_id").unique("gtin_upc", keep="last")
        .filter((pl.col("available_date") >= "2023") & (pl.col("ingredients").fill_null("") != ""))
        .join(names, on="fdc_id", how="left")
        .with_columns(name=pl.col("description").fill_null("").str.to_lowercase(),
                      ing=pl.col("ingredients").str.to_lowercase(), group=pl.col("branded_food_category").fill_null(""))
        .sort("fdc_id").to_pandas()
    )


def pounds(weight: str | None) -> float:
    """Weight of a package in pounds, from text such as "15 LBR" or "16 oz/454 g". NaN if it cannot be read."""
    found = re.match(r"\s*(\d+(?:\.\d+)?)\s*([a-z]+)", str(weight or "").lower())
    if not found:
        return float("nan")
    unit = next((per for start, per in (("oz", 1 / 16), ("onz", 1 / 16), ("lb", 1), ("kg", 2.2046), ("g", 1 / 453.6)) if found[2].startswith(start)), None)
    return float(found[1]) * unit if unit else float("nan")


def sort_products(t: pd.DataFrame) -> pd.DataFrame:
    """Add `added` and `vegetable` (what each product is cured with) and `kind` (the model's product group)."""
    name, ing, group = t["name"], t["ing"], t["group"]
    added = ing.str.replace(CLAIM, " ", regex=True).str.contains(ADDED)
    claim = ing.str.contains(CLAIM)
    vegetable = ~added & (claim | ing.str.contains(VEGETABLE) & ing.str.contains(CURED_WITH))
    fish = ing.str.slice(0, 45).str.contains(FISH)
    certain = name.str.contains(CERTAIN) | ing.str.contains(CERTAIN)
    seasoning = (name.str.contains("bread|nugget|cutlet|patties") | ing.str.contains("breading|bread ?crumb")
                 | ~(ing.str.contains(ANY_MEAT) | name.str.contains(ANY_MEAT) | fish))
    vegetable &= certain | ~seasoning

    meatless = name.str.contains("vegan|plant|veggie|meatless|vegetarian")
    in_meat_group = group.str.contains(MEAT_GROUP) & ~group.str.contains("Vegetarian|Fish")
    meat_first = ing.str.slice(0, 60).str.contains(r"^\W*(?:[\w% ]{0,30} )?" + MEAT) & ~fish
    mixed = name.str.contains(MIXED) | group.str.contains(MIXED_GROUP) | ing.str.contains(MIXED_INGREDIENTS)
    alone = meat_first & ~mixed

    kind = pd.Series("contains", index=t.index)
    kind[(in_meat_group | alone) & ~meatless] = "cured"
    stick = alone & ~in_meat_group & (group.str.contains("Snack") | name.str.contains(STICKS))
    kind[(name.str.contains(JERKY) & ing.str.contains(MEAT) | stick) & ~meatless] = "jerky"
    kind[group.eq("Canned Meat") & ~meatless] = "canned"
    return t.assign(added=added, vegetable=vegetable, kind=kind, meat=(in_meat_group | name.str.contains(JERKY) & ing.str.contains(MEAT)) & ~meatless)


def main(folder: str) -> None:
    t = sort_products(load(folder))
    for title, hit in (("Added nitrite", t["added"]), ("Any source", t["added"] | t["vegetable"])):
        some = t[hit].assign(company=lambda d: d["brand_owner"].fillna("").map(company_name), formula=lambda d: d["ing"].map(formula_key))
        big = some[some["kind"].eq("cured") & (some["package_weight"].map(pounds) >= BULK)]
        family = some.drop_duplicates(["company", "group", "formula"]).groupby(["company", "group"]).size().mean()
        print(f"{title}: {some.groupby('kind').size().to_dict()}, {family:.1f} recipes per company and food group")
        print(f"  Cured meat in packs of {BULK} pounds or more: {len(big)}, with {big.drop_duplicates(['company', 'formula']).shape[0] / len(big):.2f} recipes per product")
    left, rows = t["meat"].copy(), {}
    for food, words in TYPES.items():
        these = left & t["name"].str.contains(words)
        left &= ~these
        rows[food] = {"products": these.sum(), "added": t["added"][these].mean(), "vegetable": t["vegetable"][these].mean()}
    print(pd.DataFrame(rows).T.assign(neither=lambda d: 1 - d["added"] - d["vegetable"]).round(2).to_string())


if __name__ == "__main__":
    main(sys.argv[1])
