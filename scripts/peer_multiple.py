"""Fit the multiple used for products that cannot meet a limit. Run: python scripts/peer_multiple.py

peer_multiple.csv has one row per food and law. `met_before` is the share of products that met the limit
at the start. `followed` is the share of the others that met it later. Both are worked out from tables or
quartiles in the published studies listed in docs/sources.md. South Africa's are the least exact: the share
before is read off quartiles, and foods reported only as above 70% are entered as 70%. Its cereals and cured
meats are left out because 75% or more already complied, and raw sausages because only three were sampled later.

The model says followed = min(1, multiple * met_before). Rows for saturated fat are left out, since companies
often kept a label for sugar or calories anyway. So are foods where 75% or more already complied, because
they cannot show a multiple much above 1.
"""
from pathlib import Path

import numpy as np
import pandas as pd

GRID = np.arange(0.1, 15, 0.01)


def fit(rows, level=None):
    """Best multiple by least squares, or the one that leaves a share `level` of the results below it."""
    miss = rows["followed"].to_numpy() - np.minimum(1, GRID[:, None] * rows["met_before"].to_numpy())
    loss = miss**2 if level is None else np.where(miss > 0, level * miss, (level - 1) * miss)
    return GRID[loss.sum(axis=1).argmin()]


def main():
    rows = pd.read_csv(Path(__file__).with_suffix(".csv"))
    rows = rows[(rows["nutrient"] != "saturated fat") & (rows["met_before"] < 0.75)].reset_index(drop=True)
    for name, part in (("Chile", rows[rows["law"] == "Chile"]), ("Without Mexico", rows[rows["law"] != "Mexico"]), ("All", rows),
                       ("Without South Africa", rows[rows["law"] != "South Africa"])):
        print(f"{name}: {len(part)} results. Least squares {fit(part):.2f}, middle {fit(part, 0.5):.2f}, "
              f"top quarter {fit(part, 0.75):.2f}")
    miss, flat = [], []
    for i in rows.index:  # predict each result from the others
        rest, row = rows.drop(i), rows.loc[i]
        miss.append(row["followed"] - min(1, fit(rest) * row["met_before"]))
        flat.append(row["followed"] - rest["followed"].mean())
    print(f"Typical miss on a result left out: {np.sqrt(np.mean(np.square(miss))):.2f}. "
          f"Using the same share for every food: {np.sqrt(np.mean(np.square(flat))):.2f}")
    rng = np.random.default_rng(0)
    for name, part in (("Without Mexico", rows[rows["law"] != "Mexico"]), ("All", rows)):
        again = [fit(part.iloc[rng.integers(0, len(part), len(part))], 0.75) for _ in range(1000)]
        print(f"{name}, top quarter, 90% range if the foods are redrawn: {np.quantile(again, 0.05):.1f} to {np.quantile(again, 0.95):.1f}")
    ratio = (rows["followed"] / rows["met_before"]).replace(np.inf, np.nan)
    print(rows.assign(multiple=ratio).nlargest(6, "multiple").round(2).to_string(index=False))


if __name__ == "__main__":
    main()
