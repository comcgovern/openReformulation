"""California's law on ultra-processed school foods: a mix of difficulties in one group, in one state's schools."""
import numpy as np
import pytest

from reformcost import Policy, estimate, load_policy
from reformcost.params import load


@pytest.fixture(scope="module")
def rule():
    return load_policy("ca_ab1264_schools")


def one(**more):
    return {"name": "a", "category": "Bakery", "formulas": {"n": [100, 100, 100]}} | more


def total(**more):
    policy = Policy(name="t", compliance_months=48, ingredient_role="major", product_groups=(one(**more),))
    return estimate(policy, draws=500).draws["total"].to_numpy()


def test_sources_exist(rule):
    assert not set(rule.sources) - set(load()["sources"])


def test_a_mix_is_the_weighted_sum_of_its_levels():
    mixed = total(roles={"minor_functional": 0.25, "major": 0.75})
    assert np.allclose(mixed, 0.25 * total(role="minor_functional") + 0.75 * total(role="major"))


def test_a_mix_keeps_the_count_of_products():
    policy = Policy(name="t", compliance_months=48, ingredient_role="major", product_groups=(one(roles={"minor_functional": 0.25, "major": 0.75}),))
    assert estimate(policy, draws=200).counts["formulas"] == pytest.approx(100)


@pytest.mark.parametrize("bad", [{"roles": {"major": 0.9}}, {"roles": {"huge": 1.0}}, {"roles": {}},
                                 {"roles": {"major": 1.0}, "role": "major"}, {"roles": {"major": 1.0, "minor_functional": 0.0}}])
def test_bad_mixes_rejected(bad):
    with pytest.raises(ValueError):
        total(**bad)


def test_one_level_for_every_product_drops_the_mix(rule):
    assert not any("roles" in g or "role" in g for g in rule.with_role("major").product_groups)


def test_a_small_market_gets_less_reformulation_than_the_whole_country(rule):
    here, nation = (estimate(p, draws=1000) for p in (rule, rule.with_(market_share=1.0)))
    changed = [r.by_response.set_index("response")["share_of_sales"].get("Reformulated everywhere", 0) for r in (here, nation)]
    assert changed[0] < 0.4 < changed[1]
    assert here.draws["total"].median() < nation.draws["total"].median()
