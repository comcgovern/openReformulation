"""How fast did FDA's 2016 Nutrition Facts label spread? Measured from USDA FoodData Central.

Usage: python scripts/label_timing.py path/to/FoodData_Central_branded_food_csv_2026-10-29

The new label added lines for added sugars and vitamin D. For each date, the script takes the products
whose record was updated in the months before it and counts how many had either line. It divides by the
share that has one now, since some products leave both out. Large companies had until January 1, 2020
(first set for July 26, 2018), and small ones another year.

Records updated because the label changed are overcounted, and records nobody refreshed are undercounted.
The three windows show how much that matters. Used for `late_share` in parameters.yaml.
"""
from __future__ import annotations

import argparse
import datetime as dt
from pathlib import Path

import polars as pl

DATES = [dt.date(y, m, 1) for y, m in ((2018, 4), (2018, 7), (2019, 1), (2019, 7), (2020, 1))]


def records(release: Path) -> pl.DataFrame:
    new = (pl.scan_csv(release / "food_nutrient.csv", infer_schema=False).select("fdc_id", "nutrient_id")
           .filter(pl.col("nutrient_id").is_in(["1235", "1110", "1114"]))  # added sugars, vitamin D (IU and mcg)
           .select("fdc_id").unique().collect(engine="streaming").with_columns(new=pl.lit(True)))
    return (pl.scan_csv(release / "branded_food.csv", infer_schema=False)
            .select("fdc_id", "brand_owner", "gtin_upc", "branded_food_category", "data_source", "modified_date", "market_country")
            .filter(pl.col("market_country").is_in(["United States", "US"]) & (pl.col("data_source") == "LI")).collect()
            .with_columns(gtin=pl.col("gtin_upc").str.strip_chars_start("0"),
                          date=pl.col("modified_date").str.slice(0, 10).str.to_date(strict=False))
            .drop_nulls("date").join(new, on="fdc_id", how="left").with_columns(pl.col("new").fill_null(False))
            .unique(["gtin", "date", "new"], maintain_order=True))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("release_dir", type=Path)
    table = records(parser.parse_args().release_dir)
    now = (table.filter(pl.col("date") >= dt.date(2022, 7, 1)).group_by("branded_food_category")
           .agg(pl.col("new").mean().alias("now"), pl.len().alias("n")).filter(pl.col("n") >= 50))
    before = table.filter(pl.col("date") < dt.date(2017, 10, 1))["new"].mean()  # hardly any had switched
    for window in (3, 6, 12):
        print(f"\nRecords updated in the previous {window} months")
        for end in DATES:
            month = end.year * 12 + end.month - 1 - window
            seen = (table.filter((pl.col("date") < end) & (pl.col("date") >= dt.date(month // 12, month % 12 + 1, 1)))
                    .sort("date", "fdc_id").unique("gtin", keep="last", maintain_order=True).join(now, on="branded_food_category"))
            owners = seen.group_by("brand_owner").agg(pl.col("new").max(), pl.len().alias("n")).filter(pl.col("n") >= 5)
            share = (seen["new"].mean() - before) / (seen["now"].mean() - before)
            print(f"  by {end}: {share:.0%} of {seen.height:,} products; {owners['new'].mean():.0%} of companies on at least one")


if __name__ == "__main__":
    main()
