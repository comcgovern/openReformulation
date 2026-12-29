"""Turn a policy into a distribution of one-time industry compliance costs."""
from __future__ import annotations

from dataclasses import dataclass, field, replace
from importlib import resources
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yaml

from . import costs, products
from .params import load

BASELINES = ("gross", "incremental")
METHODS = ("fda", "expanded")
# Where the expanded method departs from RTI's model. Any of them can be left out.
ADJUSTMENTS = {
    "shared_work": "shared work across a product family",
    "recordkeeping": "reduced recordkeeping hours",
    "firm_sizes": "a separate cost for $1M to $10M firms",
    "product_exit": "dropping products not worth fixing",
    "turnover": "products due to be retired anyway",
}


@dataclass(frozen=True)
class Policy:
    """A policy scenario. See policies/*.yaml for documented examples."""

    name: str
    compliance_months: int
    ingredient_role: str
    substances: tuple[str, ...] = ()
    already_banned: tuple[str, ...] = ()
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
    label_change: bool = True
    formulas_per_family: float = 1.0
    repeat_cost_share: float | None = None  # fixes the expanded method's value; None draws from parameters.yaml
    description: str = ""
    sources: tuple[str, ...] = ()
    notes: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if bool(self.substances) == bool(self.product_groups):
            raise ValueError("Give either substances or product_groups, not both or neither")
        if self.ingredient_role not in costs.ROLES:
            raise ValueError(f"ingredient_role must be one of {costs.ROLES}")
        for group in self.product_groups:
            if group.get("role", self.ingredient_role) not in costs.ROLES:
                raise ValueError(f"role must be one of {costs.ROLES}")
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
    draws: pd.DataFrame  # columns: reformulation, labeling, lost_products, total
    by_group: pd.DataFrame
    counts: dict[str, float] = field(default_factory=dict)

    def summary(self) -> pd.DataFrame:
        q = self.draws.quantile([0.05, 0.5, 0.95]).T
        q.columns = ["p5", "median", "p95"]
        q["mean"] = self.draws.mean()
        return q

    def annualized(self, rate: float, years: int = 10) -> pd.Series:
        """Level annual cost equivalent to spending evenly over the compliance period."""
        spend_years = max(1, int(np.ceil(self.policy.compliance_months / 12)))
        present_value = sum((1 + rate) ** -t for t in range(1, spend_years + 1)) / spend_years
        annuity = (1 - (1 + rate) ** -years) / rate if rate else years
        return self.summary().loc["total"] * present_value / annuity


def load_policy(name_or_path: str | Path) -> Policy:
    path = Path(name_or_path)
    if path.suffix in {".yaml", ".yml"}:
        text = path.read_text(encoding="utf-8")
    else:
        text = resources.files("reformcost").joinpath(f"policies/{name_or_path}.yaml").read_text(encoding="utf-8")
    raw = yaml.safe_load(text)
    for key in ("substances", "already_banned", "product_groups", "sources", "notes"):
        raw[key] = tuple(raw.get(key) or ())
    if raw.get("count_adjustment"):
        raw["count_adjustment"] = tuple(raw["count_adjustment"])
    return Policy(**raw)


def _triangular(rng: np.random.Generator, bounds: tuple[float, float, float], n: int) -> np.ndarray:
    low, mode, high = bounds
    if low == high:
        return np.full(n, float(mode))
    return rng.triangular(low, mode, high, n)


def _bounds(p: dict[str, float]) -> tuple[float, float, float]:
    return p["low"], p["value"], p["high"]


def _groups(policy: Policy, baseline: str, dollar_year: int, rng: np.random.Generator, n: int):
    """Yield (name, category, role, size, private-label share, UPCs, formulas, mean sales per UPC)."""
    p = load()
    per_upc = _triangular(rng, _bounds(p["formulas_per_upc"]), n)
    if policy.substances:
        share = _triangular(rng, policy.count_adjustment or _bounds(p["prevalence_uncertainty"]), n)
        table = products.from_ingredients(policy.substances, policy.already_banned)
        if baseline == "incremental":
            table = table[~table["pledged"]]
        for category, rows in table.groupby("category"):
            upcs = rows["upcs"].sum()
            private = rows.loc[rows["private_label"], "upcs"].sum() / upcs
            retail = None
            if policy.retail_sales_per_upc:
                retail = policy.retail_sales_per_upc.get(category, policy.retail_sales_per_upc["default"])
            sales = np.full(n, costs.sales_per_upc(category, dollar_year, retail))
            yield category, category, policy.ingredient_role, None, private, upcs * share, upcs * share * per_upc, sales
    else:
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
                   private, formulas / per_upc, formulas, sales)


def estimate(policy: Policy, baseline: str = "incremental", dollar_year: int = 2025,
             draws: int = 10_000, seed: int = 0, method: str = "expanded",
             without: tuple[str, ...] = ()) -> Result:
    """Estimate one-time compliance cost.

    method="fda": every affected product is reformulated and every formula costs
    the full amount, as in FDA's published analyses.

    method="expanded": makes the five ADJUSTMENTS. Further formulas in a company's
    product family cost less than the first. Recordkeeping hours are cut. Firms with
    $1M to $10M in sales get their own cost. A product worth less to its owner than
    its compliance cost is dropped, with the lost profit counted instead. Products
    due to be retired before the deadline cost nothing. What a
    product is worth depends on its sales in the regulated market, which may be only
    part of its total sales. Groups with no sales figure have no exit
    or turnover. Name
    adjustments in `without` to leave them out.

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
    unit_error = _triangular(rng, (reform["low_ratio"]["value"], 1.0, reform["high_ratio"]["value"]), draws)
    label_unit = {}
    label_u = rng.uniform(size=draws)  # both label costs move together
    for kind in ("uncoordinated", "coordinated"):
        label_unit[kind] = _triangular_ppf(label_u, costs.label_cost(kind, dollar_year))

    n = policy.formulas_per_family
    repeat_u, kept_u = rng.uniform(size=draws), rng.uniform(size=draws)
    records = reform["recordkeeping"]
    kept = _triangular_ppf(kept_u, _bounds(records["kept"])) if "recordkeeping" in active else np.ones(draws)

    def family_factor(role: str) -> np.ndarray:
        """Average cost per formula in a family, relative to a formula done alone."""
        if "shared_work" not in active:
            return np.ones(draws)
        p = reform["repeat_cost_share"]
        repeat = _triangular_ppf(repeat_u, (p["low"], p["value"][role], p["high"]))
        if policy.repeat_cost_share is not None:
            repeat = np.full(draws, policy.repeat_cost_share)
        return (1 + (n - 1) * repeat) / n

    exit_params = load()["exit"]
    multiple = _triangular(rng, _bounds(exit_params["loss_multiple"]), draws)
    spread = _triangular(rng, _bounds(exit_params["sales_spread"]), draws)

    lost_total, dropped_total = np.zeros(draws), np.zeros(draws)
    reform_total, label_total, rows = np.zeros(draws), np.zeros(draws), []
    upcs_total, formulas_total = np.zeros(draws), np.zeros(draws)
    for name, category, role, size, private, upcs, formulas, sales in _groups(policy, baseline, dollar_year, rng, draws):
        # Cost per formula at each firm size, smallest first. Small firms spend almost
        # nothing on recordkeeping in RTI's model, so there is nothing to cut.
        shares = {size: 1.0} if size else costs.size_shares(split_medium="firm_sizes" in active)
        family = family_factor(role)
        unit = {k: costs.reformulation_cost(role, policy.compliance_months, dollar_year, category, k)
                * family * (1.0 if k == "small" else 1 - records["share"][role] * (1 - kept)) for k in shares}
        average_unit = sum(shares[k] * unit[k] for k in shares)
        per_upc = formulas / upcs
        label_per_upc = np.zeros(draws)
        if policy.label_change:
            alone = (private * costs.uncoordinated_share(policy.compliance_months, True)
                     + (1 - private) * costs.uncoordinated_share(policy.compliance_months, False))
            label_per_upc = alone * label_unit["uncoordinated"] + (1 - alone) * label_unit["coordinated"]
        group_reform = formulas * average_unit * unit_error
        group_label = upcs * label_per_upc
        full_cost = (group_reform + group_label) / upcs
        lost, dropped = np.zeros(draws), np.zeros(draws)
        if "product_exit" in active and sales is not None:
            # Decide product by product (UPC), the level at which sales are measured.
            tiers = [(shares[k], unit[k] * unit_error * per_upc + label_per_upc) for k in shares]
            retired = 0.0
            if "turnover" in active:
                retired = 1 - (1 - exit_params["annual_turnover"]["value"]) ** (policy.compliance_months / 12)
            spending, lost, dropped = costs.cost_with_exit(tiers, sales * multiple, spread, retired)
            group_label = group_label * (1 - dropped - retired)
            group_reform = spending * upcs - group_label
            lost = lost * upcs
        lost_total += lost
        dropped_total += dropped * upcs
        reform_total += group_reform
        label_total += group_label
        upcs_total += upcs
        formulas_total += formulas
        rows.append({"group": name, "upcs": np.median(upcs), "formulas": np.median(formulas),
                     "unit_cost": np.median(average_unit), "reformulation": np.median(group_reform),
                     "labeling": np.median(group_label), "lost_products": np.median(lost),
                     "total": np.median(group_reform + group_label + lost), "share_dropped": np.median(dropped),
                     "sales_per_product": np.nan if sales is None else np.median(sales),
                     "breakeven_sales": np.median(full_cost / multiple)})

    frame = pd.DataFrame({"reformulation": reform_total, "labeling": label_total, "lost_products": lost_total,
                          "total": reform_total + label_total + lost_total})
    by_group = pd.DataFrame(rows, columns=["group", "upcs", "formulas", "unit_cost", "reformulation", "labeling",
                                           "lost_products", "total", "share_dropped", "sales_per_product",
                                           "breakeven_sales"]).sort_values("total", ascending=False, ignore_index=True)
    counts = {"upcs": float(np.median(upcs_total)), "formulas": float(np.median(formulas_total)),
              "dropped": float(np.median(dropped_total))}
    return Result(policy, baseline, method, dollar_year, frame, by_group, counts)


def _triangular_ppf(u: np.ndarray, bounds: tuple[float, float, float]) -> np.ndarray:
    low, mode, high = bounds
    split = (mode - low) / (high - low)
    left = low + np.sqrt(u * (high - low) * (mode - low))
    right = high - np.sqrt((1 - u) * (high - low) * (high - mode))
    return np.where(u < split, left, right)


def sensitivity(policy: Policy, baseline: str = "incremental", dollar_year: int = 2025,
                method: str = "expanded") -> pd.DataFrame:
    """Total cost when one assumption at a time is changed."""
    base = {"baseline": baseline, "method": method}
    cases = {"Base case": (policy, base)}
    if policy.substances or any("annual_sales" in g for g in policy.product_groups):
        other = "fda" if method == "expanded" else "expanded"
        cases[f"Method: {other}"] = (policy, base | {"method": other})
    for role in costs.ROLES:
        if role != policy.ingredient_role or any("role" in g for g in policy.product_groups):
            cases[f"Ingredient role: {role.replace('_', ' ')}"] = (policy.with_role(role), base)
    for months in (12, 24, 36, 48):
        if months != policy.compliance_months:
            cases[f"Compliance period: {months} months"] = (policy.with_(compliance_months=months), base)
    if method == "expanded":
        has_sales = bool(policy.substances) or any("annual_sales" in g for g in policy.product_groups)
        for key, label in ADJUSTMENTS.items():
            if (key == "shared_work" and policy.formulas_per_family == 1) or (key in ("product_exit", "turnover") and not has_sales):
                continue
            cases[f"Without {label}"] = (policy, base | {"without": (key,)})
    if method == "expanded" and policy.formulas_per_family > 1:
        for share in (0.25,):
            cases[f"Further formulas cost {share:.0%} of the first"] = (policy.with_(repeat_cost_share=share), base)
    other = "gross" if baseline == "incremental" else "incremental"
    cases[f"Baseline: {other}"] = (policy, base | {"baseline": other})
    rows = []
    for label, (case, options) in cases.items():
        total = estimate(case, dollar_year=dollar_year, **options).summary().loc["total"]
        rows.append({"case": label, "p5": total["p5"], "median": total["median"], "p95": total["p95"]})
    return pd.DataFrame(rows)
