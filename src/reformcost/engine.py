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
from .params import inflate, load

BASELINES = ("gross", "incremental")
METHODS = ("fda", "expanded")
BY_CUT = "by_cut"
# Where the expanded method departs from RTI's model. Any of them can be left out.
ADJUSTMENTS = {
    "step_costs": "costs built up step by step",
    "shared_work": "shared work across a product family",
    "firm_sizes": "a separate cost for $1M to $10M firms",
    "product_exit": "dropping products not worth fixing",
    "rivals": "competitors winning a dropped product's sales",
    "technical_limits": "products that cannot meet a nutrient limit",
    "turnover": "products due to be retired anyway",
    "routine": "recipe changes already planned",
    "label_cycle": "the two- to five-year redesign cycle for labels",
    "late_labels": "companies that leave labels to the last year",
    "ongoing": "yearly costs in the choice to keep a product",
    "responses": "responses other than reformulating or dropping",
}
# Uncertain inputs that `fixed` can hold at one value, and where they are in parameters.yaml.
FIXABLE = {
    "loss_multiple": ("exit", "loss_multiple"), "sales_spread": ("exit", "sales_spread"),
    "lost_to_industry": ("exit", "lost_to_industry"), "pass_through": ("ongoing", "pass_through"),
    "peer_multiple": ("technical_limit", "peer_multiple"),
}
PRODUCT_COUNTS = ("fda", "store")
LAST_YEAR = 12  # months before the deadline that count as late for label work
# What a company can do with a product. Keys of Result.by_response.
RESPONSES = {
    "reformulate": "Reformulated everywhere",
    "separate": "Separate version for the regulated market",
    "label": "Recipe kept, with the required statement",
    "leave": "Taken off the regulated market",
    "retired": "Due to be retired anyway",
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
    # `exempt` lists foods the limit leaves out.
    # `max_by_food` can come with `mean_by_food`, targets for the average of each food. They
    # count only if `meet_averages` is true.
    # With ingredient_role "by_cut", difficulty depends on how much must come out.
    limits: tuple[dict[str, Any], ...] = ()
    meet_averages: bool = False
    # A policy can have both substances and limits. A product that breaks both rules is then
    # counted once. `ban_role` is the kind of change the banned substances need.
    ban_role: str = "minor_functional"
    # Direct counts, used when `substances` is empty. Each group is a dict with
    # name, category, optional size, baseline ("incremental" or "voluntary") and
    # `formulas`: named factors, each [low, central, high], multiplied together.
    # Optional `role` replaces ingredient_role for that group.
    # Optional `sales_kept_on_exit`, [low, central, high]: see exit in parameters.yaml.
    # Optional `annual_sales`: factors that multiply to the affected products' yearly
    # sales in the regulated market. Needed for the expanded method's product exit.
    product_groups: tuple[dict[str, Any], ...] = ()
    # For ingredient bans: market evidence that replaces the general assumptions in
    # parameters.yaml. `count_adjustment` is [low, central, high] on products affected.
    # `file_mix` spreads products across categories as in USDA's file, not by FDA's counts.
    # `retail_sales_per_upc` is 2025 dollars by category, with a "default" entry.
    count_adjustment: tuple[float, float, float] | None = None
    file_mix: bool = False
    retail_sales_per_upc: dict[str, float] | None = None
    # Added yearly cost as a share of the affected products' manufacturer sales,
    # [low, central, high]. A product group can carry its own.
    ongoing_cost_share: tuple[float, float, float] | None = None
    # New equipment, in dollars of the result's year: an average over every recipe changed, for a firm
    # with $10M to $500M in sales. No public figure was found, so it is left out unless you give one.
    equipment_per_recipe: float = 0.0
    # Share of these products' US sales that the law covers. Below 1 for a state law. A company can
    # then change the product everywhere, make a separate version, or leave that market.
    market_share: float = 1.0
    # If the law lets a company keep the recipe and put a statement or warning on the package:
    # the share of the regulated market's sales it loses by doing so, [low, central, high].
    label_sales_loss: tuple[float, float, float] | None = None
    # A label on the front of the package. `definition` says which products must carry it: a reading
    # of the federal draft definition of ultra-processed food (see upf.py) or "every_product".
    # A company can keep the recipe and carry the label, change the recipe to avoid it, or drop the
    # product. With `definition`, `label_sales_loss` is how much less a labeled product sells than
    # an unlabeled one of the same kind. Without it, the label is assumed not to move sales.
    definition: str | None = None
    # Count the cost of finding out which products need the label, for every product on the market.
    check_every_product: bool = False
    # Another country's market. `products_on_market` is how many packaged products it has, spread over
    # categories as in the US. `market_size` is its food spending as a share of US spending. Used with `definition`.
    products_on_market: float | None = None
    market_size: float = 1.0
    # (low, central, high) share of products whose labels are left to the last year before the deadline, when few can
    # be folded into a planned redesign. None means the share in parameters.yaml.
    late_label_share: tuple[float, float, float] | None = None
    # Share of recipe work rushed into the last year, at the 12-month deadline cost. Zero by default: recipes do
    # change late, but nothing shows that the work started late or cost more. Expanded method only.
    rushed_recipe_share: float = 0.0
    label_change: bool = True
    formulas_per_family: float = 1.0
    repeat_cost_share: float | None = None  # fixes the expanded method's value; None draws from parameters.yaml
    description: str = ""
    sources: tuple[str, ...] = ()
    notes: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if bool(self.product_groups) + bool(self.substances or self.limits) + bool(self.definition) != 1:
            raise ValueError("Give one of product_groups, definition, or substances, limits or both")
        if self.definition and self.definition not in products.DEFINITIONS:
            raise ValueError(f"definition must be one of {products.DEFINITIONS}")
        if self.definition and self.market_share < 1:
            raise ValueError("A front-of-package label can only be modeled for the whole country")
        if self.check_every_product and not self.definition:
            raise ValueError("check_every_product needs a definition")
        if self.late_label_share is not None and not (
                0 <= self.late_label_share[0] <= self.late_label_share[1] <= self.late_label_share[2] <= 1):
            raise ValueError("late_label_share must be low <= central <= high, between 0 and 1")
        if not 0 <= self.rushed_recipe_share <= 1:
            raise ValueError("rushed_recipe_share must be between 0 and 1")
        if (self.products_on_market is not None or self.market_size != 1) and not self.definition:
            raise ValueError("products_on_market and market_size need a definition")
        if not (self.products_on_market is None or self.products_on_market > 0) or self.market_size <= 0:
            raise ValueError("products_on_market and market_size must be positive")
        if self.ban_role not in costs.ROLES:
            raise ValueError(f"ban_role must be one of {costs.ROLES}")
        if self.ingredient_role not in costs.ROLES and not (
                (self.limits or self.definition) and self.ingredient_role == BY_CUT):
            raise ValueError(f"ingredient_role must be one of {costs.ROLES}, or {BY_CUT!r} with limits or a definition")
        shares = [("ongoing_cost_share", self.ongoing_cost_share), ("label_sales_loss", self.label_sales_loss)]
        shares += [(key, g.get(key)) for g in self.product_groups for key in ("ongoing_cost_share", "sales_kept_on_exit")]
        for key, share in shares:
            if share is not None and not (len(share) == 3 and 0 <= share[0] <= share[1] <= share[2] < 1):
                raise ValueError(f"{key} must be [low, central, high], from 0 up to 1")
        if not 0 < self.market_share <= 1:
            raise ValueError("market_share must be above 0 and at most 1")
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

    @property
    def count_scale(self) -> float:
        """Products on this market for each product on the US market."""
        if self.products_on_market is None:
            return 1.0
        return self.products_on_market / sum(v["upcs"] for v in load()["categories"]["values"].values())

    @property
    def has_own_counts(self) -> bool:
        """Whether the policy sets its own count of products or their sales, so that no other count applies."""
        return bool(self.product_groups or self.count_adjustment or self.products_on_market or self.retail_sales_per_upc)

    @property
    def active_limits(self) -> tuple[dict[str, Any], ...]:
        if self.meet_averages:
            return self.limits
        return tuple({k: v for k, v in limit.items() if k != "mean_by_food"} for limit in self.limits)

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
    # Columns: reformulation, labeling, checking, lost_products, total (their sum, one-time),
    # ongoing (per year when the rule takes effect, not part of total), ongoing_year_10 (the same
    # cost ten years later), and two amounts that are not part of total, because rivals gain them:
    # won_by_rivals (profit on dropped products that competitors win) and label_shift (profit that
    # labeled products lose over their lives, most of which goes to rivals).
    draws: pd.DataFrame
    by_group: pd.DataFrame
    by_role: pd.DataFrame
    # Average products, and shares of products and of sales, by what the company does. Empty without sales figures.
    by_response: pd.DataFrame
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
    for key in ("count_adjustment", "ongoing_cost_share", "label_sales_loss"):
        if raw.get(key):
            raw[key] = tuple(raw[key])
    return Policy(**raw)


def _median(x: np.ndarray) -> float:
    """Median of the draws that have a value."""
    return float(np.median(x[~np.isnan(x)])) if not np.isnan(x).all() else float("nan")


def _triangular(rng: np.random.Generator, bounds: tuple[float, float, float], n: int) -> np.ndarray:
    low, mode, high = bounds
    if low == high:
        return np.full(n, float(mode))
    return rng.triangular(low, mode, high, n)


def _bounds(p: dict[str, float]) -> tuple[float, float, float]:
    return p["low"], p["value"], p["high"]


def _groups(policy: Policy, baseline: str, dollar_year: int, rng: np.random.Generator, n: int,
            followed: np.ndarray | None = None, product_counts: str = "fda"):
    """Yield (name, category, role, size, private-label share, UPCs, formulas, mean sales per UPC,
    yearly cost share, sales kept on exit, whether a recipe change could work, share of rival products labeled).

    `followed` is the multiple of today's compliance that is possible (see products.multiple_needed).
    With it, products over a nutrient limit are split into those that can meet it and those that cannot.
    """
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
                   private, formulas / per_upc, formulas, sales, group.get("ongoing_cost_share"),
                   group.get("sales_kept_on_exit"), True, 0.0)
        return
    share = _triangular(rng, policy.count_adjustment or _bounds(p["prevalence_uncertainty"]), n)
    if policy.definition:
        table = products.from_definition(policy.definition)
        table = table.assign(upcs=table["upcs"] * policy.count_scale)
        if policy.ingredient_role != BY_CUT:
            table = table.assign(role=policy.ingredient_role)
    elif policy.limits:
        table = products.from_limits(policy.active_limits, policy.substances, policy.already_banned, policy.ban_role)
        if policy.ingredient_role != BY_CUT:
            table = table.assign(role=policy.ingredient_role)
    else:
        table = products.from_ingredients(policy.substances, policy.already_banned, file_mix=policy.file_mix)
        table = table.assign(role=policy.ingredient_role)
    if baseline == "incremental":  # there are no pledge data for nutrients
        table = table[~table["pledged"]]
    in_category = table.groupby("category")["share_of_category"].sum()
    if not policy.definition:
        table = table.assign(can_change=True, labeled=table["category"].map(in_category).astype(float))
    for (category, role, can_change), rows in table.groupby(["category", "role", "can_change"]):
        upcs = rows["upcs"].sum()
        private = rows.loc[rows["private_label"], "upcs"].sum() / upcs
        retail = None
        if policy.retail_sales_per_upc:
            retail = policy.retail_sales_per_upc.get(category, policy.retail_sales_per_upc["default"])
        sales = np.full(n, costs.sales_per_upc(category, dollar_year, retail) * policy.market_size / policy.count_scale)
        # No more products can be affected than there are.
        upcs = upcs * (np.minimum(share, 1 / in_category[category]) if policy.definition else share)
        labeled = np.average(rows["labeled"], weights=rows["upcs"])
        parts = [(can_change, upcs)]
        if followed is not None:
            needed = np.sort(np.concatenate(rows["needed"].to_list()))
            able = np.searchsorted(needed, followed, side="right") / len(needed)
            # A tiny floor instead of zero, so that averages per product stay defined.
            parts = [(can, np.maximum(upcs * share_of, 1e-9)) for can, share_of in ((True, able), (False, 1 - able)) if share_of.any()]
        for can, count in parts:
            # A higher count of products spreads the same total sales over more of them.
            more = costs.store_count_ratio(category) if product_counts == "store" else 1.0
            yield category, category, role, None, private, count * more, count * more * per_upc, sales / more, None, None, can, labeled


def estimate(policy: Policy, baseline: str = "incremental", dollar_year: int = 2025,
             draws: int = 10_000, seed: int = 0, method: str = "expanded",
             without: tuple[str, ...] = (),
             step_changes: dict[str, dict[str, dict[str, float]]] | None = None,
             fixed: dict[str, float] | None = None, product_counts: str = "fda") -> Result:
    """Estimate compliance cost: one-time, and per year once the rule is in force.

    method="fda": every affected product is reformulated and every formula costs
    the full amount, as in FDA's published analyses. For a front-of-package label, every
    affected product is relabeled and no recipe changes, as in FDA's analysis of its own.

    method="expanded": makes the changes listed in ADJUSTMENTS. The cost of one recipe is
    built up from hours, pay and bought-in costs for each step (see steps.py).
    Some labels have no redesign planned before the deadline, and some are left to the last year.
    Further recipes in a company's product family cost less than the first. Firms
    with $1M to $10M in sales get their own cost. A product worth less to its owner than its
    compliance cost is dropped, with the lost profit counted instead. Its other products may win
    back some of those sales. The profit that competitors win is not a cost to the industry, so it is
    reported as won_by_rivals and left out of the total. Under a state law, a company can make a separate version or leave
    the state. If the law allows it, a company can keep the recipe and label it. Products due to be
    retired before the deadline cost nothing, and some recipe changes can be combined with
    ones already planned. What a product is worth depends on its sales
    in the regulated market, which may be only part of its total sales, and on any yearly
    cost its owner cannot recover. Yearly costs are reported separately. Groups with no
    sales figure have no exit, turnover or yearly cost. Name adjustments in `without` to
    leave them out. Without "step_costs", RTI's cost per recipe is used.

    step_changes replaces central values in the step-by-step cost, by role and step:
    {"minor_functional": {"recipe": {"hours": 400}, "plant": {"bought": 20_000}}}.
    They are for a firm with $10M to $500M in sales. Ranges and other firm sizes scale with them.

    fixed holds an uncertain input at one value, to test how much it matters: {"loss_multiple": 0.25}.
    See FIXABLE for the names.

    product_counts="fda" uses FDA's count of products on the market. "store" uses a count from 2025
    store data, about twice as high, with the same total sales and the same share of products
    affected. Policies with their own counts accept only "fda" (see has_own_counts).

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
    fixed_at = fixed or {}
    if unknown := set(fixed_at) - set(FIXABLE):
        raise ValueError(f"Cannot fix {sorted(unknown)}; expected {sorted(FIXABLE)}")
    if any(not value > 0 for value in fixed_at.values()):
        raise ValueError("Values in fixed must be positive")
    if product_counts not in PRODUCT_COUNTS:
        raise ValueError(f"product_counts must be one of {PRODUCT_COUNTS}")
    if product_counts == "store" and policy.has_own_counts:
        raise ValueError("This policy already has its own count of products")
    active = set(ADJUSTMENTS) - set(without) if method == "expanded" else set()
    rng = np.random.default_rng(seed)
    reform = load()["reformulation"]

    def uncertain(name: str, own_rng: np.random.Generator) -> np.ndarray:
        """Draws of an input that `fixed` can override. It is drawn either way, so other figures keep their draws."""
        section, key = FIXABLE[name]
        drawn = _triangular(own_rng, _bounds(load()[section][key]), draws)
        return np.full(draws, float(fixed_at[name])) if name in fixed_at else drawn

    rti_error = _triangular(rng, (reform["low_ratio"]["value"], 1.0, reform["high_ratio"]["value"]), draws)
    built = steps.Draws(rng, draws, dollar_year, step_changes)
    label_unit = {}
    label_u = rng.uniform(size=draws)  # both label costs move together
    for kind in ("uncoordinated", "coordinated"):
        label_unit[kind] = costs.triangular_ppf(label_u, costs.label_cost(kind, dollar_year))
        label_unit[f"front_{kind}"] = costs.triangular_ppf(label_u, costs.label_cost(kind, dollar_year, front=True))

    late = np.zeros(draws)  # share of labels left to the last year
    if "late_labels" in active and policy.compliance_months > LAST_YEAR:
        late = _triangular(np.random.default_rng([seed, 2]), policy.late_label_share or _bounds(load()["labeling"]["late_share"]), draws)

    n = policy.formulas_per_family
    routine = load()["routine_changes"]
    planned = 1 - (1 - _triangular(rng, _bounds(routine["per_year"]), draws)) ** (policy.compliance_months / 12)
    folded_in = 1 - planned * _triangular(rng, _bounds(routine["saving"]), draws)

    def unit_cost(role: str, category: str, size: str) -> np.ndarray:
        """Average cost per recipe in a product family, before any product is dropped."""
        if "step_costs" in active:
            cost = (sum(built.cost(role, size).values()) * costs.category_index(category)
                    * costs.deadline_multiplier(policy.compliance_months, size))
        else:
            cost = costs.reformulation_cost(role, policy.compliance_months, dollar_year, category, size) * rti_error
        if method == "expanded" and policy.compliance_months > LAST_YEAR:
            on_time, rushed = (costs.deadline_multiplier(months, size) for months in (policy.compliance_months, LAST_YEAR))
            cost = cost * (1 + policy.rushed_recipe_share * (rushed / on_time - 1))
        if "shared_work" in active and n > 1:
            repeat = policy.repeat_cost_share
            if repeat is None:
                repeat = built.repeat_share(role, size)
            cost = cost * (1 + (n - 1) * repeat) / n
        if "routine" in active:
            cost = cost * folded_in
        if method == "expanded":
            cost = cost + policy.equipment_per_recipe * load()["steps"]["scale"]["values"][size]["other"][1]
        return cost

    exit_params = load()["exit"]
    multiple = uncertain("loss_multiple", rng)
    spread = uncertain("sales_spread", rng)

    ongoing_params = load()["ongoing"]
    ongoing_u = rng.uniform(size=draws)  # yearly cost errors are shared too
    unrecovered = 1 - uncertain("pass_through", rng)
    drift = _triangular(rng, _bounds(ongoing_params["change_after_10_years"]), draws)
    salt = {}
    if policy.limits and not policy.substances and all(limit["nutrient"] == "sodium_mg" for limit in policy.limits):
        salt = products.salt_removed(policy.active_limits)

    def ongoing_share(category: str, role: str, own: tuple[float, float, float] | None) -> np.ndarray:
        if method != "expanded":
            return np.zeros(draws)
        default = tuple(ongoing_params["cost_share"][k][role] for k in ("low", "value", "high"))
        if salt:
            default = products.sodium_cost_share(salt.get((category, role), 0.0), role, category)
        return costs.triangular_ppf(ongoing_u, own or policy.ongoing_cost_share or default)

    kept_u, label_loss_u = rng.uniform(size=draws), rng.uniform(size=draws)
    handling = _triangular(rng, _bounds(exit_params["separate_version"]), draws)
    over_time = 1 + drift / 2  # average over the ten years a product's value is counted
    margin = ongoing_params["operating_margin"]["value"]
    market = policy.market_share if method == "expanded" else 1.0

    def yearly_hit(share: np.ndarray) -> np.ndarray:
        """Yearly cost that prices do not recover, as a share of what a product is worth."""
        return np.minimum(unrecovered * share / margin, 0.95) if "ongoing" in active else np.zeros(draws)

    # A draw of its own, so that adding it leaves every other figure as it was.
    followed = None
    if policy.limits and "technical_limits" in active:
        followed = uncertain("peer_multiple", np.random.default_rng([seed, 3]))

    leaves_industry = np.ones(draws)  # share of a dropped product's lost sales that no competitor wins
    if "rivals" in active:
        leaves_industry = uncertain("lost_to_industry", np.random.default_rng([seed, 4]))

    parts = []
    for name, category, role, size, private, upcs, formulas, sales, own_share, own_kept, can_change, labeled in _groups(
            policy, baseline, dollar_year, rng, draws, followed, product_counts):
        # Cost per formula at each firm size, smallest first.
        shares = {size: 1.0} if size else costs.size_shares(split_medium="firm_sizes" in active)
        unit = {k: unit_cost(role, category, k) for k in shares}
        average_unit = sum(shares[k] * unit[k] for k in shares)
        per_upc = formulas / upcs
        on_time, rushed = (sum(share * costs.uncoordinated_share(months, store_brand, "label_cycle" in active)
                               for store_brand, share in ((True, private), (False, 1 - private)))
                           for months in (policy.compliance_months, LAST_YEAR))
        alone = (1 - late) * on_time + late * max(rushed, on_time)
        new_label = alone * label_unit["uncoordinated"] + (1 - alone) * label_unit["coordinated"]
        label_per_upc = new_label if policy.label_change else np.zeros(draws)
        required_label = new_label  # for a product that keeps its recipe
        if policy.definition:
            required_label = alone * label_unit["front_uncoordinated"] + (1 - alone) * label_unit["front_coordinated"]
        group_reform, group_label = formulas * average_unit, upcs * label_per_upc
        full_cost, breakeven = group_reform + group_label, np.full(draws, np.nan)
        saveable = np.broadcast_to(upcs, draws)
        lost, ongoing, extra_handling, shift = (np.zeros(draws) for _ in range(4))
        taken = {"reformulate": np.ones(draws)}  # share of products by response
        sold = {"reformulate": np.ones(draws)}  # share of sales by response
        if policy.definition and (sales is None or "product_exit" not in active):  # no choice: all are labeled
            group_reform, group_label = np.zeros(draws), upcs * required_label
            full_cost = group_label
            taken, sold = ({"reformulate": np.zeros(draws), "label": np.ones(draws)} for _ in range(2))
        if sales is not None:
            yearly = ongoing_share(category, role, own_share)
            ingredient_hit = yearly_hit(yearly * over_time)
            if "product_exit" in active:
                more = "responses" in active
                kept = costs.triangular_ppf(kept_u, own_kept or _bounds(exit_params["sales_kept_on_exit"])) if more else 0.0
                # Each response costs a fixed amount plus a share of what the product is worth nationally.
                # Where a recipe change cannot work, it is priced so that no one picks it.
                slopes = {"reformulate": ingredient_hit if can_change else np.ones(draws)}
                if more and market < 1:
                    slopes["separate"] = (market * np.minimum(ingredient_hit + yearly_hit(handling), 0.95) if can_change
                                          else np.ones(draws))
                state_label_only = np.zeros(draws, dtype=bool)
                if (more and policy.label_sales_loss is not None) or policy.definition:
                    relative = costs.triangular_ppf(label_loss_u, policy.label_sales_loss or (0.0, 0.0, 0.0))
                    sales_loss = relative * (1 - kept)
                    slopes["label"] = sales_loss
                    if market < 1:  # label every package, or make a labeled version for this market only
                        only_here = market * np.minimum(sales_loss + yearly_hit(handling), 0.95)
                        state_label_only = only_here < sales_loss
                        slopes["label"] = np.minimum(only_here, sales_loss)
                slopes["leave"] = np.full(draws, market * (1 - kept))
                fixed = {k: {r: {"leave": np.zeros(draws), "label": required_label}.get(r, unit[k] * per_upc + label_per_upc)
                             for r in slopes} for k in shares}
                retired = 0.0
                if "turnover" in active:
                    retired = 1 - (1 - exit_params["annual_turnover"]["value"]) ** (policy.compliance_months / 12)
                worth = sales * multiple
                picks = dict(zip(slopes, costs.choose(
                    [(shares[k], [(fixed[k][r], slopes[r]) for r in slopes]) for k in shares], worth, spread, retired, exit_params["size_link"]["value"])))
                taken = {r: pick[0] for r, pick in picks.items()}
                sold = {r: pick[2] / worth for r, pick in picks.items()}
                taken["retired"], sold["retired"] = 1 - sum(taken.values()), 1 - sum(sold.values())
                recipe_changed = taken["reformulate"] + taken.get("separate", 0)
                spending = sum(pick[1] for pick in picks.values()) * upcs
                group_label = upcs * (label_per_upc * recipe_changed + required_label * taken.get("label", 0))
                group_reform = spending - group_label
                lost = picks["leave"][2] * slopes["leave"] * upcs
                if "label" in picks:
                    # A company weighs a labeled product against an unlabeled one. Once most rivals carry the
                    # label too, a labeled product loses little compared with today: total sales of the food
                    # hold up, and shoppers have few unlabeled ones to move to.
                    staying = sold["label"] + sold["reformulate"] + sold.get("separate", 0)
                    still = labeled * sold["label"] / np.maximum(staying, 1e-9)
                    share_lost = relative * (1 - still) / (1 - relative * still) * (1 - kept)
                    shift = picks["label"][2] * np.where(state_label_only, market, 1.0) * share_lost * upcs
                with np.errstate(divide="ignore", invalid="ignore"):
                    gaps = {r: slopes["leave"] - s for r, s in slopes.items() if r != "leave"}
                    average_fixed = {r: required_label if r == "label" else full_cost / upcs for r in gaps}
                    breakeven = np.min([np.where(g > 0, average_fixed[r] / (g * multiple), np.inf)
                                        for r, g in gaps.items()], axis=0) * upcs
                    if not can_change and "label" not in gaps:  # no amount of sales would save it
                        breakeven = saveable = np.zeros(draws)
                extra_handling = handling * market * sales * upcs * (
                    sold.get("separate", 0) + np.where(state_label_only, sold.get("label", 0), 0))
            ongoing = (yearly * sales * upcs * (sold["reformulate"] + market * sold.get("separate", 0))
                       + extra_handling)
            if method != "expanded":
                ongoing = np.zeros(draws)
        parts.append({"group": name, "role": role, "upcs": upcs, "formulas": formulas,
                      "alone_cost": formulas * average_unit, "reformulation": group_reform, "labeling": group_label,
                      "checking": np.zeros(draws), "lost_products": lost * leaves_industry,
                      "won_by_rivals": lost * (1 - leaves_industry), "label_shift": shift,
                      "total": group_reform + group_label + lost * leaves_industry, "ongoing": ongoing,
                      "handling": extra_handling, "dropped": taken.get("leave", np.zeros(draws)) * upcs,
                      "sales": np.full(draws, np.nan) if sales is None else sales * upcs,
                      "breakeven": breakeven, "saveable": saveable, "cannot": np.zeros(draws) if can_change else upcs, "taken": taken, "sold": sold})

    if policy.check_every_product:
        # A draw of its own, so that adding it leaves every other figure as it was.
        check = _triangular(np.random.default_rng([seed, 1]), tuple(inflate(load()["front_label"]["checking"][k],
                            load()["front_label"]["checking"]["dollar_year"], dollar_year) for k in ("low", "value", "high")), draws)
        for part in parts:  # products that need no label are checked too, and counted with their category
            covered = sum(other["upcs"] for other in parts if other["group"] == part["group"])
            on_market = load()["categories"]["values"][part["group"]]["upcs"] * policy.count_scale
            if product_counts == "store":
                on_market *= costs.store_count_ratio(part["group"])
            part["checking"] = check * on_market * part["upcs"] / covered
            part["total"] = part["total"] + part["checking"]
    for part in parts:
        part["dropped_sales"] = part["sales"] * part["sold"].get("leave", 0)
    amounts = ("upcs", "formulas", "alone_cost", "reformulation", "labeling", "checking", "lost_products", "won_by_rivals", "total", "ongoing",
               "dropped", "dropped_sales", "sales", "breakeven", "saveable")

    def combine(key: str, names: list[str]) -> pd.DataFrame:
        """Medians by group, adding up draws where several parts share a name."""
        rows = []
        for name in names:
            t = {a: sum(part[a] for part in parts if part[key] == name) for a in amounts}
            rows.append({key: name, **{a: np.median(t[a]) for a in ("upcs", "formulas", "reformulation", "labeling",
                                                                    "checking", "lost_products", "won_by_rivals", "total", "ongoing")},
                         "unit_cost": np.median(t["alone_cost"] / t["formulas"]),
                         "share_dropped": np.median(t["dropped"] / t["upcs"]),
                         "share_of_sales_dropped": np.median(t["dropped_sales"] / t["sales"]),
                         "sales_per_product": np.median(t["sales"] / t["upcs"]),
                         "breakeven_sales": _median(t["breakeven"] / np.where(t["saveable"] > 0, t["saveable"], np.nan))})
        return pd.DataFrame(rows, columns=[key, "upcs", "formulas", "unit_cost", "reformulation", "labeling",
                                           "checking", "lost_products", "won_by_rivals", "total", "ongoing", "share_dropped",
                                           "share_of_sales_dropped", "sales_per_product",
                                           "breakeven_sales"])

    by_group = combine("group", list(dict.fromkeys(part["group"] for part in parts)))
    by_group = by_group.sort_values("total", ascending=False, ignore_index=True)
    by_role = combine("role", [r for r in costs.ROLES if any(part["role"] == r for part in parts)])
    frame = pd.DataFrame({k: sum((part[k] for part in parts), np.zeros(draws))
                          for k in ("reformulation", "labeling", "checking", "lost_products", "total", "ongoing", "won_by_rivals", "label_shift")})
    # Ingredient costs drift. The cost of handling a separate version does not.
    steady = sum((part["handling"] for part in parts), np.zeros(draws))
    frame["ongoing_year_10"] = (frame["ongoing"] - steady) * (1 + drift) + steady
    rows = []
    priced = [part for part in parts if not np.isnan(part["sales"]).any()]
    all_upcs = sum((part["upcs"] for part in priced), np.zeros(draws))
    all_sales = sum((part["sales"] for part in priced), np.zeros(draws))
    for key, label in RESPONSES.items():
        if any(key in part["taken"] for part in priced):
            count = sum(part["upcs"] * part["taken"].get(key, 0) for part in priced)
            value = sum(part["sales"] * part["sold"].get(key, 0) for part in priced)
            # Averages, so that the shares add up. In many cases one response takes nearly everything.
            rows.append({"response": label, "upcs": np.mean(count), "share_of_products": np.mean(count / all_upcs),
                         "share_of_sales": np.mean(value / all_sales)})
    by_response = pd.DataFrame(rows, columns=["response", "upcs", "share_of_products", "share_of_sales"])
    counts = {k: float(np.median(sum((part[k] for part in parts), np.zeros(draws))))
              for k in ("upcs", "formulas", "dropped")}
    counts["cannot"] = float(np.mean(sum((part["cannot"] for part in parts), np.zeros(draws))))
    return Result(policy, baseline, method, dollar_year, frame, by_group, by_role, by_response, counts)


READING_NAMES = {
    "as_written": "Definition as drafted: sugar and spices count",
    "spices_exempt": "Natural flavors, herbs and spices exempt",
    "additives": "Only industrial additives count",
    "every_product": "Every product",
    "high_in_canada": "High in saturated fat, sugars or sodium under Canada's rule",
}


def _label_cases(policy: Policy, options: dict) -> dict[str, tuple[Policy, dict]]:
    """Other readings of the definition and other effects of the label on sales."""
    cases = {}
    if policy.definition in products.READINGS:
        cases |= {f"Reading: {READING_NAMES[r]}": (policy.with_(definition=r), options)
                  for r in products.READINGS if r != policy.definition}
    if policy.label_sales_loss:
        cases |= {f"Labeled products sell {loss:.0%} less": (policy.with_(label_sales_loss=(loss,) * 3), options)
                  for loss in (0.0, 0.05, 0.1, 0.26)}
    if policy.compliance_months > LAST_YEAR and options["method"] == "expanded":
        cases["Every company leaves labels to the last year"] = (policy.with_(late_label_share=(1.0, 1.0, 1.0)), options)
        most = load()["reformulation"]["short_deadline"]["most_rushed"]["value"]
        cases[f"{most:.0%} of recipe work is rushed into the last year"] = (policy.with_(rushed_recipe_share=most), options)
    return cases


def sensitivity(policy: Policy, baseline: str = "incremental", dollar_year: int = 2025,
                method: str = "expanded", step_changes: dict | None = None) -> pd.DataFrame:
    """One-time and yearly cost when one assumption at a time is changed.

    The base case uses `step_changes`, if given. The rows that halve or double hours or
    bought-in costs start from the built-in values instead.
    """
    base = {"baseline": baseline, "method": method, "step_changes": step_changes}
    cases = {"Base case": (policy, base)}
    if policy.definition:
        cases |= _label_cases(policy, base)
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
            if (key == "shared_work" and policy.formulas_per_family == 1) or (key in ("product_exit", "rivals", "turnover", "ongoing", "responses") and not has_sales) or (
                    key == "technical_limits" and not policy.limits) or (
                    key in ("product_exit", "responses") and policy.definition):  # these would leave no choice but the label
                continue
            cases[f"Without {label}"] = (policy, base | {"without": (key,)})
    if method == "expanded" and policy.formulas_per_family > 1:
        for share in (0.25,):
            cases[f"Further formulas cost {share:.0%} of the first"] = (policy.with_(repeat_cost_share=share), base)
    if method == "expanded":
        for label, kind, factor in (("Half the staff hours", "hours", 0.5), ("Twice the staff hours", "hours", 2),
                                    ("Twice the bought-in costs", "bought", 2)):
            cases[label] = (policy, base | {"step_changes": steps.scaled(kind, factor)})
        if has_sales:
            for label, name in (("What a product is worth to its owner", "loss_multiple"), ("How uneven sales are", "sales_spread"),
                                ("Share of dropped sales no competitor wins", "lost_to_industry"),
                                ("Share of yearly costs recovered in prices", "pass_through"),
                                ("Multiple of today's compliance within reach", "peer_multiple")):
                if name == "peer_multiple" and not policy.limits:
                    continue
                p = load()[FIXABLE[name][0]][FIXABLE[name][1]]
                for end, value in (("low", p["low"]), ("high", p["high"])):
                    cases[f"{label}: {end} end ({value:g})"] = (policy, base | {"fixed": {name: value}})
        if policy.market_share < 1:
            cases["If the law covered the whole country"] = (policy.with_(market_share=1.0), base)
        if not policy.equipment_per_recipe:
            cases["With $25,000 of equipment per recipe"] = (policy.with_(equipment_per_recipe=25_000.0), base)
    if not policy.has_own_counts:
        cases["Count of products from store data"] = (policy, base | {"product_counts": "store"})
    if policy.substances or policy.product_groups:  # there are no pledge data for nutrients
        other = "gross" if baseline == "incremental" else "incremental"
        cases[f"Baseline: {other}"] = (policy, base | {"baseline": other})
    rows = []
    for label, (case, options) in cases.items():
        summary = estimate(case, dollar_year=dollar_year, **options).summary()
        rows.append({"case": label, **summary.loc["total", ["p5", "median", "p95"]],
                     "ongoing": summary.loc["ongoing", "median"]})
    return pd.DataFrame(rows)


def scale_limits(policy: Policy, factor: float) -> Policy:
    """The same policy with every nutrient limit multiplied by `factor`. Below 1 is stricter."""
    def scaled(limit: dict) -> dict:
        out = dict(limit)
        if "max" in out:
            out["max"] = out["max"] * factor
        for key in ("max_by_food", "mean_by_food"):
            if key in out:
                out[key] = {food: None if v is None else v * factor for food, v in out[key].items()}
        return out

    if factor < 0:
        raise ValueError("factor cannot be negative")
    return policy.with_(limits=tuple(scaled(limit) for limit in policy.limits))


def overlap(first: Policy, second: Policy, baseline: str = "incremental", dollar_year: int = 2025,
            method: str = "expanded") -> pd.DataFrame:
    """Cost of two national laws alone, and of both when each product is changed once for both.

    The two must be ingredient bans or nutrient limits. All three rows use the sooner of the
    two deadlines and the general assumptions on product counts, sales and yearly cost, so
    they differ from each law's own estimate. Yearly cost is left out: one figure cannot
    stand for two kinds of change.
    """
    if any(p.product_groups or p.definition or p.market_share < 1 for p in (first, second)):
        raise ValueError("Only national ingredient bans and nutrient limits can be combined")
    months = min(first.compliance_months, second.compliance_months)

    def plain(p: Policy, **more: Any) -> Policy:
        return p.with_(compliance_months=months, count_adjustment=None, retail_sales_per_upc=None, file_mix=False,
                       ongoing_cost_share=None, **more)

    def ban_role(p: Policy) -> str:
        return p.ban_role if p.ingredient_role == BY_CUT else p.ingredient_role

    bans = [p for p in (first, second) if p.substances]
    limited = [p for p in (first, second) if p.limits]
    if len({p.ingredient_role for p in limited}) > 1:
        raise ValueError("Two nutrient limits need the same ingredient_role")
    both = plain(
        first, name=f"{first.name} + {second.name}",
        substances=tuple(dict.fromkeys(s for p in bans for s in p.substances)),
        already_banned=tuple(dict.fromkeys(s for p in bans for s in p.already_banned)),
        limits=tuple(limit for p in limited for limit in p.active_limits), meet_averages=True,
        ingredient_role=limited[0].ingredient_role if limited else max((ban_role(p) for p in bans), key=costs.ROLES.index),
        ban_role=max((ban_role(p) for p in bans), key=costs.ROLES.index) if bans else "minor_functional",
        formulas_per_family=max(first.formulas_per_family, second.formulas_per_family))
    results = [estimate(p, baseline, dollar_year, method=method) for p in (plain(first), plain(second), both)]
    rows = [{"case": label, "upcs": r.counts["upcs"], **r.summary().loc["total", ["p5", "median", "p95"]]}
            for label, r in zip(("First law alone", "Second law alone", "Both together"), results)]
    return pd.DataFrame(rows)
