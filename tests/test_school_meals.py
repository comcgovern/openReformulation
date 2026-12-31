"""USDA's December 2026 proposed school meals rule: several limits in one market, with different deadlines."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

from reformcost import Policy, estimate, load_policy, sensitivity
from reformcost.params import load

SUGAR, GRAIN = "Grain foods over the sugar limit", "Other grain foods with refined flour"
FRIED = "Breaded chicken and turkey"


@pytest.fixture(scope="module")
def rule():
    return load_policy("school_meals_2026")


def one(name="a", **more):
    return {"name": name, "category": "Bakery", "formulas": {"n": [100, 100, 100]}} | more


def cost(*groups, months=31, **kwargs):
    policy = Policy(name="t", compliance_months=months, ingredient_role="major", product_groups=groups)
    return np.median(estimate(policy, draws=2000, **kwargs).draws["total"])


def test_sources_exist(rule):
    assert not set(rule.sources) - set(load()["sources"])


@pytest.mark.parametrize("method", ("fda", "expanded"))
def test_earlier_deadline_is_the_same_as_a_shorter_one(method):
    assert cost(one(months_earlier=12), method=method) == pytest.approx(cost(one(), months=19, method=method))
    assert cost(one(months_earlier=12), method=method) > cost(one(), method=method)


def test_groups_keep_their_own_deadlines():
    early, late = one("early", months_earlier=19), one("late")
    policy = Policy(name="t", compliance_months=31, ingredient_role="major", product_groups=(early, late))
    assert policy.months_by_group == {"early": 12, "late": 31}
    unit = estimate(policy, draws=2000).by_group.set_index("group")["unit_cost"]
    assert unit["early"] > unit["late"]


def test_deadline_never_falls_below_a_month():
    assert Policy(name="t", compliance_months=6, ingredient_role="major",
                  product_groups=(one(months_earlier=24),)).months_by_group == {"a": 1}
    with pytest.raises(ValueError):
        Policy(name="t", compliance_months=6, ingredient_role="major", product_groups=(one(months_earlier=-1),))


def test_deadlines_follow_the_rule(rule):
    """July 2027, 2028 and 2029, counted from the December 2026 proposal."""
    months = rule.months_by_group
    assert months[SUGAR] == 19 and months[GRAIN] == months[FRIED] == 31
    assert months["Yogurt with sugar substitutes"] == 7


def test_independent_usda_reformulation_cost():
    """USDA put 58.7 grain recipes at $12.1M, from $3.4M to $26.7M. It used FDA's older cost model from 2002."""
    recipes = one(formulas={"n": [58.7] * 3}, recipes_per_product=[1, 1, 1])
    policy = Policy(name="t", compliance_months=36, ingredient_role="major", label_change=False, product_groups=(recipes,))
    low, mid, high = estimate(policy).draws["total"].quantile([0.05, 0.5, 0.95]) / 1e6
    assert low < 12.1 < high and 3.4 < mid < 26.7


def test_whole_grain_cost_fits_school_bids(rule):
    """The high end is the middle gap between white and half whole grain. The center sits inside the half to 100% gaps."""
    path = Path(__file__).parents[1] / "scripts" / "school_bread_prices.py"
    spec = importlib.util.spec_from_file_location("school_bread_prices", path)
    bids = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bids)
    low, center, high = next(g for g in rule.product_groups if g["name"] == GRAIN)["ongoing_cost_share"]
    assert high == pytest.approx(np.median(bids.gaps(bids.WHITE_TO_HALF)), abs=0.01)
    assert min(bids.gaps(bids.HALF_TO_WHOLE)) < low < center < np.median(bids.gaps(bids.HALF_TO_WHOLE))


def test_most_sales_survive_where_a_recipe_change_works(rule):
    table = estimate(rule, draws=3000).by_group.set_index("group")
    assert (table.loc[[SUGAR, GRAIN], "share_of_sales_dropped"] < 0.25).all()
    assert (table.loc[["Fried chips", "Ice cream and other frozen desserts"], "share_of_sales_dropped"] > 0.5).all()


def test_fried_foods_are_replaced_not_reformulated(rule):
    """The cost is lost profit, so it falls as companies win back more sales. It becomes recipe work if the food can change."""
    foods = tuple(g for g in rule.product_groups if g.get("replaced"))
    assert len(foods) == 5 and FRIED in {g["name"] for g in foods}

    def draws(**more):
        groups = tuple({k: v for k, v in (g | more).items() if v is not None} for g in foods)
        return estimate(rule.with_(product_groups=groups), draws=3000).draws.median()

    base, changed = draws(), draws(cannot_change=None)
    assert base["lost_products"] > 5 * base["reformulation"]
    assert changed["reformulation"] > changed["lost_products"]
    kept = [draws(sales_kept_on_exit=[k] * 3)["total"] for k in (0.25, 0.5, 0.8)]
    assert kept == sorted(kept, reverse=True)


def test_no_product_is_in_two_groups(rule):
    """Grain foods are split at the sugar limit, so the two groups cannot exceed the grain foods in the file (913)."""
    groups = {g["name"]: g for g in rule.product_groups}
    counts = [next(iter(groups[n]["formulas"].values()))[1] for n in (SUGAR, GRAIN)]
    assert sum(counts) <= 913


def test_schools_must_buy_something_else(rule):
    """A group's own share of sales lost to the industry moves profit between companies. It changes nothing else."""
    general = tuple({k: v for k, v in g.items() if k != "lost_to_industry"} for g in rule.product_groups)
    own, usual = (estimate(p, draws=3000).draws for p in (rule, rule.with_(product_groups=general)))
    assert own["lost_products"].median() < 0.6 * usual["lost_products"].median()
    assert own["reformulation"].equals(usual["reformulation"]) and own["ongoing"].equals(usual["ongoing"])
    both = [d["lost_products"] + d["won_by_rivals"] for d in (own, usual)]
    assert (abs(both[0] - both[1]) < 1).all()
    with pytest.raises(ValueError, match="lost_to_industry"):
        rule.with_(product_groups=(rule.product_groups[0] | {"lost_to_industry": [0.5, 0.1, 0.3]},))


def test_sensitivity_covers_this_rule(rule):
    """Deadlines too short for the earliest foods are skipped, and each food's own settings are tested at both ends."""
    assert rule.shortest_deadline == 25
    foods = tuple(g for g in rule.product_groups if g["name"] in (GRAIN, FRIED, "Fried chips"))
    table = sensitivity(rule.with_(product_groups=foods)).set_index("case")["median"]
    assert "Compliance period: 12 months" in table  # these three share the last deadline
    ends = lambda label: (table[f"{label}: low end"], table[f"{label}: high end"])
    base = table["Base case"]
    low, high = ends("Share of dropped sales no competitor wins")
    assert low < base < high
    low, high = ends("Sales companies keep after dropping a product, set by food")
    assert low > base > high
    assert "Products that no recipe change can fix, set by food: high end" in table
    assert "Yearly cost of new recipes, set by food: high end" in table


def test_sensitivity_skips_deadlines_that_are_too_short(rule):
    late = Policy(name="t", compliance_months=31, ingredient_role="major", product_groups=(one("a", months_earlier=24), one("b")))
    cases = set(sensitivity(late)["case"])
    assert "Compliance period: 36 months" in cases
    assert not {"Compliance period: 12 months", "Compliance period: 24 months"} & cases
