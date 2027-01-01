"""Front-of-package labels, and the draft federal definition of ultra-processed food."""
import numpy as np
import pytest

from reformcost import Policy, costs, estimate, load_policy, products, sensitivity
from reformcost.costs import products_on_market
from reformcost.params import load
from reformcost.upf import READINGS, change_needed, could_be_healthy, find_triggers, is_upf, single_ingredient


@pytest.fixture(scope="module")
def upf():
    return load_policy("upf_label")


@pytest.mark.parametrize("text, expected", [
    ("Water, sugar, Red 40, sodium benzoate (preservative)", {"color", "sugar", "preservative"}),
    ("Carbonated water, natural flavors", {"natural_flavor"}),
    ("Milk, artificial flavor, sucralose, carrageenan", {"flavor", "sweetener", "texture"}),
    ("Pasteurized milk, cheese cultures, salt, enzymes", set()),
    ("Tomatoes, salt, garlic powder, modified corn starch", {"seasoning", "texture"}),
    ("Chicken, water, potato starch", {"starch"}),
    # Vitamins, baking powder, plain annatto and statements about what is absent do not count.
    ("Durum flour, niacin, iron, thiamine mononitrate, riboflavin, folic acid", set()),
    ("Whole wheat flour, water, leavening (sodium acid pyrophosphate, baking soda), salt", set()),
    ("Milk, annatto (color)", set()),
    ("100% pure flaxseed, no preservatives added", set()),
    ("Peanuts, salt. May contain sugar, milk", set()),
    ("Plantains, oil (may contain one or more of the following: corn, palm), sucralose", {"sweetener"}),
    ("Beans, beef (beef, may also contain guar gum), less than 2% of: high fructose corn syrup", {"sugar"}),
    ("100% orange juice from concentrate (water, orange juice concentrate)", set()),
    ("", set()), (None, set()),
])
def test_triggers(text, expected):
    assert find_triggers(text) == expected


def test_readings_and_exceptions():
    sweet, dyed = frozenset({"sugar"}), frozenset({"color", "sugar"})
    assert is_upf(sweet, False) and not is_upf(sweet, False, "additives")
    assert not is_upf(sweet, True)
    assert is_upf(dyed, True)  # no exception covers certified colors or low-calorie sweeteners
    assert is_upf(frozenset({"seasoning"}), False) and not is_upf(frozenset({"seasoning"}), False, "spices_exempt")
    assert READINGS["additives"] < READINGS["as_written"] and READINGS["spices_exempt"] < READINGS["as_written"]


def test_every_reason_has_to_go():
    assert change_needed(frozenset({"preservative"})) == "minor_functional"
    assert change_needed(frozenset({"preservative", "texture"})) == "major"
    assert change_needed(frozenset({"sugar"})) == "major"
    assert change_needed(frozenset({"preservative", "sugar"}), "additives") == "minor_functional"


def test_single_ingredient():
    assert single_ingredient("Organic broccoli florets.") and single_ingredient("Pure maple syrup")
    assert single_ingredient("Reduced fat milk, vitamin A palmitate, vitamin D3")
    assert not single_ingredient("Peanuts, sugar") and not single_ingredient("")


def test_healthy_uses_fda_limits():
    def bread(sugar, first="whole wheat flour"):
        return could_be_healthy("Bakery", "Breads & Buns", f"{first}, water, yeast", 40, 250, sugar, 400, 0.5)
    assert bread(9) and not bread(11)  # 5 grams per 50 grams
    assert not bread(9, "enriched wheat flour")
    chips = ("Snacks and Soup", "Chips, Pretzels & Snacks", "corn, soybean oil, salt", 28, 500, 0)
    assert not could_be_healthy(*chips, 700, 1)
    assert not could_be_healthy("Snacks and Soup", "Crackers", "soybean oil, salt", 28, 500, 0, 100, 1)


def test_share_covered_is_near_outside_estimates():
    """Philipson et al. counted 72% of products under an additive-based definition, on the same USDA file."""
    shares = {r: products.labeled_products(r).mean() for r in READINGS}
    assert shares["additives"] == pytest.approx(0.723, abs=0.04)
    assert shares["additives"] < shares["spices_exempt"] < shares["as_written"] < 0.85


def test_counts_scale_to_the_total():
    table = products.from_definition("every_product")
    assert table["upcs"].sum() == pytest.approx(322_326 + 40_000)
    assert table["meat_upcs"].sum() == pytest.approx(40_000)
    assert products.from_definition("every_product", covers_meat=False)["upcs"].sum() == pytest.approx(322_326)
    assert not table["can_change"].any()
    drafted = products.from_definition("as_written")
    assert drafted["labeled"].between(0, 1).all()
    assert (drafted[~drafted["can_change"]]["labeled"] > 0.8).all()


def test_fda_box_is_within_fdas_range():
    """FDA: $1,333 million, from $911 million to $1,807 million, in 2023 dollars with three years to comply."""
    total = estimate(load_policy("fda_nutrition_box_2025"), method="fda", dollar_year=2023).summary().loc["total"]
    assert 911e6 < total["median"] < 1807e6


def test_fda_method_labels_and_changes_no_recipe(upf):
    draws = estimate(upf, method="fda").draws
    assert (draws["reformulation"] == 0).all() and (draws["ongoing"] == 0).all() and (draws["labeling"] > 0).all()


def test_total_adds_up(upf):
    result = estimate(upf)
    d = result.draws
    assert np.allclose(d["total"], d[["reformulation", "labeling", "checking", "lost_products"]].sum(axis=1))
    assert result.by_response["share_of_products"].sum() == pytest.approx(1)
    assert result.counts["upcs"] <= sum(products_on_market().values())


def test_checking_covers_products_without_a_label(upf):
    with_, without = estimate(upf), estimate(upf.with_(check_every_product=False))
    everything = sum(products_on_market().values())
    assert with_.draws["checking"].mean() == pytest.approx(everything * np.mean([376, 1500, 3084]), rel=0.02)
    assert np.allclose(with_.draws["total"] - with_.draws["checking"], without.draws["total"])


def test_no_sales_effect_means_no_recipe_change(upf):
    result = estimate(upf.with_(label_sales_loss=(0.0, 0.0, 0.0)))
    # In a few draws, a recipe change costs a very small firm less than a new front label.
    assert result.draws["reformulation"].median() < 1 and (result.draws["reformulation"] < 0.01 * result.draws["total"]).all()
    assert (result.draws["label_shift"] == 0).all()


def test_recipes_change_only_where_they_can(upf):
    """Nearly every cookie or candy has a trigger, so those categories mostly keep the label however large the loss."""
    groups = estimate(upf.with_(label_sales_loss=(0.26, 0.26, 0.26))).by_group.set_index("group")
    candy, dairy = groups.loc["Confectionary/Dessert/Sweeteners and Sugars"], groups.loc["Dairy"]
    assert candy["reformulation"] / candy["upcs"] < 0.2 * dairy["reformulation"] / dairy["upcs"]


def test_label_loss_shrinks_when_rivals_are_labeled_too(upf):
    """If every product carries the label, shoppers have nowhere to go and none loses sales compared with today."""
    box = load_policy("fda_nutrition_box_2025").with_(label_sales_loss=(0.26, 0.26, 0.26))
    assert estimate(box).draws["label_shift"].max() == pytest.approx(0, abs=1e6)
    assert estimate(upf).draws["label_shift"].median() > 1e8


def test_front_label_costs_more_than_small_print():
    for kind in ("uncoordinated", "coordinated"):
        assert costs.label_cost(kind, 2023, front=True)[1] > costs.label_cost(kind, 2023)[1]


def test_sensitivity_covers_readings_and_sales_effect(upf):
    cases = sensitivity(upf.with_(compliance_months=48)).set_index("case")
    assert sum(c.startswith("Reading") for c in cases.index) == 2
    assert cases.loc["Labeled products sell 26% less", "median"] > cases.loc["Labeled products sell 0% less", "median"]


@pytest.mark.parametrize("bad", [dict(definition="nova"), dict(definition="additives", market_share=0.1),
                                 dict(definition="additives", substances=("bha",)), dict(substances=("bha",), check_every_product=True)])
def test_bad_label_policies_rejected(bad):
    with pytest.raises(ValueError):
        Policy(**{"name": "x", "compliance_months": 24, "ingredient_role": "major"} | bad)


def test_escaping_a_label_pays_for_what_comes_out():
    sugar_counts = products.label_yearly_shares("as_written")
    sugar_off = products.label_yearly_shares("additives")
    flat = load()["ongoing"]["cost_share"]["value"]
    candy = ("Confectionary/Dessert/Sweeteners and Sugars", "major")
    assert sugar_counts[candy][1] > 0.1 > sugar_off[candy][1]
    # With sugar off the list, only the flat share is left. Never both for the same sugar.
    assert all(v[1] == pytest.approx(flat[role]) for (_, role), v in sugar_off.items())
    assert sugar_counts[("Beverages", "minor_functional")][1] == pytest.approx(flat["minor_functional"])
    assert all(low <= mid <= high for low, mid, high in sugar_counts.values())
    assert products.label_yearly_shares("every_product") == {}
