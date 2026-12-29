"""Does the model stay close to figures federal agencies have published?

Two kinds of check. "Calibration" tests compare against figures used to set the
parameters, so they catch drift but are not independent evidence. "Independent"
tests use published figures that were not used to set anything.
"""
import pytest

from reformcost import costs, load_policy, products
from reformcost.params import load

# FDA front-of-package analysis: UPCs reformulated (Table 8, primary) and
# reformulation cost in $ millions, 2023 dollars (Table 10, primary).
FOP = {
    "Bakery": (375, 383),
    "Beverages": (102, 87),
    "Breakfast Cereal": (98, 125),
    "Dairy": (189, 183),
    "Dressings/Sauce/Seasoning/Savory and Sweet Spreads": (312, 243),
    "Main Dishes and Meals": (192, 201),
    "Packaged fruit/vegetable": (235, 209),
    "Processed fish/meat/egg": (63, 59),
    "Snacks and Soup": (621, 698),
}


def triangular_mean_factor():
    p = load()["reformulation"]
    return (p["low_ratio"]["value"] + 1 + p["high_ratio"]["value"]) / 3


@pytest.mark.parametrize("category", FOP)
def test_calibration_fop_reformulation(category):
    upcs, published = FOP[category]
    unit = costs.reformulation_cost("major", 36, 2023, category)
    ours = upcs * 0.8 * unit * triangular_mean_factor() / 1e6
    assert ours == pytest.approx(published, rel=0.05)


def test_calibration_role_factors_average_to_one():
    values = load()["reformulation"]["role_factor"]["values"].values()
    assert sum(values) / len(values) == pytest.approx(1)


def test_calibration_size_factors_average_to_one():
    p = load()["reformulation"]
    shares, factors = p["size_share"]["values"], p["size_factor"]["values"]
    assert sum(shares.values()) == pytest.approx(1)
    assert sum(shares[k] * factors[k] for k in shares) == pytest.approx(1, abs=0.02)


def test_calibration_bvo_minor_nonfunctional():
    """BVO final rule: $106.08 thousand per formula, 12 months."""
    assert costs.reformulation_cost("minor_nonfunctional", 12, 2024) == pytest.approx(106_080, rel=0.10)


def test_calibration_infant_formula_large_firm():
    """Infant formula analysis: $850,280 for a large firm, functional minor ingredient.

    Consulted when choosing the role factors, so not independent.
    """
    ours = costs.reformulation_cost("minor_functional", 36, 2025, size="large")
    assert ours == pytest.approx(850_280, rel=0.25)


def test_independent_trans_fat_company_average():
    """Trans fat analysis: a producer reported $25 million for 187 product lines.

    The mix of minor roles and the 2013 dollar year are assumptions, so the
    tolerance is wide.
    """
    ours = sum(costs.reformulation_cost(r, 36, 2013) for r in ("minor_nonfunctional", "minor_functional")) / 2
    assert ours == pytest.approx(25e6 / 187, rel=0.35)


@pytest.mark.xfail(reason="Known gap: the model is far below FDA's figure for small firms", strict=True)
def test_independent_infant_formula_small_firm():
    """Infant formula analysis: $43,280 for a firm under $10 million in sales."""
    ours = costs.reformulation_cost("minor_functional", 36, 2025, size="small")
    assert ours == pytest.approx(43_280, rel=0.25)


@pytest.mark.parametrize("months, private, expected", [
    (12, False, 0.89), (12, True, 0.95), (36, False, 0.0), (36, True, 0.43),
])
def test_calibration_coordination(months, private, expected):
    assert costs.uncoordinated_share(months, private) == pytest.approx(expected, abs=0.006)


@pytest.mark.parametrize("dye, sold_in_2025", [("red_40", 27_253), ("yellow_5", 25_201)])
def test_calibration_dyed_product_counts(dye, sold_in_2025):
    """Products sold in 2025 by dye, from scanner data in RTI's report for the candy industry."""
    adjustment = load_policy("hr5027_food_dyes").count_adjustment[1]
    assert products.from_ingredients([dye])["upcs"].sum() * adjustment == pytest.approx(sold_in_2025, rel=0.10)
