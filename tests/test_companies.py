import numpy as np
import pandas as pd
import pytest

from reformcost import companies, estimate, load_policy, products
from reformcost.costs import products_on_market
from reformcost.engine import _annuity
from reformcost.ingredients import company_name
from reformcost.params import load


@pytest.fixture(scope="module")
def dyes():
    return estimate(load_policy("hr5027_food_dyes"), draws=1000)


@pytest.fixture(scope="module")
def box():
    return estimate(load_policy("fda_nutrition_box_2025"), draws=1000)


def test_companies_have_no_names_and_stand_for_census_counts():
    table = companies.company_table()
    raw = pd.read_csv("src/reformcost/data/companies.csv")
    assert list(raw) == ["company", "sector", "sales_from"]
    assert table["company"].is_unique and len(table) > 800
    firms = companies.firm_counts()
    makers = load()["small_companies"]["census_firms"]["values"]
    assert sum(makers.values()) == 11_461 and 14_000 < sum(firms.values()) < 15_000
    assert table.groupby("sales_from")["weight"].sum().to_dict() == pytest.approx(firms)
    listed = products.nutrient_table()
    assert set(listed["company"].dropna().astype(int)) == set(table["company"])
    assert not listed.loc[listed["company"].notna(), "private_label"].any()


def test_company_name():
    assert company_name("The Foo-Bar Co., Inc.") == company_name("FOOBAR LLC") == "foobar"
    assert company_name(None) == ""


@pytest.mark.parametrize("name", ["hr5027_food_dyes", "sodium_targets_2024", "upf_label", "fda_nutrition_box_2025"])
def test_affected_products_match_the_counts(name):
    """The list of products used for companies follows the same rules as the industry totals."""
    policy = load_policy(name)
    if policy.definition:
        table = products.from_definition(policy.definition, policy.covers_meat)
    elif policy.limits:
        table = products.from_limits(policy.active_limits)
    else:
        table = products.from_ingredients(policy.substances, policy.already_banned)
    one_by_one = products.affected_products(policy)
    everything = pd.Series(products_on_market(policy.covers_meat))
    assert (one_by_one.groupby("category")["stands_for"].sum() / everything).dropna().to_dict() == pytest.approx(
        table.groupby("category")["share_of_category"].sum().to_dict())


def test_one_product_company_by_hand(box):
    """A company with one product, one label to change, and checking to pay for."""
    got = companies.burden(box, draws=300, products_per_listed=1)
    listed = products.nutrient_table()
    listed = listed[listed["company"].notna()]
    count = listed["company"].value_counts()
    order = {c: i for i, c in enumerate(companies.company_table()["company"])}
    rows = products.affected_products(box.policy)
    checked = 0
    for company in count[count == 1].index[:60]:
        if company not in set(rows["company"]):  # its one product is a meat food, which FDA's rule does not cover
            continue
        i, row = order[company], rows[rows["company"] == company].iloc[0]
        offer = box.prices["offers"][row["category"], row["role"], row["can_change"]]
        size = companies.company_table()["size"][i]
        for d in range(0, 300, 50):
            sales = got["sales"][i, d]
            worth = sales * offer["multiple"][d]
            options = {r: offer["fixed"][size][r][d] + offer["slopes"][r][d] * worth for r in offer["slopes"]}
            best = min(options, key=options.get)
            assert best != "reformulate"
            once = offer["fixed"][size][best][d] + np.broadcast_to(offer["once"][best], 1000)[d] * worth
            each_year = np.broadcast_to(offer["yearly"].get(best, 0.0), 1000)[d]
            assert each_year == 0
            check = box.prices["check"][d]
            retired_or_not = [check / sales, (check + once) / sales]
            assert min(abs(got["one_time"][i, d] - x) for x in retired_or_not) < 1e-9
            years = box.policy.compliance_months // 12
            spread = np.mean([1.03**-t for t in range(1, years + 1)]) / _annuity(0.03, 10)
            assert got["share"][i, d] == pytest.approx(got["one_time"][i, d] * spread)
            checked += 1
    assert checked > 200


def test_shares_over_each_level(dyes):
    table = companies.count_over(dyes).set_index(["size", "level"])
    for size in companies.SIZES.values():
        over = table.loc[size]
        assert over["share"].is_monotonic_decreasing
        assert (over["share"] <= over["share_affected"]).all()
        assert (over["p5"] <= over["share"]).all() and (over["share"] <= over["p95"]).all()
    # Few small companies use dyes, but the ones that do are hit hard.
    three = table.loc["All under $10M"].loc[0.03]
    assert 0.03 < three["share_affected"] < 0.10
    assert 0.005 < three["share"] < 0.03
    assert three["share_of_affected"] > 0.15
    assert three["chance_substantial"] > 0.8


def test_a_label_weighs_most_on_the_smallest(box):
    table = companies.count_over(box).set_index(["size", "level"])["share"]
    assert table["Under $1M", 0.01] > 5 * table["$1M to $10M", 0.01]


def test_exempting_low_sellers(box):
    base, let_off = (companies.count_over(box, exempt_below=x).set_index(["size", "level"])["share"] for x in (0, 250_000))
    assert let_off["All under $10M", 0.03] < 0.01 < base["All under $10M", 0.03]


def test_not_for_every_policy():
    for name, method in (("school_added_sugars_2024", "expanded"), ("canada_front_label", "expanded"), ("hr5027_food_dyes", "fda")):
        result = estimate(load_policy(name), method=method, draws=200)
        assert not companies.can_estimate(result)
        with pytest.raises(ValueError):
            companies.burden(result)


def test_small_companies_have_about_as_many_products_as_in_the_totals(box):
    """Two routes to the products of companies under $10M: company lists, and RTI's shares of all products."""
    table = companies.company_table().set_index("company")
    listed = products.nutrient_table()["company"].value_counts().reindex(table.index)
    by_company = (listed * table["weight"]).sum() * load()["small_companies"]["products_per_listed"]["value"]
    in_totals = box.by_size().set_index("size")["upcs"][["Under $1M", "$1M to $10M"]].sum()
    assert 0.7 < by_company / in_totals < 1.4


def test_a_later_deadline_saves_small_companies_money(box):
    saved = companies.extra_time(box, 12, draws=1000)
    assert 0 < saved["p5"] < saved["saved"] < saved["p95"] < saved["before"]
    assert companies.extra_time(box, 0, draws=1000)["saved"] == 0
    with pytest.raises(ValueError):
        companies.extra_time(estimate(load_policy("school_added_sugars_2024"), draws=200))
