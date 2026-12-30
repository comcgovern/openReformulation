"""Canada's front-of-package symbol, checked against the rule and against published figures."""
import pandas as pd
import pytest

from reformcost import Policy, canada, estimate, load_policy
from reformcost.params import load
from reformcost.products import EVERY_PRODUCT, HIGH_IN_CANADA, from_definition, labeled_products, nutrient_table


@pytest.fixture(scope="module")
def rule():
    return load_policy("canada_front_label")


def food(name, group="Other", serving=30, added=0.0, triggers=frozenset(), **per_100g):
    row = {"type": name, "food": group, "serving": serving, "added_sugars_g": added, "triggers": triggers,
           "saturated_fat_g": 0.0, "total_sugars_g": 0.0, "sodium_mg": 0.0} | per_100g
    return canada.required_cuts(pd.DataFrame([row])).iloc[0]


@pytest.mark.parametrize("name,held,high", [
    ("Cookies", 6.7, True), ("Cookies", 6.6, False),  # 30 g: 10% of 20 g is 2 g, or 6.67 g per 100 g
    ("Pizza with meat", 3.0, True), ("Pizza with meat", 2.9, False),  # 200 g meal: 30% is 6 g
    ("White bread", 4.0, True), ("White bread", 3.9, False)])  # 75 g: 15% is 3 g
def test_thresholds_follow_the_reference_amount(name, held, high):
    assert (food(name, saturated_fat_g=held)["saturated_fat_g"] > 0) == high


def test_cut_brings_a_product_to_the_line():
    assert food("White bread", sodium_mg=920)["sodium_mg"] == pytest.approx(0.5)  # 690 mg against 345 mg


def test_exemptions():
    assert (food("Butter", saturated_fat_g=50, sodium_mg=600) == 0).all()
    assert (food("Cheddar cheese", saturated_fat_g=20, sodium_mg=700) == 0).all()
    assert food("Cream cheese", saturated_fat_g=20)["saturated_fat_g"] > 0
    assert food(None, "Yogurt", 115, total_sugars_g=15)["total_sugars_g"] == 0
    assert food(None, "Yogurt", 115, added=8, total_sugars_g=15)["total_sugars_g"] > 0


def test_share_matches_published_counts():
    """Health Canada: 57.5% of products. A Toronto study: 54%. Quebec's food observatory: 60% of 15 food types."""
    counts = {k: v["upcs"] for k, v in load()["categories"]["values"].items()}
    share = labeled_products(HIGH_IN_CANADA).groupby(nutrient_table()["category"]).mean()
    assert 0.52 < sum(share[k] * n for k, n in counts.items()) / sum(counts.values()) < 0.62


def test_market_size(rule):
    # The count range is centered a little above 1, because products are missed more often than wrongly counted.
    assert estimate(rule, draws=2000).counts["upcs"] == pytest.approx(
        from_definition(HIGH_IN_CANADA)["upcs"].sum() * 80_000 / sum(v["upcs"] for v in load()["categories"]["values"].values()), rel=0.05)
    whole = Policy(name="x", compliance_months=36, ingredient_role="by_cut", definition=EVERY_PRODUCT)
    third = whole.with_(products_on_market=whole.count_scale * 322_326 / 3)
    a, b = (estimate(p, method="fda").summary().loc["total", "median"] for p in (whole, third))
    assert b == pytest.approx(a / 3, rel=0.02)


def test_little_reformulation_as_observed(rule):
    """The share of products needing the symbol barely moved before the deadline. Health Canada assumed 20% would change."""
    changed = estimate(rule).by_response.set_index("response").loc["Reformulated everywhere"]
    assert changed["share_of_products"] < 0.05 < changed["share_of_sales"]


def test_waiting_to_change_labels_costs_more(rule):
    everyone, some, no_one = (estimate(rule.with_(late_label_share=share)).draws["labeling"].median()
                              for share in ((1, 1, 1), None, (0, 0, 0)))
    assert everyone > 3 * no_one and no_one < some < everyone


def test_late_labels_leave_fdas_method_alone(rule):
    a, b = (estimate(rule.with_(late_label_share=share), method="fda").draws["labeling"] for share in ((1, 1, 1), (0, 0, 0)))
    assert (a == b).all()


def test_some_labels_have_no_redesign_due_in_time():
    box = load_policy("fda_nutrition_box_2025")
    cost = lambda **options: estimate(box, **options).draws["labeling"].median()
    assert cost() > 1.05 * cost(without=("label_cycle",))
    five_years = box.with_(compliance_months=60)  # every cycle has come round
    assert estimate(five_years).draws["labeling"].median() == pytest.approx(
        estimate(five_years, without=("label_cycle",)).draws["labeling"].median(), rel=1e-6)


@pytest.mark.parametrize("bad", [dict(products_on_market=100), dict(definition=EVERY_PRODUCT, market_size=0),
                                 dict(definition=EVERY_PRODUCT, late_label_share=(0.5, 0.2, 0.6))])
def test_bad_markets_rejected(bad):
    with pytest.raises(ValueError):
        Policy(**{"name": "x", "compliance_months": 24, "ingredient_role": "major"} | bad)
