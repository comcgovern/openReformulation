"""Reduce USDA Branded Foods to the small tables the model uses.

    pip install -e .[data]
    # download and unzip a "Branded" CSV release from
    # https://fdc.nal.usda.gov/download-datasets
    python scripts/build_fdc_extract.py raw/FoodData_Central_branded_food_csv_2026-10-29 raw/company_sizes.csv

The second file comes from build_company_sizes.py. Only a number for each company and a range of sales
are kept from it. It also gives dye_use_by_size.csv, the share of products with dyes by size of company.

USDA FoodData Central is public domain (CC0 1.0): https://fdc.nal.usda.gov/
"""
from __future__ import annotations

import argparse
import gzip
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import polars as pl

from reformcost.food_types import food_type, is_meat_food
from reformcost.ingredients import company_name, find_substances, formula_key
from reformcost.upf import could_be_healthy, find_triggers, single_ingredient

DATA = Path(__file__).resolve().parents[1] / "src" / "reformcost" / "data"

# First match wins, so specific rules come before general ones. Categories map to
# the ten groups in FDA's front-of-package analysis (FDA-2024-N-2910, Table 3).
CATEGORY_RULES = [
    ("EXCLUDED", r"^alcoholic bev|^alcohol$|^beer$|supplement|vitamin|mineral|remed|oral hygiene|health care"
                 r"|weight control|media|gardening|accessor|baby|infant|unprepared/unprocessed|tobacco|miscel"),
    ("Confectionary/Dessert/Sweeteners and Sugars", r"baking decorations"),
    ("Main Dishes and Meals", r"variety packs|breakfast foods|sandwich"),
    ("Bakery", r"snack cakes"),
    ("Packaged fruit/vegetable", r"^peppers$"),
    ("Breakfast Cereal", r"^cereal$|processed cereal|cereals products"),
    ("Dairy", r"cheese(?! sauce)|yogurt(?!.*ice)|^milk|cream(?!.*ice)|butter(?! ?s$)|plant based milk|dairy|ice cream"
              r"|frozen dessert"),
    ("Snacks and Soup", r"chip|pretzel|popcorn|snack|nuts/seeds|cracker|granola|muesli|soup|chili|stew|bars"),
    ("Bakery", r"bread|bakery|cookie|biscuit|cake|croissant|crust|dough|pastr|pies|muffin|pancake|baking"
               r"|flour|corn meal|stuffing"),
    ("Confectionary/Dessert/Sweeteners and Sugars",
     r"candy|chocolate|confection|gum|gelatin|pudding|dessert|sugar|syrup|honey|jam, jelly|sweet spread"),
    ("Beverages", r"soda|drink|juice(?! conc)|water|tea|coffee|beverage"),
    ("Dressings/Sauce/Seasoning/Savory and Sweet Spreads",
     r"sauce|dressing|dip|ketchup|season|marinade|condiment|spice|gravy|pickle|relish|nut & seed butter|oil|fats"
     r"|vinegar"),
    ("Processed fish/meat/egg", r"meat|sausage|bacon|pepperoni|poultry|chicken|turkey|beef|pork|patties|fish|seafood"
                                r"|tuna|shellfish|egg|cooked & prepared"),
    ("Main Dishes and Meals", r"pizza|dinner|meal|entree|sandwich|sushi|wrap|pasta|noodle|rice|grain|deli|appetizer"
                              r"|prepared sides"),
    ("Packaged fruit/vegetable", r"fruit|vegetable|tomato|bean|potato|chickpea"),
]

# Retailers and distributors whose brand_owner entries are store brands.
PRIVATE_LABEL = (
    r"target stores|wal.?mart|meijer|topco|kroger|hy-vee|weis markets|supervalu|safeway|ahold|schnuck|tops markets"
    r"|walgreen|smart & final|associated wholesale|food town|giant eagle|family dollar|cvs|nash finch|hannaford"
    r"|7-eleven|harris.?teeter|big y|brookshire|rite aid|wakefern|aldi|costco|trader joe|whole foods market|publix"
    r"|albertson|food lion|delhaize|winco|h\.? ?e\.? ?b|dollar general|sam.?s west|save.?a.?lot|moran foods|spartan"
    r"|roundy|ingles|raley|stater|unified grocers|winn.?dixie|bi-lo|lidl|sprouts|fresh & easy|price chopper|marsh super"
)

# Share of branded products made by companies with yearly sales under $1M, $1M to $10M, $10M to $500M
# and more, from the product counts in RTI's reformulation cost model (Tables 3-1 and C-1).
MAKER_SIZES = {"small": 0.268, "lower_medium": 0.220, "medium": 0.314, "large": 0.198}


def add_maker_size(products: pl.DataFrame) -> pl.DataFrame:
    """Sort brand owners into company sizes by how many products they have.

    The file has no sales figures. Owners are ranked by their number of products, and cut so that each
    size holds the share of branded products that RTI found in store data. Store brands count as
    medium, as in RTI's model. Small differences in how a company's name is written are ignored.
    """
    names = {n: company_name(n) for n in products["owner"].unique()}
    products = products.with_columns(pl.col("owner").replace_strict(names, return_dtype=pl.String).alias("maker_name"))
    brands = products.filter(~pl.col("private_label") & (pl.col("maker_name") != ""))
    ranked = (brands.group_by("vintage", "maker_name").len("n").sort("vintage", "n", "maker_name")
              .with_columns((pl.col("n").cum_sum() / pl.col("n").sum()).over("vintage").alias("rank")))
    ends = np.cumsum(list(MAKER_SIZES.values()))[:-1].tolist()
    size = pl.lit("large")
    for smaller, end in list(zip(MAKER_SIZES, ends))[::-1]:
        size = pl.when(pl.col("rank") <= end).then(pl.lit(smaller)).otherwise(size)
    products = products.join(ranked.select("vintage", "maker_name", size.alias("maker")), on=["vintage", "maker_name"], how="left")
    return products.with_columns(pl.when(pl.col("private_label")).then(pl.lit("medium")).otherwise(pl.col("maker")).fill_null("medium").alias("maker"))


LEAST_SALES_PER_PRODUCT = 2_000  # dollars a year, on average. Below this, the match is taken to be wrong.
# Ranges of yearly sales in Census's count of firms, in thousands of dollars. The last one is open.
SALES_BANDS = [0, 100, 500, 1_000, 2_500, 5_000, 7_500, 10_000]


def add_company(products: pl.DataFrame, sizes: Path) -> pl.DataFrame:
    """Number the brand owners whose sales are estimated at under $10M, in an order that says nothing about them."""
    found = pl.read_csv(sizes).filter(pl.col("sales") < SALES_BANDS[-1] * 1e3)
    start = np.array(SALES_BANDS)[np.digitize(found["sales"] / 1e3, SALES_BANDS) - 1]
    found = found.with_columns(pl.Series("sales_from", start))
    owners = products.filter((pl.col("vintage") == "2023+") & ~pl.col("private_label")).group_by("maker_name").len("products")
    found = owners.join(found, left_on="maker_name", right_on="name").sort("maker_name")
    # Some small borrowers share the name of a large brand, such as its local distributors. Too many products give them away.
    found = found.filter(pl.col("sales") / pl.col("products") >= LEAST_SALES_PER_PRODUCT)
    found = found.sample(fraction=1, shuffle=True, seed=0).with_row_index("company", offset=1)
    found.select("company", "sector", "sales_from").write_csv(DATA / "companies.csv")
    return products.join(found.select("maker_name", "company"), on="maker_name", how="left").with_columns(
        pl.when(~pl.col("private_label")).then(pl.col("company")).alias("company"))


DYES = "red_|yellow_|blue_|green_3|orange_b|titanium_dioxide"
SIZE_STARTS = {"small": 0, "lower_medium": 1e6, "medium": 1e7, "large": 5e8}  # yearly sales


def dye_use(products: pl.DataFrame, sizes: Path, draws: int = 200) -> pd.DataFrame:
    """Share of branded products with a synthetic dye or titanium dioxide, by size of company, in the same mix of foods.

    `by_count` sorts companies by how many products they list, as add_maker_size does. `by_loan` sorts those
    with loan records by their estimated sales. `low` and `high` are its 5th and 95th percentiles when the
    companies are drawn again at random. Few companies over $500M took loans, so that row is thin.
    """
    brands = (products.filter((pl.col("vintage") == "2023+") & ~pl.col("private_label") & (pl.col("maker_name") != ""))
              .select("maker_name", "maker", "category", pl.col("substances").str.contains(DYES).alias("dye")).to_pandas())
    foods = brands["category"].value_counts(normalize=True)

    def same_foods(rows: pd.DataFrame, by: str) -> pd.Series:
        rates = rows.pivot_table(index="category", columns=by, values="dye", aggfunc="mean").reindex(columns=list(SIZE_STARTS))
        weight = rates.notna().mul(foods, axis=0)
        return (rates.fillna(0) * weight).sum() / weight.sum()

    sales = pd.read_csv(sizes).set_index("name")["sales"]
    listed = brands["maker_name"].value_counts()
    sales = sales[sales.index.isin(listed.index)]
    sales = sales[sales / listed.reindex(sales.index) >= LEAST_SALES_PER_PRODUCT]
    band = np.array(list(SIZE_STARTS))[np.digitize(sales, list(SIZE_STARTS.values())) - 1]
    sized = brands.merge(pd.DataFrame({"loan_size": band}, index=sales.index), left_on="maker_name", right_index=True).reset_index(drop=True)
    of_each = list(sized.groupby("maker_name").indices.values())
    rng = np.random.default_rng(0)
    again = pd.DataFrame([same_foods(sized.iloc[np.concatenate([of_each[i] for i in rng.integers(len(of_each), size=len(of_each))])], "loan_size")
                          for _ in range(draws)])
    return pd.DataFrame({"by_count": same_foods(brands, "maker"), "by_loan": same_foods(sized, "loan_size"),
                         "low": again.quantile(0.05), "high": again.quantile(0.95),
                         "companies": pd.Series(band).value_counts()}).loc[list(SIZE_STARTS)].rename_axis("maker").round(4)


def map_category(name: str | None) -> str:
    import re

    text = (name or "").lower()
    if not text:
        return "EXCLUDED"
    for group, pattern in CATEGORY_RULES:
        if re.search(pattern, text):
            return group
    return "UNMAPPED"


# FoodData Central nutrient ids, amounts per 100 g or 100 mL.
NUTRIENT_IDS = {"1008": "kcal", "1093": "sodium_mg", "1235": "added_sugars_g", "1258": "saturated_fat_g",
                "2000": "total_sugars", "1063": "total_sugars_nlea"}
SWEETENED = r"sugar|syrup|honey|dextrose|fructose|sucrose|maltose|molasses|agave|juice concentrate|cane juice|nectar"


def _definition(row: tuple) -> tuple[str, bool]:
    """Reasons a product could be ultra-processed, and whether it may be let off."""
    category, food, ingredients, *amounts = row
    return (";".join(sorted(find_triggers(ingredients))),
            single_ingredient(ingredients) or could_be_healthy(category, food, ingredients, *amounts))


def nutrient_extract(release_dir: Path, products: pl.DataFrame) -> dict:
    """Write one row per product posted since 2023: food, finer type, private label,
    whether USDA probably regulates it, dye pledge, size of company, company number where its sales are known, tracked substances, serving size, calories, four nutrients, what upf.py needs,
    and numbers for its recipe and its family: one company's recipes in one USDA food group.

    A third of labels have no added sugars entry. These are filled in: zero if no sweetener
    is listed or total sugars are zero, otherwise total sugars times the usual added share
    for that kind of food. Missing saturated fat and sodium are read as zero, because labels
    may leave out amounts too small to declare.
    """
    recent = products.filter(pl.col("vintage") == "2023+")
    long = (
        pl.scan_csv(release_dir / "food_nutrient.csv", infer_schema_length=0)
        .select("fdc_id", "nutrient_id", pl.col("amount").cast(pl.Float64, strict=False))
        .filter(pl.col("nutrient_id").is_in(list(NUTRIENT_IDS)))
        .collect(engine="streaming")
        .unique(["fdc_id", "nutrient_id"])
    )
    wide = long.pivot(on="nutrient_id", index="fdc_id", values="amount").rename(NUTRIENT_IDS)
    t = recent.join(wide, on="fdc_id", how="left").with_columns(
        pl.coalesce("total_sugars", "total_sugars_nlea").alias("total"),
        pl.col("serving_size").cast(pl.Float64, strict=False).alias("serving"),
        pl.col("ingredients").fill_null("").str.to_lowercase().str.contains(SWEETENED).alias("sweetened"),
        pl.col("added_sugars_g").is_null().alias("filled"),
    )
    typical = (
        t.filter(~pl.col("filled") & pl.col("sweetened") & (pl.col("total") > 0))
        .with_columns((pl.col("added_sugars_g") / pl.col("total")).clip(0, 1).alias("part"))
        .group_by("branded_food_category").agg(pl.col("part").median())
    )
    t = t.join(typical, on="branded_food_category", how="left").with_columns(
        pl.when(~pl.col("filled")).then(pl.col("added_sugars_g"))
        .when(pl.col("sweetened")).then(pl.col("total").fill_null(0) * pl.col("part").fill_null(1))
        .otherwise(0.0).alias("added_sugars_g"),
        pl.when((pl.col("serving") > 0) & (pl.col("serving") <= 1000)).then(pl.col("serving")).alias("serving"),
    )
    types = [food_type(group, name) for group, name in zip(t["branded_food_category"], t["description"])]
    rows = t.select("category", "branded_food_category", "ingredients", "serving", pl.col("kcal").cast(pl.Float64, strict=False),
                    pl.col("added_sugars_g").fill_null(0), pl.col("sodium_mg").fill_null(0), pl.col("saturated_fat_g").fill_null(0)).rows()
    with ProcessPoolExecutor() as pool:
        definition = list(pool.map(_definition, rows, chunksize=2000))
    out = t.select(
        pl.col("branded_food_category").alias("food"), pl.Series("type", types, dtype=pl.String), pl.col("private_label").cast(pl.Int8),
        pl.col("meat").cast(pl.Int8), pl.col("dye_pledge").cast(pl.Int8), pl.col("maker"), pl.col("substances"),
        pl.col("serving").round(1), pl.col("kcal").round(0).cast(pl.Int32, strict=False),
        pl.col("sodium_mg").fill_null(0).round(0).cast(pl.Int64), pl.col("added_sugars_g").round(1),
        pl.max_horizontal(pl.col("total").fill_null(0), "added_sugars_g").round(1).alias("total_sugars_g"),
        pl.col("saturated_fat_g").fill_null(0).round(1),
        pl.Series("triggers", [d[0] for d in definition]), pl.Series("let_off", [int(d[1]) for d in definition]), pl.col("company"),
        pl.struct("owner", "formula").alias("recipe"), pl.struct("owner", "branded_food_category").alias("family"),
    )
    out = out.sort(out.columns)
    # Numbers in place of names.
    out = out.with_columns(pl.col(c).rank("dense").alias(c) for c in ("recipe", "family"))
    with gzip.GzipFile(DATA / "fdc_nutrients.csv.gz", "wb", mtime=0) as handle:
        handle.write(out.write_csv().encode())
    reported = t.select((~pl.col("filled")).mean()).item()
    return {"products": out.height, "added_sugars_on_label": round(reported, 3),
            "serving_size_known": round(1 - out["serving"].null_count() / out.height, 3)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("release_dir", type=Path)
    parser.add_argument("company_sizes", type=Path)
    args = parser.parse_args()

    columns = ["fdc_id", "brand_owner", "gtin_upc", "ingredients", "branded_food_category",
               "available_date", "market_country", "serving_size"]
    raw = pl.read_csv(args.release_dir / "branded_food.csv", infer_schema=False, columns=columns)
    products = (
        raw.filter(pl.col("market_country").is_in(["United States", "US"]))
        .with_columns(pl.col("gtin_upc").str.strip_chars_start("0").alias("gtin"))
        .sort("available_date", "fdc_id")
        .unique("gtin", keep="last")  # the file keeps every past version of a product
        .with_columns(pl.col("available_date").str.slice(0, 4).cast(pl.Int32).alias("year"))
    )

    categories = {c: map_category(c) for c in products["branded_food_category"].unique()}
    unmapped = sorted(str(c) for c, g in categories.items() if g == "UNMAPPED")
    if unmapped:
        raise SystemExit(f"Unmapped categories, extend CATEGORY_RULES: {unmapped}")

    pledge_pattern = "|".join(f"(?:{p})" for p in pd.read_csv(DATA / "fda_dye_pledges.csv")["owner_pattern"])
    owner = pl.col("brand_owner").fill_null("").str.to_lowercase()
    unique_text = products["ingredients"].unique().to_list()
    substances = {t: ";".join(sorted(find_substances(t))) for t in unique_text}
    keys = {t: formula_key(t) for t in unique_text}

    names = pl.read_csv(args.release_dir / "food.csv", infer_schema=False, columns=["fdc_id", "description"])
    products = products.join(names, on="fdc_id", how="left")
    products = products.with_columns(
        pl.Series("meat", [is_meat_food(*row) for row in products.select("branded_food_category", "description", "ingredients").iter_rows()]),
        pl.Series("category", [categories[c] for c in products["branded_food_category"]]),
        pl.Series("substances", [substances[t] for t in products["ingredients"]]),
        pl.Series("formula", [keys[t] for t in products["ingredients"]]),
        owner.alias("owner"),
        owner.str.contains(PRIVATE_LABEL).alias("private_label"),
        owner.str.contains(pledge_pattern).alias("dye_pledge"),
        pl.when(pl.col("year") >= 2023).then(pl.lit("2023+")).otherwise(pl.lit("2019-2022")).alias("vintage"),
    ).filter((pl.col("category") != "EXCLUDED") & (pl.col("formula") != ""))
    products = add_company(add_maker_size(products), args.company_sizes)

    table = (
        products.group_by("vintage", "category", "meat", "private_label", "dye_pledge", "maker", "substances")
        .agg(pl.len().alias("upcs"), pl.struct("owner", "formula").n_unique().alias("formulas"))
        .sort("vintage", "category", "meat", "private_label", "dye_pledge", "maker", "substances")
    )
    table.write_csv(DATA / "fdc_prevalence.csv")
    dye_use(products, args.company_sizes).to_csv(DATA / "dye_use_by_size.csv", lineterminator="\n")

    dyed = products.filter((pl.col("vintage") == "2023+") & pl.col("substances").str.contains("red_40|yellow_|blue_"))
    meta = {
        "source": "USDA FoodData Central, Branded Foods",
        "url": "https://fdc.nal.usda.gov/download-datasets",
        "release": args.release_dir.name,
        "license": "CC0 1.0",
        "unique_us_products_used": products.height,
        "dyed_2023plus": {
            "upcs": dyed.height,
            "formulas": dyed.select(pl.struct("owner", "formula").n_unique()).item(),
            "owner_category_families": dyed.select(pl.struct("owner", "branded_food_category").n_unique()).item(),
        },
        "nutrients_2023plus": nutrient_extract(args.release_dir, products),
    }
    (DATA / "fdc_prevalence_meta.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(table.shape, json.dumps(meta, indent=2))
    mapping = pd.DataFrame(sorted((str(k), v) for k, v in categories.items()), columns=["fdc_category", "model_category"])
    mapping.to_csv(DATA / "fdc_category_map.csv", index=False)


if __name__ == "__main__":
    main()
