import numpy as np
import pytest

from reformcost import Policy, costs, estimate, load_policy, products, sensitivity
from reformcost.params import inflate, load

POLICIES = ("hr5027_food_dyes", "school_added_sugars_2024")


@pytest.fixture(scope="module")
def dyes():
    return load_policy("hr5027_food_dyes")


def median(policy, **kwargs):
    return estimate(policy, **kwargs).summary().loc["total", "median"]


@pytest.mark.parametrize("name", POLICIES)
def test_policies_cite_known_sources(name):
    policy = load_policy(name)
    assert policy.sources
    assert set(policy.sources) <= set(load()["sources"])


def test_every_parameter_source_exists():
    known = set(load()["sources"])

    def walk(node):
        if isinstance(node, dict):
            if "source" in node:
                assert node["source"] in known, node
                assert node.get("grade") in set("ABCD"), node
            for child in node.values():
                walk(child)

    walk({k: v for k, v in load().items() if k != "sources"})


@pytest.mark.parametrize("name", POLICIES)
def test_result_is_reproducible_and_adds_up(name):
    a, b = estimate(load_policy(name)), estimate(load_policy(name))
    assert a.draws.equals(b.draws)
    parts = a.draws[["reformulation", "labeling", "lost_products"]].sum(axis=1)
    assert np.allclose(parts, a.draws["total"])
    assert (a.draws >= -1e-6).all().all()


def test_hand_calculation():
    """One group, no uncertainty in counts, compared with arithmetic done here."""
    policy = Policy(name="t", compliance_months=36, ingredient_role="major", label_change=False,
                    product_groups=({"name": "g", "category": "Dairy", "formulas": {"count": [10, 10, 10]}},))
    draws = estimate(policy, dollar_year=2024, method="fda", draws=50_000).draws["total"]
    index = load()["categories"]["values"]
    average = sum(v["upcs"] * v["major_cost"] for v in index.values()) / sum(v["upcs"] for v in index.values())
    unit = 530_000 * 2.22 * index["Dairy"]["major_cost"] / average
    assert draws.mean() == pytest.approx(10 * unit * (0.476 + 1 + 1.8) / 3, rel=0.01)


@pytest.mark.parametrize("name", POLICIES)
def test_directions(name):
    policy = load_policy(name)
    base = median(policy)
    assert median(policy, baseline="gross") > base
    assert median(policy.with_(compliance_months=36)) < base
    assert median(policy.with_(ingredient_role="minor_nonfunctional")) < base
    assert median(policy, dollar_year=2020) < base


def test_expanded_method_never_costs_more(dyes):
    fda, expanded = estimate(dyes, method="fda"), estimate(dyes, method="expanded")
    assert (expanded.draws["total"] <= fda.draws["total"] + 1e-6).all()
    assert fda.counts["dropped"] == 0


def test_school_exit_depends_on_school_market_size():
    """A product that sells less in the regulated market is less worth fixing."""
    policy = load_policy("school_added_sugars_2024")
    assert estimate(policy, method="fda").counts["dropped"] == 0

    def scaled(k):
        return policy.with_(product_groups=tuple(
            g | {"annual_sales": g["annual_sales"] | {"Scale": [k, k, k]}} for g in policy.product_groups))

    small, base, large = (estimate(scaled(k)).by_group.set_index("group") for k in (0.1, 1, 10_000))
    assert (small["share_dropped"] > base["share_dropped"]).all()
    assert (large["share_dropped"] < 0.05).all()
    assert (small["total"] < base["total"]).all()
    assert np.allclose(large["breakeven_sales"], base["breakeven_sales"])


def test_factor_named_twice_uses_one_draw():
    """Share over the limit scales counts and sales alike, so sales per product must not move with it."""
    group = {"name": "g", "category": "Dairy", "size": "medium",
             "formulas": {"count": [10, 10, 10], "share": [0.1, 0.5, 0.9]},
             "annual_sales": {"dollars": [1e7, 1e7, 1e7], "share": [0.1, 0.5, 0.9]}}
    from reformcost.engine import _groups
    policy = Policy(name="t", compliance_months=36, ingredient_role="major", product_groups=(group,))
    *_, upcs, formulas, sales = next(_groups(policy, "gross", 2025, np.random.default_rng(0), 1000))
    assert np.allclose(sales, 1e7 / 10 * formulas / upcs)


def test_group_without_sales_has_no_exit():
    group = {"name": "g", "category": "Dairy", "formulas": {"count": [10, 10, 10]}}
    policy = Policy(name="t", compliance_months=36, ingredient_role="major", product_groups=(group,))
    assert estimate(policy).counts["dropped"] == 0


def test_already_banned_substances_do_not_count():
    red_3 = products.from_ingredients(["red_3"], already_banned=["red_3"])
    assert red_3.empty
    more = products.from_ingredients(["red_40", "red_3"])["upcs"].sum()
    less = products.from_ingredients(["red_40", "red_3"], already_banned=["red_3"])["upcs"].sum()
    assert less < more


def test_exit_limits():
    """Free compliance: nothing dropped. Unaffordable compliance: everything is."""
    value, spread = np.array([1e6]), np.array([1.6])
    spend, lost, dropped = costs.cost_with_exit([(1.0, np.array([1e-3]))], value, spread)
    assert dropped[0] < 1e-6 and spend[0] == pytest.approx(1e-3, rel=1e-3)
    spend, lost, dropped = costs.cost_with_exit([(1.0, np.array([1e14]))], value, spread)
    assert dropped[0] > 0.999 and lost[0] == pytest.approx(1e6, rel=1e-3)


def test_exit_matches_simulation():
    rng = np.random.default_rng(1)
    value, spread = 1e6, 1.6
    z = np.sort(rng.standard_normal(400_000))
    worth = np.exp(np.log(value) - spread**2 / 2 + spread * z)
    cost = np.where(np.arange(z.size) < 0.3 * z.size, 2e4, 5e5)
    keep = worth >= cost
    spend, lost, dropped = costs.cost_with_exit(
        [(0.3, np.array([2e4])), (0.7, np.array([5e5]))], np.array([value]), np.array([spread]))
    assert spend[0] == pytest.approx((cost * keep).mean(), rel=0.01)
    assert lost[0] == pytest.approx((worth * ~keep).mean(), rel=0.02)
    assert dropped[0] == pytest.approx((~keep).mean(), abs=0.005)


def test_inflation():
    assert inflate(100, 2020, 2020) == 100
    with pytest.raises(ValueError):
        inflate(1, 2020, 1990)


@pytest.mark.parametrize("bad", [
    dict(ingredient_role="huge"), dict(compliance_months=0), dict(substances=()), dict(repeat_cost_share=2),
])
def test_bad_policies_rejected(dyes, bad):
    with pytest.raises(ValueError):
        dyes.with_(**bad)


def test_unknown_substance_rejected(dyes):
    with pytest.raises(ValueError, match="Untracked"):
        estimate(dyes.with_(substances=("sugar",)))


def test_annualized_zero_and_positive_rates(dyes):
    result = estimate(dyes)
    assert result.annualized(0.0)["median"] == pytest.approx(result.summary().loc["total", "median"] / 10)
    assert result.annualized(0.07)["median"] > result.annualized(0.03)["median"]


def test_sensitivity_has_base_first(dyes):
    assert sensitivity(dyes)["case"].iloc[0] == "Base case"
