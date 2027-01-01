"""Unit costs: one formula reformulated, one label changed."""
from __future__ import annotations

import math

import numpy as np

from .params import inflate, load

ROLES = ("minor_nonfunctional", "minor_functional", "major")
SIZES = ("small", "medium", "large")
EXPANDED_SIZES = ("small", "lower_medium", "medium", "large")


def category_index(category: str) -> float:
    """Cost of a category relative to the UPC-weighted average category."""
    values = load()["categories"]["values"]
    if category not in values:
        raise ValueError(f"Unknown category {category!r}; expected one of {sorted(values)}")
    total = sum(v["upcs"] for v in values.values())
    average = sum(v["upcs"] * v["major_cost"] for v in values.values()) / total
    return values[category]["major_cost"] / average


def size_shares(split_medium: bool = False) -> dict[str, float]:
    """Share of formulas by firm size, smallest first."""
    p = load()["reformulation"]
    shares = dict(p["size_share"]["values"])
    if not split_medium:
        return {k: shares[k] for k in SIZES}
    shares["lower_medium"] = p["lower_medium"]["share"]
    shares["medium"] -= shares["lower_medium"]
    return {k: shares[k] for k in EXPANDED_SIZES}


def size_factor(role: str, size: str) -> float:
    values = load()["reformulation"]["size_factor"]["values"][role]
    if size == "lower_medium":
        return math.sqrt(values["small"] * values["medium"])
    if size not in values:
        raise ValueError(f"Unknown firm size {size!r}; expected one of {EXPANDED_SIZES}")
    return values[size]


def deadline_multiplier(months: int, size: str, share: float | np.ndarray = 1.0) -> float | np.ndarray:
    """How much more a recipe change costs with `months` to do it. `share` is how much of RTI's extra cost to charge."""
    p = load()["reformulation"]["short_deadline"]
    full = float(np.interp(months, p["months"], p["values"]["medium" if size == "lower_medium" else size]))
    return 1 + share * (full - 1)


def reformulation_cost(role: str, months: int, dollar_year: int, category: str | None = None,
                       size: str | None = None, deadline_share: float | np.ndarray = 1.0) -> float | np.ndarray:
    """Central one-time cost per formula. With no size, the average over RTI's three firm sizes."""
    p = load()["reformulation"]
    if role not in p["role_factor"]["values"]:
        raise ValueError(f"Unknown ingredient role {role!r}; expected one of {ROLES}")
    if size is None:
        return sum(share * reformulation_cost(role, months, dollar_year, category, k, deadline_share)
                   for k, share in size_shares().items())
    cost = inflate(p["blended_cost"]["value"], p["blended_cost"]["dollar_year"], dollar_year)
    cost *= p["role_factor"]["values"][role]
    if category is not None:
        cost *= category_index(category)
    return cost * size_factor(role, size) * deadline_multiplier(months, size, deadline_share)


def uncoordinated_share(months: int, private_label: bool, cycle: bool = False) -> float:
    """Share of label changes that cannot be folded into a planned redesign.

    The base is FDA's model. With `cycle`, the share is never less than the share of labels whose own
    two- to five-year redesign cycle falls after the deadline.
    """
    fda = _fda_uncoordinated_share(months, private_label)
    return max(fda, beyond_cycle(months)) if cycle else fda


def beyond_cycle(months: float) -> float:
    """Share of labels with no planned change before the deadline.

    Cycle lengths are spread evenly between two bounds, and each label is at a random point in its cycle.
    """
    p = load()["labeling"]["relabel_cycle_years"]
    low, high, years = p["low"], p["high"], months / 12
    middle = min(max(years, low), high)  # cycles shorter than this have all come round
    return 1 - (middle - low + years * math.log(high / middle)) / (high - low)


def _fda_uncoordinated_share(months: int, private_label: bool) -> float:
    zero_at = load()["labeling"]["uncoordinated_share"]["zero_at_months"]
    end = zero_at["private_label" if private_label else "branded"]
    if months <= 9:
        return 1.0
    return math.sqrt(max(0.0, end - months) / (end - 9))


def label_cost(kind: str, dollar_year: int, front: bool = False) -> tuple[float, float, float]:
    """(low, central, high) cost per UPC; kind is 'uncoordinated' or 'coordinated'.

    `front` is for a redesign of the front of the package, not a change to the small print.
    """
    p = (load()["front_label"] if front else load()["labeling"])[kind]
    return tuple(inflate(p[k], p["dollar_year"], dollar_year) for k in ("low", "value", "high"))


def products_on_market(meat: bool = True) -> dict[str, float]:
    """Products on the US market in each category: FDA's count, plus the meat foods that it leaves out."""
    more = load()["meat_foods"]["products"]
    return {c: v["upcs"] + (more.get(c, 0) if meat else 0) for c, v in load()["categories"]["values"].items()}


def sales_per_upc(category: str, dollar_year: int, retail: float | None = None) -> float:
    """Average annual manufacturer sales of one product.

    `retail` is yearly retail sales per product where known. Otherwise store sales in the
    group of categories are divided by the count of products. Store data miss some
    sales, so the engine then raises the result by `store_gap`.
    """
    p = load()["exit"]
    if retail is None:
        upcs = products_on_market()
        group = next(g for g in p["retail_sales"]["groups"] if category in g["categories"])
        retail = group["sales"] * 1e6 / sum(upcs[c] for c in group["categories"])
    return inflate(retail * p["manufacturer_share"]["value"], p["retail_sales"]["dollar_year"], dollar_year)


def store_count_ratio(category: str) -> float:
    """Products with store sales in 2025, as a multiple of the count from FDA and USDA."""
    upcs = products_on_market()
    for group in load()["store_counts"]["groups"]:
        if category in group["categories"]:
            return group["products"] / sum(upcs[c] for c in group["categories"])
    return 1.0


_GRID = np.linspace(-9, 9, 6001)
_CDF = np.array([0.5 * math.erfc(-x / math.sqrt(2)) for x in _GRID])


_PER_UNIT = (len(_GRID) - 1) / (_GRID[-1] - _GRID[0])
_RISE = np.append(np.diff(_CDF), 0.0)


def normal_cdf(x: np.ndarray | float) -> np.ndarray:
    # The grid is even, so the position can be worked out instead of searched for as np.interp does.
    position = np.clip((np.asarray(x, dtype=float) - _GRID[0]) * _PER_UNIT, 0, len(_GRID) - 1)
    below = position.astype(np.intp)
    return _CDF[below] + _RISE[below] * (position - below)


def _firms_in_tier(start: float, stop: float, link: float, points: int = 6) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Points along one tier of firms: where each sits, its share of products and its share of sales.

    Firms are ranked by size on a normal scale. The points follow Gauss-Legendre quadrature.
    """
    if start <= 0 and stop >= 1:  # one tier: firm size says nothing
        return np.zeros(1), np.ones(1), np.ones(1)
    low, high = np.interp([start, stop], _CDF, _GRID)
    low, high = max(low, -5.0), min(high, 5.0 + link)
    x, weight = np.polynomial.legendre.leggauss(points)
    at = (low + high) / 2 + x * (high - low) / 2
    products, sales = (weight * np.exp(-(at - shift)**2 / 2) for shift in (0.0, link))
    in_tier = [float(normal_cdf(high - shift) - normal_cdf(low - shift)) for shift in (0.0, link)]
    return at, products / products.sum() * (stop - start), sales / sales.sum() * in_tier[1]


def tier_spans(shares: dict[str, float]) -> dict[str, tuple[float, float]]:
    """Where each firm size starts and stops when all products are ranked by the size of their maker."""
    stops = np.minimum(np.cumsum(list(shares.values())), 1.0)
    return dict(zip(shares, zip([0.0, *stops[:-1]], stops)))


def relative_sales(shares: dict[str, float], link: float) -> dict[str, float]:
    """Sales of the average product at each firm size, relative to the average of all products."""
    sales = {k: _firms_in_tier(*span, link)[2].sum() for k, span in tier_spans(shares).items()}
    return {k: v / shares[k] / sum(sales.values()) for k, v in sales.items()}


def choose_by_size(tiers: list[tuple[float, list[tuple[np.ndarray, np.ndarray]]]], mean_value: np.ndarray,
                   spread: np.ndarray, retired: float = 0.0, link: float = 0.0,
                   spans: list[tuple[float, float]] | None = None) -> list[list[tuple[np.ndarray, np.ndarray, np.ndarray]]]:
    """Which response each product's owner picks, if every owner picks the cheapest.

    A response costs a fixed amount plus a share of what the product is worth. Worth is
    lognormal with the given mean and log standard deviation. `tiers` lists (share of
    products, [(fixed cost, share of worth), ...]) with the same responses in the same order,
    smallest firms first. Bigger firms' products tend to sell more: `link` is how far log sales rise
    with firm size, both on a normal scale. 0 means no link, and `spread` a perfect one.
    `spans` says where each tier sits among all products on the market, when the products in question
    come from some sizes of firm more than others. Without it, they mirror the market.
    `retired` is the share due to leave the market anyway, taken to be the lowest sellers.
    They cost nothing and are not counted under any response.
    Returns, for each tier and response, and averaged over all products in question: the share of
    products that take it, the fixed costs they pay, and what those products are worth.
    """
    mu = np.log(mean_value) - spread**2 / 2
    if spans is None:
        spans = list(tier_spans({i: share for i, (share, _) in enumerate(tiers)}).values())
    floor = np.interp(retired, _CDF, _GRID)
    out = []
    for (share, lines), (start, stop) in zip(tiers, spans):
        firms, products, sales = _firms_in_tier(start, stop, link)
        weight = share / (stop - start) if stop > start else 0.0
        pull = np.minimum(link / spread, 0.999) if firms.size > 1 else np.zeros_like(spread)
        rest = np.sqrt(1 - pull**2)  # spread of sales among firms of one size, relative to the whole
        responses = []
        for i, (fixed, slope) in enumerate(lines):
            # The worths at which this response beats every other one form a single interval.
            low, high = np.zeros_like(mean_value), np.full_like(mean_value, np.inf)
            for j, (other_fixed, other_slope) in enumerate(lines):
                if i == j:
                    continue
                gap = np.asarray(slope - other_slope, dtype=float)
                with np.errstate(divide="ignore", invalid="ignore"):
                    crossing = (other_fixed - fixed) / gap
                better = (fixed < other_fixed) | ((fixed == other_fixed) & (i < j))
                high = np.where(gap > 0, np.minimum(high, crossing), np.where((gap == 0) & ~better, 0.0, high))
                low = np.where(gap < 0, np.maximum(low, crossing), low)
            with np.errstate(divide="ignore"):
                a = np.clip((np.log(np.maximum(low, 0)) - mu) / spread, floor, _GRID[-1])
                b = np.maximum(np.clip((np.log(np.maximum(high, 0)) - mu) / spread, floor, _GRID[-1]), a)
            some = b > a
            taken, worth = np.zeros_like(mean_value), np.zeros_like(mean_value)
            if some.any() and weight > 0:
                for firm, of_products, of_sales in zip(firms, products * weight, sales * weight):
                    top, bottom = ((end[some] - pull[some] * firm) / rest[some] for end in (b, a))
                    shift = spread[some] * rest[some]
                    taken[some] += of_products * (normal_cdf(top) - normal_cdf(bottom))
                    worth[some] += of_sales * (normal_cdf(top - shift) - normal_cdf(bottom - shift))
            responses.append((taken, fixed * taken, mean_value * worth))
        out.append(responses)
    return out


def choose(*args, **kwargs) -> list[tuple[np.ndarray, np.ndarray, np.ndarray]]:
    """choose_by_size, added up over firm sizes."""
    return [tuple(sum(parts) for parts in zip(*tiers)) for tiers in zip(*choose_by_size(*args, **kwargs))]


def triangular_ppf(u: np.ndarray, bounds: tuple[float, float, float]) -> np.ndarray:
    """Turn uniform draws into triangular ones, so several quantities can share a draw."""
    low, mode, high = bounds
    if low == high:
        return np.full(np.shape(u), float(mode))
    split = (mode - low) / (high - low)
    left = low + np.sqrt(u * (high - low) * (mode - low))
    right = high - np.sqrt((1 - u) * (high - low) * (high - mode))
    return np.where(u < split, left, right)
