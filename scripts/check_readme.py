"""Recompute the results table in the README and list any figure that no longer matches.

Usage: python scripts/check_readme.py     (about a minute)
"""
from __future__ import annotations

import re
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from reformcost import estimate, load_policy

README = Path(__file__).parents[1] / "README.md"
# In the order of the table. "+averages" turns on FDA's lower targets for each food's average.
ROWS = ("hr5027_food_dyes", "hr10913_preservatives", "nitrite_ban_added", "nitrite_ban_any_source", "sodium_targets_2024",
        "sodium_targets_2024+averages", "school_added_sugars_2024", "school_meals_2026", "ca_ab1264_schools", "wv_hb2354",
        "upf_label", "hr9048_gluten_grains", "hr9048_wheat_labels", "sesame_faster_act", "fda_nutrition_box_2025")


def amounts(row: str) -> list[list[float] | None]:
    """Median, 5th and 95th percentile in dollars, for the table's four columns."""
    name, _, averages = row.partition("+")
    policy = load_policy(name).with_(meet_averages=True) if averages else load_policy(name)
    base, fda = estimate(policy).summary(), estimate(policy, method="fda").summary()
    store = None if policy.has_own_counts else estimate(policy, product_counts="store").summary()
    return [None if table is None else [float(table.loc[item, c]) for c in ("median", "p5", "p95")]
            for table, item in ((base, "total"), (store, "total"), (base, "ongoing"), (fda, "total"))]


def matches(written: str, value: float) -> bool:
    """Whether a figure such as $1.2B or $447M is `value`, rounded the same way."""
    number, unit = written[1:-1].replace(",", ""), {"B": 1e9, "M": 1e6}[written[-1]]
    step = unit * 10.0 ** -len(number.partition(".")[2])
    return abs(float(number) * unit - value) <= 0.5001 * (step if float(number) else 0.1 * unit)


if __name__ == "__main__":
    text = README.read_text(encoding="utf-8")
    start = text.index("| H.R. 5027, proposed ban on nine")
    lines = text[start:text.index("\n\n", start)].splitlines()
    assert len(lines) == len(ROWS), "the README table and ROWS differ in length"
    wrong = 0
    with ProcessPoolExecutor() as pool:
        for row, line, found in zip(ROWS, lines, pool.map(amounts, ROWS)):
            for cell, values in zip(line.split("|")[2:6], found):
                shown = re.findall(r"\$[\d.,]+[BM]", cell)
                if values and shown and not all(map(matches, shown, values)):
                    wrong += 1
                    print(f"{row}: says {cell.strip()}, now {' '.join(f'{v / 1e6:,.1f}' for v in values)} (millions)")
    print(f"{wrong} cells out of date" if wrong else "README table is up to date")
