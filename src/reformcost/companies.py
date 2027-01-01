"""How many small companies would a policy cost more than a given share of their sales?

`Result.by_size` gives the cost for a company whose products are all affected. Most companies have some
affected products or none. This module works through real product lists, one company at a time. USDA's file
shows which products belong to one owner, and public loan records show how big about 900 of the small owners
are (see scripts/build_company_sizes.py). Companies are identified by number only.
"""
from __future__ import annotations

from dataclasses import replace
from functools import lru_cache
from importlib import resources

import numpy as np
import pandas as pd

from . import products
from .engine import KEPT_DRAWS, Result, _annuity, _triangular, estimate
from .params import inflate, load

SIZES = {"small": "Under $1M", "lower_medium": "$1M to $10M", "all": "All under $10M"}
LEVELS = (0.01, 0.03, 0.05)  # shares of sales
SUBSTANTIAL = 0.05  # the federal health department's mark for "a substantial number" of the affected small companies


def firm_counts() -> dict[int, float]:
    """Companies with employees that sell packaged food, by yearly sales in thousands of dollars.

    Census's food makers, plus brand owners that hire someone else to make their food.
    """
    p = load()["small_companies"]
    extra = p["brands_without_plant"]
    return {start: n * (1 + extra["small" if start < 1000 else "lower_medium"]) for start, n in p["census_firms"]["values"].items()}


@lru_cache(maxsize=1)
def company_table() -> pd.DataFrame:
    """One row per company: what kind it is and the range its yearly sales fall in."""
    with resources.files("reformcost").joinpath("data/companies.csv").open(encoding="utf-8") as handle:
        table = pd.read_csv(handle)
    bands = firm_counts()
    starts = list(bands)
    table["low"] = table["sales_from"].map({start: max(start, 20) for start in starts}) * 1e3
    table["high"] = table["sales_from"].map(dict(zip(starts, [*starts[1:], 10_000]))) * 1e3
    in_file = table["sales_from"].value_counts()
    # Counts of companies say how common each size is, so that the sample stands for all of them.
    table["weight"] = table["sales_from"].map({start: n / in_file[start] for start, n in bands.items()})
    table["size"] = np.where(table["high"] <= 1e6, "small", "lower_medium")
    return table


def can_estimate(result: Result) -> bool:
    policy = result.policy
    return bool(result.prices.get("offers")) and not policy.product_groups and policy.market_size == 1 and policy.count_scale == 1


def burden(result: Result, draws: int = KEPT_DRAWS, rate: float = 0.03, years: int = 10, seed: int = 0,
           products_per_listed: float | None = None, exempt_below: float = 0.0) -> dict[str, np.ndarray]:
    """Yearly cost to each company as a share of its sales, one row per company and one column per draw.

    One-time costs are spread over `years` at `rate`. The cost includes profit lost to competitors, and comes
    before any price increase. Products that sell less than `exempt_below` a year are let off. Returns `share`,
    `one_time` (the one-time cost as a share of a year's sales), `affected` (whether any product is), `sales`,
    `weight` and `size`.
    """
    if not can_estimate(result):
        raise ValueError("Company counts need the expanded method and a policy that covers the national market")
    draws = min(draws, len(result.draws), KEPT_DRAWS)
    policy, prices, p = result.policy, result.prices, load()["small_companies"]
    rng = np.random.default_rng([seed, 5])
    firms = company_table().set_index("company")
    order = {number: i for i, number in enumerate(firms.index)}

    listed = products.nutrient_table()["company"]
    listed = listed[listed.notna()]
    is_meat = products.nutrient_table().loc[listed.index, "meat"].to_numpy()
    owner = listed.map(order).to_numpy(dtype=int)
    row = pd.Series(np.arange(len(listed)), index=listed.index)

    # Sales of each company, then of each product. A few products bring in most of a company's sales.
    sales = np.exp(rng.uniform(np.log(firms["low"].to_numpy())[:, None], np.log(firms["high"].to_numpy())[:, None], (len(firms), draws)))
    sales = inflate(sales, p["census_firms"]["dollar_year"], result.dollar_year)
    spread = _triangular(rng, tuple(p["sales_spread"][k] for k in ("low", "value", "high")), draws)
    part = np.exp(spread * rng.standard_normal((len(listed), draws)))
    total = np.zeros((len(firms), draws))
    np.add.at(total, owner, part)
    of_each = sales[owner] * part / total[owner]
    more = _triangular(rng, tuple(p["products_per_listed"][k] for k in ("low", "value", "high")), draws)
    if products_per_listed is not None:
        more = np.full(draws, float(products_per_listed))
    of_each = of_each / more  # each listed product stands for this many alike

    over = products.affected_products(policy)
    over = over[over["company"].notna()]
    if result.baseline == "incremental":
        over = over[~over["pledged"].astype(bool)]
    over = over.assign(at=row.loc[over.index], owner=owner[row.loc[over.index]])
    # Where counts are scaled down, USDA's file is thought to list products that have since changed. A company
    # that has moved on is taken to have changed them all.
    counted = of_each >= exempt_below
    kept = np.ones((len(firms), draws), dtype=bool)
    if policy.count_adjustment:
        kept = rng.uniform(size=kept.shape) < _triangular(rng, tuple(policy.count_adjustment), draws)
    same_family = over.groupby(["owner", "category"])["at"].transform("size").to_numpy()

    once, yearly, steady = (np.zeros((len(firms), draws)) for _ in range(3))
    followed = prices["followed"]
    small = (firms["size"] == "small").to_numpy()
    for (category, role), rows in over.groupby(["category", "role"], observed=True):
        family = same_family[over.index.get_indexer(rows.index)]
        if "can_change" in rows:
            able = np.repeat(rows["can_change"].to_numpy(dtype=bool)[:, None], draws, axis=1)
        elif followed is not None:
            able = rows["needed"].to_numpy()[:, None] <= followed[:draws]
        else:
            able = np.ones((len(rows), draws), dtype=bool)
        who, at = rows["owner"].to_numpy(), rows["at"].to_numpy()
        for size, mine in (("small", small[who]), ("lower_medium", ~small[who])):
            for can in (True, False):
                chosen = mine[:, None] & (able == can) & kept[who] & counted[at]
                offer = prices["offers"].get((category, role, can))
                if offer is None or not chosen.any():
                    continue
                i, d = np.nonzero(chosen)
                sold = of_each[at[i], d]
                worth = sold * offer["multiple"][d]
                n, repeat = prices["family"], prices["repeat"][role, size][d]
                own = np.maximum(family[i] * more[d], 1.0)
                # A company with one or two recipes has little work to share. The usual cost assumes a family of n.
                shared = (1 + (own - 1) * repeat) / own / ((1 + (n - 1) * repeat) / n) if n > 1 else 1.0
                names = list(offer["slopes"])
                fixed = np.array([_at(offer["fixed"][size][r], d) + (_at(offer["recipe"][size], d) * (shared - 1)
                                  if r in ("reformulate", "separate") else 0.0) for r in names])
                pick = np.argmin(fixed + np.array([_at(offer["slopes"][r], d) for r in names]) * worth, axis=0)
                each = np.arange(len(i))
                lost, added, flat = (np.array([_at(offer[k].get(r, 0.0), d) for r in names])[pick, each] for k in ("once", "yearly", "steady"))
                stays = rng.uniform(size=len(i)) >= _at(offer["retired"], d)  # the rest were due to go anyway
                for into, amount in ((once, fixed[pick, each] + lost * worth), (yearly, added * sold), (steady, flat * sold)):
                    np.add.at(into, (who[i], d), amount * stays * more[d])
    touched = np.zeros((len(firms), draws))
    np.add.at(touched, over["owner"].to_numpy(), counted[over["at"].to_numpy()])
    affected = (touched > 0) & kept
    if policy.check_every_product:
        checked = np.zeros((len(firms), draws))
        np.add.at(checked, owner, counted & (policy.covers_meat | ~is_meat)[:, None])
        once += prices["check"][:draws] * checked * more
        affected = checked > 0
    # The same timing as Result._discounted.
    value = np.empty_like(once)
    for d in range(draws):
        frame = pd.DataFrame({"total": once[:, d], "ongoing": yearly[:, d] + steady[:, d],
                              "ongoing_year_10": yearly[:, d] * (1 + prices["drift"][d]) + steady[:, d]})
        value[:, d] = result._discounted(frame, rate, years) / _annuity(rate, years)
    return {"share": value / sales, "one_time": once / sales, "affected": affected, "sales": sales, "weight": firms["weight"].to_numpy(),
            "size": firms["size"].to_numpy()}


def _at(values, draw: np.ndarray) -> np.ndarray:
    """The value in each draw, for numbers that may be the same in all of them."""
    values = np.asarray(values, dtype=float)
    return np.full(draw.shape, float(values)) if values.ndim == 0 else values[draw]


def _weighted_median(values: np.ndarray, weight: np.ndarray) -> float:
    order = np.argsort(values)
    total = np.cumsum(weight[order])
    return float(values[order][np.searchsorted(total, total[-1] / 2)]) if total[-1] > 0 else np.nan


def count_over(result: Result, levels: tuple[float, ...] = LEVELS, draws: int = KEPT_DRAWS, seed: int = 0, **options) -> pd.DataFrame:
    """Share and number of small companies whose yearly cost passes each share of sales.

    `share` is out of all small companies, `share_of_affected` out of those with an affected product. The
    companies are a sample, so each draw also reweights them at random (a Bayesian bootstrap).
    `typical_cost` is the yearly cost of the middle affected company, as a share of its sales.
    `chance_substantial` is how often at least 5% of affected companies pass the level.
    """
    got = burden(result, draws=draws, seed=seed, **options)
    draws = got["share"].shape[1]
    rng = np.random.default_rng([seed, 6])
    weight = got["weight"][:, None] * rng.exponential(size=got["share"].shape)
    firms = firm_counts()
    number = {"small": sum(n for start, n in firms.items() if start < 1000), "lower_medium": sum(n for start, n in firms.items() if start >= 1000)}
    number["all"] = sum(number.values())
    # Reweighting must leave each size with its number of companies.
    band = company_table()["sales_from"].to_numpy()
    for start, n in firms.items():
        inside = band == start
        weight[inside] *= n / weight[inside].sum(axis=0)
    rows = []
    for size, label in SIZES.items():
        here = np.ones(len(band), dtype=bool) if size == "all" else got["size"] == size
        w, touched = weight[here], got["affected"][here]
        typical = np.nanmedian([_weighted_median(got["share"][here][:, d], w[:, d] * touched[:, d]) for d in range(draws)])
        any_affected = (w * touched).sum(axis=0) / w.sum(axis=0)
        for level in levels:
            over = (w * (got["share"][here] > level)).sum(axis=0) / w.sum(axis=0)
            low, middle, high = np.quantile(over, [0.05, 0.5, 0.95])
            of_affected = np.divide(over, any_affected, out=np.zeros(draws), where=any_affected > 0)
            rows.append({"size": label, "level": level, "companies": number[size], "typical_cost": typical, "share_affected": np.median(any_affected),
                         "share": middle, "p5": low, "p95": high, "number": middle * number[size],
                         "share_of_affected": np.median(of_affected), "affected_p5": np.quantile(of_affected, 0.05),
                         "affected_p95": np.quantile(of_affected, 0.95),
                         "chance_substantial": np.mean(of_affected >= SUBSTANTIAL)})
    return pd.DataFrame(rows)


def extra_time(result: Result, months: int = 12, **options) -> dict[str, float]:
    """What a later deadline for companies under $10M would save them, once. Other companies keep the original date.

    `options` are those given to `estimate` for `result`. Both runs use the same random draws.
    """
    if not result.size_draws or result.policy.product_groups:
        raise ValueError("Needs the expanded method and a policy without its own product groups")
    later = estimate(replace(result.policy, compliance_months=result.policy.compliance_months + months), result.baseline, result.dollar_year, **options)
    small = ("small", "lower_medium")
    before = sum(result.size_draws[s]["total"] for s in small)
    saved = before - sum(later.size_draws[s]["total"] for s in small)
    low, middle, high = saved.quantile([0.05, 0.5, 0.95])
    return {"before": before.median(), "saved": middle, "p5": low, "p95": high}
