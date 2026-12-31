"""Count products with sesame or gluten grains in USDA's file, for the two allergen cases.

    python scripts/allergen_count.py raw/FoodData_Central_branded_food_csv_2026-10-29

The folder needs branded_food.csv and food.csv. It prints two things, for foods FDA regulates.

1. By food category. Sesame is counted before the law (posted 2019 to July 2021), gluten grains today (since 2023).
   - `with`: share that contain the allergen
   - `relabel`: share that contain it and either have another major allergen, so that they probably carry a
     "Contains" statement that must now grow, or do not name the grain (just "malt")
   - `beside`: share that do not contain it, but whose company makes one that does in the same USDA food group.
     These may be made on the same equipment. For gluten, both sides leave out products with wheat, which is
     already a major allergen and has to be controlled today.
2. What companies did when sesame became a major allergen in January 2023: the same barcodes before and after,
   next to an earlier period with no law.

It prints counts only, with no product or company names.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

from reformcost.food_types import is_meat_food
from reformcost.ingredients import company_name

CATEGORIES = Path(__file__).parents[1] / "src/reformcost/data/fdc_category_map.csv"
# Advice such as "may contain sesame" or "made on equipment that also handles wheat" is not an ingredient.
ADVICE = (r"may (?:also )?contain[^.]*|(?:made|manufactured|produced|processed|packaged|packed|baked)[^.]{0,60}"
          r"(?:facility|equipment|line|bakery|plant)[^.]*")
WHEAT = r"wheat|\bflour \(|enriched flour|semolina|durum|farina|spelt|kamut|farro|graham|triticale|seitan|bulgur|couscous"
NUTS = r"almond|cashew|pecan|walnut|hazelnut|pistachio|macadamia|brazil nut|pine nut|filbert"
OTHERS = (r"\bmilk|whey|casein|butter|cream|cheese|yogurt|lactose|\beggs?\b|albumen|soy|edamame|tofu|miso|peanut|"
          r"\bfish|anchov|tuna|salmon|cod\b|shrimp|crab|lobster|" + NUTS)
FLAGS = {"sesame": r"sesam|tahini|benne ", "wheat": WHEAT, "gluten": r"barley|\brye\b|triticale|\bmalt(?:ed)?\b",
         "named": r"barley|\brye\b", "others": OTHERS}
PERIODS = {"before": ("2019", "2021-07"), "after": ("2022-10", "2100"), "now": ("2023", "2100"),
           "earlier_before": ("2019", "2020-07"), "earlier_after": ("2021-01", "2022-07")}


def load(folder: str) -> dict[str, pd.DataFrame]:
    """One row per barcode in each period."""
    import polars as pl  # only needed to read the files

    columns = ["fdc_id", "gtin_upc", "brand_owner", "ingredients", "branded_food_category", "available_date", "market_country"]
    names = pl.read_csv(Path(folder) / "food.csv", infer_schema=False, columns=["fdc_id", "description"])
    every = (
        pl.read_csv(Path(folder) / "branded_food.csv", infer_schema=False, columns=columns)
        .filter(pl.col("market_country").is_in(["United States", "US"]) & (pl.col("ingredients").fill_null("") != "")
                & (pl.col("available_date") >= "2019"))
        .with_columns(code=pl.col("gtin_upc").str.strip_chars_start("0"))
        .sort("available_date", "fdc_id")
    )
    categories = pd.read_csv(CATEGORIES).set_index("fdc_category")["model_category"]
    out = {}
    for period, (start, stop) in PERIODS.items():
        t = every.filter((pl.col("available_date") >= start) & (pl.col("available_date") < stop)).unique("code", keep="last")
        text = pl.col("ingredients").str.to_lowercase().str.replace_all(ADVICE, " ")
        t = t.with_columns(text=text).with_columns(**{k: pl.col("text").str.contains(v) for k, v in FLAGS.items()})
        t = t.join(names, on="fdc_id", how="left").sort("fdc_id").to_pandas()
        meat = [is_meat_food(*row) for row in t[["branded_food_category", "description", "ingredients"]].itertuples(index=False)]
        t = t[~pd.Series(meat, index=t.index)]
        t["category"], t["maker"] = t["branded_food_category"].map(categories), t["brand_owner"].fillna("").map(company_name)
        out[period] = t.drop(columns=["text", "ingredients"])
    return out


def shares_line(t: pd.DataFrame, source: pd.Series) -> pd.Series:
    """Whether the product's company makes one of the `source` products in the same USDA food group."""
    return source.groupby([t["maker"], t["branded_food_category"].fillna("")]).transform("any") & (t["maker"] != "")


def by_category(old: pd.DataFrame, now: pd.DataFrame) -> None:
    either, barley = now["gluten"] | now["wheat"], now["gluten"] & ~now["wheat"]
    unnamed = now["gluten"] & ~now["named"]
    cases = {"Sesame, before the law": (old, old["sesame"], old["others"] | old["wheat"], old["sesame"], ~old["sesame"]),
             "Barley, rye or malt": (now, now["gluten"], now["others"] | now["wheat"] | now["sesame"] | unnamed, barley, ~either),
             "Any gluten grain": (now, either, now["others"] | now["wheat"] | now["sesame"] | unnamed, barley, ~either)}
    for title, (t, has, more, source, free) in cases.items():
        beside = free & shares_line(t, source)
        out = pd.DataFrame({"category": t["category"], "with": has, "relabel": has & more, "beside": beside}).groupby("category").mean()
        print(f"\n{title}: {has.sum():,} of {len(t):,} products contain it. Labels likely to change: {(has & more).sum():,}. "
              f"May share equipment: {beside.sum():,}")
        print(out.round(4).to_string())
    print(f"\nBarley, rye or malt: {unnamed.sum() / now['gluten'].sum():.0%} say only malt. "
          f"{(now['gluten'] & now['wheat']).sum() / now['gluten'].sum():.0%} also have wheat")


def before_and_after(tables: dict[str, pd.DataFrame]) -> None:
    for title, first, second in (("Around the law", "before", "after"), ("Earlier, no law", "earlier_before", "earlier_after")):
        old = tables[first].assign(beside=lambda t: ~t["sesame"] & shares_line(t, t["sesame"]))
        both = old.merge(tables[second][["code", "sesame"]], on="code", suffixes=("", "_new"))
        breads = both["branded_food_category"] == "Breads & Buns"
        print(f"\n{title}: {len(both):,} products listed before and after")
        for label, group in (("Breads and buns", breads), ("Bakery", both["category"] == "Bakery"), ("Other foods", both["category"] != "Bakery")):
            for kind, rows, changed in (("sesame-free, may share equipment", both["beside"], both["sesame_new"]),
                                        ("sesame-free, other", ~both["sesame"] & ~both["beside"], both["sesame_new"]),
                                        ("with sesame", both["sesame"], ~both["sesame_new"])):
                rows = rows & group
                print(f"  {label}, {kind}: {rows.sum():,}, {changed[rows].sum():,} changed ({changed[rows].mean():.2%})")


def main(folder: str) -> None:
    tables = load(folder)
    by_category(tables["before"], tables["now"])
    before_and_after(tables)


if __name__ == "__main__":
    main(sys.argv[1])
