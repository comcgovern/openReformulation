"""A new major allergen, such as sesame since 2023 or the gluten grains in H.R. 9048.

The other laws in this package ask what is in a product. This one also reaches products that do not contain
the ingredient at all, when they share equipment with some that do. Three costs follow:

- Labels. A product that contains the allergen needs a new label if its "Contains" statement leaves it out.
- Checking. Every recipe has to be looked at, including spices and flavors that may hide the allergen.
- Cross-contact. A product that does not contain the allergen but shares a line with one that does needs
  controls: scheduling, cleaning, partitions, training. Its company can instead add the allergen and declare
  it, as some bakers did with sesame, or drop the product. Each company is taken to pick the cheapest.

What controls cost varies widely between lines, and no source gives the spread. The model sets it so that a sesame
law leads as many companies to add the allergen as USDA's product file shows (see `spread` in parameters.yaml).
"""
from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from . import costs, steps
from .params import inflate, load

RESPONSES = {"label": "Change the label", "control": "Prevent contact with the allergen", "add": "Add the allergen and declare it",
             "leave": "Drop the product", "retired": "Leaves the market anyway"}
# Inputs of the policy's `allergen` block that replace the general ones in parameters.yaml.
INPUTS = ("statement_share", "review_hours", "shares_line", "plant_once", "plant_yearly", "products_per_plant", "control_error", "spread")
COLUMNS = ("reformulation", "labeling", "checking", "controls", "lost_products", "total", "ongoing", "won_by_rivals", "label_shift")
POINTS = 10  # points along the spread of sales, for each size of company


def check(block: dict[str, Any]) -> None:
    """Raise ValueError if a policy's `allergen` block cannot be used."""
    if unknown := set(block) - {"name", "avoided_by", "products", *INPUTS}:
        raise ValueError(f"Unknown allergen inputs {sorted(unknown)}")
    if missing := {"avoided_by", "products"} - set(block):
        raise ValueError(f"An allergen policy needs {sorted(missing)}")
    if unknown := set(block["products"]) - set(costs.products_on_market(meat=False)):
        raise ValueError(f"Unknown categories {sorted(unknown)}")
    for category, shares in block["products"].items():
        if set(shares) != {"relabel", "beside"} or not all(0 <= v <= 1 for v in shares.values()):
            raise ValueError(f"{category} needs `relabel` and `beside`, each a share from 0 to 1")


def _inputs(policy) -> dict[str, Any]:
    return {k: policy.allergen.get(k, load()["allergen"][k]) for k in INPUTS}


def _draw(rng: np.random.Generator, bounds: Any, n: int) -> np.ndarray:
    low, mode, high = (bounds[k] for k in ("low", "value", "high")) if isinstance(bounds, dict) else bounds
    return costs.triangular_ppf(rng.uniform(size=n), (low, mode, high))


def estimate_allergen(policy, dollar_year: int, draws: int, seed: int, method: str, active: set[str],
                      step_changes: dict | None, fixed: dict[str, float], product_counts: str):
    """The same kind of Result as engine.estimate, for a policy with an `allergen` block.

    method="fda" counts only checking and labels, as FDA did for sesame. Results have one more column,
    `controls`: the one-time cost of preventing contact. Its yearly cost is in `ongoing`. Profit lost because
    people who avoid the allergen stop buying a product it was added to is in `label_shift`, since most of
    it goes to rivals. Baselines make no difference, because no data show who would act without the law.
    """
    from .engine import LAST_YEAR, Result

    expanded = method == "expanded"
    p, own = load(), _inputs(policy)
    dollars = p["allergen"]["dollar_year"]

    def rng(stream: int) -> np.random.Generator:
        return np.random.default_rng([seed, 20 + stream])  # one stream for each input, so they do not disturb each other

    def general(section: str, key: str, stream: int) -> np.ndarray:
        drawn = _draw(rng(stream), p[section][key], draws)
        return np.full(draws, float(fixed[key])) if key in fixed else drawn

    months = policy.compliance_months
    count_error = _draw(rng(0), p["prevalence_uncertainty"], draws)
    statement = _draw(rng(1), own["statement_share"], draws)
    review = _draw(rng(2), own["review_hours"], draws) * steps.hourly_cost(p["allergen"]["review_step"], dollar_year)

    # Labels, as in engine.estimate.
    label_u = rng(3).uniform(size=draws)
    apart, together = (costs.triangular_ppf(label_u, costs.label_cost(kind, dollar_year)) for kind in ("uncoordinated", "coordinated"))
    late = np.zeros(draws)
    if "late_labels" in active and months > LAST_YEAR:
        late = _draw(rng(4), policy.late_label_share or p["labeling"]["late_share"], draws)
    store_brand = p["labeling"]["private_label_share"]["value"]
    on_time, rushed = (sum(share * costs.uncoordinated_share(m, brand, "label_cycle" in active)
                           for brand, share in ((True, store_brand), (False, 1 - store_brand))) for m in (months, LAST_YEAR))
    alone = (1 - late) * on_time + late * max(rushed, on_time)
    label = alone * apart + (1 - alone) * together

    # Controls for one product on a typical line: what the plant spends, over the products that need protecting.
    # Bigger plants spend more and have more to protect, so those three share a draw.
    per_plant = _draw(rng(5), own["products_per_plant"], draws)
    error = inflate(1.0, dollars, dollar_year) * _draw(rng(6), own["control_error"], draws)
    once, yearly = (error * _draw(rng(5), own[k], draws) / per_plant for k in ("plant_once", "plant_yearly"))
    rate, years = p["allergen"]["discount_rate"], p["allergen"]["years"]
    typical = once + yearly * (1 - (1 + rate) ** -years) / rate
    shares_line = _draw(rng(7), own["shares_line"], draws)
    avoided_by = _draw(rng(8), policy.allergen["avoided_by"], draws)

    # What a product is worth to its owner.
    multiple, spread = general("exit", "loss_multiple", 9), general("exit", "sales_spread", 10)
    gap, leaves_industry = general("exit", "store_gap", 11), general("exit", "lost_to_industry", 12)
    kept = _draw(rng(13), p["exit"]["sales_kept_on_exit"], draws)
    link = fixed.get("size_link", p["exit"]["size_link"]["value"])
    shares = costs.size_shares(split_medium=expanded)
    relative = costs.relative_sales(shares, link)
    retired = 1 - (1 - p["exit"]["annual_turnover"]["value"]) ** (months / 12) if "turnover" in active else 0.0
    within = np.sqrt(np.maximum(spread**2 - link**2, 0.25))[:, None]  # spread of sales among companies of one size
    x, weight = np.polynomial.legendre.leggauss(POINTS)
    low = float(np.interp(retired, costs._CDF, costs._GRID)) if retired else -5.0
    # Points on a normal scale, up to where the largest sellers still count: their sales are weighted by exp(within * z).
    high = 5.0
    z = (low + high) / 2 + x * (high - low) / 2
    weight = weight * np.exp(-z**2 / 2)
    weight = weight / weight.sum() * (1 - retired)
    size_of_sale = np.exp(within * z)  # draws by points
    size_of_sale = size_of_sale / (size_of_sale * weight).sum(axis=1, keepdims=True)

    # Adding the allergen: a small recipe change, shared by the products a company changes together.
    built = steps.Draws(rng(14), draws, dollar_year, step_changes)
    routine = p["routine_changes"]
    planned = 1 - (1 - _draw(rng(15), routine["per_year"], draws)) ** (months / 12)
    folded_in = 1 - planned * _draw(rng(16), routine["saving"], draws) if "routine" in active else 1.0
    per_upc, family = _draw(rng(17), p["formulas_per_upc"], draws), policy.family_size
    role = policy.ingredient_role
    deadline_share = policy.deadline_cost_share
    if deadline_share is None:
        deadline_share = _draw(rng(18), p["reformulation"]["short_deadline"]["share"], draws)

    def recipe(category: str, size: str) -> np.ndarray:
        cost = sum(built.cost(role, size).values()) * costs.category_index(category) * costs.deadline_multiplier(months, size, deadline_share)
        cost = cost * (1 + (family - 1) * built.repeat_share(role, size)) / family * folded_in
        cost = cost + policy.equipment_per_recipe * p["steps"]["scale"]["values"][size]["other"][1]
        return per_upc * cost

    parts = []
    for category, on_market in costs.products_on_market(meat=False).items():
        rate_of = policy.allergen["products"].get(category, {"relabel": 0.0, "beside": 0.0})
        sales = costs.sales_per_upc(category, dollar_year) * gap
        if product_counts == "store":
            on_market = on_market * costs.store_count_ratio(category)
            sales = sales / costs.store_count_ratio(category)
        labeled = on_market * rate_of["relabel"] * count_error * statement
        exposed = on_market * rate_of["beside"] * count_error * shares_line if expanded else np.zeros(draws)
        s = own["spread"].get(category, own["spread"]["default"])
        by_size = {}
        for size, share in shares.items():
            sold = sales[:, None] * relative[size] * size_of_sale  # yearly sales at each point
            leaving = sold * multiple[:, None] * (1 - kept[:, None])
            row = {k: np.zeros(draws) for k in (*COLUMNS, *(f"n_{r}" for r in RESPONSES), *(f"s_{r}" for r in RESPONSES))}
            # Products that contain the allergen: a new label, or drop the product.
            keeps = label[:, None] < leaving if expanded else np.ones_like(sold, dtype=bool)
            row["n_label"] = labeled * share * (keeps * weight).sum(axis=1)
            row["labeling"] = row["n_label"] * label
            gone, sales_gone = ((~keeps * weight * amount).sum(axis=1) * labeled * share for amount in (1.0, sold))
            lost = (~keeps * weight * leaving).sum(axis=1) * labeled * share
            row["s_label"] = (keeps * weight * sold).sum(axis=1) * labeled * share
            if expanded:
                # Products that share a line with the allergen. Controls cost some companies far more than others.
                change = recipe(category, size)
                adding = (change + label)[:, None] + sold * multiple[:, None] * avoided_by[:, None]
                limit = np.minimum(adding, leaving)
                at = np.log(limit / typical[:, None]) / s
                controlled = costs.normal_cdf(at) * weight
                spent = np.exp(s**2 / 2) * costs.normal_cdf(at - s) * weight  # next to a typical line
                rest, adds = weight - controlled, adding <= leaving
                n = exposed * share
                row["n_control"], row["s_control"] = n * controlled.sum(axis=1), n * (controlled * sold).sum(axis=1)
                row["controls"], row["ongoing"] = n * once * spent.sum(axis=1), n * yearly * spent.sum(axis=1)
                row["n_add"], row["s_add"] = n * (rest * adds).sum(axis=1), n * (rest * adds * sold).sum(axis=1)
                row["reformulation"] = row["n_add"] * change
                row["labeling"] = row["labeling"] + row["n_add"] * label
                row["label_shift"] = row["s_add"] * multiple * avoided_by
                gone, sales_gone = gone + n * (rest * ~adds).sum(axis=1), sales_gone + n * (rest * ~adds * sold).sum(axis=1)
                lost = lost + n * (rest * ~adds * leaving).sum(axis=1)
            row["n_leave"], row["s_leave"] = gone, sales_gone
            row["n_retired"] = (labeled + exposed) * share * retired
            row["checking"] = np.full(draws, on_market * share) * review
            row["lost_products"], row["won_by_rivals"] = lost * leaves_industry, lost * (1 - leaves_industry)
            row["total"] = sum(row[k] for k in ("reformulation", "labeling", "checking", "controls", "lost_products"))
            row["upcs"], row["dropped"] = (labeled + exposed) * share, gone
            row["sales"] = row["upcs"] * sales * relative[size]
            row["on_market"] = np.full(draws, on_market * share)
            by_size[size] = row
        whole = {k: sum(row[k] for row in by_size.values()) for k in by_size[next(iter(by_size))]}
        parts.append({"group": category, "by_size": by_size, "labeled": labeled, "exposed": exposed, **whole})

    def add_up(rows: list[dict], more: tuple[str, ...] = ()) -> pd.DataFrame:
        frame = pd.DataFrame({k: sum(row[k] for row in rows) for k in (*COLUMNS, *more)})
        return frame.assign(ongoing_year_10=frame["ongoing"])  # wages and cleaning are not expected to drift

    def medians(key: str, name: str, rows: list[dict]) -> dict:
        t = {k: sum(row[k] for row in rows) for k in ("upcs", "dropped", "s_leave", "sales", "n_add", *COLUMNS)}
        with np.errstate(divide="ignore", invalid="ignore"):
            return {key: name, "upcs": np.median(t["upcs"]), "formulas": np.median(t["upcs"] * per_upc),
                    "unit_cost": float(np.median(t["reformulation"] / (t["n_add"] * per_upc))) if t["n_add"].any() else np.nan,
                    **{k: np.median(t[k]) for k in COLUMNS if k != "label_shift"},
                    "share_dropped": np.median(t["dropped"] / t["upcs"]), "share_of_sales_dropped": np.median(t["s_leave"] / t["sales"]),
                    "sales_per_product": np.median(t["sales"] / t["upcs"]), "breakeven_sales": np.nan}

    frame = add_up(parts)
    by_group = pd.DataFrame([medians("group", part["group"], [part]) for part in parts])
    by_group = by_group.sort_values("total", ascending=False, ignore_index=True)
    by_role = pd.DataFrame([medians("role", role, parts)])
    size_draws = {size: add_up([part["by_size"][size] for part in parts], ("upcs", "sales", "dropped", "on_market")) for size in shares}
    affected, all_sales = sum(part["upcs"] for part in parts), sum(part["sales"] for part in parts)
    answers = []
    for key, name in RESPONSES.items() if expanded else ():
        count, value = (sum(part[f"{kind}_{key}"] for part in parts) for kind in "ns")
        if key == "retired":
            value = all_sales - sum(part[f"s_{k}"] for part in parts for k in RESPONSES)
        answers.append({"response": name, "upcs": count.mean(), "share_of_products": (count / affected).mean(),
                        "share_of_sales": np.mean(value / all_sales)})
    counts = {"upcs": float(np.median(affected)), "formulas": float(np.median(affected * per_upc)),
              "dropped": float(np.median(sum(part["dropped"] for part in parts))), "cannot": 0.0,
              "labels": float(np.median(sum(part["labeled"] for part in parts))),
              "at_risk": float(np.median(sum(part["exposed"] for part in parts))),
              "added": float(np.median(sum(part["n_add"] for part in parts)))}
    by_response = pd.DataFrame(answers, columns=["response", "upcs", "share_of_products", "share_of_sales"])
    return Result(policy, "gross", method, dollar_year, frame, by_group, by_role, by_response, counts, size_draws,
                  {"sales_ended": sum(part["s_leave"] for part in parts)})


def cases(policy) -> dict[str, Any]:
    """Other values of the inputs that only this kind of law has, for engine.sensitivity."""
    def change(**values: Any):
        return policy.with_(allergen=policy.allergen | values)

    own, names = _inputs(policy), {
        "statement_share": "Labels with a \"Contains\" statement", "review_hours": "Hours to check a product",
        "shares_line": "At-risk products that really share a line", "control_error": "Cost of controls, as a multiple of FDA's"}
    out = {}
    for key, name in names.items():
        for end in ("low", "high"):
            value = own[key][end]
            shown = f"{value:.0%}" if key in ("statement_share", "shares_line") else f"{value:g}"
            out[f"{name}: {shown}"] = change(**{key: {"low": value, "value": value, "high": value}})
    for factor in (0.5, 1.5):
        out[f"Control costs {'less' if factor < 1 else 'more'} uneven between lines"] = change(
            spread={k: v * factor for k, v in own["spread"].items() if isinstance(v, (int, float))})
    return out
