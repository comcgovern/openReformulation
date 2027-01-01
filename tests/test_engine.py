import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from reformcost.engine import RESPONSES
from reformcost.food_types import is_meat_food
from reformcost import Policy, costs, estimate, load_policy, overlap, products, scale_limits, sensitivity, steps
from reformcost.params import inflate, load

POLICIES = ("hr5027_food_dyes", "school_added_sugars_2024", "sodium_targets_2024", "wv_hb2354", "hr10913_preservatives",
            "nitrite_ban_added", "nitrite_ban_any_source")
WITH_PLEDGES = (*POLICIES[:2], "wv_hb2354")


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
    if name in WITH_PLEDGES:
        assert median(policy, baseline="gross") > base
    else:
        assert median(policy, baseline="gross") == base
    assert median(policy.with_(compliance_months=48)) < base
    assert median(policy.with_(ingredient_role="minor_nonfunctional")) < base
    assert median(policy, dollar_year=2020) < base


def test_expanded_method_costs_less(dyes):
    fda, expanded = estimate(dyes, method="fda"), estimate(dyes, method="expanded")
    assert (expanded.summary().loc["total"] < fda.summary().loc["total"]).all()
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
    *_, upcs, formulas, sales, _, _, _, _, _, _ = next(_groups(policy, "gross", 2025, np.random.default_rng(0), 1000))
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


def lines(cost):
    """Reformulating at a fixed cost, or giving up everything the product is worth."""
    zero = np.zeros(1)
    return [(np.array([float(cost)]), zero), (zero, np.ones(1))]


def test_exit_limits():
    """Free compliance: nothing dropped. Unaffordable compliance: everything is."""
    value, spread = np.array([1e6]), np.array([1.6])
    fix, drop = costs.choose([(1.0, lines(1e-3))], value, spread)
    assert drop[0][0] < 1e-6 and fix[1][0] == pytest.approx(1e-3, rel=1e-3)
    fix, drop = costs.choose([(1.0, lines(1e14))], value, spread)
    assert drop[0][0] > 0.999 and drop[2][0] == pytest.approx(1e6, rel=1e-3)


@pytest.mark.parametrize("link", [0.0, 0.7, 1.2])
def test_choice_matches_simulation(link):
    """Four responses, three firm sizes and some products retired anyway, against picking the cheapest one by one."""
    rng = np.random.default_rng(1)
    value, spread, retired, shares = 1e6, 1.6, 0.1, (0.3, 0.6, 0.1)
    firm = np.sort(rng.standard_normal(1_000_000))
    z = link / spread * firm + np.sqrt(1 - (link / spread)**2) * rng.standard_normal(firm.size)
    worth = np.exp(np.log(value) - spread**2 / 2 + spread * z)
    worth *= value / worth.mean()
    costs_by_size = np.array([[2e4, 2e4, 3e3, 0], [1e5, 1e5, 4e3, 0], [2e5, 2e5, 5e3, 0]])
    fixed = costs_by_size[np.searchsorted(np.cumsum(shares)[:2], np.arange(z.size) / z.size, side="right")]
    slope = np.array([0.03, 0.015, 0.05, 0.1])
    pick = (fixed + slope * worth[:, None]).argmin(axis=1)
    stays = z.argsort().argsort() / z.size >= retired
    tiers = [(s, [(np.array([float(f)]), np.array([sl])) for f, sl in zip(row, slope)]) for s, row in zip(shares, costs_by_size)]
    out = costs.choose(tiers, np.array([value]), np.array([spread]), retired, link)
    for i, (share, spent, valued) in enumerate(out):
        chosen = (pick == i) & stays
        assert share[0] == pytest.approx(chosen.mean(), abs=0.003)
        assert spent[0] == pytest.approx((fixed[:, i] * chosen).mean(), rel=0.02, abs=20)
        assert valued[0] == pytest.approx((worth * chosen).mean(), rel=0.03, abs=2000)


def test_firm_size_and_sales_match_the_published_table():
    """Hottman, Redding and Weinstein (2016), Table 2: firms by size decile, their average number of products and share of sales."""
    products = np.array([56.5, 56, 56.1, 56, 56, 56.2, 56.1, 56, 56.1, 55.6]) * [1.1, 1.5, 2, 2.7, 3.7, 5.4, 8.3, 13.5, 24.2, 64.8]
    sales = np.array([0.01, 0.03, 0.08, 0.16, 0.32, 0.61, 1.21, 2.59, 6.83, 88.16]) / 100
    link = load()["exit"]["size_link"]["value"]
    for smallest in (7, 8, 9):  # deciles, starting with the smallest firms
        _, _, modeled = costs._firms_in_tier(0.0, products[:smallest].sum() / products.sum(), link)
        assert modeled.sum() == pytest.approx(sales[:smallest].sum(), rel=0.15)


def share(result, response):
    table = result.by_response.set_index("response")["share_of_sales"]
    return table.get(RESPONSES[response], 0.0)


def test_responses_add_up(dyes):
    for policy in (dyes, dyes.with_(market_share=0.1), dyes.with_(market_share=0.1, label_sales_loss=(0, 0.1, 0.3))):
        table = estimate(policy).by_response
        assert table["share_of_products"].sum() == pytest.approx(1)
        assert table["share_of_sales"].sum() == pytest.approx(1)


def test_state_law_costs_less_and_moves_companies_out(dyes):
    results = [estimate(dyes.with_(market_share=m)) for m in (0.005, 0.1, 1.0)]
    totals = [r.summary().loc["total", "median"] for r in results]
    assert totals[0] < totals[1] < totals[2]
    assert share(results[0], "leave") > share(results[1], "leave") > share(results[2], "leave")
    # Extra choices can only lower what a company pays over the life of the product.
    assert share(results[0], "reformulate") < 0.05 < share(results[1], "separate")


def test_more_choices_never_cost_more(dyes):
    """Averaged over draws, one-time cost plus unrecovered yearly cost falls as choices are added."""
    base = estimate(dyes, without=("ongoing", "responses")).draws["total"]
    more = estimate(dyes.with_(label_sales_loss=(0.0, 0.1, 0.26)), without=("ongoing",)).draws["total"]
    assert (more <= base * (1 + 1e-9)).all()


def test_warning_label_choice_follows_chile(dyes):
    """A warning that costs no sales gives no reason to reformulate. Chile saw no loss for cookies, and 5% were
    reformulated. A loss as large as Chile's for cereal, 26%, makes reformulating the better choice for most sales."""
    no_loss = estimate(dyes.with_(label_sales_loss=(0.0, 0.0, 0.0)))
    assert share(no_loss, "label") > 0.95 and share(no_loss, "reformulate") < 0.05
    large_loss = estimate(dyes.with_(label_sales_loss=(0.26, 0.26, 0.26)))
    assert share(large_loss, "reformulate") > 0.5


def test_school_yogurt_most_sales_survive():
    """The model drops most small-selling products but few sales, as in Chile, where nearly all yogurt sales were
    reformulated."""
    groups = estimate(load_policy("school_added_sugars_2024")).by_group.set_index("group")
    assert groups.loc["School yogurt", "share_dropped"] > 0.5
    assert groups.loc["School yogurt", "share_of_sales_dropped"] < 0.2


def test_inflation():
    assert inflate(100, 2020, 2020) == 100
    with pytest.raises(ValueError):
        inflate(1, 2020, 1990)


@pytest.mark.parametrize("bad", [
    dict(ingredient_role="huge"), dict(compliance_months=0), dict(substances=()), dict(repeat_cost_share=2),
    dict(market_share=0), dict(market_share=1.1), dict(label_sales_loss=(0.3, 0.2, 0.1)),
])
def test_bad_policies_rejected(dyes, bad):
    with pytest.raises(ValueError):
        dyes.with_(**bad)


def test_unknown_substance_rejected(dyes):
    with pytest.raises(ValueError, match="Untracked"):
        estimate(dyes.with_(substances=("sugar",)))


def test_annualized_zero_and_positive_rates(dyes):
    result = estimate(dyes)
    # 24 months to comply, so 8 of the first 10 years carry the yearly cost.
    # The cost starts at its first-year level and moves a tenth of the way each year.
    first, last = result.draws["ongoing"], result.draws["ongoing_year_10"]
    by_hand = (result.draws["total"] + sum(first + (last - first) * year / 10 for year in range(8))).median()
    assert result.present_value(0.0)["median"] == pytest.approx(by_hand)
    assert result.annualized(0.0)["median"] == pytest.approx(by_hand / 10)
    one_time = estimate(dyes, method="fda")
    assert one_time.annualized(0.0)["median"] == pytest.approx(one_time.summary().loc["total", "median"] / 10)
    # Spreading a cost paid at the start costs more at a higher rate.
    assert one_time.annualized(0.07)["median"] > one_time.annualized(0.03)["median"]


def test_sensitivity_has_base_first(dyes):
    assert sensitivity(dyes)["case"].iloc[0] == "Base case"


def test_rushed_recipe_work_costs_more():
    base, some, every = (estimate(load_policy("sodium_targets_2024").with_(rushed_recipe_share=share)).draws["total"].median()
                         for share in (0, 0.6, 1))
    assert base < some < every


def test_rushing_everything_matches_a_12_month_deadline_per_recipe():
    dyes = load_policy("hr5027_food_dyes")
    off = ("product_exit", "turnover", "routine", "responses", "late_labels")  # these also depend on the months
    rushed, short = (estimate(p, without=off).draws["reformulation"].median()
                     for p in (dyes.with_(rushed_recipe_share=1), dyes.with_(compliance_months=12)))
    assert rushed == pytest.approx(short)


def test_share_of_the_deadline_cost():
    dyes = load_policy("hr5027_food_dyes")  # 24 months, which RTI calls short only for large companies
    none, full, twice = (estimate(dyes.with_(deadline_cost_share=s)).draws["total"].median() for s in (0, 1, 2))
    assert none < full < twice
    drawn = estimate(dyes).draws["total"]
    assert none < drawn.median() < full  # by default, somewhere between none and all of it
    year = dyes.with_(compliance_months=12)
    wide, narrow = (np.log(estimate(q).draws["total"]).std() for q in (year, year.with_(deadline_cost_share=0.5)))
    assert wide > narrow
    a, b = (estimate(dyes.with_(deadline_cost_share=s), method="fda").draws["total"] for s in (0, 1))
    assert (a == b).all()
    assert costs.deadline_multiplier(12, "medium", 0) == 1 and costs.deadline_multiplier(12, "medium", 0.5) == 1.625
    with pytest.raises(ValueError):
        dyes.with_(deadline_cost_share=-0.1)


def test_only_short_deadlines_show_the_deadline_cases(dyes):
    label = "Short deadlines add no cost"
    assert label in set(sensitivity(dyes)["case"])
    assert label not in set(sensitivity(dyes.with_(compliance_months=36))["case"])


def test_rushed_share_leaves_fdas_method_and_short_deadlines_alone():
    dyes = load_policy("hr5027_food_dyes")
    for policy, method in ((dyes, "fda"), (dyes.with_(compliance_months=12), "expanded")):
        a, b = (estimate(policy.with_(rushed_recipe_share=s), method=method).draws["total"] for s in (0, 1))
        assert (a == b).all()
    with pytest.raises(ValueError):
        dyes.with_(rushed_recipe_share=1.5)


def one_group(**extra):
    group = {"name": "g", "category": "Dairy", "formulas": {"count": [10, 10, 10]},
             "annual_sales": {"dollars": [1e12, 1e12, 1e12]}} | extra
    return Policy(name="t", compliance_months=36, ingredient_role="major", product_groups=(group,))


def test_ongoing_cost_by_hand():
    """Sales so large that nothing is dropped: yearly cost is the share times sales."""
    result = estimate(one_group(ongoing_cost_share=[0.02, 0.02, 0.02]))
    assert result.draws["ongoing"].median() == pytest.approx(0.02 * 1e12, rel=0.01)
    assert estimate(one_group(ongoing_cost_share=[0.02, 0.02, 0.02]), method="fda").draws["ongoing"].max() == 0


def test_ongoing_cost_makes_dropping_more_likely():
    cheap, dear = (one_group(annual_sales={"dollars": [1e7, 1e7, 1e7]}, ongoing_cost_share=[s, s, s]) for s in (0, 0.2))
    assert estimate(dear).counts["dropped"] > estimate(cheap).counts["dropped"]
    assert estimate(dear, without=("ongoing",)).counts["dropped"] == estimate(cheap).counts["dropped"]


def test_ongoing_cost_is_not_in_the_one_time_total(dyes):
    a, b = estimate(dyes, without=("ongoing",)), estimate(dyes.with_(ongoing_cost_share=(0, 0, 0)))
    assert np.allclose(a.draws["total"], b.draws["total"])
    assert (a.draws["ongoing"] > 0).all()


@pytest.mark.parametrize("bad", [(0.1, 0.05, 0.2), (0, 0.1), (-0.1, 0, 0.1)])
def test_bad_ongoing_shares_rejected(dyes, bad):
    with pytest.raises(ValueError):
        dyes.with_(ongoing_cost_share=bad)


def limit(**kwargs):
    return {"nutrient": "sodium_mg", "per": "100g"} | kwargs


def test_nutrient_cut_by_hand():
    table = products.nutrient_table()
    per_100g = products.required_cut([limit(max=400)])
    i = table.index[(table["sodium_mg"] == 800)][0]
    assert per_100g[i] == pytest.approx(0.5)
    assert (per_100g[table["sodium_mg"] <= 400] == 0).all()
    per_serving = products.required_cut([limit(max=100, per="serving")])
    assert per_serving[i] == pytest.approx(max(0, 1 - 100 / (800 * table["serving"][i] / 100)))
    per_kcal = products.required_cut([limit(max=100, per="100kcal")])
    assert per_kcal[i] == pytest.approx(max(0, 1 - 100 / (800 / table["kcal"][i] * 100)))


def test_tighter_and_wider_limits_catch_more():
    def count(*rules):
        return products.from_limits(rules)["upcs"].sum()

    assert count(limit(max=300)) > count(limit(max=600))
    assert count(limit(max=300, foods=["Dairy"])) < count(limit(max=300))
    assert count(limit(max=600), {"nutrient": "added_sugars_g", "max": 10}) > count(limit(max=600))
    assert count(limit(max_by_food={"Cheese": 600})) == pytest.approx(count(limit(max=600, foods=["Cheese"])))


def test_finer_food_types_override_the_usda_group():
    table = products.nutrient_table()
    parmesan = table["type"] == "Hard Italian cheese"
    assert parmesan.sum() > 100
    cut = products.required_cut([limit(max_by_food={"Cheese": 600, "Hard Italian cheese": None})])
    assert (cut[parmesan] == 0).all()
    assert (cut[(table["food"] == "Cheese") & ~parmesan & (table["sodium_mg"] > 600)] > 0).all()


def test_average_targets_are_met_with_the_fewest_changes():
    table = products.nutrient_table()
    cheese = table["food"] == "Cheese"
    rule = limit(max_by_food={"Cheese": 2000}, mean_by_food={"Cheese": 500})
    cut = products.required_cut([rule])
    after = (table["sodium_mg"] * (1 - cut))[cheese]
    assert after.mean() == pytest.approx(500, abs=0.5)
    # Every product cut ends at the same level, and none below that level is touched.
    assert after[cut[cheese] > 0].std() < 0.01
    assert table["sodium_mg"][cheese][cut[cheese] == 0].max() <= after.max() + 0.01


def test_average_targets_cost_more_and_are_off_by_default():
    policy = load_policy("sodium_targets_2024")
    assert not policy.meet_averages
    low = estimate(policy).summary().loc["total", "median"]
    assert estimate(policy.with_(meet_averages=True)).summary().loc["total", "median"] > 1.3 * low


def test_exempt_foods_are_left_out():
    table = products.nutrient_table()
    sugars = products.MOSTLY_THE_NUTRIENT["added_sugars_g"]
    rule = {"nutrient": "added_sugars_g", "max": 5, "exempt": sugars}
    assert (products.required_cut([rule])[table["food"].isin(sugars)] == 0).all()
    assert set().union(*products.MOSTLY_THE_NUTRIENT.values()) <= set(table["food"].cat.categories)


def test_sugar_is_harder_to_cut_where_it_gives_bulk():
    def major(food):
        found = products.from_limits([{"nutrient": "added_sugars_g", "max": 10, "foods": [food]}])
        return found[found["role"] == "major"]["upcs"].sum() / found["upcs"].sum()

    assert major("Bakery") > major("Breakfast Cereal")


def test_bigger_cuts_are_harder():
    roles = products.from_limits([limit(max=2000, foods=["Cheese"])]).groupby("role")["upcs"].sum()
    tight = products.from_limits([limit(max=300, foods=["Cheese"])]).groupby("role")["upcs"].sum()
    assert tight["major"] / tight.sum() > roles.get("major", 0) / roles.sum()


def test_limit_no_product_breaks_costs_nothing():
    policy = Policy(name="t", compliance_months=36, ingredient_role="by_cut", limits=(limit(max=1e9),))
    assert estimate(policy).summary().loc["total", "median"] == 0


@pytest.mark.parametrize("bad", [
    limit(max=5, nutrient="salt"), limit(max=5, per="cup"), limit(), limit(max=5, foods=["Cheeze"]), limit(max=-1),
    limit(max=5, max_by_food={"Cheese": 5}), limit(max=5, exempt=["Cheeze"]),
])
def test_bad_limits_rejected(bad):
    with pytest.raises(ValueError):
        products.from_limits([bad])


def test_groups_and_roles_add_up_to_the_total():
    result = estimate(load_policy("sodium_targets_2024"))
    # These are medians, and the count of meat foods varies on its own, so they do not add up exactly.
    assert result.by_group["upcs"].sum() == pytest.approx(result.counts["upcs"], rel=0.01)
    assert result.by_role["upcs"].sum() == pytest.approx(result.counts["upcs"], rel=0.01)


def test_step_cost_by_hand():
    p = load()["steps"]
    row = steps.table("major", "large").set_index("step").loc["plant"]
    spec, scale, redo = p["work"]["plant"], p["scale"]["values"]["large"]["other"][1], 1 + p["redo"]["value"]
    pay = (0.6 * p["pay"]["values"]["production"] + 0.4 * p["pay"]["values"]["scientist"]) / 2080 * 2
    assert row["hourly"] == pytest.approx(pay)
    assert row["total"] == pytest.approx((spec["hours"]["major"][1] * pay + spec["bought"]["major"][1]) * scale * redo)


def test_step_ranges_are_ordered():
    p = load()["steps"]
    for name, spec in p["work"].items():
        assert sum(spec["staff"].values()) == pytest.approx(1), name
        for kind in steps.KINDS:
            for low, middle, high in spec[kind].values():
                assert 0 <= low <= middle <= high, name
            easy, functional, major = (spec[kind][r][1] for r in costs.ROLES)
            assert easy <= functional <= major, name


def test_bigger_firms_and_harder_changes_cost_more():
    built = steps.Draws(np.random.default_rng(0), 5_000, 2025)
    median = {(r, s): np.median(sum(built.cost(r, s).values())) for r in costs.ROLES for s in costs.EXPANDED_SIZES}
    for role in costs.ROLES:
        row = [median[role, s] for s in costs.EXPANDED_SIZES]
        assert row == sorted(row)
    for size in costs.EXPANDED_SIZES:
        column = [median[r, size] for r in costs.ROLES]
        assert column == sorted(column)


def test_step_changes_scale_the_draws():
    same, more = (steps.Draws(np.random.default_rng(0), 100, 2025, c) for c in (None, {"major": {"recipe": {"hours": 1800}}}))
    assert np.allclose(more.cost("major", "medium")["recipe"], 2 * same.cost("major", "medium")["recipe"])
    assert np.allclose(more.cost("major", "medium")["plant"], same.cost("major", "medium")["plant"])
    assert np.allclose(more.cost("minor_functional", "small")["recipe"], same.cost("minor_functional", "small")["recipe"])


def test_step_changes_reach_the_estimate(dyes):
    base = median(dyes)
    assert median(dyes, step_changes=steps.scaled("hours", 2)) > base > median(dyes, step_changes=steps.scaled("hours", 0.5))
    assert median(dyes, method="fda", step_changes=steps.scaled("hours", 2)) == median(dyes, method="fda")
    # A cost that is normally zero can be added.
    assert median(dyes, step_changes={"minor_functional": {"plan": {"bought": 50_000}}}) > base


@pytest.mark.parametrize("bad", [
    {"huge": {}}, {"major": {"cook": {"hours": 1}}}, {"major": {"plan": {"days": 1}}}, {"major": {"plan": {"hours": -1}}},
    {"major": {"plan": {"hours": float("nan")}}},
])
def test_bad_step_changes_rejected(dyes, bad):
    with pytest.raises(ValueError):
        estimate(dyes, step_changes=bad)


def test_further_recipes_cost_less(dyes):
    built = steps.Draws(np.random.default_rng(0), 5_000, 2025)
    share = built.repeat_share("minor_functional", "medium")
    assert (share > 0).all() and (share <= 1).all()
    assert median(dyes.with_(repeat_cost_share=1.0)) == pytest.approx(median(dyes, without=("shared_work",)))


def test_yearly_cost_drifts_within_bounds(dyes):
    p, result = load()["ongoing"]["change_after_10_years"], estimate(dyes)
    change = result.draws["ongoing_year_10"] / result.draws["ongoing"] - 1
    assert p["low"] <= change.min() and change.max() <= p["high"]


def by_hand(kind, category, grams, end="value"):
    return products._extra_per_gram(kind, category)[("low", "value", "high").index(end)] * grams


def test_nutrient_costs_by_hand():
    # 4 grams of salt from a kilogram of cheese, replaced at 7 times the price of salt
    assert by_hand("sodium", "Dairy", 4 / 2.54) == pytest.approx(0.004 * 0.26 * 6 / 9.4)
    # The same cut is a bigger share of the price of a cheaper food.
    assert by_hand("sodium", "Packaged fruit/vegetable", 1) > by_hand("sodium", "Dairy", 1)
    assert by_hand("sugar", "Bakery", 100) == pytest.approx(0.1 * 2.8 / 8.0)
    assert by_hand("saturated_fat", "Bakery", 40) == pytest.approx(0.04 * 2.3 / 8.0)
    # Meals hold meat fat, milk fat and firm fat, in equal parts.
    assert by_hand("saturated_fat", "Main Dishes and Meals", 40) == pytest.approx(0.04 * (6.1 + 0 + 2.3) / 3 / 6.5)
    assert by_hand("sugar", "Beverages", 100, "high") == 0
    p, categories = load()["ongoing"]["nutrients"], set(load()["categories"]["values"])
    assert set(p["food_price"]["value"]) == categories
    for kind in ("sugar", "saturated_fat"):
        assert set(p["food_price_changes"][kind]) <= categories
    fat = p["saturated_fat"]
    assert set(fat["fat_in"]) == categories
    assert {f for fats in fat["fat_in"].values() for f in fats} == set(fat["added_cost"])
    for cost in (p["sugar"]["added_cost"], *fat["added_cost"].values()):
        assert 0 <= cost["low"] <= cost["value"] <= cost["high"]
    assert p["sodium"]["substitute_multiple"]["low"] >= 1


def test_costs_of_several_nutrients_add_up():
    salt = limit(max=300, foods=["Cookies"])
    sugar = {"nutrient": "added_sugars_g", "per": "serving", "max": 5.0, "foods": ["Cookies"]}
    fat = {"nutrient": "saturated_fat_g", "per": "serving", "max": 2.0, "foods": ["Cookies"]}
    removed = products.grams_removed([salt, sugar, fat])
    assert (removed >= 0).all().all() and (removed.max() > 0).all()
    alone = products.grams_removed([sugar])
    assert alone["sugar"].equals(removed["sugar"]) and alone["sodium"].max() == 0
    # Total and added sugars are the same sugar.
    total = {**sugar, "nutrient": "total_sugars_g"}
    both = products.grams_removed([sugar, total])["sugar"]
    assert both.equals(np.maximum(alone["sugar"], products.grams_removed([total])["sugar"]))
    for low, middle, high in products.yearly_cost_shares([salt, sugar, fat]).values():
        assert 0 <= low <= middle <= high < 0.3


def test_tighter_limits_cost_more_each_year():
    # One food at a time, because a tighter limit on a whole category brings in different foods.
    for nutrient, food, category, loose, tight in (("sodium_mg", "Cheese", "Dairy", 300, 100),
                                                   ("added_sugars_g", "Cookies", "Bakery", 15, 5),
                                                   ("saturated_fat_g", "Cookies", "Bakery", 5, 2)):
        costs = [products.yearly_cost_shares([{"nutrient": nutrient, "per": "100g", "max": m, "foods": [food]}])[category, "major"]
                 for m in (loose, tight)]
        assert costs[0][1] < costs[1][1]
    policy = Policy(name="t", compliance_months=36, ingredient_role="by_cut", limits=(limit(max=300, foods=["Cheese"]),))
    # A policy that states its own yearly share keeps it.
    assert estimate(policy.with_(ongoing_cost_share=(0.0, 0.0, 0.0))).draws["ongoing"].max() == 0
    assert (estimate(policy).draws["ongoing"] > 0).all()


def test_equipment_adds_to_the_cost_of_each_recipe():
    """Ten recipes, nothing dropped because sales are huge."""
    plain = one_group(size="medium")
    with_equipment, without = (estimate(p, without=("turnover",)).draws["total"]
                               for p in (plain.with_(equipment_per_recipe=25_000), plain))
    extra = with_equipment - without
    assert extra.median() == pytest.approx(10 * 25_000, rel=0.01)
    assert median(plain, method="fda") == median(plain.with_(equipment_per_recipe=25_000), method="fda")
    with pytest.raises(ValueError):
        plain.with_(equipment_per_recipe=-1)


def test_planned_changes_save_more_with_a_later_deadline():
    def saving(months):
        policy = load_policy("sodium_targets_2024").with_(compliance_months=months)
        return 1 - median(policy) / median(policy, without=("routine",))

    assert 0 < saving(12) < saving(48) < 0.15


def test_two_laws_cost_less_together_than_apart():
    dyes, sodium = load_policy("hr5027_food_dyes"), load_policy("sodium_targets_2024")
    table = overlap(dyes, sodium).set_index("case")
    first, second, both = (table.loc[c] for c in ("First law alone", "Second law alone", "Both together"))
    for column in ("upcs", "median"):
        assert max(first[column], second[column]) < both[column] < first[column] + second[column]
    same = overlap(dyes, dyes).set_index("case")
    assert same.loc["Both together", "median"] == pytest.approx(same.loc["First law alone", "median"])


def test_three_laws_and_two_deadlines():
    dyes, sodium, oils = (load_policy(n) for n in ("hr5027_food_dyes", "sodium_targets_2024", "hr10913_preservatives"))
    two = overlap(dyes, sodium)["median"]
    three = overlap(dyes, sodium, more=(oils,))
    assert list(three["case"]) == ["First law alone", "Second law alone", "Third law alone", "All together"]
    assert two.iloc[-1] < three["median"].iloc[-1] < three["median"][:-1].sum()
    later = overlap(dyes, sodium, more=(oils,), deadline="later")["median"]
    assert later.iloc[-1] < three["median"].iloc[-1]
    with pytest.raises(ValueError):
        overlap(dyes, sodium, deadline="never")


def test_overlap_needs_two_national_laws():
    with pytest.raises(ValueError):
        overlap(load_policy("hr5027_food_dyes"), load_policy("wv_hb2354"))
    with pytest.raises(ValueError):
        overlap(load_policy("school_added_sugars_2024"), load_policy("sodium_targets_2024"))


def test_scaling_a_limit():
    policy = load_policy("sodium_targets_2024")
    assert median(scale_limits(policy, 0.8)) > median(policy) > median(scale_limits(policy, 1.2))
    assert scale_limits(policy, 0.5).limits[0]["max_by_food"]["Bagels"] == 230


def test_file_mix_moves_products_but_keeps_the_total():
    dyes = ["red_40", "yellow_5"]
    by_count, by_file = (products.from_ingredients(dyes, file_mix=m) for m in (False, True))
    assert by_file["upcs"].sum() == pytest.approx(by_count["upcs"].sum())
    candy = "Confectionary/Dessert/Sweeteners and Sugars"
    share = by_file[by_file["category"] == candy]["upcs"].sum() / by_file["upcs"].sum()
    # Candy alone is 33.4% of dyed products in 2025 store data. This category also holds desserts.
    assert 0.33 < share < 0.42


def sugar_cap(grams):
    return Policy(name="cap", compliance_months=36, ingredient_role="by_cut",
                  limits=({"nutrient": "total_sugars_g", "max": grams, "per": "100g"},))


def test_some_products_cannot_meet_a_tight_limit():
    policy = sugar_cap(10)
    assert {"Candy", "Cookies"} <= set(products.hardest_foods(policy.limits)[:5])
    result, before = (estimate(policy, draws=1000, without=w) for w in ((), ("technical_limits",)))
    assert result.counts["cannot"] > 0.2 * result.counts["upcs"] and before.counts["cannot"] == 0
    assert result.counts["dropped"] > before.counts["dropped"]
    assert estimate(policy, draws=1000, method="fda").counts["cannot"] == 0


def test_draft_sodium_limits_are_within_reach():
    policy = load_policy("sodium_targets_2024")
    result = estimate(policy, draws=1000)
    assert result.counts["cannot"] < 0.05 * result.counts["upcs"]
    # Averages can be met by many small cuts, so they put nothing more out of reach.
    averages = estimate(policy.with_(meet_averages=True), draws=1000)
    assert averages.counts["cannot"] < 0.05 * averages.counts["upcs"]


def test_profit_won_by_rivals_is_left_out_of_the_total(dyes):
    result, all_lost = estimate(dyes), estimate(dyes, without=("rivals",))
    d = result.draws
    assert (all_lost.draws["won_by_rivals"] == 0).all()
    # What companies do depends on their own loss, so only the accounting changes.
    assert result.counts == all_lost.counts
    assert np.allclose(d["total"] + d["won_by_rivals"], all_lost.draws["total"])
    # Few products go, so the share lost barely rises above the one drawn for a single product.
    p, share = load()["exit"]["lost_to_industry"], d["lost_products"] / (d["lost_products"] + d["won_by_rivals"])
    assert p["low"] <= share.min() and share.max() <= 1.05 * p["high"]
    assert result.by_group["won_by_rivals"].sum() > 0
    assert (estimate(dyes, method="fda").draws["won_by_rivals"] == 0).all()


def test_industry_loses_more_when_most_of_a_food_goes():
    sodium = load_policy("sodium_targets_2024")

    def share(policy, **options):
        d = estimate(policy, draws=1000, **options).draws
        return np.median(d["lost_products"] / (d["lost_products"] + d["won_by_rivals"]))

    off = {"without": ("fewer_rivals",)}
    mild, tight = scale_limits(sodium, 1.2), scale_limits(sodium, 0.6)
    assert share(mild) == pytest.approx(share(mild, **off), rel=0.01)
    assert share(tight, **off) < 0.9 * share(tight) < 0.9
    # It only moves profit between the industry and competitors; what companies do is unchanged.
    a, b = estimate(tight, draws=500, **off), estimate(tight, draws=500)
    assert a.counts == b.counts
    assert np.allclose(a.draws["total"] + a.draws["won_by_rivals"], b.draws["total"] + b.draws["won_by_rivals"])


def test_a_product_that_cannot_change_is_not_changed():
    result = estimate(sugar_cap(10), draws=1000)
    shares = result.by_response.set_index("response")["share_of_products"]
    assert shares["Reformulated everywhere"] <= 1 - result.counts["cannot"] / result.counts["upcs"] + 1e-9
    state = estimate(sugar_cap(10).with_(market_share=0.3), draws=1000).by_response.set_index("response")["share_of_products"]
    assert state[["Reformulated everywhere", "Separate version for the regulated market"]].sum() < 1 - result.counts["cannot"] / result.counts["upcs"]


def test_peer_multiple_matches_the_published_results():
    """The setting should follow scripts/peer_multiple.csv, not drift from it."""
    path = Path(__file__).parents[1] / "scripts" / "peer_multiple.py"
    spec = importlib.util.spec_from_file_location("peer_multiple", path)
    script = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(script)
    rows = pd.read_csv(path.with_suffix(".csv"))
    rows = rows[(rows["nutrient"] != "saturated fat") & (rows["met_before"] < 0.75)]
    p = load()["technical_limit"]["peer_multiple"]
    assert p["low"] == pytest.approx(script.fit(rows, 0.5), abs=0.05)
    assert p["value"] == pytest.approx(script.fit(rows[rows["law"] != "Mexico"], 0.75), abs=0.05)


def test_sensitivity_skips_settings_that_do_nothing(dyes):
    label = "Without products that no recipe change can bring into line"
    assert label not in set(sensitivity(dyes)["case"])
    assert label in set(sensitivity(sugar_cap(10))["case"])


def test_fixed_inputs(dyes):
    low, base, high = (estimate(dyes, fixed=f).draws["total"].median() for f in ({"loss_multiple": 0.25}, None, {"loss_multiple": 1.4}))
    assert low < base < high
    assert estimate(dyes, fixed={"lost_to_industry": 0.5}).draws["reformulation"].equals(estimate(dyes).draws["reformulation"])
    sodium = load_policy("sodium_targets_2024")
    assert estimate(sodium, fixed={"peer_multiple": 0.9}).counts["cannot"] > estimate(sodium).counts["cannot"]
    for bad in ({"nope": 1.0}, {"loss_multiple": 0.0}):
        with pytest.raises(ValueError):
            estimate(dyes, fixed=bad)


@pytest.mark.parametrize("name", ["sodium_targets_2024", "fda_nutrition_box_2025"])
def test_store_count_spreads_the_same_sales_over_more_products(name):
    policy = load_policy(name)
    base, more = (estimate(policy, product_counts=c, draws=2000) for c in ("fda", "store"))
    a, b = (r.by_group.set_index("group") for r in (base, more))
    ratio = b["upcs"] / a["upcs"]
    assert ratio["Dairy"] == pytest.approx(61_400 / (33_974 + 130))
    assert ratio.min() >= 1 and ratio.max() < 2.5
    assert (a["upcs"] * a["sales_per_product"]).sum() == pytest.approx((b["upcs"] * b["sales_per_product"]).sum())
    assert more.draws["total"].median() > base.draws["total"].median()
    if policy.check_every_product:
        assert more.draws["checking"].median() / base.draws["checking"].median() == pytest.approx(ratio.mean(), rel=0.3)


def test_store_count_only_where_a_policy_has_no_count_of_its_own(dyes):
    for policy in (dyes, load_policy("school_added_sugars_2024"), load_policy("canada_front_label")):
        assert policy.has_own_counts
        with pytest.raises(ValueError):
            estimate(policy, product_counts="store")
    with pytest.raises(ValueError):
        estimate(load_policy("upf_label"), product_counts="guess")


def test_store_count_total():
    """Tables B3 and B4 of the report give counts and rounded shares by kind of food. Their ratio is the total for each."""
    tables = {"sweet": [6_551 / .174, 7_611 / .126, 11_261 / .231, 22_658 / .169], "meals": [16_244 / .128, 9_319 / .166],
              "dairy": [5_959 / .097], "sauces": [6_935 / .117]}
    for group, parts in zip(load()["store_counts"]["groups"], tables.values()):
        assert group["products"] == pytest.approx(sum(parts), rel=0.002)
    # Drinks, produce, and processed fish, meat and eggs keep the count from FDA and USDA.
    kept = 19_302 + 27_057 + 10_287 + 40 + 430 + 18_620
    counted = costs.products_on_market()
    assert sum(n * costs.store_count_ratio(c) for c, n in counted.items()) == pytest.approx(280_900 + 183_000 + 61_400 + 59_300 + kept, rel=0.002)


def test_technical_limits_leave_other_rules_alone(dyes):
    for policy in (dyes, load_policy("school_added_sugars_2024"), load_policy("canada_front_label")):
        assert median(policy) == pytest.approx(median(policy, without=("technical_limits",)))


def test_foods_that_can_change_match_chile():
    """Share of over-limit best sellers that got under Chile's final cut-off in four years (Rebolledo et al. 2025)."""
    table = products.nutrient_table()
    observed = {("total_sugars_g", 5, "Soda"): 0.61, ("total_sugars_g", 5, "Milk"): 0.85, ("total_sugars_g", 10, "Yogurt"): 1.0,
                ("total_sugars_g", 10, "Cereal"): 0.48, ("total_sugars_g", 10, "Cookies & Biscuits"): 0.07,
                ("total_sugars_g", 10, "Ice Cream & Frozen Yogurt"): 0.37, ("total_sugars_g", 10, "Candy"): 0.05,
                ("sodium_mg", 400, "Breads & Buns"): 0.77, ("sodium_mg", 400, "Cheese"): 0.12,
                ("sodium_mg", 400, "Sausages, Hotdogs & Brats"): 0.07, ("sodium_mg", 100, "Canned Soup"): 0.13}
    able = {}
    for nutrient, most, food in observed:
        limits = [{"nutrient": nutrient, "max": most, "per": "100g"}]
        over = (table["food"] == food) & (products.required_cut(limits) > 1e-4)
        able[nutrient, most, food] = (products.multiple_needed(limits)[over] <= 1.5).mean()
    ranks = pd.DataFrame({"able": able, "observed": observed}).rank()
    assert ranks["able"].corr(ranks["observed"]) > 0.6


@pytest.mark.parametrize("method", ["fda", "expanded"])
@pytest.mark.parametrize("name", ["hr5027_food_dyes", "sodium_targets_2024", "wv_hb2354", "upf_label", "fda_nutrition_box_2025",
                                  "school_added_sugars_2024", "hr10913_preservatives", "nitrite_ban_any_source"])
def test_costs_by_company_size_add_up(name, method):
    result = estimate(load_policy(name), method=method, draws=500)
    assert list(result.size_draws) == list(costs.size_shares(split_medium=method == "expanded"))
    for column in result.draws:
        added = sum(d[column] for d in result.size_draws.values())
        assert np.allclose(added, result.draws[column], rtol=1e-9, atol=1), column
    table = result.by_size()
    assert table["share_of_products"].sum() == pytest.approx(1, abs=0.01) and table["share_of_sales"].sum() == pytest.approx(1, abs=0.01)


def test_cost_by_company_size_by_hand():
    """One label change, no choice to make: each size pays by its share of products and earns by its share of sales."""
    box = load_policy("fda_nutrition_box_2025")
    table = estimate(box, method="fda", draws=2000).by_size(rate=0.0, years=10).set_index("size")
    small = table.loc["Under $1M"]
    assert small["upcs"] / table["upcs"].sum() == pytest.approx(0.19)
    # The smallest 19% of makers' products sit below -0.878 on a normal scale. Their sales share is the normal share below -0.878 - 1.17.
    assert small["share_of_sales"] == pytest.approx(float(costs.normal_cdf(-0.878 - 1.17)), rel=0.02)
    assert small["one_time_share_of_sales"] == pytest.approx(small["cost_per_product"] / small["sales_per_product"], rel=0.01)
    assert small["annual_share_of_sales"] == pytest.approx(small["one_time_share_of_sales"] / 10, rel=0.01)  # no discounting


def test_choice_when_affected_products_lean_toward_some_sizes():
    """A rule that hits big companies' products most, against picking the cheapest response one by one."""
    rng = np.random.default_rng(3)
    value, spread, link, market, affected = 1e6, 2.2, 1.17, (0.3, 0.6, 0.1), (0.1, 0.6, 0.3)
    firm = np.sort(rng.standard_normal(1_500_000))
    worth = np.exp(np.log(value) - spread**2 / 2 + link * firm + np.sqrt(spread**2 - link**2) * rng.standard_normal(firm.size))
    size = np.searchsorted(np.cumsum(market)[:2], np.arange(firm.size) / firm.size, side="right")
    weight = (np.array(affected) / np.array(market))[size]
    fixed = np.array([2e4, 6e4, 2e5])
    fix = fixed[size] < worth
    tiers = [(share, [(np.array([cost]), np.zeros(1)), (np.zeros(1), np.ones(1))]) for share, cost in zip(affected, fixed)]
    spans = list(costs.tier_spans(dict(enumerate(market))).values())
    out = costs.choose_by_size(tiers, np.array([value]), np.array([spread]), 0.0, link, spans)
    for k, (kept, dropped) in enumerate(out):
        here = weight * (size == k) / firm.size
        assert kept[0][0] == pytest.approx((here * fix).sum(), abs=0.003)
        assert dropped[2][0] == pytest.approx((here * ~fix * worth).sum(), rel=0.03)
    relative = costs.relative_sales(dict(enumerate(market)), link)
    assert sum(a * relative[k] for k, a in enumerate(affected)) == pytest.approx(np.average(worth, weights=weight) / value, rel=0.05)


def test_company_sizes_of_affected_products(dyes):
    """Small companies use dyes less often, and pledges take out large companies' products."""
    counted = {b: estimate(dyes, baseline=b, draws=500).by_size().set_index("size")["share_affected"] for b in ("gross", "incremental")}
    assert counted["gross"]["Under $1M"] < counted["gross"]["$10M to $500M"] < counted["gross"]["Over $500M"]
    assert counted["incremental"]["Over $500M"] < 0.75 * counted["gross"]["Over $500M"]
    assert counted["incremental"]["Under $1M"] > 0.95 * counted["gross"]["Under $1M"]
    even = estimate(dyes, without=("maker_mix",), draws=500).by_size()
    assert even["share_affected"].max() == pytest.approx(even["share_affected"].min())


def test_every_product_mirrors_the_market():
    market = products.market_by_maker()
    for category, makers in market.items():
        assert sum(makers.values()) == pytest.approx(costs.products_on_market()[category])
    total = sum(sum(makers.values()) for makers in market.values())
    for size, share in costs.size_shares(split_medium=True).items():
        assert sum(makers[size] for makers in market.values()) / total == pytest.approx(share, abs=0.015)


def test_dyed_products_move_to_larger_companies_but_totals_stay():
    """Loan records change which companies make dyed products, not how many there are."""
    policy = load_policy("hr5027_food_dyes")
    table = products.from_ingredients(policy.substances, policy.already_banned)
    market = costs.size_shares(split_medium=True)
    use, sizes = products.dye_use_by_size(), costs.EXPANDED_SIZES
    brands = products.nutrient_table()
    brands = brands[~brands["private_label"]]
    assert set(use.index) == set(sizes) and (use["low"] < use["by_loan"]).all() and (use["by_loan"] < use["high"]).all()
    now = products.maker_mix(table, market)
    even = use.assign(by_loan=use["by_count"])
    real, products.dye_use_by_size = products.dye_use_by_size, lambda: even
    try:
        before = products.from_ingredients(policy.substances, policy.already_banned)
    finally:
        products.dye_use_by_size = real
    was = products.maker_mix(before, market)
    pd.testing.assert_series_equal(table["upcs"], before["upcs"])
    assert now["small"] < 0.6 * was["small"] and now["large"] > was["large"]
    store = table["private_label"]
    pd.testing.assert_frame_equal(table.loc[store, list(sizes)], before.loc[store, list(sizes)], check_dtype=False)


def test_dye_use_by_number_of_products_matches_the_product_file():
    brands = products.nutrient_table()
    brands = brands[~brands["private_label"]].assign(dyed=lambda t: [bool(s & products.DYES) for s in t["substances"]])
    foods = brands["category"].value_counts(normalize=True)
    rates = brands.pivot_table(index="category", columns="maker", values="dyed", aggfunc="mean")
    for size, stated in products.dye_use_by_size()["by_count"].items():
        assert (rates[size] * foods).sum() == pytest.approx(stated, abs=0.004)


def test_a_ban_with_no_dyes_keeps_its_makers():
    use = products.dye_use_by_size()
    table = products.from_ingredients(["bha"])
    hits = products.prevalence_table()
    hits = hits[(hits["vintage"] == "2023+") & np.array(["bha" in s for s in hits["substances"]])]
    # BHA is also in products with dyes, but only dyes on the banned list count.
    listed = products.prevalence_table().query("vintage == '2023+'").groupby(["category", "meat"])["upcs"].sum()
    counted = {(c, m): costs.products_on_market(m)[c] - (costs.products_on_market(False)[c] if m else 0) for c, m in listed.index}
    stands_for = hits["upcs"] * [counted[key] / listed[key] for key in zip(hits["category"], hits["meat"])]
    assert table[list(costs.EXPANDED_SIZES)].sum().sum() == pytest.approx(stands_for.sum())
    for size in costs.EXPANDED_SIZES:
        assert table[size].sum() == pytest.approx(stands_for[hits["maker"] == size].sum())
    assert use.loc["small", "by_loan"] < use.loc["small", "by_count"]


@pytest.mark.parametrize("name", ["hr5027_food_dyes", "wv_hb2354"])
def test_measured_sales_do_not_depend_on_who_makes_the_products(name):
    """Store sales per dyed product already reflect the makers, so the mix must not raise them again."""
    policy = load_policy(name)
    options = {"baseline": "gross", "draws": 500}
    sales = [sum(part["sales"] for part in estimate(policy, **options, without=w).size_draws.values()) for w in ((), ("maker_mix",), ("firm_sizes",))]
    np.testing.assert_allclose(sales[0], sales[1])
    np.testing.assert_allclose(sales[0], sales[2])
    # Without pledged products, which come mostly from large companies, the rest sell less on average.
    left = estimate(policy, draws=500)
    average = sum(p["sales"] for p in left.size_draws.values()).median() / left.counts["upcs"]
    assert average < 0.95 * np.median(sales[0]) / estimate(policy, **options).counts["upcs"]


def test_recipe_families_are_worked_out_for_any_ban(dyes):
    """Counted by hand from USDA's file: recipes with a tracked ingredient, for each company and food group."""
    assert dyes.formulas_per_family is None and dyes.family_size == pytest.approx(4.68, abs=0.01)
    assert load_policy("sodium_targets_2024").family_size == pytest.approx(3.45, abs=0.01)
    assert dyes.with_(formulas_per_family=2.0).family_size == 2
    assert load_policy("upf_label").family_size == load_policy("school_added_sugars_2024").family_size == 1
    ban = Policy(name="t", compliance_months=24, ingredient_role="major", substances=("potassium_bromate",))
    table = products.nutrient_table()
    hit = table[["potassium_bromate" in s for s in table["substances"]]]
    assert ban.family_size == hit["recipe"].nunique() / hit["family"].nunique()
    assert median(ban) < median(ban.with_(formulas_per_family=1.0))


def test_a_mix_of_easy_and_hard_changes():
    ban = load_policy("hr10913_preservatives")
    easy, hard = (ban.with_role(r) for r in ("minor_nonfunctional", "minor_functional"))
    assert easy.role_mix is None
    assert median(ban.with_(role_mix={"minor_functional": 1.0}), draws=500) == pytest.approx(median(hard, draws=500))
    at = {name: estimate(p, method="fda", draws=500).draws["total"] for name, p in (("mix", ban), ("easy", easy), ("hard", hard))}
    assert np.allclose(at["mix"], 0.37 * at["easy"] + 0.63 * at["hard"])
    assert "Ingredient role: minor functional" in set(sensitivity(ban)["case"])
    for wrong in ({"major": 0.5}, {"major": 1.5, "minor_functional": -0.5}, {"hard": 1.0}):
        with pytest.raises(ValueError, match="role_mix"):
            ban.with_(role_mix=wrong)
    with pytest.raises(ValueError, match="role_mix"):
        load_policy("sodium_targets_2024").with_(role_mix={"major": 1.0})


def test_a_ban_not_checked_in_stores_gets_a_wider_range(dyes):
    ban = Policy(name="t", compliance_months=24, ingredient_role="minor_functional", substances=dyes.substances)
    assert dyes.checked_in_stores and not ban.checked_in_stores and load_policy("upf_label").checked_in_stores
    spread = lambda p: (lambda s: s["p95"] / s["p5"])(estimate(p, draws=2000).summary().loc["ongoing"])
    assert spread(ban) > spread(dyes)


def _with_cannot(policy, share):
    return policy.with_(product_groups=tuple(g | {"cannot_change": [share] * 3} for g in policy.product_groups))


def test_products_that_cannot_be_made_safe_are_dropped():
    group = {"name": "g", "category": "Dairy", "formulas": {"count": [80, 80, 80]}, "annual_sales": {"dollars": [1e12, 1e12, 1e12]}}
    policy = Policy(name="t", compliance_months=24, ingredient_role="major", product_groups=(group,))
    all_can, some, few_can = (estimate(_with_cannot(policy, s), draws=2000) for s in (0.0, 0.25, 0.999))
    assert np.allclose(all_can.draws["total"], estimate(policy, draws=2000).draws["total"])
    assert all_can.counts["cannot"] == 0 and all_can.counts["dropped"] < 1  # sales this large are always worth a new recipe
    assert some.counts["cannot"] == pytest.approx(0.25 * some.counts["upcs"], rel=0.01)
    staying = 0.91**2  # the rest were due to be retired within two years
    assert some.counts["dropped"] == pytest.approx(0.25 * staying * some.counts["upcs"], rel=0.02)
    assert np.allclose(few_can.draws["reformulation"], 0.001 * all_can.draws["reformulation"], rtol=0.02)
    assert some.draws["reformulation"].median() == pytest.approx(0.75 * all_can.draws["reformulation"].median(), rel=0.02)


def test_share_that_cannot_change_applies_only_where_it_should():
    ban = load_policy("nitrite_ban_any_source")
    assert estimate(ban, draws=500).counts["cannot"] > 0
    assert estimate(ban, draws=500, without=("technical_limits",)).counts["cannot"] == 0
    assert estimate(ban, draws=500, method="fda").counts["cannot"] == 0
    assert "Without products that no recipe change can bring into line" in set(sensitivity(ban)["case"])
    assert "Without products that no recipe change can bring into line" not in set(sensitivity(load_policy("nitrite_ban_added"))["case"])
    for wrong in ([0.5, 0.2, 0.6], [0.1, 0.5, 1.2]):
        with pytest.raises(ValueError, match="cannot_change"):
            ban.with_(product_groups=(ban.product_groups[0] | {"cannot_change": wrong},))
    no_sales = {k: v for k, v in ban.product_groups[0].items() if k != "annual_sales"}
    with pytest.raises(ValueError, match="annual_sales"):
        ban.with_(product_groups=(no_sales,))


def nitrite_script():
    spec = importlib.util.spec_from_file_location("nitrite_count", Path(__file__).parents[1] / "scripts" / "nitrite_count.py")
    script = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(script)
    return script


def test_nitrite_products_are_sorted_by_what_they_are():
    """The counts in both nitrite cases come from scripts/nitrite_count.py."""
    script = nitrite_script()
    rows = [  # name, USDA food group, ingredients, added nitrite, vegetable source, kind
        ("smoked bacon", "Bacon, Sausages & Ribs", "pork, water, salt, sodium nitrite", True, False, "cured"),
        ("uncured bacon", "Bacon, Sausages & Ribs", "pork, salt, celery powder. no nitrates or nitrites added", False, True, "cured"),
        ("smoked sausage", "Cooked & Prepared", "pork, salt, spices, sodium nitrite", True, False, "cured"),
        ("original steak strips", "Other Snacks", "beef, sugar, salt, sodium nitrite", True, False, "jerky"),
        ("luncheon loaf", "Canned Meat", "pork, salt, sodium nitrite", True, False, "canned"),
        ("pepperoni pizza", "Pizza", "crust, cheese, pepperoni (pork, sodium nitrite)", True, False, "contains"),
        ("mild salsa", "Dips & Salsa", "tomatoes, onion, celery powder, salt", False, False, "contains"),
        ("breaded chicken nuggets", "Frozen Patties and Burgers", "chicken, breading, celery powder", False, False, None),
    ]
    out = script.sort_products(pd.DataFrame([row[:3] for row in rows], columns=["name", "group", "ing"]))
    for (name, *_, added, vegetable, kind), found in zip(rows, out.itertuples()):
        assert (found.added, found.vegetable) == (added, vegetable), name
        assert kind is None or found.kind == kind, name


def test_closing_the_celery_route_costs_more():
    """A ban that also covers vegetable sources reaches more products, and each is harder to change."""
    added, any_source = (estimate(load_policy(f"nitrite_ban_{n}")) for n in ("added", "any_source"))
    assert any_source.counts["upcs"] > added.counts["upcs"]
    for row in ("total", "ongoing"):
        assert any_source.summary().loc[row, "median"] > 1.5 * added.summary().loc[row, "median"]


@pytest.mark.parametrize("group, name, ingredients, meat", [
    ("Pepperoni, Salami & Cold Cuts", "turkey breast", "turkey breast, water, salt", True),
    ("Pizza", "pepperoni pizza", "flour, water, tomato, cheese, yeast, oil, sugar, pepperoni (pork, beef, salt)", True),
    ("Pizza", "four cheese pizza", "flour, water, cheese, salt", False),
    ("Canned Soup", "chicken noodle soup", "chicken broth, noodles, carrots, cooked chicken meat, salt", True),
    ("Canned Soup", "tomato soup", "tomatoes, chicken broth, salt", False),
    ("Pasta by Shape & Type", "beef flavor ramen", "noodles, salt, beef extract, artificial beef flavor", False),
    ("Prepared Subs & Sandwiches", "ham sandwich", "bread, ham, cheese", False),  # closed sandwiches are FDA's
    ("Frozen Patties and Burgers", "plant-based burger", "water, pea protein", False),
    ("Frozen Fish & Seafood", "cod fillets", "cod", False),
    ("Candy", "gummy candy", "sugar, gelatin (pork), color", False),
])
def test_meat_foods_are_told_apart(group, name, ingredients, meat):
    assert is_meat_food(group, name, ingredients) is meat


def test_meat_foods_are_counted_apart():
    """The count of meat foods is spread over categories as in USDA's file, and lands between USDA's own figures."""
    p, table = load()["meat_foods"], products.nutrient_table()
    assert sum(p["products"].values()) == p["count"]["value"]
    listed = table[table["meat"]]["category"].value_counts()
    for category, count in p["products"].items():
        assert count == pytest.approx(listed[category] / listed.sum() * p["count"]["value"], abs=60)
    fresh = 0.3064  # of the 56,905 labels USDA found in store data, and assumed for the 98,374 in the label database
    assert p["count"]["low"] < 56_905 * (1 - fresh) < p["count"]["value"] < 98_374 * (1 - fresh) == pytest.approx(p["count"]["high"], rel=0.01)
    others = table[~table["meat"]]["category"].value_counts()
    fda = pd.Series(costs.products_on_market(meat=False))
    assert (listed / others * fda).sum() == pytest.approx(p["count"]["value"], rel=0.02)  # each category's share, set against FDA's count


def test_a_law_can_leave_out_meat():
    sodium = load_policy("sodium_targets_2024")
    with_, without = estimate(sodium, draws=3000), estimate(sodium.with_(covers_meat=False), draws=3000)
    a, b = (r.by_group.set_index("group")["upcs"] for r in (with_, without))
    assert a["Processed fish/meat/egg"] > 2.5 * b["Processed fish/meat/egg"] and a["Breakfast Cereal"] == pytest.approx(b["Breakfast Cereal"])
    assert with_.draws["total"].median() > without.draws["total"].median()
    box = load_policy("fda_nutrition_box_2025")
    assert not box.covers_meat and estimate(box, draws=500).counts["upcs"] == pytest.approx(322_326, rel=0.01)


def test_recipes_per_product_of_a_group():
    """Restaurant packs: one recipe in many case sizes, so fewer recipes than products."""
    table = estimate(load_policy("nitrite_ban_added"), draws=3000).by_group.set_index("group")
    kitchens = table.loc["Cured meat sold to restaurants, schools and other kitchens"]
    assert kitchens["formulas"] / kitchens["upcs"] == pytest.approx(0.38, abs=0.04)
    others = table.drop(kitchens.name)
    group = load_policy("nitrite_ban_added").product_groups[0]
    for bad in ([0, 0.5, 1], [0.5, 0.4, 0.6], [0.5, 0.6]):
        with pytest.raises(ValueError, match="recipes_per_product"):
            load_policy("nitrite_ban_added").with_(product_groups=(group | {"recipes_per_product": bad},))
    assert (others["formulas"] / others["upcs"]).between(0.75, 0.85).all()
    assert (table["upcs"] * table["sales_per_product"])[kitchens.name] == pytest.approx(7.9e9, rel=0.1)


def test_package_weights_are_read():
    pounds = nitrite_script().pounds
    assert pounds("15 LBR") == 15 and pounds("16 oz/454 g") == 1 and pounds("8 ONZ") == 0.5
    assert pounds("453.6 g") == pytest.approx(1) and pounds("2 KGM") == pytest.approx(4.4, abs=0.1)
    assert np.isnan(pounds(None)) and np.isnan(pounds("8 H87"))


def test_file_mix_updates_share_of_category():
    policy = load_policy("hr5027_food_dyes")
    table = products.from_ingredients(policy.substances, policy.already_banned, file_mix=True, covers_meat=policy.covers_meat)
    market = costs.products_on_market(policy.covers_meat)
    for cat, rows in table.groupby("category"):
        assert rows["share_of_category"].sum() == pytest.approx(rows["upcs"].sum() / market[cat])


def test_empty_role_mix_rejected(dyes):
    with pytest.raises(ValueError, match="role_mix"):
        dyes.with_(role_mix={})


def test_fewer_rivals_without_firm_sizes_stays_consistent():
    """Turning off firm_sizes folds lower_medium into medium inside fewer_rivals, so total sales are not understated."""
    sodium = load_policy("sodium_targets_2024")
    base = estimate(sodium, draws=500)
    no_split = estimate(sodium, draws=500, without=("firm_sizes",))
    # Without the fold bug, turning off firm_sizes barely changes lost_products (it only changes the 3-tier vs 4-tier split).
    assert no_split.summary().loc["lost_products", "median"] == pytest.approx(base.summary().loc["lost_products", "median"], rel=0.15)


def test_scaled_bought_respects_dollar_year():
    from reformcost import steps
    base_2023 = steps.table("minor_functional", "medium", 2023)["bought"].sum()
    doubled_2023 = steps.table("minor_functional", "medium", 2023, steps.scaled("bought", 2, 2023)["minor_functional"])["bought"].sum()
    assert doubled_2023 == pytest.approx(2 * base_2023)


def test_sensitivity_includes_all_roles_when_groups_use_roles():
    cases = set(sensitivity(load_policy("ca_ab1264_schools"))["case"])
    assert {"Ingredient role: minor nonfunctional", "Ingredient role: minor functional", "Ingredient role: major"} <= cases


def test_cli_discount_rates():
    import subprocess
    import sys
    out = subprocess.run(
        [sys.executable, "-m", "reformcost.cli", "school_added_sugars_2024", "--discount-rates", "2", "3", "7", "--social"],
        capture_output=True, text=True, check=True,
    ).stdout
    for pct in ("2%", "3%", "7%"):
        assert f"over 10 years at {pct}:" in out
        assert f"At {pct}: benefits of" in out
