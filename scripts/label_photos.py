"""When a required label changed, did the front of the package change too? Judged from photos of 231 products.

Usage: python scripts/label_photos.py

Reads the judgments in label_photos.csv. The photos are on Open Food Facts, whose database is under the Open
Database License. No photos are copied here. To see one, pad the barcode to 13 digits and split it:

    https://images.openfoodfacts.org/images/products/BAR/COD/EDI/GITS/PHOTO.400.jpg

How the products were chosen: US products photographed on two dates 90 days to 2.5 years apart, from June 2016
to the end of 2022, with a readable Nutrition Facts panel and front both times. A panel with "Calories from Fat" is
the old label and one with "Added Sugars" is the new one. "Changed" products went from old to new. The comparison
group kept the same label, half old and half new, with similar gaps between photos. At most three products a brand.

How they were judged: an AI model looked at the two fronts in shuffled order, without the group. The rules were
written first. One change came after a first look: pairs with the same photo uploaded twice were dropped.

    same      same layout, artwork, logo and colors; only small text differs
    minor     same overall look, but a visible element changed
    redesign  layout, main artwork, logo style or color scheme clearly changed
    unusable  not a front, a different product or size, or too blurry

Used only as a check on `late_share` in parameters.yaml.
"""
from __future__ import annotations

import datetime as dt
from pathlib import Path

import numpy as np
import polars as pl


def share(table: pl.DataFrame, verdicts: list[str], rng: np.random.Generator, draws: int = 4000) -> tuple[float, np.ndarray]:
    """Share with these verdicts, and redraws of it by brand, since products of one brand tend to change together."""
    brands = table.group_by("brand", maintain_order=True).agg(hits=pl.col("verdict").is_in(verdicts).sum(), size=pl.len())
    picks = rng.integers(0, brands.height, (draws, brands.height))
    hits, size = brands["hits"].to_numpy(), brands["size"].to_numpy()
    return hits.sum() / size.sum(), hits[picks].sum(1) / size[picks].sum(1)


def main() -> None:
    table = pl.read_csv(Path(__file__).with_suffix(".csv"), schema_overrides={"barcode": pl.String}, try_parse_dates=True)
    changed = pl.col("first_label") != pl.col("second_label")
    print(table.group_by(label_changed=changed).agg(pl.len(), unusable=(pl.col("verdict") == "unusable").sum()))
    usable, rng = table.filter(pl.col("verdict") != "unusable"), np.random.default_rng(0)
    for name, part in (("All", usable), ("Old label still seen in 2019 or later", usable.filter(pl.col("first_seen") >= dt.date(2019, 1, 1)))):
        print(f"\n{name}")
        for what, verdicts in (("Redesign", ["redesign"]), ("Any visible change", ["redesign", "minor"])):
            for group, rows in (("label changed", part.filter(changed)), ("label did not", part.filter(~changed))):
                value, redraws = share(rows, verdicts, rng)
                low, high = np.quantile(redraws, [0.05, 0.95])
                print(f"  {what}, {group}: {value:.0%} ({low:.0%} to {high:.0%}) of {rows.height}")


if __name__ == "__main__":
    main()
