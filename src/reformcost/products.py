"""How many products does a policy touch?

Three routes:
* `from_ingredients` screens USDA ingredient lists for restricted substances and
  scales the affected share up to a count of products on the market.
* `from_limits` does the same for limits on a nutrient, using USDA label data.
* A policy file can instead state counts directly, for markets such as school
  meals that no open product database covers.
"""
from __future__ import annotations

import json
from collections.abc import Iterable
from functools import lru_cache
from importlib import resources

import numpy as np
import pandas as pd

from . import canada
from .costs import EXPANDED_SIZES, ROLES, products_on_market, size_shares
from .ingredients import CERTIFIED_COLORS, SUBSTANCES
from .params import load
from .upf import READINGS, change_needed, is_upf

PLEDGED_SUBSTANCES = frozenset(CERTIFIED_COLORS.values())  # pledges cover certified colors only
DYES = PLEDGED_SUBSTANCES | {"titanium_dioxide"}  # what dye_use_by_size.csv counts


@lru_cache(maxsize=1)
def prevalence_table() -> pd.DataFrame:
    path = resources.files("reformcost").joinpath("data/fdc_prevalence.csv")
    with path.open(encoding="utf-8") as handle:
        table = pd.read_csv(handle, keep_default_na=False)
    table["substances"] = [frozenset(filter(None, s.split(";"))) for s in table["substances"]]
    table["meat"] = table["meat"].astype(bool)
    return table


@lru_cache(maxsize=1)
def _file_by_maker() -> dict[str, float]:
    """Share of products posted since 2023 from each size of company."""
    table = prevalence_table()
    counts = table[table["vintage"] == "2023+"].groupby("maker")["upcs"].sum()
    return {k: counts[k] / counts.sum() for k in EXPANDED_SIZES}


def maker_mix(rows: pd.DataFrame, market: dict[str, float]) -> dict[str, float]:
    """Share of the products in `rows` made by each size of company.

    `market` is the split among all products on the market. USDA's file is weighted to match it, so a size
    of company gets more than its usual share only if the rule affects more of its products than of others'.
    """
    in_file = _file_by_maker()
    weighted = {k: rows[k].sum() * market[k] / in_file[k] for k in EXPANDED_SIZES}
    return {k: v / sum(weighted.values()) for k, v in weighted.items()}


@lru_cache(maxsize=1)
def dye_use_by_size() -> pd.DataFrame:
    """Share of branded products with a dye, for companies sized by number of products and by loan records."""
    with resources.files("reformcost").joinpath("data/dye_use_by_size.csv").open(encoding="utf-8") as handle:
        return pd.read_csv(handle).set_index("maker")


def _dye_weights(products: pd.DataFrame, dyed: np.ndarray, count: np.ndarray, keys: list[str]) -> np.ndarray:
    """How much each row counts toward its size of company, once dye use is measured by real size.

    Number of products is a loose guide to a company's size. Loan records show that small companies use dyes
    less than that guide suggests, so dyed brands move toward larger companies. Totals within `keys` stay the
    same. Loans cannot size the largest companies, so their rate is kept.
    """
    use = dye_use_by_size()
    factor = (use["by_loan"] / use["by_count"]).to_dict() | {"large": 1.0}
    moves = np.asarray(dyed, dtype=bool) & ~products["private_label"].to_numpy(dtype=bool)
    share = np.where(moves, products["maker"].map(factor).astype(float), 1.0)
    market, in_file = size_shares(split_medium=True), _file_by_maker()
    real = count * products["maker"].map({k: market[k] / in_file[k] for k in EXPANDED_SIZES}).astype(float).to_numpy()
    groups = products[keys].assign(moves=moves, before=real, after=real * share).groupby([*keys, "moves"])[["before", "after"]]
    total = groups.transform("sum")
    return count * share * np.where(moves, total["before"] / total["after"], 1.0)


def _stands_for(table: pd.DataFrame, listed: pd.Series | None = None) -> np.ndarray:
    """Products on the market that each row of USDA's file stands for.

    FDA's count leaves out meat foods, which USDA regulates, so those have a count of their own. `listed` is
    the number of products in each row, one if not given.
    """
    listed = pd.Series(1, index=table.index) if listed is None else listed
    fda, every = products_on_market(meat=False), products_on_market()
    category, meat = table["category"].astype(str), table["meat"].to_numpy(dtype=bool)
    universe = np.where(meat, category.map({c: every[c] - fda[c] for c in fda}), category.map(fda)).astype(float)
    return listed.to_numpy(dtype=float) * universe / listed.groupby([category, table["meat"]]).transform("sum").to_numpy(dtype=float)


def _share_of_category(out: pd.DataFrame, covers_meat: bool) -> pd.Series:
    # astype(float): with no matches, some pandas versions return the lookup as text.
    return out["upcs"].astype(float) / out["category"].map(products_on_market(covers_meat)).astype(float)


@lru_cache(maxsize=2)
def market_by_maker(covers_meat: bool = True) -> dict[str, dict[str, float]]:
    """Products on the market in each category, by size of company."""
    table = prevalence_table()
    table = table[table["vintage"] == "2023+"]
    table = table.assign(weight=_stands_for(table, table["upcs"]))[covers_meat | ~table["meat"]]
    counts = _count_makers(table, ["category"], "weight").set_index("category")
    return {c: {k: n * share for k, share in maker_mix(counts.loc[[c]], size_shares(split_medium=True)).items()}
            for c, n in products_on_market(covers_meat).items()}


@lru_cache(maxsize=None)
def sales_group_makers(category: str) -> dict[str, float]:
    """Share of products from each size of company, in the group of foods whose store sales set `category`'s average."""
    makers = market_by_maker()
    group = next(g["categories"] for g in load()["exit"]["retail_sales"]["groups"] if category in g["categories"])
    counts = {k: sum(makers[c][k] for c in group) for k in EXPANDED_SIZES}
    return {k: v / sum(counts.values()) for k, v in counts.items()}


def _count_makers(products: pd.DataFrame, keys: list[str], upcs: str | None = None) -> pd.DataFrame:
    """Products from each size of company, one column per size, by the given keys."""
    counts = [(products[upcs] if upcs else 1) * (products["maker"] == size) for size in EXPANDED_SIZES]
    return products[keys].assign(**dict(zip(EXPANDED_SIZES, counts))).groupby(keys, as_index=False).sum()


def _targets(substances: Iterable[str], already_banned: Iterable[str]) -> frozenset[str]:
    targets = frozenset(substances)
    if unknown := targets - set(SUBSTANCES):
        raise ValueError(f"Untracked substances {sorted(unknown)}; available: {sorted(SUBSTANCES)}")
    return targets - frozenset(already_banned)


def from_ingredients(substances: Iterable[str], already_banned: Iterable[str] = (),
                     vintage: str = "2023+", file_mix: bool = False, covers_meat: bool = True) -> pd.DataFrame:
    """Affected UPCs by category, split by private label and voluntary pledge.

    With `file_mix`, the total stays the same but is spread across categories the way the
    affected products are in USDA's file. Counts of all products give candy and desserts more weight
    than store data on dyed products support.
    """
    targets = _targets(substances, already_banned)

    table = prevalence_table()
    table = table[table["vintage"] == vintage]
    if table.empty:
        raise ValueError(f"No data for vintage {vintage!r}")
    table = table.assign(listed=table["upcs"], upcs=_stands_for(table, table["upcs"]))[covers_meat | ~table["meat"]]

    hits = table[[bool(s & targets) for s in table["substances"]]].copy()
    # A pledge to drop certified colors is baseline only if nothing else restricted remains.
    only_certified = hits["substances"].map(lambda s: (s & targets) <= PLEDGED_SUBSTANCES).astype(bool)
    hits["pledged"] = hits["dye_pledge"] & only_certified
    keys = ["category", "private_label", "pledged"]
    dyed = np.array([bool(s & targets & DYES) for s in hits["substances"]], dtype=bool)
    hits["by_size"] = _dye_weights(hits, dyed, hits["upcs"].to_numpy(dtype=float), keys)
    hits["meat_upcs"] = hits["upcs"] * hits["meat"]
    out = hits.groupby(keys, as_index=False)[["upcs", "meat_upcs", "listed"]].sum().merge(_count_makers(hits, keys, "by_size"), on=keys)
    out["share_of_category"] = _share_of_category(out, covers_meat)
    if file_mix and len(out):
        out["upcs"] = out["listed"] / out["listed"].sum() * out["upcs"].sum()
        out["meat_upcs"] = 0.0  # not known once the products are spread again
    return out


def recipes_per_family(limits: Iterable[dict] = (), substances: Iterable[str] = (), already_banned: Iterable[str] = ()) -> float:
    """Recipes a rule touches for each company and USDA food group it touches."""
    targets, table = _targets(substances, already_banned), nutrient_table()
    hit = pd.Series([bool(s & targets) for s in table["substances"]], index=table.index)
    if limits := tuple(limits):
        hit |= required_cut(limits) > 1e-4
    if not hit.any():
        return 1.0
    return table.loc[hit, "recipe"].nunique() / table.loc[hit, "family"].nunique()


NUTRIENTS = {"sodium_mg": "sodium", "added_sugars_g": "added sugars", "total_sugars_g": "total sugars",
             "saturated_fat_g": "saturated fat"}
DAILY_VALUES = {"sodium_mg": 2300, "added_sugars_g": 50, "saturated_fat_g": 20}  # 21 CFR 101.9(c)
# USDA food groups that are mostly the nutrient itself. No recipe change could bring them under a limit.
_SUGARS = ("Granulated, Brown & Powdered Sugar", "Honey", "Syrups & Molasses")
MOSTLY_THE_NUTRIENT = {
    "sodium_mg": ("Seasoning Mixes, Salts, Marinades & Tenderizers",),
    "added_sugars_g": _SUGARS, "total_sugars_g": _SUGARS,
    "saturated_fat_g": ("Butter & Spread", "Butter/Butter Substitutes", "Vegetable & Cooking Oils", "Fats Edible"),
}
BASES = ("serving", "100g", "100kcal")


@lru_cache(maxsize=1)
def nutrient_table() -> pd.DataFrame:
    """One row per product posted since 2023. Nutrients are per 100 g, or per 100 mL for liquids."""
    data = resources.files("reformcost").joinpath("data")
    with resources.as_file(data.joinpath("fdc_nutrients.csv.gz")) as path:
        table = pd.read_csv(path, dtype={"food": "category", "type": "category"})
    with data.joinpath("fdc_category_map.csv").open(encoding="utf-8") as handle:
        groups = pd.read_csv(handle).set_index("fdc_category")["model_category"]
    table["category"] = table["food"].astype(str).map(groups)
    table["private_label"] = table["private_label"].astype(bool)
    table["meat"] = table["meat"].astype(bool)
    table["stands_for"] = _stands_for(table)
    table["dye_pledge"] = table["dye_pledge"].astype(bool)
    lists = {s: frozenset(s.split(";")) for s in table["substances"].dropna().unique()}
    table["substances"] = [lists.get(s, frozenset()) for s in table["substances"]]
    reasons = {s: frozenset(s.split(";")) for s in table["triggers"].dropna().unique()}
    table["triggers"] = [reasons.get(s, frozenset()) for s in table["triggers"]]
    table["let_off"] = table["let_off"].astype(bool)
    return table


EVERY_PRODUCT = "every_product"
HIGH_IN_CANADA = "high_in_canada"
DEFINITIONS = (*READINGS, EVERY_PRODUCT, HIGH_IN_CANADA)


def _role_to_avoid_symbol(cuts: pd.DataFrame, table: pd.DataFrame) -> pd.Series:
    """Kind of change that would take a product under every one of Canada's thresholds: the hardest one counts."""
    level = np.max([_difficulty(cuts[nutrient], nutrient, table) for nutrient in cuts], axis=0)
    return pd.Series(np.array([None, *ROLES], dtype=object)[level], index=table.index)


def labeled_products(definition: str) -> pd.Series:
    """Which products a front-of-package label would go on."""
    table = nutrient_table()
    if definition == EVERY_PRODUCT:
        return pd.Series(True, index=table.index)
    if definition == HIGH_IN_CANADA:
        return (canada.required_cuts(table) > 0).any(axis=1)
    return pd.Series([is_upf(t, off, definition) for t, off in zip(table["triggers"], table["let_off"])], index=table.index)


def _over_definition(definition: str, smallest: int = 20) -> pd.DataFrame:
    """One row per product that needs a label."""
    table = nutrient_table()
    hit = labeled_products(definition)
    food = _food(table)
    by_food = hit.groupby(food).agg(["mean", "size"])
    least = load()["front_label"]["unlabeled_share_needed"]["value"]
    share = food.map(by_food["mean"]).astype(float)
    # Too few products to judge: go by the category.
    judged = share.where(food.map(by_food["size"]) >= smallest, table["category"].map(hit.groupby(table["category"]).mean()).astype(float))
    if definition == EVERY_PRODUCT:
        role = pd.Series("major", index=table.index)
    elif definition == HIGH_IN_CANADA:
        role = _role_to_avoid_symbol(canada.required_cuts(table), table)
    else:
        kinds = {t: change_needed(t, definition) for t in set(table["triggers"])}
        role = table["triggers"].map(kinds)
    return table.loc[hit, ["category", "private_label", "meat", "stands_for", "maker", "company"]].assign(
        role=role[hit], can_change=judged[hit] <= 1 - least, labeled=share[hit], pledged=False)


@lru_cache(maxsize=8)
def from_definition(definition: str, covers_meat: bool = True) -> pd.DataFrame:
    """UPCs that need a label, by category, private label, kind of change and whether a change could work.

    `can_change` is false for foods in which hardly any product avoids the label today, such as
    cookies when sugar counts. `labeled` is the average share of labeled products among those
    sold as the same food.
    """
    over = _over_definition(definition)
    over = over[covers_meat | ~over["meat"]]
    keys = ["category", "private_label", "role", "can_change", "pledged"]
    over = over.assign(meat_upcs=over["stands_for"] * over["meat"])
    out = over.groupby(keys, as_index=False).agg(upcs=("stands_for", "sum"), meat_upcs=("meat_upcs", "sum"), labeled=("labeled", "mean"))
    out = out.merge(_count_makers(over, keys, "stands_for"), on=keys)
    return out.assign(share_of_category=_share_of_category(out, covers_meat))


def _matched(table: pd.DataFrame, foods: Iterable[str]) -> pd.Series:
    """Which of the named foods each product falls under, if any.

    A product's finer type is tried first, then its USDA group, then its model category.
    """
    foods = set(foods)
    known = set(table["category"]) | set(table["food"].cat.categories) | set(table["type"].cat.categories)
    if unknown := foods - known:
        raise ValueError(f"Unknown foods {sorted(unknown)}; see data/fdc_category_map.csv and food_types.py")
    out = pd.Series(None, index=table.index, dtype=object)
    for column in ("category", "food", "type"):
        names = table[column].astype(object)
        out = out.where(~names.isin(foods), names)
    return out


def _cap_for_mean(amounts: np.ndarray, target: float) -> float:
    """The lowest cap that brings the average down to the target if every product above it is cut to it."""
    if amounts.mean() <= target:
        return np.inf
    ordered = np.sort(amounts)
    below = np.concatenate([[0], np.cumsum(ordered)])[:-1]  # total of the products under each one
    left = len(ordered) - np.arange(len(ordered))
    caps = (target * len(ordered) - below) / left
    return float(caps[np.argmax(caps <= ordered)])


def required_cut(limits: Iterable[dict]) -> pd.Series:
    """Share of a nutrient each product must lose to meet every limit; the largest one counts.

    0 means it already complies. Products that cannot be judged, because the serving size
    or calories are missing, are treated as complying.
    """
    table = nutrient_table()
    cut = np.zeros(len(table))
    for limit in limits:
        nutrient, per = limit["nutrient"], limit.get("per", "serving")
        if nutrient not in NUTRIENTS:
            raise ValueError(f"Unknown nutrient {nutrient!r}; available: {sorted(NUTRIENTS)}")
        if per not in BASES:
            raise ValueError(f"per must be one of {BASES}")
        if ("max" in limit) == ("max_by_food" in limit):
            raise ValueError("Give each limit either max or max_by_food")
        amount = table[nutrient]
        if per == "serving":
            amount = amount * table["serving"] / 100
        elif per == "100kcal":
            amount = amount / table["kcal"].where(table["kcal"] > 0) * 100
        if "max" in limit:
            ceiling = pd.Series(float(limit["max"]), index=table.index)
            if limit.get("foods"):
                ceiling = ceiling.where(_matched(table, limit["foods"]).notna())
        else:  # a food set to None is exempt
            ceilings = {k: np.inf if v is None else float(v) for k, v in limit["max_by_food"].items()}
            matched = _matched(table, ceilings)
            ceiling = matched.map(ceilings).astype(float)
            for food, target in limit.get("mean_by_food", {}).items():
                # An average can be met in many ways. Cutting only the highest products touches the fewest.
                inside = (matched == food) & amount.notna()
                if inside.any():
                    capped = np.fmin(amount[inside], ceiling[inside]).to_numpy()
                    ceiling[inside] = np.fmin(ceiling[inside], _cap_for_mean(capped, target))
        if limit.get("exempt"):
            ceiling = ceiling.mask(_matched(table, limit["exempt"]).notna())
        if (ceiling < 0).any():
            raise ValueError("Limits cannot be negative")
        cut = np.fmax(cut, (1 - ceiling / amount.where(amount > 0)).to_numpy())
    return pd.Series(cut, index=table.index)


SALT_PER_SODIUM = 2.54


def _peer_multiple(cut: pd.Series, nutrient: str, food: pd.Series, table: pd.DataFrame, smallest: int = 20) -> np.ndarray:
    """How much would have to be possible, given what similar products already do, for each product to meet a limit.

    If 20% of a food's products meet the limit today, a multiple of 1 means that 20% of the
    rest could follow, and a multiple of 5 that all could. Products needing the smallest cuts go
    first. 0 means the cut is small enough to work anywhere, and infinity that no product of the
    kind meets the limit today. Foods with fewer than `smallest` products are judged by their category.
    """
    over = cut > 1e-4
    group = food.where(food.map(food.value_counts()).astype(float) >= smallest, table["category"].astype(object))
    count = over.groupby(group).transform("sum")
    # Share of the food's over-limit products that need no bigger cut than this one.
    share_before = (cut.where(over).groupby(group).rank(method="average") - 0.5) / count.where(count > 0)
    meets = 1 - over.groupby(group).transform("mean")
    multiple = np.where(meets > 0, share_before / meets.where(meets > 0), np.inf)
    multiple = np.where(over, multiple, 0.0)
    small = load()["technical_limit"]["small_cut"][nutrient]
    return np.where(cut <= small, 0.0, multiple)


def _food(table: pd.DataFrame) -> pd.Series:
    return table["type"].astype(object).fillna(table["food"].astype(object))


def multiple_needed(limits: Iterable[dict]) -> pd.Series:
    """See _peer_multiple. With several limits, the hardest one counts.

    Targets for an average are left out. They can be met by many small cuts, so no single
    product has to make one that is out of reach.
    """
    table = nutrient_table()
    food = _food(table)
    worst = np.zeros(len(table))
    for limit in limits:
        limit = {k: v for k, v in limit.items() if k != "mean_by_food"}
        worst = np.maximum(worst, _peer_multiple(required_cut([limit]), limit["nutrient"], food, table))
    return pd.Series(worst, index=table.index)


def hardest_foods(limits: Iterable[dict], multiple: float | None = None) -> list[str]:
    """Foods with the most products that could not meet the limits, largest first."""
    if multiple is None:
        multiple = load()["technical_limit"]["peer_multiple"]["value"]
    limits = list(limits)
    stuck = (multiple_needed(limits) > multiple) & (required_cut(limits) > 1e-4)
    count = stuck.groupby(_food(nutrient_table())).sum().sort_values(ascending=False)
    return list(count[count > 0].index)


def _difficulty(cut: pd.Series, nutrient: str, table: pd.DataFrame) -> np.ndarray:
    """0 for products that comply, then 1 to 3 for the roles in order."""
    steps = load()["nutrient_cut"]
    easy, functional = steps["easy_up_to"], steps["functional_up_to"][nutrient]
    if nutrient in ("added_sugars_g", "total_sugars_g"):
        bulk = steps["sugar_as_bulk"]
        inside = table["category"].isin(bulk["categories"])
        easy, functional = np.where(inside, bulk["easy_up_to"], easy), np.where(inside, bulk["functional_up_to"], functional)
    # A hundredth of a percent of slack keeps rounded label values at the limit from counting.
    return np.select([cut <= 1e-4, cut <= easy, cut <= functional], [0, 1, 2], 3)


def _extra_per_gram(kind: str, category: str) -> np.ndarray:
    """Added ingredient cost for each gram of a nutrient removed, as a share of a food's price: low, central, high."""
    p = load()["ongoing"]["nutrients"]
    ends = ("low", "value", "high")
    if kind == "sodium":
        extra = [SALT_PER_SODIUM * p[kind]["salt_price"]["value"] * (p[kind]["substitute_multiple"][k] - 1) for k in ends]
    elif kind == "saturated_fat":
        fats = [p[kind]["added_cost"][fat] for fat in p[kind]["fat_in"][category]]
        extra = [sum(fat[k] for fat in fats) / len(fats) for k in ends]
    elif category in p["sugar"]["sweetness_only"]["categories"]:
        extra = [0.0, 0.0, 0.0]
    else:
        extra = [p["sugar"]["added_cost"][k] for k in ends]
    price = p["food_price_changes"].get(kind, {}).get(category, p["food_price"]["value"][category])
    return np.array(extra) / 1000 / price


def grams_removed(limits: Iterable[dict]) -> pd.DataFrame:
    """Grams of sodium, sugar and saturated fat that must come out of a kilogram of each product."""
    table, limits = nutrient_table(), list(limits)

    def grams(nutrient: str) -> np.ndarray:
        cut = required_cut([limit for limit in limits if limit["nutrient"] == nutrient])
        return np.nan_to_num(cut * table[nutrient]) * (0.01 if nutrient.endswith("_mg") else 10)

    return pd.DataFrame({
        "sodium": grams("sodium_mg"),
        "sugar": np.maximum(grams("added_sugars_g"), grams("total_sugars_g")),  # the same sugar, counted once
        "saturated_fat": grams("saturated_fat_g"),
    }, index=table.index)


def yearly_cost_shares(limits: Iterable[dict]) -> dict[tuple[str, str], tuple[float, float, float]]:
    """Added yearly cost of nutrient limits as a share of makers' sales, by category and kind of change.

    Each is low, central, high. The median product stands for its group, because a few
    labels carry impossible values.
    """
    return dict(_yearly_cost_shares(json.dumps(list(limits), sort_keys=True)))


@lru_cache(maxsize=16)
def _yearly_cost_shares(limits_json: str) -> dict[tuple[str, str], tuple[float, float, float]]:
    table, limits = nutrient_table(), json.loads(limits_json)
    level = _hardest_change(limits, table)
    over = level > 0
    shares = _ingredient_shares(grams_removed(limits)[over], table["category"][over].astype(str))
    other = load()["ongoing"]["nutrients"]["other"]
    return _typical_shares(shares, table["category"][over], np.array(ROLES)[level[over] - 1], other)


def _ingredient_shares(removed: pd.DataFrame, category: pd.Series) -> np.ndarray:
    """Cost of replacing the grams removed, as a share of each product's price: low, central, high."""
    shares = np.zeros((len(removed), 3))
    for kind in removed:
        rates = {c: _extra_per_gram(kind, c) for c in category.unique()}
        shares += removed[kind].to_numpy()[:, None] * np.array([rates[c] for c in category]).reshape(-1, 3)
    return shares


def _typical_shares(shares: np.ndarray, category: pd.Series, role: np.ndarray, other: dict) -> dict[tuple[str, str], tuple[float, float, float]]:
    """The median product of each category and kind of change, plus a flat allowance."""
    middle = pd.DataFrame(shares).groupby([category.astype(str).to_numpy(), role]).median()
    return {key: tuple(float(x) + other[end][key[1]] for x, end in zip(row, ("low", "value", "high")))
            for key, row in zip(middle.index, middle.to_numpy())}


@lru_cache(maxsize=8)
def label_yearly_shares(definition: str) -> dict[tuple[str, str], tuple[float, float, float]]:
    """Added yearly cost of a recipe that escapes a front-of-package label, by category and kind of change.

    Only products that could escape it count. For Canada's symbol, it is the cost of what must come out. For
    ultra-processed foods, it is the cost of replacing all added sugar, where sugar counts, plus a flat share
    for the other ingredients that have to go.
    """
    if definition == EVERY_PRODUCT:
        return {}
    table, over = nutrient_table(), _over_definition(definition)
    over = over[over["can_change"]]
    rows = table.loc[over.index]
    if definition == HIGH_IN_CANADA:
        cuts = canada.required_cuts(table).loc[over.index]
        removed = pd.DataFrame({
            "sodium": np.nan_to_num(cuts["sodium_mg"] * rows["sodium_mg"]) * 0.01,
            "sugar": np.nan_to_num(cuts["total_sugars_g"] * rows["total_sugars_g"]) * 10,
            "saturated_fat": np.nan_to_num(cuts["saturated_fat_g"] * rows["saturated_fat_g"]) * 10}, index=rows.index)
        other = load()["ongoing"]["nutrients"]["other"]
    else:
        sugar_counts = np.array(["sugar" in t & READINGS[definition] for t in rows["triggers"]], dtype=bool)
        removed = pd.DataFrame({"sugar": np.nan_to_num(rows["added_sugars_g"].to_numpy(dtype=float)) * 10 * sugar_counts}, index=rows.index)
        other = {end: dict.fromkeys(ROLES, 0.0) for end in ("low", "value", "high")}
    shares = _ingredient_shares(removed, rows["category"].astype(str))
    if definition != HIGH_IN_CANADA:
        flat = load()["ongoing"]["cost_share"]
        # The flat share for a major change is itself mostly the cost of replacing sugar, so it is not added to that cost.
        alone = np.where((removed["sugar"] > 0) & (over["role"] == "major"), "minor_functional", over["role"])
        shares += np.array([[flat[end][role] for end in ("low", "value", "high")] for role in alone]).reshape(-1, 3)
    return _typical_shares(shares, rows["category"], over["role"].to_numpy(), other)


def _hardest_change(limits: Iterable[dict], table: pd.DataFrame) -> np.ndarray:
    """0 for products that meet every limit, then 1 to 3 for the hardest change each needs."""
    level = np.zeros(len(table), dtype=int)
    for limit in limits:
        level = np.maximum(level, _difficulty(required_cut([limit]), limit["nutrient"], table))
    return level


def from_limits(limits: Iterable[dict], substances: Iterable[str] = (), already_banned: Iterable[str] = (),
                ban_role: str = "minor_functional", covers_meat: bool = True) -> pd.DataFrame:
    """UPCs over a nutrient limit, by category, private label and difficulty of the change.

    `substances` adds a ban, counting products that break either rule once. A product that
    needs several changes gets the hardest of them. `needed` lists, for the products in a
    row, how hard the limit is to reach at all (see multiple_needed).
    """
    return _from_limits(json.dumps(list(limits), sort_keys=True), tuple(substances), tuple(already_banned), ban_role, covers_meat).copy()


def _over_limits(limits: list[dict], substances: Iterable[str], already_banned: Iterable[str], ban_role: str) -> pd.DataFrame:
    """One row per product over a limit or with a banned substance."""
    table = nutrient_table()
    level = _hardest_change(limits, table)
    over_limit = level > 0
    if targets := _targets(substances, already_banned):
        banned = np.array([bool(s & targets) for s in table["substances"]])
        only_certified = np.array([(s & targets) <= PLEDGED_SUBSTANCES for s in table["substances"]])
        level = np.maximum(level, banned * (ROLES.index(ban_role) + 1))
        pledged = banned & only_certified & table["dye_pledge"].to_numpy() & ~over_limit
        dyed = ~over_limit & np.array([bool(s & targets & DYES) for s in table["substances"]])
    else:
        pledged = dyed = np.zeros(len(table), dtype=bool)
    over = table.loc[level > 0, ["category", "private_label", "meat", "stands_for", "maker", "company"]]
    return over.assign(role=np.array(ROLES)[level[level > 0] - 1], pledged=pledged[level > 0], dyed=dyed[level > 0],
                       needed=multiple_needed(limits)[level > 0])


@lru_cache(maxsize=16)
def _from_limits(limits_json: str, substances: tuple[str, ...], already_banned: tuple[str, ...], ban_role: str,
                 covers_meat: bool) -> pd.DataFrame:
    over = _over_limits(json.loads(limits_json), substances, already_banned, ban_role)
    over = over[covers_meat | ~over["meat"]]
    keys = ["category", "private_label", "role", "pledged"]
    over = over.assign(by_size=_dye_weights(over, over["dyed"].to_numpy(), over["stands_for"].to_numpy(), keys), meat_upcs=over["stands_for"] * over["meat"])
    out = over.groupby(keys, as_index=False).agg(
        upcs=("stands_for", "sum"), meat_upcs=("meat_upcs", "sum"), needed=("needed", lambda x: tuple(np.sort(x)))).merge(_count_makers(over, keys, "by_size"), on=keys)
    return out.assign(share_of_category=_share_of_category(out, covers_meat))


def affected_products(policy) -> pd.DataFrame:
    """One row per product a policy touches, on the same rules as the counts: category, kind of change
    and company, whether a pledge already covers it, and what decides if a recipe change can work.
    """
    if policy.definition:
        over = _over_definition(policy.definition)
    elif policy.limits:
        over = _over_limits(list(policy.active_limits), policy.substances, policy.already_banned, policy.ban_role)
    else:
        over = _over_limits([], policy.substances, policy.already_banned, policy.ingredient_role)
    if policy.ingredient_role != "by_cut":
        over = over.assign(role=policy.ingredient_role)
    if policy.role_mix:
        # The mix does not say which products are hard, so they are picked at random, the same way every time.
        kinds, shares = zip(*policy.role_mix.items())
        over = over.assign(role=np.random.default_rng(0).choice(kinds, size=len(over), p=shares))
    return over[policy.covers_meat | ~over["meat"]]
