"""Check the model against a separate simulation of single products.

Takes from the model only how many products a law reaches, and their yearly ingredient cost. Everything else
is worked out again here, one simulated product at a time: its sales, its maker's size, the cost of a new
recipe and label, and whether its owner drops it. Every uncertain input is held at its center, and recipes
share no work, so the figures differ from the published ones. The two columns should agree within about 2%.

Usage: python scripts/rebuild_check.py [POLICY ...]     (national limits and bans on general settings)
"""
from __future__ import annotations

import copy
import importlib
import sys

import numpy as np

from reformcost import costs, engine, estimate, load_policy, params, products

SIZES = ("small", "lower_medium", "medium", "large")
POPULATION, SAMPLE = 3_000_000, 300_000


def at_center(node: object) -> None:
    """Set every low and high to the central value."""
    if isinstance(node, dict):
        if {"low", "value", "high"} <= set(node):
            node["low"] = node["high"] = node["value"]
        for child in node.values():
            at_center(child)


def centered() -> dict:
    p = copy.deepcopy(params.load())
    at_center(p)
    for step in p["steps"]["work"].values():
        for kind in ("hours", "bought"):
            step[kind] = {role: [v[1]] * 3 for role, v in step[kind].items()}
    for factors in p["steps"]["scale"]["values"].values():
        factors.update({k: [v[1]] * 3 for k, v in factors.items()})
    p["exit"]["ban_sales_error"]["value"] = 0.0
    return p


def check(name: str, p: dict) -> tuple[dict[str, float], dict[str, float]]:
    rng, ex = np.random.default_rng(5), p["exit"]
    policy = load_policy(name).with_(formulas_per_family=1.0)
    for field in ("count_adjustment", "ongoing_cost_share"):
        if bounds := getattr(policy, field):
            policy = policy.with_(**{field: (bounds[1],) * 3})
    months, model = policy.compliance_months, estimate(policy, draws=3)
    followed = np.full(3, p["technical_limit"]["peer_multiple"]["value"]) if policy.limits else None
    groups = list(engine._groups(policy, "incremental", 2025, np.random.default_rng(0), 3, followed, technical_limits=bool(policy.limits)))
    cuts = products.yearly_cost_shares(policy.active_limits) if policy.limits else {}

    # All products on the market. Bigger companies' products tend to sell more.
    stops = np.cumsum([costs.size_shares(split_medium=True)[k] for k in SIZES])
    firm = rng.standard_normal(POPULATION)
    maker = np.searchsorted(stops[:-1], firm.argsort().argsort() / POPULATION, side="right")
    spread, link = ex["sales_spread"]["value"], ex["size_link"]["value"]
    sells = np.exp(link * firm + np.sqrt(spread**2 - link**2) * rng.standard_normal(POPULATION))
    rank = sells.argsort().argsort() / POPULATION
    of_maker = [np.flatnonzero(maker == i) for i in range(4)]
    average = [sells[rows].mean() for rows in of_maker]
    market = products.market_by_maker()

    def group_of(category: str) -> dict:
        return next(g for g in ex["retail_sales"]["groups"] if category in g["categories"])

    def units(category: str) -> float:
        return sum(market[category][k] * a for k, a in zip(SIZES, average))

    def dollars(category: str) -> float:
        """Yearly sales per unit, so that all products in the group add up to its store sales."""
        group = group_of(category)
        return group["sales"] * 1e6 * ex["store_gap"]["value"] * ex["manufacturer_share"]["value"] / sum(map(units, group["categories"]))

    deflator, categories, pay = p["deflator"]["values"], p["categories"]["values"], p["steps"]["pay"]
    usual = sum(c["upcs"] * c["major_cost"] for c in categories.values()) / sum(c["upcs"] for c in categories.values())
    saved = (1 - (1 - p["routine_changes"]["per_year"]["value"]) ** (months / 12)) * p["routine_changes"]["saving"]["value"]

    def recipe(role: str, size: str) -> float:
        total, scale = 0.0, p["steps"]["scale"]["values"][size]
        for step, work in p["steps"]["work"].items():
            hourly = sum(share * pay["values"][job] for job, share in work["staff"].items()) / pay["paid_hours"] * pay["overhead"]
            again = p["steps"]["redo"]["value"] if work["redone"] else 0
            total += (work["hours"][role][1] * hourly + work["bought"][role][1]) * scale.get(step, scale["other"])[1] * (1 + again)
        return total * costs.deadline_multiplier(months, size, p["reformulation"]["short_deadline"]["share"]["value"]) * (1 - saved)

    def label(store_brand: float) -> float:
        years = p["labeling"]["relabel_cycle_years"]
        cycle, draw = rng.uniform(years["low"], years["high"], 10**6), rng.uniform(size=10**6)
        alone = [sum(share * max(1.0 if t <= 9 else np.sqrt(max(0, (end - t) / (end - 9))), (draw * cycle > t / 12).mean())
                     for share, end in ((store_brand, 42), (1 - store_brand, 24))) for t in (months, 12)]
        late = p["labeling"]["late_share"]["value"]
        alone = (1 - late) * alone[0] + late * max(alone)
        unplanned, planned = (p["labeling"][k] for k in ("uncoordinated", "coordinated"))
        return (alone * unplanned["value"] * deflator[2025] / deflator[unplanned["dollar_year"]]
                + (1 - alone) * planned["value"] * deflator[2025] / deflator[planned["dollar_year"]])

    out = dict.fromkeys(("recipes", "labels", "lost profit", "yearly", "dropped"), 0.0)
    lost: dict[str, np.ndarray] = {}
    for _, category, role, _, store_brand, upcs, formulas, *_, can_change, _, makers, _ in groups:
        upcs, formulas = np.median(upcs), np.median(formulas)
        size = rng.choice(4, size=SAMPLE, p=[makers[k] for k in SIZES])
        pick = np.empty(SAMPLE, dtype=int)
        for i in range(4):
            pick[size == i] = rng.choice(of_maker[i], (size == i).sum())
        sales, each = sells[pick] * dollars(category), upcs / SAMPLE
        new_recipe = np.array([recipe(role, k) for k in SIZES])[size] * categories[category]["major_cost"] / usual * formulas / upcs
        new_label = label(store_brand)
        yearly = (policy.ongoing_cost_share or cuts.get((category, role)) or [p["ongoing"]["cost_share"]["value"][role]] * 2)[1]
        o = p["ongoing"]
        not_passed_on = (1 - o["pass_through"]["value"]) * yearly * (1 + o["change_after_10_years"]["value"] / 2) / o["operating_margin"]["value"]
        worth = sales * ex["loss_multiple"]["value"]
        leave = worth * (1 - ex["sales_kept_on_exit"]["value"])
        change = new_recipe + new_label + worth * min(not_passed_on, 0.95) if can_change else np.inf
        alive = rank[pick] >= 1 - (1 - ex["annual_turnover"]["value"]) ** (months / 12)
        changed = alive & (change < leave)
        dropped = alive & ~changed
        out["recipes"] += (new_recipe * changed).sum() * each
        out["labels"] += new_label * changed.sum() * each
        out["yearly"] += (sales * changed).sum() * each * yearly
        out["dropped"] += dropped.sum() * each
        lost[category] = lost.get(category, 0) + np.array([(leave * dropped).sum(), (sales * dropped).sum()]) * each
    for category, (profit, sales) in lost.items():
        first, gone = ex["lost_to_industry"]["value"], min(sales / (units(category) * dollars(category)), 1)
        out["lost profit"] += profit * first / (1 - gone * (1 - first))
    row = model.draws.median()
    ours = {"recipes": row["reformulation"], "labels": row["labeling"], "lost profit": row["lost_products"], "yearly": row["ongoing"],
            "dropped": model.counts["dropped"]}
    for side in (out, ours):
        side["one-time total"] = side["recipes"] + side["labels"] + side["lost profit"]
    return ours, out


if __name__ == "__main__":
    fixed = centered()
    for module in ("params", "costs", "steps", "engine", "products"):
        importlib.import_module(f"reformcost.{module}").load = lambda: fixed
    for name in sys.argv[1:] or ("sodium_targets_2024", "hr10913_preservatives"):
        ours, out = check(name, fixed)
        print(f"\n{name}\n{'':16}{'model':>10}{'rebuilt':>10}")
        for key in ours:
            unit = 1 if key == "dropped" else 1e6
            print(f"{key:16}{ours[key] / unit:>10,.1f}{out[key] / unit:>10,.1f}")
