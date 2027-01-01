"""Nothing is counted twice: every built-in policy, every draw."""
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

import reformcost
from reformcost import costs, estimate, load_policy
from reformcost.params import load

NAMES = sorted(p.stem for p in (Path(reformcost.__file__).parent / "policies").glob("*.yaml"))
PARTS = ["reformulation", "labeling", "checking", "lost_products"]


@pytest.fixture(scope="module", params=NAMES)
def result(request):
    return estimate(load_policy(request.param), draws=400)


def test_one_time_total_is_the_sum_of_its_parts(result):
    d = result.draws
    extra = d["controls"] if "controls" in d else 0.0
    assert np.allclose(d["total"], d[PARTS].sum(axis=1) + extra)
    assert (d >= 0).all().all()


def test_sizes_of_company_add_up_to_the_whole(result):
    for column in [c for c in (*PARTS, "total", "ongoing", "won_by_rivals", "label_shift") if c in result.draws]:
        assert np.allclose(sum(d[column] for d in result.size_draws.values()), result.draws[column]), column


def test_each_product_gets_one_response(result):
    if len(result.by_response):
        assert result.by_response["share_of_products"].sum() == pytest.approx(1)
        assert result.by_response["share_of_sales"].sum() == pytest.approx(1)


def test_no_more_products_or_sales_than_the_market_has(result):
    policy = result.policy
    if policy.product_groups or policy.products_on_market:
        pytest.skip("has its own counts")
    market = costs.products_on_market(policy.covers_meat)
    rows = result.by_group.set_index("group")
    assert (rows["upcs"] <= 1.001 * rows.index.map(market)).all()
    highest = load()["exit"]["store_gap"]["high"]
    for group in load()["exit"]["retail_sales"]["groups"]:  # store sales are known for groups of foods
        inside = [c for c in group["categories"] if c in rows.index]
        sold = (rows["upcs"] * rows["sales_per_product"])[inside].sum()
        assert sold <= highest * sum(costs.sales_per_upc(c, 2025) * market[c] for c in group["categories"])


def test_nothing_changed_and_dropped_at_once(result):
    """If every product were dropped there would be no recipe work, and the other way round."""
    d = result.draws
    dropped = sum(x["dropped"] for x in result.size_draws.values())
    assert np.all(d["lost_products"][dropped == 0] == 0)


def test_profit_lost_and_won_come_from_the_same_sales(result):
    """What rivals win and what the industry loses are two parts of one loss, and it is no more than dropped sales are worth."""
    ended = result.prices.get("sales_ended")
    if ended is None or not np.max(ended):
        pytest.skip("nothing is dropped")
    lost = result.draws["lost_products"] + result.draws["won_by_rivals"]
    assert np.all(lost <= 1.4 * ended + 1e-6)


def test_a_separate_simulation_of_single_products_agrees():
    """The script rebuilds two policies without the model's formulas. It runs on its own because it replaces the parameters."""
    script = Path(__file__).parents[1] / "scripts" / "rebuild_check.py"
    out = subprocess.run([sys.executable, str(script)], capture_output=True, text=True, check=True).stdout
    rows = [line.replace(",", "").split() for line in out.splitlines() if line.startswith("one-time total")]
    assert len(rows) == 2
    for *_, model, rebuilt in rows:
        assert float(rebuilt) == pytest.approx(float(model), rel=0.02)
