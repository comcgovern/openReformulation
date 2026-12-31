"""Check two judgments in the school meals case against public records.

    python scripts/school_replacements.py raw/FoodData_Central_branded_food_csv_2026-10-29

1. New York City school purchases, from the city's open data: did the makers of its breaded chicken also supply its
   roasted and grilled chicken? Downloads about 1 MB
2. Grain foods sold in stores, from USDA's product file: how many are 100% whole grain. The folder needs
   branded_food.csv and food.csv

It prints counts and shares only, with no company names. Companies are matched on the first letters of the brand.
Word searches are rough. In stores, grains listed after "2% or less" are ignored. Cities define "breaded" in their own way, and the city's list does not say what was fried.
"""
from __future__ import annotations

import io
import sys
import urllib.parse
import urllib.request
from pathlib import Path

import pandas as pd

from school_count import GRAIN_GROUPS, WHOLE, has_refined

CITY = "https://data.cityofnewyork.us/resource/usrf-za7k.csv?"
SCHOOLS = "NYC Public Schools - Office of Food and Nutrition Services"
KINDS = {"Biscuits": "biscuit", "Buns and rolls": r"\bbuns?\b|\brolls?\b|hoagie", "Bagels": "bagel", "Muffins": "muffin",
         "Pancakes and waffles": "pancake|waffle|french toast", "Tortillas and wraps": "tortilla|wrap", "Croissants": "croissant",
         "Dough and crust": "dough|crust", "Pasta": "pasta|macaroni|penne|spaghetti|rotini|noodle|lasagna",
         "Crackers and pretzels": "cracker|graham|pretzel", "Sliced bread": r"\bbread"}


def city_chicken() -> None:
    query = urllib.parse.urlencode({"$where": f"agency='{SCHOOLS}' and food_type='Poultry'", "$limit": 20000})
    with urllib.request.urlopen(CITY + query, timeout=60) as reply:
        d = pd.read_csv(io.BytesIO(reply.read()))
    name = d["product_type"].fillna("").str.lower() + " " + d["product_name"].fillna("").str.lower()
    d["pounds"] = pd.to_numeric(d["total_weight_in_lbs"], errors="coerce").fillna(0)
    d["maker"] = d["brand_name"].fillna("").str.upper().str.replace("[^A-Z]", "", regex=True).str[:7]
    breaded = name.str.contains("breaded|tender|bites|nugget") & ~name.str.contains("unbreaded")
    plain = name.str.contains("roast|grill|unbreaded") & ~breaded
    chicken = d[name.str.contains("chicken") & (breaded | plain)].assign(kind=breaded.map({True: "breaded", False: "unbreaded"}))
    print("New York City schools, million pounds of chicken")
    print((chicken.pivot_table(index="kind", columns="time_period", values="pounds", aggfunc="sum") / 1e6).round(2).to_string())
    makers = chicken.pivot_table(index="maker", columns="kind", values="pounds", aggfunc="sum").fillna(0)
    both = makers["breaded"] > 10_000
    print(f"Share of unbreaded pounds from companies that also supplied breaded: {makers.loc[both, 'unbreaded'].sum() / makers['unbreaded'].sum():.0%}")


def store_grains(folder: str) -> None:
    import polars as pl  # only needed to read the files

    folder = Path(folder)
    t = (pl.scan_csv(folder / "branded_food.csv", infer_schema=False)
         .filter(pl.col("branded_food_category").fill_null("").str.contains(GRAIN_GROUPS)
                 & ~pl.col("trade_channel").fill_null("").str.contains("CHILD_NUTR")
                 & (pl.col("market_country") == "United States") & (pl.col("discontinued_date").fill_null("") == ""))
         .join(pl.scan_csv(folder / "food.csv", infer_schema=False).select("fdc_id", "description"), on="fdc_id", how="left")
         .collect().sort("available_date", "fdc_id").unique("gtin_upc", keep="last").to_pandas())
    t = t[t["available_date"].fillna("") >= "2022"]
    name, text = t["description"].fillna("").str.lower(), t["ingredients"].fillna("").str.lower()
    keep = text.str.contains("wheat|semolina|durum") & ~name.str.contains("sauce|cracker crust|gluten free|biscotti")
    kind = pd.Series("", index=t.index)
    for label, words in KINDS.items():
        kind[(kind == "") & name.str.contains(words)] = label
    main = text.str.split(r"2\s?(?:%|percent) or less|less than 2\s?(?:%|percent)", regex=True).str[0]
    whole = main.str.contains(WHOLE) & ~has_refined(main)
    named = name.str.contains(r"100\s?% whole (?:wheat|grain)") & keep & (kind != "")
    print(f"\nOf {named.sum():,} foods named 100% whole wheat or grain, the search finds {whole[named].mean():.0%}")
    table = pd.DataFrame({"kind": kind, "whole": whole, "maker": t["brand_owner"]})[keep & (kind != "")]
    print("\nWheat foods in stores: products, how many are 100% whole grain, and from how many companies")
    out = table.groupby("kind")["whole"].agg(["size", "sum", "mean"]).round(3)
    print(out.assign(companies=table[table["whole"]].groupby("kind")["maker"].nunique()).fillna(0).to_string())


if __name__ == "__main__":
    city_chicken()
    store_grains(sys.argv[1])
