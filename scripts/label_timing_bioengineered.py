"""How fast did the bioengineered food disclosure spread? Measured from Open Food Facts.

Usage: python scripts/label_timing_bioengineered.py [path/to/food.parquet]

With no path, it reads only the columns it needs from Hugging Face (about 100 MB). Results change as the
database grows. Open Food Facts is under the Open Database License: https://world.openfoodfacts.org/terms-of-use

USDA published the rule on December 21, 2018. The disclosure became mandatory on January 1, 2022. Volunteers
photograph packages, and the photo's date shows which label was on sale. The script takes US products that:

- list corn, soy, canola or a sweetener or starch made from them, and are not organic or non-GMO
- had all photos taken within 90 days, so the date is clear
- have text from below the ingredients, such as the maker's address, where the disclosure is printed

It then counts how many say "bioengineered". Many products never need it, so the share is compared with the
level reached after the deadline. The samples are small. Used only as a check on `late_share` in parameters.yaml.
"""
from __future__ import annotations

import argparse
import datetime as dt

import numpy as np
import polars as pl

SOURCE = "https://huggingface.co/datasets/openfoodfacts/product-database/resolve/main/food.parquet"
CROPS = r"corn syrup|corn ?starch|corn ?meal|corn flour|\bsoy\b|soybean|canola|modified (food|corn) starch|beet sugar|maltodextrin|dextrose"
MAKER = r"distributed|dist\.? ?by|manufactured (by|for)|\binc\b|\bllc\b|\bco\."
PERIODS = ("2018-01", "2020-01", "2021-01", "2021-07", "2022-01", "2022-07", "2023-07", "2024-07", "2025-07", "2027-01")


def day(month: str) -> dt.date:
    return dt.date(int(month[:4]), int(month[5:]), 1)


def products(path: str) -> pl.DataFrame:
    rows = (pl.scan_parquet(path).filter(pl.col("countries_tags").list.contains("en:united-states"))
            .select("code", "creator", "ingredients_text", "images").collect(engine="streaming"))
    photos = (rows.select("code", "images").explode("images").unnest("images").drop_nulls("uploaded_t").group_by("code")
              .agg(first=pl.col("uploaded_t").min(), last=pl.col("uploaded_t").max()))
    text = (rows.select("code", "ingredients_text").explode("ingredients_text").unnest("ingredients_text")
            .filter(pl.col("text").is_not_null() & (pl.col("lang") != "main")).group_by("code")
            .agg(text=pl.col("text").str.join(" ").str.to_lowercase()))
    said = pl.col("text").str.contains(r"bio-?\s?engineer") & ~pl.col("text").str.contains(r"(no|non|not|without)[- ][^.]{0,25}bio-?\s?engineer")
    return (rows.select("code", "creator").join(photos, on="code").join(text, on="code")
            .filter((pl.col("last") - pl.col("first") <= 90 * 86400) & pl.col("text").str.contains(CROPS)
                    & pl.col("text").str.contains(MAKER) & ~pl.col("text").str.contains(r"organic|non-?\s?gmo"))
            .select("creator", date=pl.from_epoch("last").dt.date(), disclosed=said).sort("date", "creator", "disclosed"))


def spread(table: pl.DataFrame, rng: np.random.Generator, draws: int = 4000) -> dict[str, np.ndarray]:
    """Share switched, as a share of the level after July 2022, with sampling error."""
    def drawn(start: str, end: str) -> np.ndarray:
        seen = table.filter(pl.col("date").is_between(day(start), day(end), closed="left"))["disclosed"]
        return rng.beta(seen.sum() + 0.5, len(seen) - seen.sum() + 0.5, draws)

    level = drawn("2022-07", "2027-01")
    return {"a year before the deadline (photos July 2020 to June 2021)": drawn("2020-07", "2021-07") / level,
            "at the deadline (photos October 2021 to March 2022)": drawn("2021-10", "2022-04") / level}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("path", nargs="?", default=SOURCE)
    table = products(parser.parse_args().path)
    for start, end in zip(PERIODS, PERIODS[1:]):
        seen = table.filter(pl.col("date").is_between(day(start), day(end), closed="left"))
        print(f"{start} to {end}: {seen['disclosed'].sum():>3} of {seen.height:>4} say bioengineered ({seen['disclosed'].mean():.0%})")
    busiest = table["creator"].value_counts(sort=True)["creator"][0]
    for name, part in (("All", table), ("Busiest contributor", table.filter(pl.col("creator") == busiest)),
                       ("Everyone else", table.filter(pl.col("creator") != busiest))):
        print(f"\n{name} ({part.height:,} products)")
        for when, share in spread(part, np.random.default_rng(0)).items():
            low, middle, high = np.quantile(share, [0.05, 0.5, 0.95])
            print(f"  switched {when}: {middle:.0%} ({low:.0%} to {high:.0%})")


if __name__ == "__main__":
    main()
