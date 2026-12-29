"""Turn a policy into a distribution of industry compliance costs, one-time and yearly."""
from __future__ import annotations

from dataclasses import dataclass, field, replace
from importlib import resources
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yaml

from . import costs, products, steps
from .params import load

BASELINES = ("gross", "incremental")
METHODS = ("fda", "expanded")
BY_CUT = "by_cut"
# Where the expanded method departs from RTI's model. Any of them can be left out.
ADJUSTMENTS = {
    "step_costs": "costs built up step by step",
    "shared_work": "shared work across a product family",
    "firm_sizes": "a separate cost for $1M to $10M firms",
    "product_exit": "dropping products not worth fixing",
    "turnover": "products due to be retired anyway",
    "ongoing": "yearly costs in the choice to keep a product",
}


@dataclass(frozen=True)
class Policy:
    """A policy scenario. See policies/*.yaml for documented examples."""

    name: str
    compliance_months: int
    ingredient_role: str
    substances: tuple[str, ...] = ()
    already_banned: tuple[str, ...] = ()
    # Limits on a nutrient, counted from USDA label data. Each is a dict with `nutrient`
    # (sodium_mg, added_sugars_g or saturated_fat_g), `per` (serving, 100g or 100kcal) and
    # either `max`, optionally with `foods` (USDA or model categories), or `max_by_food`.
    # With ingredient_role "by_cut", difficulty depends on how much must come out.
    limits: tuple[dict[str, Any], ...] = ()
    # Direct counts, used when `substances` is empty. Each group is a dict with
    # name, category, optional size, baseline ("incremental" or "voluntary") and
    # `formulas`: named factors, each [low, central, high], multiplied together.
    # Optional `role` replaces ingredient_role for that group.
    # Optional `annual_sales`: factors that multiply to the affected products' yearly
    # sales in the regulated market. Needed for the expanded method's product exit.
    product_groups: tuple[dict[str, Any], ...] = ()
    # For ingredient bans: market evidence that replaces the general assumptions in
    # parameters.yaml. `count_adjustment` is [low, central, high] on products affected.
    # `retail_sales_per_upc` is 2025 dollars by category, with a "default" entry.
    count_adjustment: tuple[float, float, float] | None = None
    retail_sales_per_upc: dict[str, float] | None = None
    # Added yearly cost as a share of the affected products' manufacturer sales,
    # [low, central, high]. A product group can carry its own.
    ongoing_cost_share: tuple[float, float, float] | None = None
    # New equipment, in dollars of the result's year: an average over every recipe changed, for a firm
    # with $10M to $500M in sales. No public figure was found, so it is left out unless you give one.
    equipment_per_recipe: float = 0.0
    label_change: bool = True
    formulas_per_family: float = 1.0
    repeat_cost_share: float | None = None  # fixes the expanded method's value; None draws from parameters.yaml
    description: str = ""
    sources: tuple[str, ...] = ()
    notes: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if sum(map(bool, (self.substances, self.limits, self.product_groups))) != 1:
            raise ValueError("Give exactly one of substances, limits or product_groups")
        if self.ingredient_role not in costs.ROLES and not (self.limits and self.ingredient_role == BY_CUT):
            raise ValueError(f"ingredient_role must be one of {costs.ROLES}, or {BY_CUT!r} with limits")
        for share in (self.ongoing_cost_share, *(g.get("ongoing_cost_share") for g in self.product_groups)):
            if share is not None and not (len(share) == 3 and 0 <= share[0] <= share[1] <= share[2] < 1):
                raise ValueError("ongoing_cost_share must be [low, central, high], from 0 up to 1")
        for group in self.product_groups:
            if group.get("role", self.ingredient_role) not in costs.ROLES:
                raise ValueError(f"role must be one of {costs.ROLES}")
        if not 0 <= self.equipment_per_recipe < float("inf"):
            raise ValueError("equipment_per_recipe cannot be negative")
        if self.compliance_months <= 0:
            raise ValueError("compliance_months must be positive")
        if self.repeat_cost_share is not None and not 0 <= self.repeat_cost_share <= 1:
            raise ValueError("repeat_cost_share must be between 0 and 1")
        if self.retail_sales_per_upc is not None and "default" not in self.retail_sales_per_upc:
            raise ValueError("retail_sales_per_upc needs a 'default' entry")
        if self.formulas_per_family < 1:
            raise ValueError("formulas_per_family must be at least 1")

    def with_(self, **changes: Any) -> "Policy":
        return replace(self, **changes)

    def with_role(self, role: str) -> "Policy":
        """Use one ingredient role for every product, dropping any set group by group."""
        groups = tuple({k: v for k, v in g.items() if k != "role"} for g in self.product_groups)
        return replace(self, ingredient_role=role, product_groups=groups)


@dataclass(frozen=True)
class Result:
    policy: Policy
    baseline: str
    method: str
    dollar_year: int
    # Columns: reformulation, labeling, lost_products, total (their sum, one-time) and
    # ongoing (per year when the rule takes effect, not part of total) and ongoing_year_10
    # (the same cost ten years later).
    draws: pd.DataFrame
    by_group: pd.DataFrame
    by_role: pd.DataFrame
    counts: dict[str, float] = field(default_factory=dict)

    def summary(self) -> pd.DataFrame:
        q = self.draws.quantile([0.05, 0.5, 0.95]).T
        q.columns = ["p5", "median", "p95"]
        q["mean"] = self.draws.mean()
        return q

    def present_value(self, rate: float, years: int = 10) -> pd.Series:
        """One-time and yearly costs over `years` from enactment, in today's money.

        One-time costs are spread evenly over the compliance period. Yearly costs
        start when it ends, then move in a straight line toward their level ten years later.
        """
        t = np.arange(1, max(years, int(np.ceil(self.policy.compliance_months / 12))) + 1)
        discount = (1 + rate) ** -t.astype(float)
        spend_years = max(1, int(np.ceil(self.policy.compliance_months / 12)))
        in_force = np.where(t <= years, np.clip(t - self.policy.compliance_months / 12, 0, 1), 0)
        later = np.clip(t - 1 - self.policy.compliance_months / 12, 0, 10) / 10
        value = (self.draws["total"] * discount[:spend_years].mean()
                 + self.draws["ongoing"] * (in_force * discount * (1 - later)).sum()
                 + self.draws["ongoing_year_10"] * (in_force * discount * later).sum())
        q = value.quantile([0.05, 0.5, 0.95])
        return pd.Series({"p5": q[0.05], "median": q[0.5], "p95": q[0.95], "mean": value.mean()})

    def annualized(self, rate: float, years: int = 10) -> pd.Series:
        """The present value as a level yearly cost."""
        annuity = (1 - (1 + rate) ** -years) / rate if rate else years
        return self.present_value(rate, years) / annuity


def load_policy(name_or_path: str | Path) -> Policy:
    path = Path(name_or_path)
    if path.suffix in {".yaml", ".yml"}:
        text = path.read_text(encoding="utf-8")
    else:
        text = resources.files("reformcost").joinpath(f"policies/{name_or_path}.yaml").read_text(encoding="utf-8")
    raw = yaml.safe_load(text)
    for key in ("substances", "already_banned", "limits", "product_groups", "sources", "notes"):
        raw[key] = tuple(raw.get(key) or ())
    for key in ("count_adjustment", "ongoing_cost_share"):
        if raw.get(key):
            raw[key] = tuple(raw[key])
    return Policy(**raw)


def _triangular(rng: np.random.Generator, bounds: tuple[float, float, float], n: int) -> np.ndarray:
    low, mode, high = bounds
    if low == high:
        return np.full(n, float(mode))
    return rng.triangular(low, mode, high, n)


def _bounds(p: dict[str, float]) -> tuple[float, float, float]:
    return p["low"], p["value"], p["high"]


def _groups(policy: Policy, baseline: str, dollar_year: int, rng: np.random.Generator, n: int):
    """Yield (name, category, role, size, private-label share, UPCs, formulas, mean sales per UPC,
    yearly cost share)."""
    p = load()
    per_upc = _triangular(rng, _bounds(p["formulas_per_upc"]), n)
    if policy.product_groups:
        for group in policy.product_groups:
            if baseline == "incremental" and group.get("baseline") == "voluntary":
                continue
            factors = group["formulas"] | group.get("annual_sales", {})
            drawn = {name: _triangular(rng, tuple(bounds), n) for name, bounds in factors.items()}
            formulas = np.prod([drawn[name] for name in group["formulas"]], axis=0)
            sales = None
            if "annual_sales" in group:
                sales = np.prod([drawn[name] for name in group["annual_sales"]], axis=0) / (formulas / per_upc)
            private = group.get("private_label_share", p["labeling"]["private_label_share"]["value"])
            yield (group["name"], group["category"], group.get("role", policy.ingredient_role), group.get("size"),
                   private, formulas / per_upc, formulas, sales, group.get("ongoing_cost_share"))
        return
    share = _triangular(rng, policy.count_adjustment or _bounds(p["prevalence_uncertainty"]), n)
    if policy.substances:
        table = products.from_ingredients(policy.substances, policy.already_banned)
        if baseline == "incremental":
            table = table[~table["pledged"]]
        table = table.assign(role=policy.ingredient_role)
    else:
        table = products.from_limits(policy.limits)
        if policy.ingredient_role != BY_CUT:
            table = table.assign(role=policy.ingredient_role)
    for (category, role), rows in table.groupby(["category", "role"]):
        upcs = rows["upcs"].sum()
        private = rows.loc[rows["private_label"], "upcs"].sum() / upcs
        retail = None
        if policy.retail_sales_per_upc:
            retail = policy.retail_sales_per_upc.get(category, policy.retail_sales_per_upc["default"])
        sales = np.full(n, costs.sales_per_upc(category, dollar_year, retail))
        yield category, category, role, None, private, upcs * share, upcs * share * per_upc, sales, None


def estimate(policy: Policy, baseline: str = "incremental", dollar_year: int = 2025,
             draws: int = 10_000, seed: int = 0, method: str = "expanded",
             without: tuple[str, ...] = (),
             step_changes: dict[str, dict[str, dict[str, float]]] | None = None) -> Result:
    """Estimate compliance cost: one-time, and per year once the rule is in force.

    method="fda": every affected product is reformulated and every formula costs
    the full amount, as in FDA's published analyses.

    method="expanded": makes the changes listed in ADJUSTMENTS. The cost of one recipe is
    built up from staff hours, pay and bought-in costs for each step (see steps.py).
    Further recipes in a company's product family cost less than the first. Firms
    with $1M to $10M in sales get their own cost. A product worth less to its owner than its
    compliance cost is dropped, with the lost profit counted instead. Products due to be
    retired before the deadline cost nothing. What a product is worth depends on its sales
    in the regulated market, which may be only part of its total sales, and on any yearly
    cost its owner cannot recover. Yearly costs are reported separately. Groups with no
    sales figure have no exit, turnover or yearly cost. Name adjustments in `without` to
    leave them out. Without "step_costs", RTI's cost per recipe is used.

    step_changes replaces central values in the step-by-step cost, by role and step:
    {"minor_functional": {"recipe": {"hours": 400}, "plant": {"bought": 20_000}}}.
    They are for a firm with $10M to $500M in sales. Ranges and other firm sizes scale with them.

    Unit-cost uncertainty is drawn once per simulation and applied to every
    product. The question is whether the unit cost is right on average, so errors
    are shared; drawing them independently would make the range far too narrow.
    """
    if baseline not in BASELINES:
        raise ValueError(f"baseline must be one of {BASELINES}")
    if method not in METHODS:
        raise ValueError(f"method must be one of {METHODS}")
    if unknown := set(without) - set(ADJUSTMENTS):
        raise ValueError(f"Unknown adjustments {sorted(unknown)}; expected {sorted(ADJUSTMENTS)}")
    active = set(ADJUSTMENTS) - set(without) if method == "expanded" else set()
    rng = np.random.default_rng(seed)
    reform = load()["reformulation"]
    rti_error = _triangular(rng, (reform["low_ratio"]["value"], 1.0, reform["high_ratio"]["value"]), draws)
    built = steps.Draws(rng, draws, dollar_year, step_changes)
    label_unit = {}
    label_u = rng.uniform(size=draws)  # both label costs move together
    for kind in ("uncoordinated", "coordinated"):
        label_unit[kind] = costs.triangular_ppf(label_u, costs.label_cost(kind, dollar_year))

    n = policy.formulas_per_family

    def unit_cost(role: str, category: str, size: str) -> np.ndarray:
        """Average cost per recipe in a product family, before any product is dropped."""
        if "step_costs" in active:
            cost = (sum(built.cost(role, size).values()) * costs.category_index(category)
                    * costs.deadline_multiplier(policy.compliance_months, size))
        else:
            cost = costs.reformulation_cost(role, policy.compliance_months, dollar_year, category, size) * rti_error
        if "shared_work" in active and n > 1:
            repeat = policy.repeat_cost_share
            if repeat is None:
                repeat = built.repeat_share(role, size)
            cost = cost * (1 + (n - 1) * repeat) / n
        if method == "expanded":
            cost = cost + policy.equipment_per_recipe * load()["steps"]["scale"]["values"][size]["other"][1]
        return cost

    exit_params = load()["exit"]
    multiple = _triangular(rng, _bounds(exit_params["loss_multiple"]), draws)
    spread = _triangular(rng, _bounds(exit_params["sales_spread"]), draws)

    ongoing_params = load()["ongoing"]
    ongoing_u = rng.uniform(size=draws)  # yearly cost errors are shared too
    unrecovered = 1 - _triangular(rng, _bounds(ongoing_params["pass_through"]), draws)
    drift = _triangular(rng, _bounds(ongoing_params["change_after_10_years"]), draws)
    salt = {}
    if policy.limits and all(limit["nutrient"] == "sodium_mg" for limit in policy.limits):
        salt = products.salt_removed(policy.limits)

    def ongoing_share(role: str, own: tuple[float, float, float] | None) -> np.ndarray:
        if method != "expanded":
            return np.zeros(draws)
        default = tuple(ongoing_params["cost_share"][k][role] for k in ("low", "value", "high"))
        if salt:
            default = products.sodium_cost_share(salt[role], role)
        return costs.triangular_ppf(ongoing_u, own or policy.ongoing_cost_share or default)

    parts = []
    for name, category, role, size, private, upcs, formulas, sales, own_share in _groups(
            policy, baseline, dollar_year, rng, draws):
        # Cost per formula at each firm size, smallest first.
        shares = {size: 1.0} if size else costs.size_shares(split_medium="firm_sizes" in active)
        unit = {k: unit_cost(role, category, k) for k in shares}
        average_unit = sum(shares[k] * unit[k] for k in shares)
        per_upc = formulas / upcs
        label_per_upc = np.zeros(draws)
        if policy.label_change:
            alone = (private * costs.uncoordinated_share(policy.compliance_months, True)
                     + (1 - private) * costs.uncoordinated_share(policy.compliance_months, False))
            label_per_upc = alone * label_unit["uncoordinated"] + (1 - alone) * label_unit["coordinated"]
        group_reform = formulas * average_unit
        group_label = upcs * label_per_upc
        full_cost = group_reform + group_label
        lost, dropped, ongoing = np.zeros(draws), np.zeros(draws), np.zeros(draws)
        worth = multiple
        if sales is not None:
            yearly = ongoing_share(role, own_share)
            if "ongoing" in active:
                over_time = 1 + drift / 2  # average over the ten years a product's value is counted
                profit_hit = unrecovered * yearly * over_time / ongoing_params["operating_margin"]["value"]
                worth = multiple * (1 - np.minimum(profit_hit, 0.95))
            kept_sales = 1.0
            if "product_exit" in active:
                # Decide product by product (UPC), the level at which sales are measured.
                tiers = [(shares[k], unit[k] * per_upc + label_per_upc) for k in shares]
                retired = 0.0
                if "turnover" in active:
                    retired = 1 - (1 - exit_params["annual_turnover"]["value"]) ** (policy.compliance_months / 12)
                spending, lost, dropped = costs.cost_with_exit(tiers, sales * worth, spread, retired)
                kept_sales = 1 - lost / (sales * worth)
                group_label = group_label * (1 - dropped - retired)
                group_reform = spending * upcs - group_label
                lost = lost * upcs
            ongoing = yearly * sales * upcs * kept_sales
        parts.append({"group": name, "role": role, "upcs": upcs, "formulas": formulas,
                      "alone_cost": formulas * average_unit, "reformulation": group_reform, "labeling": group_label,
                      "lost_products": lost, "total": group_reform + group_label + lost, "ongoing": ongoing,
                      "dropped": dropped * upcs, "sales": np.full(draws, np.nan) if sales is None else sales * upcs,
                      "breakeven": full_cost / worth})

    amounts = ("upcs", "formulas", "alone_cost", "reformulation", "labeling", "lost_products", "total", "ongoing",
               "dropped", "sales", "breakeven")

    def combine(key: str, names: list[str]) -> pd.DataFrame:
        """Medians by group, adding up draws where several parts share a name."""
        rows = []
        for name in names:
            t = {a: sum(part[a] for part in parts if part[key] == name) for a in amounts}
            rows.append({key: name, **{a: np.median(t[a]) for a in ("upcs", "formulas", "reformulation", "labeling",
                                                                    "lost_products", "total", "ongoing")},
                         "unit_cost": np.median(t["alone_cost"] / t["formulas"]),
                         "share_dropped": np.median(t["dropped"] / t["upcs"]),
                         "sales_per_product": np.median(t["sales"] / t["upcs"]),
                         "breakeven_sales": np.median(t["breakeven"] / t["upcs"])})
        return pd.DataFrame(rows, columns=[key, "upcs", "formulas", "unit_cost", "reformulation", "labeling",
                                           "lost_products", "total", "ongoing", "share_dropped", "sales_per_product",
                                           "breakeven_sales"])

    by_group = combine("group", list(dict.fromkeys(part["group"] for part in parts)))
    by_group = by_group.sort_values("total", ascending=False, ignore_index=True)
    by_role = combine("role", [r for r in costs.ROLES if any(part["role"] == r for part in parts)])
    frame = pd.DataFrame({k: sum((part[k] for part in parts), np.zeros(draws))
                          for k in ("reformulation", "labeling", "lost_products", "total", "ongoing")})
    frame["ongoing_year_10"] = frame["ongoing"] * (1 + drift)
    counts = {k: float(np.median(sum((part[k] for part in parts), np.zeros(draws))))
              for k in ("upcs", "formulas", "dropped")}
    return Result(policy, baseline, method, dollar_year, frame, by_group, by_role, counts)


def sensitivity(policy: Policy, baseline: str = "incremental", dollar_year: int = 2025,
                method: str = "expanded", step_changes: dict | None = None) -> pd.DataFrame:
    """One-time and yearly cost when one assumption at a time is changed.

    The base case uses `step_changes`, if given. The rows that halve or double hours or
    bought-in costs start from the built-in values instead.
    """
    base = {"baseline": baseline, "method": method, "step_changes": step_changes}
    cases = {"Base case": (policy, base)}
    if not policy.product_groups or any("annual_sales" in g for g in policy.product_groups):
        other = "fda" if method == "expanded" else "expanded"
        cases[f"Method: {other}"] = (policy, base | {"method": other})
    for role in costs.ROLES:
        if role != policy.ingredient_role or any("role" in g for g in policy.product_groups):
            cases[f"Ingredient role: {role.replace('_', ' ')}"] = (policy.with_role(role), base)
    for months in (12, 24, 36, 48):
        if months != policy.compliance_months:
            cases[f"Compliance period: {months} months"] = (policy.with_(compliance_months=months), base)
    if method == "expanded":
        has_sales = not policy.product_groups or any("annual_sales" in g for g in policy.product_groups)
        for key, label in ADJUSTMENTS.items():
            if (key == "shared_work" and policy.formulas_per_family == 1) or (key in ("product_exit", "turnover", "ongoing") and not has_sales):
                continue
            cases[f"Without {label}"] = (policy, base | {"without": (key,)})
    if method == "expanded" and policy.formulas_per_family > 1:
        for share in (0.25,):
            cases[f"Further formulas cost {share:.0%} of the first"] = (policy.with_(repeat_cost_share=share), base)
    if method == "expanded":
        for label, kind, factor in (("Half the staff hours", "hours", 0.5), ("Twice the staff hours", "hours", 2),
                                    ("Twice the bought-in costs", "bought", 2)):
            cases[label] = (policy, base | {"step_changes": steps.scaled(kind, factor)})
        if not policy.equipment_per_recipe:
            cases["With $25,000 of equipment per recipe"] = (policy.with_(equipment_per_recipe=25_000.0), base)
    if not policy.limits:  # no pledge data for nutrients, so both baselines are the same
        other = "gross" if baseline == "incremental" else "incremental"
        cases[f"Baseline: {other}"] = (policy, base | {"baseline": other})
    rows = []
    for label, (case, options) in cases.items():
        summary = estimate(case, dollar_year=dollar_year, **options).summary()
        rows.append({"case": label, **summary.loc["total", ["p5", "median", "p95"]],
                     "ongoing": summary.loc["ongoing", "median"]})
    return pd.DataFrame(rows)
