"""The allergen module: hand calculations, how it responds, and how the sesame case compares with outside figures."""
import numpy as np
import pytest

from reformcost import costs, estimate, load_policy, overlap, sensitivity, steps
from reformcost.params import inflate, load

NAMES = ("sesame_faster_act", "hr9048_gluten_grains", "hr9048_wheat_labels")
PARTS = ["reformulation", "labeling", "checking", "controls", "lost_products"]


@pytest.fixture(scope="module")
def sesame():
    return load_policy("sesame_faster_act")


def change(policy, **values):
    return policy.with_(allergen=policy.allergen | values)


def total(policy, column="total", **options):
    return estimate(policy, **options).summary().loc[column, "median"]


def only(category, relabel, beside):
    return {category: {"relabel": relabel, "beside": beside}}


@pytest.mark.parametrize("name", NAMES)
@pytest.mark.parametrize("method", ("expanded", "fda"))
def test_adds_up_and_is_reproducible(name, method):
    policy = load_policy(name)
    assert policy.sources and set(policy.sources) <= set(load()["sources"])
    a, b = estimate(policy, method=method), estimate(policy, method=method)
    assert a.draws.equals(b.draws) and (a.draws >= -1e-6).all().all()
    assert np.allclose(a.draws[PARTS].sum(axis=1), a.draws["total"])
    for column in a.draws:
        assert np.allclose(sum(d[column] for d in a.size_draws.values()), a.draws[column])
    if method == "expanded":
        assert a.by_response[["share_of_products", "share_of_sales"]].sum().round(6).tolist() == [1, 1]
        assert (a.by_response["share_of_sales"] >= -1e-9).all()


def test_fda_method_by_hand(sesame):
    """No uncertainty: products that need a label times its cost, plus an hour of checking for every product."""
    fixed = (1.0, 1.0, 1.0)
    policy = change(sesame, products=only("Dairy", 0.5, 0.5), statement_share=fixed, review_hours=fixed).with_(compliance_months=9)
    found = estimate(policy, method="fda").draws
    n = costs.products_on_market(meat=False)
    low, mode, high = costs.label_cost("uncoordinated", 2025)  # with 9 months, no label can wait for a planned redesign
    assert found["labeling"].mean() == pytest.approx(n["Dairy"] * 0.5 * (low + mode + high) / 3, rel=0.02)
    assert found["checking"].mean() == pytest.approx(sum(n.values()) * steps.hourly_cost("records", 2025), rel=1e-6)
    assert found["ongoing"].eq(0).all() and found["controls"].eq(0).all()


def test_controls_by_hand(sesame):
    """If every line costs about the same and controls are cheap, all products at risk pay FDA's cost for a plant, shared out."""
    one = (1.0, 1.0, 1.0)
    policy = change(sesame, products=only("Bakery", 0.0, 0.4), shares_line=one, control_error=one, products_per_plant=(10, 10, 10),
                    plant_once=(500, 500, 500), plant_yearly=(100, 100, 100), spread={"default": 0.01})
    found = estimate(policy, without=("turnover",))
    protected = found.by_response.set_index("response").loc["Prevent contact with the allergen", "upcs"]
    assert protected == pytest.approx(costs.products_on_market(meat=False)["Bakery"] * 0.4, rel=0.02)  # a few sell too little to be worth it
    assert found.draws["ongoing"].mean() == pytest.approx(protected * inflate(10, 2013, 2025), rel=0.01)
    assert found.draws["controls"].mean() == pytest.approx(protected * inflate(50, 2013, 2025), rel=0.01)


def test_companies_add_the_allergen_when_controls_cost_too_much(sesame):
    added = [estimate(change(sesame, control_error=(e, e, e))).counts["added"] for e in (0.5, 1.0, 5.0)]
    assert added == sorted(added) and added[2] > 5 * added[1]
    fewer = estimate(change(sesame, avoided_by=(0.3, 0.3, 0.3))).counts["added"]  # if many shoppers avoid it, adding it is a bad idea
    assert fewer < 0.7 * estimate(sesame).counts["added"]


def test_yearly_cost_never_passes_the_cost_of_adding_it(sesame):
    """However dear controls get, a company can add the allergen or drop the product instead."""
    dear = estimate(change(sesame, control_error=(1000, 1000, 1000)))
    assert dear.summary().loc["ongoing", "median"] < 0.2 * total(sesame, "ongoing")
    assert dear.counts["added"] > 0.4 * dear.counts["at_risk"]


def test_responds_in_the_right_direction(sesame):
    base = total(sesame)
    assert total(sesame.with_(compliance_months=12)) > base > total(sesame.with_(compliance_months=48))
    assert total(sesame, product_counts="store") > 1.4 * base
    assert total(sesame, method="fda") < base
    assert total(sesame.with_(late_label_share=(1.0, 1.0, 1.0))) > base
    table = sensitivity(sesame).set_index("case")
    assert len(table) > 12 and table["median"].nunique() > 10


def test_wheat_reading_multiplies_the_labels():
    narrow, broad = (estimate(load_policy(n)) for n in NAMES[1:])
    assert 2.5 < broad.counts["labels"] / narrow.counts["labels"] < 3.5
    assert broad.counts["at_risk"] == narrow.counts["at_risk"]


@pytest.mark.parametrize("bad", [
    {"products": {"Bread": {"relabel": 0.1, "beside": 0.1}}}, {"products": {"Bakery": {"relabel": 1.2, "beside": 0.1}}},
    {"products": {"Bakery": {"relabel": 0.1}}}, {"cleaning": (1, 2, 3)}])
def test_bad_blocks_rejected(sesame, bad):
    with pytest.raises(ValueError):
        change(sesame, **bad)


def test_other_limits(sesame):
    with pytest.raises(ValueError):
        sesame.with_(covers_meat=True)
    with pytest.raises(ValueError):
        sesame.with_(substances=("bha",))
    with pytest.raises(ValueError):
        overlap(sesame, load_policy("hr10913_preservatives"))


# Comparisons with outside figures.

def test_sesame_was_added_as_often_as_seen(sesame):
    """The spread of control costs was set to match this, so it guards the calibration and is not evidence.

    In USDA's file, 91 of 3,874 at-risk bakery products had sesame added, and 15 of 19,087 others."""
    n = costs.products_on_market(meat=False)
    for bakery, seen in ((True, 91 / 3874), (False, 15 / 19087)):
        some = {c: v for c, v in sesame.allergen["products"].items() if (c == "Bakery") == bakery}
        beside = sum(n[c] * v["beside"] for c, v in some.items())
        assert estimate(change(sesame, products=some)).counts["added"] / beside == pytest.approx(seen, rel=0.1)


def test_plants_needing_controls_are_plausible(sesame):
    """FDA counts 16,285 food plants under its preventive controls rule. Sesame should touch a minority of them."""
    plants = estimate(sesame).counts["at_risk"] / load()["allergen"]["products_per_plant"]["value"]
    assert 1000 < plants < 0.4 * 16285


def test_near_canadas_estimate_for_allergen_labels(sesame):
    """Canada put its 2011 allergen labeling rule at C$101.8 million once and C$12.95 million a year. That rule covered all allergens
    in a market about a tenth the size, so per product it should cost far more than one new allergen in the US."""
    once, yearly = total(sesame), total(sesame, "ongoing")
    assert once < 101.8e6
    assert 0.3 * 12.95e6 < yearly < 3 * 12.95e6


def test_equipment_per_recipe_affects_allergen_estimate(sesame):
    base = estimate(sesame, draws=500)
    with_equip = estimate(sesame.with_(equipment_per_recipe=100_000.0), draws=500)
    # Raising the cost of adding the allergen pushes companies toward cross-contact controls (higher ongoing and present-value cost).
    assert with_equip.counts["added"] < base.counts["added"]
    assert with_equip.summary().loc["ongoing", "median"] > base.summary().loc["ongoing", "median"]
    assert with_equip.present_value(0.07)["median"] > base.present_value(0.07)["median"]
