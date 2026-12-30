"""How often do food labels change anyway? Measured from USDA FoodData Central.

Usage: python scripts/label_changes.py path/to/FoodData_Central_branded_food_csv_2026-10-29

Takes US products whose maker sends data straight to USDA (source "GDSN") and that have records at least a year
apart, all from 2021 on, after the Nutrition Facts deadline. It compares the first and last record. A different
ingredient list or serving size, or a nutrient amount off by more than 3%, would normally need a new label.

This likely overstates change. Records are often sent because something changed, and some nutrient changes are only
a new way of reporting. A few large companies make up most of the products. Changes to the design alone are missed.
Records from the other source, "LI", are left out: their differences barely grow with time, so most are typing noise.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import polars as pl

NUTRIENTS = ["1008", "1093", "2000", "1258", "1004", "1005", "1003"]  # calories, sodium, sugars, saturated fat, fat, carbs, protein


def pairs(release: Path) -> pl.DataFrame:
    foods = (pl.scan_csv(release / "branded_food.csv", infer_schema=False)
             .select("fdc_id", "brand_owner", "gtin_upc", "ingredients", "serving_size", "data_source", "modified_date", "market_country")
             .filter(pl.col("market_country").is_in(["United States", "US"]) & (pl.col("data_source") == "GDSN") & pl.col("ingredients").is_not_null())
             .collect().with_columns(gtin=pl.col("gtin_upc").str.strip_chars_start("0"),
                                     date=pl.col("modified_date").str.slice(0, 10).str.to_date(strict=False),
                                     text=pl.col("ingredients").str.to_lowercase().str.replace_all(r"[^a-z0-9]+", ""),
                                     serving=pl.col("serving_size").cast(pl.Float64, strict=False))
             .drop_nulls("date").filter(pl.col("date") >= pl.date(2021, 1, 1)))
    amounts = (pl.scan_csv(release / "food_nutrient.csv", infer_schema=False).select("fdc_id", "nutrient_id", "amount")
               .filter(pl.col("nutrient_id").is_in(NUTRIENTS) & pl.col("fdc_id").is_in(foods["fdc_id"].implode()))
               .with_columns(pl.col("amount").cast(pl.Float64, strict=False)).collect(engine="streaming")
               .sort("fdc_id", "nutrient_id", "amount").unique(["fdc_id", "nutrient_id"], keep="first").pivot("nutrient_id", index="fdc_id", values="amount"))
    records = foods.join(amounts, on="fdc_id", how="left").sort("gtin", "date", "fdc_id").group_by("gtin", maintain_order=True)
    moved = [((pl.col(f"{n}_new") - pl.col(n)).abs() > 0.03 * pl.max_horizontal(n, f"{n}_new", pl.lit(1.0))).fill_null(False) for n in NUTRIENTS]
    return (records.first().join(records.last(), on="gtin", suffix="_new")
            .with_columns(years=(pl.col("date_new") - pl.col("date")).dt.total_days() / 365.25, ingredients_changed=pl.col("text") != pl.col("text_new"))
            .filter(pl.col("years") >= 1)
            .with_columns(anything_changed=pl.any_horizontal("ingredients_changed", (pl.col("serving") - pl.col("serving_new")).abs().fill_null(0) > 0.5, *moved)))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("release_dir", type=Path)
    table = pairs(parser.parse_args().release_dir)
    print(f"{table.height:,} products from {table['brand_owner'].n_unique()} companies")
    print(table.group_by(years_apart=pl.col("years").round(0).cast(pl.Int32)).agg(
        pl.len(), pl.col("ingredients_changed").mean().round(2), pl.col("anything_changed").mean().round(2)).sort("years_apart"))


if __name__ == "__main__":
    main()
