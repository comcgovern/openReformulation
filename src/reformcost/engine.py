"""Turn a policy into a distribution of industry compliance costs, one-time and yearly."""
from __future__ import annotations

from dataclasses import dataclass, field, replace
from importlib import resources
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yaml

from . import allergen, costs, products, steps
from .params import inflate, load

BASELINES = ("gross", "incremental")
METHODS = ("fda", "expanded")
BY_CUT = "by_cut"
# Where the expanded method departs from RTI's model. Any of them can be left out.
ADJUSTMENTS = {
    "step_costs": "costs built up step by step",
    "shared_work": "shared work across a product family",
    "firm_sizes": "a separate cost for $1M to $10M firms",
    "maker_mix": "which sizes of company make the affected products",
    "product_exit": "dropping products not worth fixing",
    "rivals": "competitors winning a dropped product's sales",
    "fewer_rivals": "fewer rivals left to buy from when much of a food goes",
    "technical_limits": "products that no recipe change can bring into line",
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
    "peer_multiple": ("technical_limit", "peer_multiple"), "size_link": ("exit", "size_link"),
    "store_gap": ("exit", "store_gap"),
}
PRODUCT_COUNTS = ("fda", "store")
SIZE_NAMES = {"small": "Under $1M", "lower_medium": "$1M to $10M", "medium": "$10M to $500M", "large": "Over $500M"}
KEPT_DRAWS = 1000  # draws of the cost of one product kept for companies.py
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
    # (sodium_mg, added_sugars_g, total_sugars_g or saturated_fat_g), `per` (serving, 100g or 100kcal) and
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
    # For an ingredient ban whose changes are not all equally hard: the share of products at each level, adding
    # up to 1. Used in place of ingredient_role.
    role_mix: dict[str, float] | None = None
    # Direct counts, used when `substances` is empty. Each group is a dict with
    # name, category, optional size, baseline ("incremental" or "voluntary") and
    # `formulas`: named factors, each [low, central, high], multiplied together.
    # Optional `role` replaces ingredient_role for that group.
    # Optional `recipes_per_product`, [low, central, high], replaces the general figure, for example where one recipe
    # is sold in many pack sizes. `formulas` then multiplies up to products, not recipes.
    # Optional `sales_kept_on_exit`, [low, central, high]: see exit in parameters.yaml.
    # Optional `cannot_change`, [low, central, high]: the share of the group's products that no recipe change
    # can bring into line, for example because the food would not be safe. They are dropped. Needs `annual_sales`.
    # Optional `roles`: a mix of difficulties in place of one `role`, as shares that add up to 1.
    # Optional `lost_to_industry`, [low, central, high]: see exit in parameters.yaml. Low where buyers must buy something else.
    # Optional `replaced: true` says that is because a version that complies would be a different product, such as grilled
    # chicken for nuggets. The app then offers to assume the food could be changed after all.
    # Optional `months_earlier`: how long before the policy's own deadline this group must comply, for rules that phase in.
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
    # How much of RTI's extra cost for a short deadline to charge: 1 is all of it, 0 none, 2 twice as much.
    # None draws from parameters.yaml, from none to all, since research points both ways. Expanded method only.
    deadline_cost_share: float | None = None
    # A new major allergen. Reaches products that share equipment with it as well as those that contain it, so it has
    # its own module, allergen.py. `avoided_by` is [low, central, high] share of sales that go to people who
    # avoid it. `products` gives, by category, the share of products that need a new label (`relabel`) and the
    # share made by a company that uses the allergen in the same kind of food (`beside`). Any input under
    # allergen in parameters.yaml can be replaced here. `ingredient_role` is then the work of adding the allergen.
    allergen: dict[str, Any] | None = None
    label_change: bool = True
    # Whether shoppers choose these products themselves. False for school food. Only social.py uses it.
    bought_by_shoppers: bool = True
    # Whether the law reaches foods with meat or poultry in them, which USDA regulates and FDA's count leaves out.
    covers_meat: bool = True
    # Recipes a company changes together: similar products under the same rule, which share some of the work.
    # None works it out from USDA's file for bans and limits. It is 1, no sharing, for anything else.
    formulas_per_family: float | None = None
    repeat_cost_share: float | None = None  # fixes the expanded method's value; None draws from parameters.yaml
    description: str = ""
    sources: tuple[str, ...] = ()
    notes: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if bool(self.product_groups) + bool(self.substances or self.limits) + bool(self.definition) + bool(self.allergen) != 1:
            raise ValueError("Give one of product_groups, definition, allergen, or substances, limits or both")
        if self.allergen:
            allergen.check(self.allergen)
            if self.covers_meat or self.market_share < 1 or self.has_own_counts:
                raise ValueError("An allergen policy covers foods FDA regulates, nationwide, with the general counts and sales. Set covers_meat to false")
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
        if self.deadline_cost_share is not None and self.deadline_cost_share < 0:
            raise ValueError("deadline_cost_share cannot be negative")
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
        shares += [(key, g.get(key)) for g in self.product_groups for key in ("ongoing_cost_share", "sales_kept_on_exit", "cannot_change", "lost_to_industry")]
        for key, share in shares:
            if share is not None and not (len(share) == 3 and 0 <= share[0] <= share[1] <= share[2] < 1):
                raise ValueError(f"{key} must be [low, central, high], from 0 up to 1")
        if not 0 < self.market_share <= 1:
            raise ValueError("market_share must be above 0 and at most 1")
        for group in self.product_groups:
            if group.get("role", self.ingredient_role) not in costs.ROLES:
                raise ValueError(f"role must be one of {costs.ROLES}")
            if (mix := group.get("roles")) is not None and (
                    "role" in group or set(mix) - set(costs.ROLES) or min(mix.values(), default=0) <= 0 or abs(sum(mix.values()) - 1) > 1e-6):
                raise ValueError(f"roles needs shares of {costs.ROLES}, each above 0, that add up to 1, and no role beside it")
            recipes = group.get("recipes_per_product")
            if recipes is not None and not (len(recipes) == 3 and 0 < recipes[0] <= recipes[1] <= recipes[2] <= 1):
                raise ValueError("recipes_per_product must be [low, central, high], above 0 and up to 1")
            if group.get("cannot_change") and "annual_sales" not in group:
                raise ValueError("cannot_change needs annual_sales, since those products are dropped")
        if not 0 <= self.equipment_per_recipe < float("inf"):
            raise ValueError("equipment_per_recipe cannot be negative")
        if self.compliance_months <= 0:
            raise ValueError("compliance_months must be positive")
        if any(group.get("months_earlier", 0) < 0 for group in self.product_groups):
            raise ValueError("months_earlier cannot be negative")
        if self.repeat_cost_share is not None and not 0 <= self.repeat_cost_share <= 1:
            raise ValueError("repeat_cost_share must be between 0 and 1")
        if self.retail_sales_per_upc is not None and "default" not in self.retail_sales_per_upc:
            raise ValueError("retail_sales_per_upc needs a 'default' entry")
        if self.formulas_per_family is not None and self.formulas_per_family < 1:
            raise ValueError("formulas_per_family must be at least 1")
        if self.role_mix is not None:
            if not self.substances or self.limits:
                raise ValueError("role_mix is only for ingredient bans without limits")
            if set(self.role_mix) - set(costs.ROLES) or min(self.role_mix.values(), default=0) < 0 or abs(sum(self.role_mix.values()) - 1) > 1e-6:
                raise ValueError(f"role_mix needs shares of {costs.ROLES} that add up to 1")

    @property
    def months_by_group(self) -> dict[str, int]:
        """Months each product group has to comply. At least one, however short the policy's own deadline is."""
        return {g["name"]: max(1, self.compliance_months - g.get("months_earlier", 0)) for g in self.product_groups}

    @property
    def shortest_deadline(self) -> int:
        """The shortest `compliance_months` that leaves every product group at least a month."""
        return 1 + max((g.get("months_earlier", 0) for g in self.product_groups), default=0)

    @property
    def family_size(self) -> float:
        """Recipes a company changes together, on average."""
        if self.formulas_per_family is not None:
            return self.formulas_per_family
        if not (self.substances or self.limits):
            return 1.0
        return products.recipes_per_family(self.active_limits, self.substances, self.already_banned)

    @property
    def checked_in_stores(self) -> bool:
        """Whether a ban's or limit's count of products has been set from outside data on that same rule."""
        return bool(self.count_adjustment) or not (self.substances or self.limits)

    @property
    def count_scale(self) -> float:
        """Products on this market for each product on the US market."""
        if self.products_on_market is None:
            return 1.0
        return self.products_on_market / sum(costs.products_on_market(self.covers_meat).values())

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
        if "ingredient_role" in changes and "role_mix" not in changes:
            changes["role_mix"] = None  # one level for every product
        return replace(self, **changes)

    def with_role(self, role: str) -> "Policy":
        """Use one ingredient role for every product, dropping any set group by group."""
        groups = tuple({k: v for k, v in g.items() if k not in ("role", "roles")} for g in self.product_groups)
        return replace(self, ingredient_role=role, product_groups=groups, role_mix=None)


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
    # Draws for each size of company: the columns of `draws`, plus affected products, their sales a year, products
    # dropped and all products on the market. Added up over sizes, costs equal `draws`.
    size_draws: dict[str, pd.DataFrame] = field(default_factory=dict)
    prices: dict[str, Any] = field(default_factory=dict, repr=False)  # what one product costs its owner, for companies.py

    def by_size(self, rate: float = 0.03, years: int = 10) -> pd.DataFrame:
        """Cost by size of company, in total and against the sales of the affected products.

        Shares of sales are for a company whose products are all affected. To get the average company of that
        size, multiply by `share_affected`. They include the profit on lost sales that rivals win
        (`lost_to_rivals`), which is a loss to the company though not to the industry. `annual_share_of_sales`
        spreads one-time costs over `years` at `rate` and adds yearly costs. Yearly costs are
        before any price increase.
        """
        rows = []
        every = pd.concat(self.size_draws.values())
        for size, d in self.size_draws.items():
            lost = d["won_by_rivals"] + d["label_shift"]
            own = d.assign(total=d["total"] + lost)
            annual = self._discounted(own, rate, years) / _annuity(rate, years)
            rows.append({
                "size": SIZE_NAMES[size], "upcs": d["upcs"].median(),
                "share_of_products": (d["upcs"] / every["upcs"].groupby(level=0).sum()).median(),
                "share_of_sales": (d["sales"] / every["sales"].groupby(level=0).sum()).median(),
                "share_affected": (d["upcs"] / d["on_market"]).median() if "on_market" in d else np.nan,
                "share_dropped": (d["dropped"] / d["upcs"]).median(),
                "total": d["total"].median(), "lost_to_rivals": lost.median(), "ongoing": d["ongoing"].median(),
                "sales_per_product": (d["sales"] / d["upcs"]).median(),
                "cost_per_product": (own["total"] / d["upcs"]).median(),
                "one_time_share_of_sales": (own["total"] / d["sales"]).median(),
                "ongoing_share_of_sales": (d["ongoing"] / d["sales"]).median(),
                "annual_share_of_sales": (annual / d["sales"]).median(),
                "annual_share_of_sales_p95": (annual / d["sales"]).quantile(0.95)})
        return pd.DataFrame(rows)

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
        value = self._discounted(self.draws, rate, years)
        q = value.quantile([0.05, 0.5, 0.95])
        return pd.Series({"p5": q[0.05], "median": q[0.5], "p95": q[0.95], "mean": value.mean()})

    def _discounted(self, draws: pd.DataFrame, rate: float, years: int) -> pd.Series:
        t = np.arange(1, max(years, int(np.ceil(self.policy.compliance_months / 12))) + 1)
        discount = (1 + rate) ** -t.astype(float)
        spend_years = max(1, int(np.ceil(self.policy.compliance_months / 12)))
        in_force = np.where(t <= years, np.clip(t - self.policy.compliance_months / 12, 0, 1), 0)
        later = np.clip(t - 1 - self.policy.compliance_months / 12, 0, 10) / 10
        return (draws["total"] * discount[:spend_years].mean()
                + draws["ongoing"] * (in_force * discount * (1 - later)).sum()
                + draws["ongoing_year_10"] * (in_force * discount * later).sum())

    def annualized(self, rate: float, years: int = 10) -> pd.Series:
        """The present value as a level yearly cost."""
        return self.present_value(rate, years) / _annuity(rate, years)


def _annuity(rate: float, years: int) -> float:
    return (1 - (1 + rate) ** -years) / rate if rate else years


def load_policy(name_or_path: str | Path) -> Policy:
    path = Path(name_or_path)
    if path.suffix in {".yaml", ".yml"}:
        text = path.read_text(encoding="utf-8")
    else:
        text = resources.files("reformcost").joinpath(f"policies/{name_or_path}.yaml").read_text(encoding="utf-8")
    raw = yaml.safe_load(text)
    for key in ("substances", "already_banned", "limits", "product_groups", "sources", "notes"):
        raw[key] = tuple(raw.get(key) or ())
    for key in ("count_adjustment", "ongoing_cost_share", "label_sales_loss", "late_label_share"):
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
            followed: np.ndarray | None = None, product_counts: str = "fda", store_gap: float | np.ndarray = 1.0,
            technical_limits: bool = False, meat_seed: int = 0):
    """Yield (name, category, role, size, private-label share, UPCs, formulas, mean sales per UPC,
    yearly cost share, sales kept on exit, whether a recipe change could work, share of rival products labeled).

    `followed` is the multiple of today's compliance that is possible (see products.multiple_needed).
    With it, products over a nutrient limit are split into those that can meet it and those that cannot.
    `technical_limits` does the same for product groups with a `cannot_change` share.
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
            recipes = per_upc
            if "recipes_per_product" in group:
                recipes = _triangular(rng, tuple(group["recipes_per_product"]), n)
                formulas = formulas * recipes
            sales = None
            if "annual_sales" in group:
                sales = np.prod([drawn[name] for name in group["annual_sales"]], axis=0) / (formulas / recipes)
            private = group.get("private_label_share", p["labeling"]["private_label_share"]["value"])
            cannot = np.zeros(n)
            if technical_limits and group.get("cannot_change"):
                cannot = _triangular(rng, tuple(group["cannot_change"]), n)
            # A tiny floor instead of zero, so that averages per product stay defined.
            for role, mixed in group.get("roles", {group.get("role", policy.ingredient_role): 1.0}).items():
                for can, part in ((True, 1 - cannot), (False, np.maximum(cannot, 1e-9))):
                    if can or cannot.any():
                        part = part * mixed
                        yield (group["name"], group["category"], role, group.get("size"),
                               private, formulas * part / recipes, formulas * part, sales, group.get("ongoing_cost_share"),
                               group.get("sales_kept_on_exit"), can, 0.0, None, None)
        return
    ban = policy.substances and not policy.limits
    share = _triangular(rng, policy.count_adjustment or _bounds(p["ban_count_uncertainty" if ban else "prevalence_uncertainty"]), n)
    if policy.definition:
        table = products.from_definition(policy.definition, policy.covers_meat)
        table = table.assign(upcs=table["upcs"] * policy.count_scale, meat_upcs=table["meat_upcs"] * policy.count_scale)
        if policy.ingredient_role != BY_CUT:
            table = table.assign(role=policy.ingredient_role)
    elif policy.limits:
        table = products.from_limits(policy.active_limits, policy.substances, policy.already_banned, policy.ban_role, policy.covers_meat)
        if policy.ingredient_role != BY_CUT:
            table = table.assign(role=policy.ingredient_role)
    else:
        table = products.from_ingredients(policy.substances, policy.already_banned, file_mix=policy.file_mix,
                                          covers_meat=policy.covers_meat)
        table = table.assign(role=policy.ingredient_role)
        if policy.role_mix:
            columns = ["upcs", "meat_upcs", "share_of_category", *products.EXPANDED_SIZES]
            table = pd.concat([table.assign(role=role, **{c: table[c] * part for c in columns})
                               for role, part in policy.role_mix.items() if part > 0], ignore_index=True)
    everyone = table
    if baseline == "incremental":  # there are no pledge data for nutrients
        table = table[~table["pledged"]]
    in_category = table.groupby("category")["share_of_category"].sum()
    # How many meat foods there are is less certain than the rest. A draw of its own, so that adding it leaves every
    # other figure as it was. Counts set from store data already include meat, and Health Canada's covers all food.
    meat, fda, every = np.ones(n), costs.products_on_market(meat=False), costs.products_on_market()
    if policy.covers_meat and not policy.retail_sales_per_upc and policy.products_on_market is None:
        count = p["meat_foods"]["count"]
        meat = _triangular(np.random.default_rng([meat_seed, 9]), _bounds(count), n) / count["value"]
    if not policy.definition:
        table = table.assign(can_change=True, labeled=table["category"].map(in_category).astype(float))
    for (category, role, can_change), rows in table.groupby(["category", "role", "can_change"]):
        upcs = rows["upcs"].sum()
        private = rows.loc[rows["private_label"], "upcs"].sum() / upcs
        in_meat = rows["meat_upcs"].sum() / upcs
        retail = None
        if policy.retail_sales_per_upc:
            retail = policy.retail_sales_per_upc.get(category, policy.retail_sales_per_upc["default"])
        sales = np.full(n, costs.sales_per_upc(category, dollar_year, retail) * policy.market_size / policy.count_scale)
        if retail is None:
            # Total sales are known better than the count, so more meat foods means that each sells less.
            sales = sales * store_gap * every[category] / (fda[category] + (every[category] - fda[category]) * meat)
        # No more products can be affected than there are.
        upcs = upcs * (np.minimum(share, 1 / in_category[category]) if policy.definition else share) * (1 - in_meat + in_meat * meat)
        labeled = np.average(rows["labeled"], weights=rows["upcs"])
        makers = products.maker_mix(rows, costs.size_shares(split_medium=True))
        # Whose products the sales figure was measured on. With a figure for the affected products, theirs, pledged
        # ones included. Otherwise all products in the group of foods that the store sales cover.
        sold_by = (products.maker_mix(everyone[everyone["category"] == category], costs.size_shares(split_medium=True)) if retail
                   else products.sales_group_makers(category))
        parts = [(can_change, upcs)]
        if followed is not None:
            needed = np.sort(np.concatenate(rows["needed"].to_list()))
            able = np.searchsorted(needed, followed, side="right") / len(needed)
            # A tiny floor instead of zero, so that averages per product stay defined.
            parts = [(can, np.maximum(upcs * share_of, 1e-9)) for can, share_of in ((True, able), (False, 1 - able)) if share_of.any()]
        for can, count in parts:
            # A higher count of products spreads the same total sales over more of them.
            more = costs.store_count_ratio(category) if product_counts == "store" else 1.0
            yield category, category, role, None, private, count * more, count * more * per_upc, sales / more, None, None, can, labeled, makers, sold_by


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
    with $1M to $10M in sales get their own cost. Which sizes of company make the affected products comes
    from USDA's product file (see products.maker_mix). A product worth less to its owner than its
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

    A policy with an `allergen` block is worked out in allergen.py. It uses only the adjustments for labels, turnover and
    routine changes, and only the fixed inputs for what a product is worth.

    step_changes replaces central values in the step-by-step cost, by role and step:
    {"minor_functional": {"recipe": {"hours": 400}, "plant": {"bought": 20_000}}}.
    They are for a firm with $10M to $500M in sales. Ranges and other firm sizes scale with them.

    fixed holds an uncertain input at one value, to test how much it matters: {"loss_multiple": 0.25}.
    See FIXABLE for the names.

    product_counts="fda" uses FDA's count of products on the market, plus USDA's for meat. "store" uses a count from 2025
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
    if policy.allergen:
        return allergen.estimate_allergen(policy, dollar_year, draws, seed, method, active, step_changes, fixed_at, product_counts)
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

    n = policy.family_size
    routine = load()["routine_changes"]
    changes_a_year = _triangular(rng, _bounds(routine["per_year"]), draws)
    combined_saving = _triangular(rng, _bounds(routine["saving"]), draws)
    time_given = policy.months_by_group
    deadline_share = 1.0 if method == "fda" else policy.deadline_cost_share
    if deadline_share is None:
        deadline_share = _triangular(np.random.default_rng([seed, 10]), _bounds(reform["short_deadline"]["share"]), draws)

    def unit_cost(role: str, category: str, size: str, given: int) -> np.ndarray:
        """Average cost per recipe in a product family, before any product is dropped, with `given` months to comply."""
        if "step_costs" in active:
            cost = (sum(built.cost(role, size).values()) * costs.category_index(category)
                    * costs.deadline_multiplier(given, size, deadline_share))
        else:
            cost = costs.reformulation_cost(role, given, dollar_year, category, size, deadline_share) * rti_error
        if method == "expanded" and given > LAST_YEAR:
            on_time, rushed = (costs.deadline_multiplier(months, size, deadline_share) for months in (given, LAST_YEAR))
            cost = cost * (1 + policy.rushed_recipe_share * (rushed / on_time - 1))
        if "shared_work" in active and n > 1:
            repeat = policy.repeat_cost_share
            if repeat is None:
                repeat = built.repeat_share(role, size)
            cost = cost * (1 + (n - 1) * repeat) / n
        if "routine" in active:
            cost = cost * (1 - (1 - (1 - changes_a_year) ** (given / 12)) * combined_saving)
        if method == "expanded":
            cost = cost + policy.equipment_per_recipe * load()["steps"]["scale"]["values"][size]["other"][1]
        return cost

    exit_params = load()["exit"]
    link = fixed_at.get("size_link", exit_params["size_link"]["value"])  # one value in every draw
    multiple = uncertain("loss_multiple", rng)
    spread = uncertain("sales_spread", rng)

    ongoing_params = load()["ongoing"]
    ongoing_u = rng.uniform(size=draws)  # yearly cost errors are shared too
    unrecovered = 1 - uncertain("pass_through", rng)
    drift = _triangular(rng, _bounds(ongoing_params["change_after_10_years"]), draws)
    store_gap = uncertain("store_gap", np.random.default_rng([seed, 7]))
    all_foods_gap = store_gap
    if policy.substances and not policy.limits and not policy.retail_sales_per_upc:  # one ingredient's products are not average
        store_gap = store_gap * np.exp(exit_params["ban_sales_error"]["value"] * np.random.default_rng([seed, 8]).standard_normal(draws))
    by_cut = {}
    if policy.limits and not policy.substances:
        by_cut = products.yearly_cost_shares(policy.active_limits)
    elif policy.definition:
        by_cut = products.label_yearly_shares(policy.definition)

    def ongoing_share(category: str, role: str, own: tuple[float, float, float] | None) -> np.ndarray:
        if method != "expanded":
            return np.zeros(draws)
        default = tuple(ongoing_params["cost_share"][k][role] for k in ("low", "value", "high"))
        default = by_cut.get((category, role), default)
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

    everywhere = leaves_industry
    own_lost = {g["name"]: g["lost_to_industry"] for g in policy.product_groups if g.get("lost_to_industry")}

    parts = []
    for name, category, role, size, private, upcs, formulas, sales, own_share, own_kept, can_change, labeled, makers, sold_by in _groups(
            policy, baseline, dollar_year, rng, draws, followed, product_counts, store_gap, "technical_limits" in active, seed):
        leaves_industry = everywhere
        if name in own_lost and "rivals" in active:  # the same draw, so that products lose more or less together
            leaves_industry = costs.triangular_ppf(np.random.default_rng([seed, 4]).uniform(size=draws), own_lost[name])
        # Cost per formula at each firm size, smallest first.
        on_market = {size: 1.0} if size else costs.size_shares(split_medium="firm_sizes" in active)
        shares = measured = on_market
        if makers and "maker_mix" in active:
            shares, measured = ({k: mix[k] + (mix["lower_medium"] if k == "medium" and "lower_medium" not in on_market else 0) for k in on_market}
                                if mix else on_market for mix in (makers, sold_by))
        # Bigger companies' products sell more, so the mix of makers also moves average sales. The average given
        # is for the `measured` mix: every product in the same group of foods, or the affected ones where stores measured those.
        relative = costs.relative_sales(on_market, link)
        sales_mix = sum(shares[k] * relative[k] for k in shares)
        measured_mix = sum(measured[k] * relative[k] for k in shares)
        given = time_given.get(name, policy.compliance_months)
        unit = {k: unit_cost(role, category, k, given) for k in shares}
        average_unit = sum(shares[k] * unit[k] for k in shares)
        per_upc = formulas / upcs
        on_time, rushed = (sum(share * costs.uncoordinated_share(months, store_brand, "label_cycle" in active)
                               for store_brand, share in ((True, private), (False, 1 - private)))
                           for months in (given, LAST_YEAR))
        alone = (1 - late) * on_time + late * max(rushed, on_time)
        new_label = alone * label_unit["uncoordinated"] + (1 - alone) * label_unit["coordinated"]
        label_per_upc = new_label if policy.label_change else np.zeros(draws)
        required_label = new_label  # for a product that keeps its recipe
        if policy.definition:
            required_label = alone * label_unit["front_uncoordinated"] + (1 - alone) * label_unit["front_coordinated"]
        unlabeled = policy.definition and (sales is None or "product_exit" not in active)  # no choice: all are labeled
        only = "label" if unlabeled else "reformulate"
        full_cost = upcs * required_label if unlabeled else formulas * average_unit + upcs * label_per_upc
        breakeven, saveable = np.full(draws, np.nan), np.broadcast_to(upcs, draws)
        # Shares of affected products, and of their sales, by size of company and response.
        taken = {k: {only: np.full(draws, shares[k])} for k in shares}
        offer = None
        sold = {k: {only: np.full(draws, shares[k] * relative[k] / sales_mix)} for k in shares}
        lost_share, label_loss, handled = 0.0, 0.0, np.zeros(draws, dtype=bool)
        yearly = np.zeros(draws)
        if sales is not None:
            sales = sales * sales_mix / measured_mix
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
                if (more and policy.label_sales_loss is not None) or policy.definition:
                    relative_loss = costs.triangular_ppf(label_loss_u, policy.label_sales_loss or (0.0, 0.0, 0.0))
                    sales_loss = relative_loss * (1 - kept)
                    slopes["label"] = sales_loss
                    if market < 1:  # label every package, or make a labeled version for this market only
                        only_here = market * np.minimum(sales_loss + yearly_hit(handling), 0.95)
                        handled = only_here < sales_loss
                        slopes["label"] = np.minimum(only_here, sales_loss)
                slopes["leave"] = np.full(draws, market * (1 - kept))
                fixed = {k: {r: {"leave": np.zeros(draws), "label": required_label}.get(r, unit[k] * per_upc + label_per_upc)
                             for r in slopes} for k in shares}
                retired = 0.0
                if "turnover" in active:
                    retired = 1 - (1 - exit_params["annual_turnover"]["value"]) ** (given / 12)
                worth = sales * multiple
                spans = costs.tier_spans(on_market)
                picks = costs.choose_by_size([(shares[k], [(fixed[k][r], slopes[r]) for r in slopes]) for k in shares],
                                             worth / sales_mix, spread, retired, link,
                                             [spans[k] for k in shares])
                for k, tier in zip(shares, picks):
                    due = {r: (pick[0], pick[2] / worth) for r, pick in zip(slopes, tier)}
                    due["retired"] = (taken[k][only] - sum(x[0] for x in due.values()), sold[k][only] - sum(x[1] for x in due.values()))
                    taken[k], sold[k] = ({r: x[i] for r, x in due.items()} for i in (0, 1))
                lost_share = slopes["leave"]
                offer = {"fixed": fixed, "slopes": slopes, "retired": retired, "multiple": multiple}
                if "label" in slopes:
                    # A company weighs a labeled product against an unlabeled one. Once most rivals carry the
                    # label too, a labeled product loses little compared with today: total sales of the food
                    # hold up, and shoppers have few unlabeled ones to move to.
                    kept_on = {r: sum(sold[k].get(r, 0) for k in shares) for r in ("label", "reformulate", "separate")}
                    still = labeled * kept_on["label"] / np.maximum(sum(kept_on.values()), 1e-9)
                    label_loss = (relative_loss * (1 - still) / (1 - relative_loss * still) * (1 - kept)
                                  * np.where(handled, market, 1.0))
                with np.errstate(divide="ignore", invalid="ignore"):
                    gaps = {r: slopes["leave"] - s for r, s in slopes.items() if r != "leave"}
                    average_fixed = {r: required_label if r == "label" else full_cost / upcs for r in gaps}
                    breakeven = np.min([np.where(g > 0, average_fixed[r] / (g * multiple), np.inf)
                                        for r, g in gaps.items()], axis=0) * upcs
                    if not can_change and "label" not in gaps:  # no amount of sales would save it
                        breakeven = saveable = np.zeros(draws)
        if offer:
            # What a product costs its owner under each response, beyond the fixed cost: once, as a share of
            # what the product is worth, and yearly, as a share of its sales.
            shipped = handling * market
            offer["once"] = {"leave": lost_share, "label": label_loss}
            offer["yearly"] = {"reformulate": yearly, "separate": market * yearly}
            offer["steady"] = {"separate": shipped, "label": np.where(handled, shipped, 0.0)}
            offer["recipe"] = {k: unit[k] * per_upc for k in shares}
        by_size = {}
        for k in shares:
            changed = taken[k].get("reformulate", 0) + taken[k].get("separate", 0)
            made = 0.0 if sales is None else sales * upcs
            lost = np.zeros(draws) + sold[k].get("leave", 0) * lost_share * multiple * made
            extra_handling = np.zeros(draws) + handling * market * made * (
                sold[k].get("separate", 0) + np.where(handled, sold[k].get("label", 0), 0))
            ongoing = yearly * made * (sold[k].get("reformulate", 0) + market * sold[k].get("separate", 0)) + extra_handling
            reformulation = formulas * unit[k] * changed
            labeling = upcs * (label_per_upc * changed + required_label * taken[k].get("label", 0))
            by_size[k] = {
                "upcs": upcs * shares[k], "sales": np.full(draws, np.nan) if sales is None else made * shares[k] * relative[k] / sales_mix,
                "reformulation": reformulation, "labeling": labeling, "checking": np.zeros(draws),
                "lost_products": lost * leaves_industry, "won_by_rivals": lost * (1 - leaves_industry),
                "label_shift": np.zeros(draws) + sold[k].get("label", 0) * label_loss * multiple * made,
                "total": reformulation + labeling + lost * leaves_industry, "handling": extra_handling,
                "ongoing": ongoing if method == "expanded" else np.zeros(draws),
                "dropped": upcs * taken[k].get("leave", np.zeros(draws)), "dropped_sales": made * sold[k].get("leave", 0) + np.zeros(draws)}
        responses = next(iter(taken.values()))
        taken, sold = ({r: sum(tier[r] for tier in sized.values()) for r in responses} for sized in (taken, sold))
        part = {column: sum(tier[column] for tier in by_size.values()) for column in by_size[next(iter(by_size))]}
        if sales is None:
            part["sales"] = np.full(draws, np.nan)
        parts.append(part | {"group": name, "role": role, "upcs": upcs, "formulas": formulas, "alone_cost": formulas * average_unit,
                             "breakeven": breakeven, "saveable": saveable, "cannot": np.zeros(draws) if can_change else upcs,
                             "taken": taken, "sold": sold, "by_size": by_size, "on_market": on_market,
                             "offer": offer, "can_change": can_change})

    if {"rivals", "fewer_rivals", "product_exit"} <= active and not policy.product_groups:
        # The more of a food leaves, the fewer rivals are left to win its sales. If a share `first` of the sales of
        # one dropped product is lost to the industry, then a share first / (1 - gone * (1 - first)) is lost when a
        # share `gone` of the food's sales leaves. This follows from a logit model of what shoppers choose.
        for category in {part["group"] for part in parts}:
            same = [part for part in parts if part["group"] == category]
            # All sales of the food, worked out the same way as sales of the affected products.
            relative = costs.relative_sales(on_market, link)
            in_food, in_group = (sum((makers.get(k, 0) + (makers.get("lower_medium", 0) if k == "medium" and "lower_medium" not in relative else 0))
                                     * relative[k] for k in relative) / sum(makers.values())
                                 for makers in (products.market_by_maker(policy.covers_meat)[category], products.sales_group_makers(category)))
            whole = (costs.sales_per_upc(category, dollar_year) * (in_food / in_group if "maker_mix" in active else 1.0) * all_foods_gap
                     * costs.products_on_market(policy.covers_meat)[category] * policy.market_size)
            gone = np.minimum(sum(part["dropped_sales"] for part in same) / whole, 1.0)
            lost_now = everywhere / (1 - gone * (1 - everywhere))
            for part in same:
                for row in (part, *part["by_size"].values()):
                    both = row["lost_products"] + row["won_by_rivals"]
                    row["total"] = row["total"] + both * lost_now - row["lost_products"]
                    row["lost_products"], row["won_by_rivals"] = both * lost_now, both * (1 - lost_now)

    check = np.zeros(draws)
    if policy.check_every_product:
        # A draw of its own, so that adding it leaves every other figure as it was.
        check = _triangular(np.random.default_rng([seed, 1]), tuple(inflate(load()["front_label"]["checking"][k],
                            load()["front_label"]["checking"]["dollar_year"], dollar_year) for k in ("low", "value", "high")), draws)
        for part in parts:  # products that need no label are checked too, and counted with their category
            covered = sum(other["upcs"] for other in parts if other["group"] == part["group"])
            checked = costs.products_on_market(policy.covers_meat)[part["group"]] * policy.count_scale
            if product_counts == "store":
                checked *= costs.store_count_ratio(part["group"])
            checking = check * checked * part["upcs"] / covered
            for row, share in [(part, 1.0)] + [(part["by_size"][k], part["on_market"][k]) for k in part["on_market"]]:
                row["checking"] = checking * share
                row["total"] = row["total"] + row["checking"]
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

    def add_up(pieces: list[dict], more: tuple[str, ...] = ()) -> pd.DataFrame:
        columns = ("reformulation", "labeling", "checking", "lost_products", "total", "ongoing", "won_by_rivals", "label_shift", *more)
        out = pd.DataFrame({k: sum((piece[k] for piece in pieces), np.zeros(draws)) for k in columns})
        # Ingredient costs drift. The cost of handling a separate version does not.
        steady = sum((piece["handling"] for piece in pieces), np.zeros(draws))
        return out.assign(ongoing_year_10=(out["ongoing"] - steady) * (1 + drift) + steady)

    frame = add_up(parts)
    size_draws = {}
    for size in costs.EXPANDED_SIZES:
        if pieces := [part["by_size"][size] for part in parts if size in part["by_size"]]:
            size_draws[size] = add_up(pieces, ("upcs", "sales", "dropped"))
            if not policy.product_groups:
                every = {c: sum(makers.values()) * on_market[size] for c, makers in products.market_by_maker(policy.covers_meat).items()}
                if "maker_mix" in active:
                    merged = (size, "lower_medium") if size == "medium" and "lower_medium" not in on_market else (size,)
                    every = {c: sum(makers[k] for k in merged) for c, makers in products.market_by_maker(policy.covers_meat).items()}
                if product_counts == "store":
                    every = {c: n * costs.store_count_ratio(c) for c, n in every.items()}
                size_draws[size]["on_market"] = sum(every.values()) * policy.count_scale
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
    # What companies.py needs to work out costs one company at a time.
    first = slice(0, KEPT_DRAWS)

    def trimmed(x: Any) -> Any:
        if isinstance(x, dict):
            return {k: trimmed(v) for k, v in x.items() if k not in ("medium", "large")}
        return np.array(x[first]) if isinstance(x, np.ndarray) and x.ndim else x

    repeat = {(role, k): built.repeat_share(role, k) if policy.repeat_cost_share is None else np.full(draws, policy.repeat_cost_share)
              for role in {part["role"] for part in parts} for k in ("small", "lower_medium")}
    prices = trimmed({"offers": {(part["group"], part["role"], part["can_change"]): part["offer"] for part in parts if part["offer"]},
                      "check": check, "followed": followed, "drift": drift, "family": n if "shared_work" in active else 1.0, "repeat": repeat})
    # Yearly manufacturer sales that stop because products leave the regulated market, for social.py.
    prices["sales_ended"] = market * sum((part["dropped_sales"] for part in parts), np.zeros(draws))
    return Result(policy, baseline, method, dollar_year, frame, by_group, by_role, by_response, counts, size_draws, prices)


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


def _deadline_cases(policy: Policy) -> dict[str, Policy]:
    """Other views of what a short deadline adds, for laws short enough to matter."""
    soonest = min([policy.compliance_months, *policy.months_by_group.values()])
    if costs.deadline_multiplier(soonest, "large") == 1:
        return {}
    return {"Short deadlines add no cost": policy.with_(deadline_cost_share=0.0),
            "Short deadlines add all of RTI's extra cost": policy.with_(deadline_cost_share=1.0),
            "Short deadlines add twice RTI's extra cost": policy.with_(deadline_cost_share=2.0)}


def sensitivity(policy: Policy, baseline: str = "incremental", dollar_year: int = 2025,
                method: str = "expanded", step_changes: dict | None = None) -> pd.DataFrame:
    """One-time and yearly cost when one assumption at a time is changed.

    The base case uses `step_changes`, if given. The rows that halve or double hours or
    bought-in costs start from the built-in values instead.
    """
    base = {"baseline": baseline, "method": method, "step_changes": step_changes}
    cases = {"Base case": (policy, base)}
    if policy.allergen:
        cases[f"Method: {'fda' if method == 'expanded' else 'expanded'}"] = (policy, base | {"method": "fda" if method == "expanded" else "expanded"})
        cases |= {f"Compliance period: {m} months": (policy.with_(compliance_months=m), base) for m in (12, 24, 36, 48) if m != policy.compliance_months}
        if method == "expanded":
            cases |= {label: (case, base) for label, case in (_deadline_cases(policy) | allergen.cases(policy)).items()}
            cases["Every company leaves labels to the last year"] = (policy.with_(late_label_share=(1.0, 1.0, 1.0)), base)
        cases["Count of products from store data"] = (policy, base | {"product_counts": "store"})
        return _run_cases(cases, dollar_year)
    if policy.definition:
        cases |= _label_cases(policy, base)
    if not policy.product_groups or any("annual_sales" in g for g in policy.product_groups):
        other = "fda" if method == "expanded" else "expanded"
        cases[f"Method: {other}"] = (policy, base | {"method": other})
    for role in costs.ROLES:
        if role != policy.ingredient_role or policy.role_mix or any("role" in g or "roles" in g for g in policy.product_groups):
            cases[f"Ingredient role: {role.replace('_', ' ')}"] = (policy.with_role(role), base)
    for months in (12, 24, 36, 48):
        if months != policy.compliance_months and months >= policy.shortest_deadline:
            cases[f"Compliance period: {months} months"] = (policy.with_(compliance_months=months), base)
    if method == "expanded":
        cases |= {label: (case, base) for label, case in _deadline_cases(policy).items()}
        has_sales = not policy.product_groups or any("annual_sales" in g for g in policy.product_groups)
        for key, label in ADJUSTMENTS.items():
            if (key == "shared_work" and policy.family_size == 1) or (key in ("product_exit", "rivals", "turnover", "ongoing", "responses") and not has_sales) or (
                    key == "technical_limits" and not policy.limits and not any(g.get("cannot_change") for g in policy.product_groups)) or (
                    key in ("product_exit", "responses") and policy.definition):  # these would leave no choice but the label
                continue
            cases[f"Without {label}"] = (policy, base | {"without": (key,)})
    if method == "expanded" and policy.family_size > 1:
        for share in (0.25,):
            cases[f"Further formulas cost {share:.0%} of the first"] = (policy.with_(repeat_cost_share=share), base)
    if method == "expanded":
        for label, kind, factor in (("Half the staff hours", "hours", 0.5), ("Twice the staff hours", "hours", 2),
                                    ("Twice the bought-in costs", "bought", 2)):
            cases[label] = (policy, base | {"step_changes": steps.scaled(kind, factor, dollar_year)})
        if has_sales:
            for label, name in (("What a product is worth to its owner", "loss_multiple"), ("How uneven sales are", "sales_spread"),
                                ("How much more big companies' products sell", "size_link"),
                                ("Share of dropped sales no competitor wins", "lost_to_industry"),
                                ("Sales that store data miss", "store_gap"),
                                ("Share of yearly costs recovered in prices", "pass_through"),
                                ("Multiple of today's compliance within reach", "peer_multiple")):
                if (name == "peer_multiple" and not policy.limits) or (
                        name == "store_gap" and (policy.product_groups or policy.retail_sales_per_upc)):
                    continue
                p = load()[FIXABLE[name][0]][FIXABLE[name][1]]
                own = any(name in g for g in policy.product_groups)  # those groups move to the end of their own range
                for i, end in ((0, "low"), (2, "high")):
                    cases[f"{label}: {end} end" + ("" if own else f" ({p[end]:g})")] = (
                        _groups_at(policy, name, i), base | {"fixed": {name: p[end]}})
            for label, name in (("Sales companies keep after dropping a product, set by food", "sales_kept_on_exit"),
                                ("Products that no recipe change can fix, set by food", "cannot_change"),
                                ("Yearly cost of new recipes, set by food", "ongoing_cost_share")):
                if any(name in g for g in policy.product_groups):
                    cases |= {f"{label}: {end} end": (_groups_at(policy, name, i), base) for i, end in ((0, "low"), (2, "high"))}
        if policy.market_share < 1:
            cases["If the law covered the whole country"] = (policy.with_(market_share=1.0), base)
        if not policy.equipment_per_recipe:
            cases["With $25,000 of equipment per recipe"] = (policy.with_(equipment_per_recipe=25_000.0), base)
    if not policy.has_own_counts:
        cases["Count of products from store data"] = (policy, base | {"product_counts": "store"})
    if policy.substances or policy.product_groups:  # there are no pledge data for nutrients
        other = "gross" if baseline == "incremental" else "incremental"
        cases[f"Baseline: {other}"] = (policy, base | {"baseline": other})
    return _run_cases(cases, dollar_year)


def _groups_at(policy: Policy, key: str, end: int) -> Policy:
    """The policy with every product group that sets `key` held at one end of its own range."""
    return policy.with_(product_groups=tuple(g | {key: [g[key][end]] * 3} if g.get(key) else g for g in policy.product_groups))


def _run_cases(cases: dict[str, tuple[Policy, dict]], dollar_year: int) -> pd.DataFrame:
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
            method: str = "expanded", more: tuple[Policy, ...] = (), deadline: str = "sooner") -> pd.DataFrame:
    """Cost of national laws alone, and of all of them when each product is changed once.

    The laws must be ingredient bans or nutrient limits. `more` adds a third law and beyond. Every row
    uses one deadline, the sooner or the later of the laws' own, and the general assumptions on product
    counts, sales and yearly cost, so the rows differ from each law's own estimate. Where deadlines
    differ, the true figure lies between the two settings. Yearly cost is left out: one figure cannot
    stand for two kinds of change.
    """
    laws = (first, second, *more)
    if any(p.product_groups or p.definition or p.allergen or p.market_share < 1 for p in laws):
        raise ValueError("Only national ingredient bans and nutrient limits can be combined")
    if deadline not in ("sooner", "later"):
        raise ValueError("deadline must be 'sooner' or 'later'")
    months = (min if deadline == "sooner" else max)(p.compliance_months for p in laws)

    def plain(p: Policy, **changes: Any) -> Policy:
        return p.with_(compliance_months=months, count_adjustment=_bounds(load()["prevalence_uncertainty"]), retail_sales_per_upc=None,
                       file_mix=False, ongoing_cost_share=None, role_mix=None, **changes)

    def ban_role(p: Policy) -> str:
        return p.ban_role if p.ingredient_role == BY_CUT else p.ingredient_role

    bans = [p for p in laws if p.substances]
    limited = [p for p in laws if p.limits]
    if len({p.ingredient_role for p in limited}) > 1:
        raise ValueError("Nutrient limits need the same ingredient_role")
    both = plain(
        first, name=" + ".join(p.name for p in laws),
        substances=tuple(dict.fromkeys(s for p in bans for s in p.substances)),
        already_banned=tuple(dict.fromkeys(s for p in bans for s in p.already_banned)),
        limits=tuple(limit for p in limited for limit in p.active_limits), meet_averages=True,
        ingredient_role=limited[0].ingredient_role if limited else max((ban_role(p) for p in bans), key=costs.ROLES.index),
        ban_role=max((ban_role(p) for p in bans), key=costs.ROLES.index) if bans else "minor_functional",
        formulas_per_family=None)
    results = [estimate(p, baseline, dollar_year, method=method) for p in (*map(plain, laws), both)]
    names = ["First", "Second", "Third", *(f"{i}th" for i in range(4, len(laws) + 1))][:len(laws)]
    rows = [{"case": label, "upcs": r.counts["upcs"], **r.summary().loc["total", ["p5", "median", "p95"]]}
            for label, r in zip([f"{n} law alone" for n in names] + ["All together" if more else "Both together"], results)]
    return pd.DataFrame(rows)
