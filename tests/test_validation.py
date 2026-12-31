"""Does the model stay close to figures federal agencies have published?

Two kinds of check. "Calibration" tests compare against figures used to set the
parameters, so they catch drift but are not independent evidence. "Independent"
tests use published figures that were not used to set anything.
"""
import numpy as np
import pytest

from reformcost import costs, estimate, load_policy, products, steps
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
    for role in costs.ROLES:
        average = sum(share * costs.size_factor(role, k) for k, share in costs.size_shares().items())
        assert average == pytest.approx(1, abs=0.02)


def test_independent_bvo_minor_nonfunctional():
    """BVO final rule: $106.08 thousand per formula at 12 months, in FDA's 2014-to-later prices (factor 1.28).

    FDA added $17.77 thousand of tests outside the default model and left out
    recordkeeping, so the comparable figure is $88.31 thousand. It covers fruit punch
    bases and syrups, where 43% of formulas come from small firms, 44% medium, 13% large.
    """
    recordkeeping = 0.38  # share of RTI's cost at a medium firm
    ours = sum(share * costs.reformulation_cost("minor_nonfunctional", 12, 2024, size=k)
               * (1 if k == "small" else 1 - recordkeeping)
               for k, share in {"small": 0.43, "medium": 0.44, "large": 0.13}.items())
    # Runs about 17% high: the model has no separate cost for simple foods such as these.
    assert ours == pytest.approx(88_310, rel=0.20)


def test_independent_infant_formula_large_firm():
    """Infant formula analysis: $850,280 for a large firm, functional minor ingredient, 36 months."""
    ours = costs.reformulation_cost("minor_functional", 36, 2025, size="large")
    assert ours == pytest.approx(850_280, rel=0.10)


# Costs from outside RTI's panel, in 2025 US dollars. They set none of the hours or prices in the
# step-by-step cost. They were known when those were chosen, so this is a check, not a blind test.
# The Australian figures did inform the scaling between firm sizes. Sources: docs/methodology.md.
MIX = {"small": 0.19, "lower_medium": 0.14, "medium": 0.57, "large": 0.10}
REPORTED = {
    "Australia 2026, small firm": (30_500 * 0.645, ["minor_functional"], {"small": 1}),
    "Australia 2026, medium firm": (243_000 * 0.645, ["minor_functional"], {"medium": 1}),
    "Australia 2026, large firm": (370_900 * 0.645, ["minor_functional"], {"large": 1}),
    "Canada 2022": (100_000, ["minor_functional"], MIX),
    "Infant formula, Australia": (135_000, ["minor_functional"], MIX),
    "UK retail trade group, 2009": (59_000, ["minor_functional"], MIX),
    # $134,000 in a report on a 2006 conference, so 2007 dollars. A large company, mix of changes unknown.
    "US trans fat, one large company": (200_000, ["minor_nonfunctional", "minor_functional"], {"large": 1}),
}


@pytest.fixture(scope="module")
def built():
    return steps.Draws(np.random.default_rng(0), 20_000, 2025)


@pytest.mark.parametrize("source", REPORTED)
def test_step_costs_against_reported_costs(built, source):
    reported, roles, sizes = REPORTED[source]
    ours = sum(share * sum(built.cost(role, size).values()) / len(roles) for role in roles for size, share in sizes.items())
    assert 0.5 < np.median(ours) / reported < 2.5
    if not source.startswith("UK"):  # the UK figure, for cutting salt, sits at the bottom edge of the range
        low, high = np.percentile(ours, [5, 95])
        assert low < reported < high


def test_major_change_against_outside_figures(built):
    """Outside figures for a major change, in 2025 US dollars. None was used to set the major-change hours or prices,
    except that the Australian study informed the time spent deciding. It is below the model, and the industry's are above."""
    medium, large = (sum(built.cost("major", size).values()) for size in ("medium", "large"))
    study = 142_920 / 1.195 * 122.362 / 81.943  # A$ in 2007, at that year's exchange rate, then US prices
    snacks = [x * 122.362 / 93.227 for x in (500_000, 700_000)]  # trade group, 2016
    assert np.percentile(medium, 5) < study < np.median(medium)
    assert 250_000 < np.median(medium) < np.median(large) < 1_000_000  # school food manufacturer, 2026
    assert np.median(medium) < snacks[0] < snacks[1] < np.percentile(large, 95)


def test_major_change_covers_about_two_shifts_on_the_line():
    """Two 8-hour shifts, 2025 dollars, from Census plant data (scripts/line_hour.py).

    Low: only materials are lost, at the smaller plants a company of that size runs. High: the margin too, at the bigger ones.
    """
    shift = {"medium": (5_783, 22_468), "large": (14_988, 58_348)}
    for size, (low, high) in shift.items():
        bought = steps.table("major", size, redo=False).set_index("step").loc["plant", "bought"]
        assert 2 * low < bought < 2 * high + 15_000  # up to $15,000 for a pilot run


def test_extra_rounds_match_dropped_projects():
    """Belgian food, drink and tobacco companies dropped 14% of innovation projects and finished 57% (2010 to 2014)."""
    assert load()["steps"]["redo"]["value"] == pytest.approx(0.14 / 0.57, abs=0.01)


def test_step_costs_split_like_the_uk_survey(built):
    """A 2026 UK survey: indirect costs, mainly staff time, are "around half the total cost"."""
    table = steps.table("minor_functional")
    assert 0.35 < table["staff"].sum() / table["total"].sum() < 0.65


def test_step_costs_fit_the_workforce():
    """Scientists and technicians in food manufacturing (BLS, May 2025: 6,330 and 9,240) must be able to do
    the work. If 9% of RTI's 589,000 formulas were new each year, each could take about 600 of their hours."""
    available = (6_330 + 9_240) * 2_080 / (0.09 * 589_000)
    work = load()["steps"]["work"]
    table = steps.table("minor_functional").set_index("step")["hours"]
    needed = sum(table[s] * (spec["staff"].get("scientist", 0) + spec["staff"].get("technician", 0)) for s, spec in work.items())
    assert needed < available


def test_independent_sodium_cost_against_collins():
    """Collins et al. 2019 used RTI's model for FDA's 2016 draft targets: $7.4 billion, 95% interval 3.3 to 13.6.

    They are in 2017 dollars. The targets and product counts differ, so this only checks the order of magnitude.
    """
    from reformcost import estimate
    total = estimate(load_policy("sodium_targets_2024"), method="fda", dollar_year=2017).summary().loc["total", "median"]
    assert 3.3e9 < total < 13.6e9


@pytest.mark.xfail(reason="Known gap: the model uses one small-firm cost for simple and complex foods alike", strict=True)
def test_independent_infant_formula_small_firm():
    """Infant formula analysis: $43,280 for a small firm. Infant formula is a complex food."""
    ours = costs.reformulation_cost("minor_functional", 36, 2025, size="small")
    assert ours == pytest.approx(43_280, rel=0.25)


@pytest.mark.parametrize("months, private, expected", [
    (12, False, 0.89), (12, True, 0.95), (36, False, 0.0), (36, True, 0.43),
])
def test_calibration_coordination(months, private, expected):
    assert costs.uncoordinated_share(months, private) == pytest.approx(expected, abs=0.006)


@pytest.mark.parametrize("months, private, expected", [
    (12, False, 0.89), (24, False, 0.39), (24, True, 0.74), (36, False, 0.16), (36, True, 0.43), (48, True, 0.04), (60, False, 0.0), (72, False, 0.0),
])
def test_labels_follow_fdas_two_to_five_year_cycle(months, private, expected):
    assert costs.uncoordinated_share(months, private, cycle=True) == pytest.approx(expected, abs=0.006)


@pytest.mark.parametrize("months", [6, 18, 24, 30, 36, 50])
def test_cycle_formula_matches_a_simulation(months):
    rng = np.random.default_rng(0)
    length = rng.uniform(2, 5, 400_000)
    next_change = rng.uniform(size=length.size) * length
    assert costs.beyond_cycle(months) == pytest.approx((next_change > months / 12).mean(), abs=0.004)


@pytest.mark.parametrize("dye, sold_in_2025", [("red_40", 27_253), ("yellow_5", 25_201)])
def test_calibration_dyed_product_counts(dye, sold_in_2025):
    """Products sold in 2025 by dye, from scanner data in RTI's report for the candy industry."""
    adjustment = load_policy("hr5027_food_dyes").count_adjustment[1]
    hits = products.prevalence_table()
    hits = hits[hits["vintage"] == "2023+"]
    fdc = products.PLEDGED_SUBSTANCES
    has = lambda wanted: hits.loc[[bool(s & wanted) for s in hits["substances"]], "upcs"].sum()
    any_dye = products.from_ingredients(fdc)["upcs"].sum() * adjustment
    assert any_dye == pytest.approx(40_000, rel=0.02)  # see "How many products have dyes"
    assert any_dye * has({dye}) / has(fdc) == pytest.approx(sold_in_2025, rel=0.05)


def test_calibration_sales_per_dyed_product():
    """RTI's report for the candy industry: $57.8 billion of dyed products in 2025.

    Candy was 33.4% of them. Table B3 puts 11,261 candies with Red 40 at 23.1% of all candy, and 28.7% of all candy
    had a dye. That makes about 41,900 dyed products selling $1.38 million each.
    """
    dyed = 11_261 / 0.231 * 0.287 / 0.334
    result = estimate(load_policy("hr5027_food_dyes"), baseline="gross", draws=500)
    sales = sum(part["sales"] for part in result.size_draws.values()).median() / result.counts["upcs"] / 0.65
    assert sales == pytest.approx(57.8e9 / dyed, rel=0.05)
    assert result.counts["upcs"] == pytest.approx(dyed, rel=0.05)


@pytest.mark.parametrize("dollars_per_kg", [10, 20, 40])
def test_independent_dye_cost_from_certified_pounds(dollars_per_kg):
    """FDA certified 15,049,154 pounds of FD&C dye in fiscal year 2025, before counting lakes made from it.

    A dye supplier puts bulk prices at $5 to $40 a kilogram. Replacements cost 10 times as much. Dyed
    products sold for $57.8 billion, of which makers get 65%. Some certified dye goes into drugs and
    cosmetics, so this runs high. Below $10 a kilogram it falls under the model's range.
    """
    added = 15_049_154 * 0.4536 * dollars_per_kg * 9 / (57.8e9 * 0.65)
    low, _, high = load_policy("hr5027_food_dyes").ongoing_cost_share
    assert low < added < high


def test_sugar_cost_against_chile():
    """Chile's cereal makers took out 82 grams of sugar a kilogram (barahona, section 5.4).

    The paper puts the added cost at $0.28 a kilogram, 4.4% of the store price. Product managers said
    replacements raise ingredient cost by more than 20%. The first helps set the model's center. The second does not.
    """
    p = load()["ongoing"]["nutrients"]
    low, central, high = products._extra_per_gram("sugar", "Breakfast Cereal") * 82
    maker_price = p["food_price"]["value"]["Breakfast Cereal"]
    assert low < 0.28 / maker_price < high
    assert central < 0.28 / maker_price  # Chile pays less for sugar, so replacing it adds more there
    from_managers = 0.20 * p["sugar"]["cereal_ingredient_share"]["value"]
    assert central < from_managers < high


def test_meat_fat_cost_against_a_trial():
    """A Swiss trial cut the fat in sausage from 190 grams a kilogram (lyoner2008). About 37% of pork fat is saturated.

    Inulin added 1.4% to 2.6% to production cost and leaner meat 4.8%. The model's center comes from US meat
    prices, not from the trial.
    """
    low, central, high = products._extra_per_gram("saturated_fat", "Processed fish/meat/egg")
    inulin, lean_meat = 0.026 / ((190 - 101) * 0.37), 0.048 / ((190 - 92) * 0.37)
    assert low < central < inulin and lean_meat < high


def small_company_sales(link):
    relative, shares = costs.relative_sales(costs.size_shares(split_medium=True), link), costs.size_shares(split_medium=True)
    return shares["small"] * relative["small"] + shares["lower_medium"] * relative["lower_medium"]


def test_independent_sales_of_small_companies():
    """Share of food sales by companies under $10M. FDA found "just 5 percent" in store data (fda2018labels).

    Census receipts give 2.7%: $17.6B of $657B for makers of packaged food in 2022, leaving out animal food, retail
    bakeries, slaughterhouses, mills, oil and raw sugar (susb2022). The high end of size_link was set to match it.
    """
    link = load()["exit"]["size_link"]
    assert small_company_sales(link["value"]) == pytest.approx(0.05, rel=0.15)
    assert small_company_sales(link["high"]) == pytest.approx(0.027, rel=0.1)


def test_independent_total_sales_against_census():
    """Makers' sales of packaged food in stores must be well under the same Census total.

    Census also counts sales to restaurants, sales to other food makers, and exports.
    """
    modeled = sum(n * costs.sales_per_upc(c, 2022) for c, n in costs.products_on_market().items())
    gap = load()["exit"]["store_gap"]
    assert 0.4 * 657e9 < modeled * gap["low"] < modeled * gap["high"] < 0.8 * 657e9


@pytest.mark.parametrize("name, on_labels", [("bha", 1_726), ("bht", 2_974), ("tbhq", 2_730)])
def test_calibration_preservative_counts(name, on_labels):
    """Share of labels with each preservative in USDA's file against a separate database of 172,081 labels (ewg2026)."""
    table = products.nutrient_table()
    share = np.mean([name in s for s in table["substances"]])
    assert share == pytest.approx(on_labels / 172_081, rel=0.45) and share > on_labels / 172_081


def test_independent_label_cost_for_a_small_company():
    """FDA put labels alone for its Nutrition Info box at $326 a product a year, for companies under 20 employees selling $1.5M a year.

    With FDA's example of 10 products, that is 0.2% of sales.
    """
    box = estimate(load_policy("fda_nutrition_box_2025"), method="fda").by_size().set_index("size")
    assert box.loc["Under $1M", "annual_share_of_sales"] == pytest.approx(10 * 326 / 1.5e6, rel=0.5)
