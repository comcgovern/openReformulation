"""How many cured meats sold in France list no added nitrite, by when they were entered in Open Food Facts.

    python scripts/nitrite_france.py raw/food.parquet

Get the file (about 8 GB) from https://huggingface.co/datasets/openfoodfacts/product-database. It is under the Open
Database License. Volunteers enter the products, so this is not a sample of sales. Some lists are misread or
incomplete, which makes nitrite look rarer. Products without added nitrite often use plant extracts, which can
carry some nitrate of their own. It prints counts only, with no product or company names.
"""
from __future__ import annotations

import sys

import polars as pl

FOODS = {
    "Cooked ham": ["en:cooked-hams", "en:white-hams"],
    "Bacon and lardons": ["en:bacon", "en:lardons", "fr:lardons", "en:smoked-bacon", "en:diced-bacon", "en:pork-belly"],
    "Hot dogs": ["en:frankfurter-sausages", "en:strasbourg-sausages", "en:knackwurst", "fr:knacks", "en:hot-dog-sausages", "en:frankfurters"],
    "Dry sausage": ["en:dry-sausages", "en:salami", "en:cured-sausages", "fr:saucissons-secs", "en:chorizo"],
}
ADDED = r"nitrit|nitrat|salp[eê]tr|\be ?-?2(?:49|5[012])\b"
CLAIM = r"(?:sans|without|no|0 ?%?) (?:\w+ ){0,3}nitrit"
NAMED = r"nitrite de|sodium nitrite|e ?250|conservateur"
CODES = ["en:e249", "en:e250", "en:e251", "en:e252"]


def main(path: str) -> None:
    text = (
        pl.coalesce(
            pl.col("ingredients_text").list.eval(pl.element().filter(pl.element().struct["lang"] == "main").struct["text"]).list.first(),
            pl.col("ingredients_text").list.eval(pl.element().struct["text"]).list.first(),
        ).fill_null("").str.to_lowercase()
    )
    t = (
        pl.scan_parquet(path)
        .select("categories_tags", "countries_tags", "additives_tags", "created_t", ing=text)
        .filter(pl.col("countries_tags").list.contains("en:france"), pl.col("ing").str.len_chars() > 12,
                pl.col("categories_tags").list.set_intersection([c for tags in FOODS.values() for c in tags]).list.len() > 0)
        .with_columns(year=pl.from_epoch("created_t").dt.year())
        .with_columns(added=(pl.col("ing").str.contains(ADDED) | (pl.col("additives_tags").list.set_intersection(CODES).list.len() > 0).fill_null(False))
                      & ~(pl.col("ing").str.contains(CLAIM) & ~pl.col("ing").str.contains(NAMED)))
        .collect()
    )
    for food, tags in FOODS.items():
        for first, last in ((2012, 2017), (2021, 2026)):
            some = t.filter(pl.col("categories_tags").list.set_intersection(tags).list.len() > 0, pl.col("year").is_between(first, last))
            print(f"{food:18} {first}-{last}: {1 - some['added'].mean():.0%} of {some.height:,} list no added nitrite")


if __name__ == "__main__":
    main(sys.argv[1])
