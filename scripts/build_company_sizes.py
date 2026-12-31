"""Estimate the yearly sales of small companies in USDA's product file from public loan records.

    pip install -e .[data]
    python scripts/build_company_sizes.py raw/branded_food.csv raw/us_6digitnaics_rcptsize_2022.xlsx raw/company_sizes.csv

The Paycheck Protection Program lent companies 2.5 times their average monthly payroll. The Small Business
Administration publishes every loan. A brand owner is matched to a borrower by name. Census figures on payroll
and sales then turn its payroll into sales. The output has company names, so it is not kept in the repository.
Give it to build_fdc_extract.py, which keeps only a number for each company and a range of sales.

Loans: https://data.sba.gov/dataset/ppp-foia   Census: https://www.census.gov/data/tables/2022/econ/susb/2022-susb-annual.html
Both are federal works, public domain in the US.
"""
from __future__ import annotations

import argparse
import csv
import io
import urllib.request
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path

import numpy as np
import pandas as pd

from reformcost.ingredients import company_name
from reformcost.params import inflate

BASE = "https://data.sba.gov/sites/default/files/distribution/SBA-OCA-2022-07-001/public_{}_240930.csv"
FILES = ["150k_plus", *(f"up_to_150k_{i}" for i in range(1, 13))]
PAYROLL_YEARS = 2.5 / 12  # a first loan was 2.5 months of payroll
# Food and soft drink makers, without animal food and retail bakeries.
MAKERS, NOT_MAKERS = ("311", "312111", "312112"), ("3111", "311811")
# Industries taken out of the Census figures for makers: meat packing, mills, and raw sugar and oil.
NOT_PACKAGED = {"3111", "311811", "311611", "311615", "311211", "311212", "311213", "311221", "311224", "311225", "311313", "311314"}


def kind(naics: str) -> str:
    if naics.startswith("4244"):
        return "wholesaler"
    return "maker" if naics.startswith(MAKERS) and not naics.startswith(NOT_MAKERS) else ""


def loans(name: str, owners: set[str]) -> list[tuple[str, str, float]]:
    """First loans to food companies whose name is that of a brand owner."""
    with urllib.request.urlopen(BASE.format(name)) as raw:
        rows = csv.DictReader(io.TextIOWrapper(raw, encoding="latin-1", newline=""))
        found = []
        for row in rows:
            sector = kind(row["NAICSCode"] or "")
            if sector and row["ProcessingMethod"] == "PPP" and (borrower := company_name(row["BorrowerName"])) in owners:
                found.append((borrower, sector, float(row["InitialApprovalAmount"])))
    return found


def census(path: Path) -> dict[str, pd.DataFrame]:
    """Firms, payroll and sales by size of firm, for food makers and for food wholesalers."""
    table = pd.read_excel(path, header=2)
    table.columns = ["naics", "industry", "size", "firms", "places", "staff", "_", "payroll", "_2", "sales", "_3"]
    table = table[~table["size"].astype(str).str.startswith("01")]
    out = {}
    for sector, plus, minus in (("maker", set(MAKERS), NOT_PACKAGED), ("wholesaler", {"4244"}, set())):
        sign = table["naics"].astype(str).map(lambda n: 1 if n in plus else -1 if n in minus else 0)
        out[sector] = table[["firms", "payroll", "sales"]].astype(float).mul(sign, axis=0)[sign != 0].groupby(table["size"]).sum()
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("branded_food", type=Path)
    parser.add_argument("census", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()

    owners = pd.read_csv(args.branded_food, usecols=["brand_owner"], dtype=str)["brand_owner"].dropna().unique()
    names = {n for n in map(company_name, owners) if len(n) >= 6}  # short names match the wrong company too easily
    with ProcessPoolExecutor(4) as pool:
        found = [loan for part in pool.map(partial(loans, owners=names), FILES) for loan in part]
    table = pd.DataFrame(found, columns=["name", "sector", "loan"])
    table = table[~table["name"].duplicated(keep=False)]  # two borrowers with one name cannot be told apart
    sizes = census(args.census)
    print(sizes["maker"].assign(sales_per_firm=lambda t: t["sales"] / t["firms"]).round(0))
    for sector, firms in sizes.items():
        payroll = firms["payroll"] / firms["firms"] * 1e3
        sales = firms["sales"] / firms["firms"] * 1e3
        here = table["sector"] == sector
        paid = inflate(table.loc[here, "loan"] / PAYROLL_YEARS, 2019, 2022)
        table.loc[here, "sales"] = np.exp(np.interp(np.log(paid.clip(lower=1)), np.log(payroll), np.log(sales)))
    table.to_csv(args.out, index=False)
    print(table.groupby("sector")["sales"].describe(percentiles=[.1, .25, .5, .75, .9]).round(0).to_string())


if __name__ == "__main__":
    main()
