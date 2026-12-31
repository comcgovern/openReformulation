"""Count products sold to schools that USDA's December 2026 proposed rule would reach.

    python scripts/school_count.py raw/FoodData_Central_branded_food_csv_2026-10-29 raw/CN_label_report.xlsx

The folder needs branded_food.csv, food.csv and food_nutrient.csv. The spreadsheet is USDA's monthly "CN Label
Verification Report", which lists every main dish with a valid Child Nutrition label. It prints three things.

1. Grain foods that companies tagged for child nutrition programs in USDA's product file: how many have at least
   10 g of added sugars a serving, and how many still have refined grain
2. Main dishes with a Child Nutrition label: how many are breaded or fried, and how many others have grain
3. How complete USDA's file is: the share of those labels held by companies that also list school products in the file

It prints counts only, with no product or company names. Word searches are rough. In a hand check of 50 main dishes in
each group, all 50 counted as breaded were right, and 2 of the 50 others looked breaded. Company names are matched on
their first letters, which misses units listed under a parent's name. Matching those by hand raises the last figure
from 31% to 47%.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import pandas as pd

ADDED_SUGARS, LIMIT = "1235", 10
GRAIN_GROUPS = "Bread|Bakery|Cereal|Biscuits|Snacks|Pasta|Grain|Dough|Variety|Dessert"
GRAIN = r"flour|wheat|corn meal|cornmeal|masa|oats|rice|semolina|barley|rye"
MAIN_DISH = (r"pizza|burrito|taco|sandwich|chicken|beef|turkey|sausage|pork|fish|egg|quesadilla|enchilada|cheese stick|"
             r"corn ?dog|pollock")
# Refined grain: what is left after taking out the whole kinds. USDA credits corn treated with lime, such as masa, as whole
# grain (memo SP 34-2019). Cultured and malted flours are preservatives and yeast food, and rice starch and syrup are not grain.
WHOLE = (r"(?:whole|brown)[- ](?:(?:grain|white|yellow|ground|milled|rolled|durum) )*(?:wheat|corn|rice|durum)"
         r"(?: (?:durum|wheat|semolina))*(?: flour| ?meal)?")
NOT_REFINED = (WHOLE + r"|(?:corn )?masa(?: harina)?(?: flour)?|hominy|corn(?: ?meal| flour)?[^,()]{0,25}(?:\(|treated )[^)]{0,40}"
               r"(?:lime|calcium hydroxide)|rice (?:starch|vinegar|syrup|extract|concentrate|bran)|(?:cultured|malted|fermented)[a-z ]*flour")
REFINED = (r"enriched|\bwheat flour|\bdurum flour|semolina|white rice|bleached|\bflour \(wheat|milled corn|corn ?meal|"
           r"\brice\b|corn flour|degerm")
BREADS = (r"biscuit|\bbuns?\b|roll|hoagie|sub\b|bread|loaf|toast|bagel|dough|crust|muffin|pancake|waffle|pasta|macaroni|penne|"
          r"spaghetti|rotini|noodle|lasagna")
NOT_BREADS = "cracker|cereal|toaster|tortilla|wrap|crunch|bar|butter"
BREADED = (r"bread(?:ed|ing)|batter|\bfried|crispy|crunchy|tempura|nugget|corn ?dog|fritter|taquito|egg ?roll|popcorn|"
           r"chicken fries")
NOT_BREADED = r"un-?breaded|grill|garlic bread|french bread|flatbread|wrapped precook|pancake"
# Later entries win, so a chicken corn dog counts as a corn dog.
BREADED_KINDS = {"Beef and pork": r"\bbeef|\bpork|\bham\b", "Fish": "fish|pollock|cod|haddock|salmon|tilapia|shrimp",
                 "Corn dogs and egg rolls": r"corn ?dog|egg ?roll|taquito"}
PLAIN_MEATS = {"Chicken, turkey and other": "chicken|turkey", "Beef and pork": r"\bbeef|\bpork|\bham\b",
               "Fish": BREADED_KINDS["Fish"], "Corn dogs and egg rolls": "chicken|turkey|beef|pork"}
KINDS = {"Muffins": "muffin", "Cookies, brownies and cakes": "cookie|brownie|cake", "Toaster pastries": "toaster|pop-?tart",
         "Sweet rolls, pastries and doughnuts": "cinnamon|danish|donut|bun.*glaz|breakfast bun|honey bun|churro|croissant|pastr|strudel|cinn",
         "Pancakes, waffles and French toast": "pancake|french toast|waffle", "Bars and granola": r"\bbars?\b|granola",
         "Cereals": "cereal|oat|flakes|crunch|kit", "Crackers": "cracker|graham|goldfish", "Breads, rolls and tortillas":
         "bun|bread|roll|bagel|biscuit|tortilla|wrap|loaf|hoagie|dough|crust|flat|pita|naan|toast|sub"}


def short(name: str) -> str:
    return re.sub(r"\W", "", name.lower())[:7]


def has_refined(text: pd.Series) -> pd.Series:
    return text.str.replace(NOT_REFINED, "", regex=True).str.contains(REFINED)


def school_products(folder: str) -> pd.DataFrame:
    """The latest entry for each barcode tagged for child nutrition programs."""
    import polars as pl  # only needed to read the files

    folder = Path(folder)
    names = pl.scan_csv(folder / "food.csv", infer_schema=False).select("fdc_id", "description")
    tagged = pl.col("trade_channel").fill_null("").str.contains("CHILD_NUTR")
    t = (pl.scan_csv(folder / "branded_food.csv", infer_schema=False).filter(tagged)
         .join(names, on="fdc_id", how="left").collect()
         .with_columns(code=pl.col("gtin_upc").str.strip_chars_start("0"), name=pl.col("description").fill_null("").str.to_lowercase(),
                       text=pl.col("ingredients").fill_null("").str.to_lowercase())
         .sort("available_date", "fdc_id").unique("code", keep="last"))
    sugar = (pl.scan_csv(folder / "food_nutrient.csv", infer_schema=False)
             .filter((pl.col("nutrient_id") == ADDED_SUGARS) & pl.col("fdc_id").is_in(t["fdc_id"].to_list()))
             .select("fdc_id", per_100=pl.col("amount").cast(float)).collect())
    t = t.join(sugar, on="fdc_id", how="left").sort("fdc_id").to_pandas()
    gone = (t["discontinued_date"].fillna("") != "") | t["name"].str.contains("inactive|closeout")
    print(f"{len(t):,} products from {t['brand_owner'].nunique()} company names, {(~gone).sum():,} still sold")
    t = t[~gone].copy()
    t["sugar"] = t["per_100"] * pd.to_numeric(t["serving_size"], errors="coerce") / 100
    return t


def grain_foods(t: pd.DataFrame) -> None:
    dish = t["name"].str.contains(MAIN_DISH)
    has_grain = t["text"].str.contains(GRAIN)
    g = t[t["branded_food_category"].fillna("").str.contains(GRAIN_GROUPS) & ~dish & has_grain].copy()
    g["refined"] = has_refined(g["text"])
    g["over"] = g["sugar"] >= LIMIT
    kind = pd.Series("Other", index=g.index)
    for label, words in KINDS.items():
        kind[(kind == "Other") & g["name"].str.contains(words)] = label
    print(f"\nGrain foods: {len(g):,}. At or over {LIMIT} g added sugars: {g['over'].sum():,} ({g['over'].mean():.0%}), "
          f"of which {(g['over'] & g['refined']).sum():,} also have refined grain. "
          f"Under the limit with refined grain: {(~g['over'] & g['refined']).sum():,} of {(~g['over']).sum():,}. "
          f"From {LIMIT} to 15 g: {g['sugar'].between(LIMIT, 15, inclusive='left').sum():,}. Added sugars not listed: {g['sugar'].isna().sum():,}")
    for label, rows in (("over", g["over"]), ("under, refined", ~g["over"] & g["refined"])):
        print(f"  Recipes per product, {label}: {g[rows].groupby(['brand_owner', 'text']).ngroups / rows.sum():.2f}")
    print(g.assign(kind=kind).groupby("kind").agg(products=("over", "size"), over=("over", "mean"), refined=("refined", "mean")).round(2).to_string())
    d = t[dish & has_grain & ~(t["name"].str.contains(BREADED) & ~t["name"].str.contains(NOT_BREADED))]
    refined = has_refined(d["text"])
    b = g[g["name"].str.contains(BREADS) & ~g["name"].str.contains(NOT_BREADS)]
    print(f"Breads, buns, pancakes, pasta and similar: {len(b):,}, {b['refined'].sum():,} with refined grain, "
          f"{b['text'].str.contains(WHOLE).sum():,} with whole grain")
    print(f"Main dishes with grain, not breaded: {len(d):,}, {refined.mean():.0%} with refined grain, "
          f"{d.groupby(['brand_owner', 'text']).ngroups / len(d):.2f} recipes per product")
    b = t[t["name"].str.contains(BREADED) & ~t["name"].str.contains(NOT_BREADED) & dish]
    print(f"Breaded main dishes: {len(b):,}. Label says fried or set in oil: "
          f"{(b['text'] + b['name']).str.contains('fried|(?:set|browned|cooked) in (?:vegetable |soybean )?oil').mean():.0%}")


def labels(path: str, t: pd.DataFrame) -> None:
    raw = pd.read_excel(path, header=None, dtype=str)
    top = next(i for i, row in raw.iterrows() if row.astype(str).str.contains("Product Description").any())
    v = raw.iloc[top + 1:].set_axis(raw.iloc[top].astype(str).str.replace(r"\s+", " ", regex=True).str.strip(), axis=1)
    find = lambda word: next(c for c in v.columns if word in c)
    v = v[v[find("Product Description")].notna()]
    name, maker = v[find("Product Description")].str.lower(), v[find("Company")].fillna("")
    fried = name.str.contains(BREADED) & ~name.str.contains(NOT_BREADED)
    grain = v[find("Crediting")].fillna("").str.lower().str.contains("grain|bread")
    print(f"\nMain dishes with a valid label: {len(v):,} from {maker.nunique()} companies")
    for label, rows in (("Breaded or fried", fried), ("Other, with grain", grain & ~fried)):
        same = pd.concat([maker, name], axis=1)[rows].drop_duplicates()
        plants = v.loc[rows, find("Est")].astype(str).str.split(r"[,;\n]").explode().str.strip().nunique()
        print(f"  {label}: {rows.sum():,} from {maker[rows].nunique()} companies and {plants} plants, "
              f"{len(same) / rows.sum():.2f} distinct names per label")
    # Breaded foods by kind, and whether the same company also has a label for the same meat with no breading or grain.
    makers, plain = maker.map(short), ~fried & ~grain
    kind = pd.Series("Chicken, turkey and other", index=v.index)
    for label, words in BREADED_KINDS.items():
        kind[name.str.contains(words)] = label
    print("\nBreaded or fried, by kind:")
    for label in kind[fried].unique():
        meat = name.str.contains(PLAIN_MEATS[label])
        same = makers[fried & (kind == label)].isin(set(makers[plain & meat]))
        print(f"  {label}: {len(same):,} labels from {makers[same.index].nunique()} companies. "
              f"Held by companies that also sell that meat unbreaded: {same.mean():.0%}")
    listed = {short(x) for x in t["brand_owner"].dropna()}
    print(f"Share of labels held by companies that list school products in USDA's file: {maker.map(short).isin(listed).mean():.0%}")


def main(folder: str, report: str) -> None:
    t = school_products(folder)
    grain_foods(t)
    labels(report, t)


if __name__ == "__main__":
    main(*sys.argv[1:3])
