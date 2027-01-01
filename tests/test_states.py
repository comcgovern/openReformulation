import pytest

from reformcost import estimate, load_policy, states

DRAWS = 1500


@pytest.fixture(scope="module")
def ban():
    return load_policy("hr5027_food_dyes")


def test_state_shares():
    assert states.populations().sum() == 341_784_857 and len(states.populations()) == 51
    assert states.share(["West Virginia"]) == pytest.approx(load_policy("wv_hb2354").market_share, abs=1e-4)
    assert states.share(["Texas", "Texas"]) == states.share(["Texas"])
    with pytest.raises(ValueError):
        states.share(["Puerto Rico"])


def test_state_laws_lower_what_a_national_law_adds(ban):
    small = states.after_state_laws(ban, ["West Virginia"], draws=DRAWS)
    large = states.after_state_laws(ban, ["West Virginia", "Texas", "California"], draws=DRAWS)
    assert large["left"] < small["left"] < small["national"]
    assert small["left"] > 0.98 * small["national"]
    assert large["yearly_left"] < large["yearly_national"]
    for found in (small, large):  # the two parts add up to the national cost
        assert found["left"] + found["paid"] == pytest.approx(found["national"], rel=0.06)
        assert found["paid"] <= found["states_alone"] * 1.3


def test_more_states_push_companies_to_change_products_everywhere(ban):
    found = states.spread(ban, (0.02, 0.2, 0.5, 1.0), draws=DRAWS)
    assert found["total"].is_monotonic_increasing and found["everywhere_sales"].is_monotonic_increasing
    assert found["everywhere_sales"].iloc[0] < 0.01 and found["everywhere_sales"].iloc[-1] > 0.9
    assert found["total"].iloc[-1] == pytest.approx(estimate(ban, draws=DRAWS).summary().loc["total", "median"])


def test_state_laws_need_a_national_policy(ban):
    with pytest.raises(ValueError):
        states.after_state_laws(load_policy("wv_hb2354"), ["Texas"], draws=50)
    with pytest.raises(ValueError):
        states.after_state_laws(ban, ["Texas"], draws=50, method="fda")
    with pytest.raises(ValueError):
        states.spread(load_policy("upf_label"), draws=50)
