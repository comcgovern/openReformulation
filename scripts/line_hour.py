"""What an hour on one food production line is worth, from Census plant data.

    python scripts/line_hour.py raw/EC2200SIZEEMPEST.dat raw/EC2231BASIC.dat

Both files are public domain, from the 2022 Economic Census:
https://www2.census.gov/programs-surveys/economic-census/data/2022/ (sector00 and sector31).

It covers processed foods: sweets, fruit and vegetables, frozen meals, dairy, seafood, bakery, snacks and sauces.
Slaughterhouses, mills and animal feed are left out. They handle far more material an hour and would raise the figures.
Drinks are left out because Census counts breweries and wineries with them.

For each size of plant it prints, per hour on one line in 2025 dollars:
- `sales`: the value of the food made
- `materials`: ingredients, packaging and energy, which are lost if the food from a trial is thrown away
- `margin`: what is left after materials and the crew's pay, which is lost only if the line would have been
  busy. The crew's pay is left out because the model already counts staff hours.
- `shift`: materials alone, then materials and margin, for eight hours

Two inputs are rough. FDA's experts put the average plant at 3, 7, 13 or 18 lines, depending on its size. Census's
plant survey puts most food groups at 66 to 103 hours a week in 2026, so every plant is taken to run 85.
"""
from __future__ import annotations

import sys

import pandas as pd

from reformcost.params import inflate

HOURS = 85 * 51  # a year
FOODS = ["3113", "3114", "3115", "3117", "3118", "3119"]
PLANTS = {"Under 20": (["210", "215", "220"], 3), "20 to 99": (["225", "230"], 7),
          "100 to 499": (["235", "245"], 13), "500 and over": (["250"], 18)}


def food(path: str, name: str, industries: list[str]) -> pd.DataFrame:
    rows = pd.read_csv(path, sep="|", dtype=str)
    return rows[(rows[name] == "United States") & rows["NAICS2022"].isin(industries)]


def main(sizes: str, basic: str) -> None:
    plants, whole = food(sizes, "GEO_LABEL", FOODS).set_index("EMPSZFE"), food(basic, "GEO_TTL", FOODS)
    crew = whole["PAYANPW"].astype(float).sum() / whole["PAYANN"].astype(float).sum()  # production workers' share of pay
    rows = {}
    for size, (codes, lines) in PLANTS.items():
        count, sales, added, pay = (plants.loc[codes, c].astype(float).sum() for c in ("ESTAB", "RCPTOT", "VALADD", "PAYANN"))
        hour = inflate(1000, 2022, 2025) / count / HOURS / lines
        materials, margin = (sales - added) * hour, (added - pay * crew) * hour
        rows[size] = {"plants": count, "sales a plant, $M": sales / count / 1000, "sales": sales * hour, "materials": materials,
                      "margin": margin, "shift, materials": 8 * materials, "shift, both": 8 * (materials + margin)}
    print(pd.DataFrame(rows).T.round(0).astype(int).to_string())
    every = food(sizes, "GEO_LABEL", ["311"]).set_index("EMPSZFE").loc["001"]
    print("Sales of the average food plant of any kind, all lines together, per hour:",
          round(float(every["RCPTOT"]) * inflate(1000, 2022, 2025) / float(every["ESTAB"]) / HOURS))


if __name__ == "__main__":
    main(*sys.argv[1:3])
