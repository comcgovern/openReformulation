"""Social cost: the same money regrouped, with transfers kept apart."""
import numpy as np
import pytest

from reformcost import estimate, load_policy, social, swaps
from reformcost.params import load

NAMES = ("hr5027_food_dyes", "sodium_targets_2024", "upf_label", "school_meals_2026", "sesame_faster_act", "wv_hb2354")


@pytest.fixture(scope="module")
def results():
    return {name: estimate(load_policy(name), draws=1000) for name in NAMES}


@pytest.mark.parametrize("name", NAMES)
def test_nothing_is_counted_twice(results, name):
    """Without the shoppers' loss, each draw equals the cost to industry. No cost is added or dropped by regrouping."""
    result, draws = results[name], social.yearly(results[name])
    industry = result._discounted(result.draws, 0.07, 10) / sum(1.07 ** -t for t in range(1, 11))
    assert np.allclose(draws["total"] - draws["shoppers"], industry)
    assert np.allclose(draws[list(social.ITEMS)].sum(axis=1), draws["total"])


def test_it_changes_nothing_else(results):
    before = results["hr5027_food_dyes"].draws.copy()
    social.table(results["hr5027_food_dyes"])
    assert before.equals(results["hr5027_food_dyes"].draws)


def test_schools_are_not_shoppers(results):
    assert social.yearly(results["school_meals_2026"])["shoppers"].max() == 0
    assert social.yearly(results["hr5027_food_dyes"])["shoppers"].median() > 0


def test_shopper_loss_follows_the_market(results):
    """A state law only takes products off that state's shelves."""
    result = results["wv_hb2354"]
    sales = result.by_group["sales_per_product"] * result.by_group["upcs"]
    assert np.median(result.prices["sales_ended"]) < 0.0053 * sales.sum()


def test_government_cost_is_added_as_given(results):
    plain, more = (social.break_even(results["hr5027_food_dyes"], government=g)["yearly"] for g in (0, 5e6))
    assert more - plain == pytest.approx(5e6)
    with pytest.raises(ValueError):
        social.yearly(results["hr5027_food_dyes"], government=-1)


def test_needs_a_us_policy_and_the_expanded_method():
    for result in (estimate(load_policy("canada_front_label"), draws=100), estimate(load_policy("hr5027_food_dyes"), draws=100, method="fda")):
        assert not social.can_estimate(result)
        with pytest.raises(ValueError):
            social.yearly(result)


def test_swaps_have_sources():
    for name in ("upf_label", "canada_front_label"):
        notes = swaps.likely(load_policy(name))
        assert notes and all(n["source"] in load()["sources"] for n in notes)
    assert not swaps.likely(load_policy("hr5027_food_dyes"))
