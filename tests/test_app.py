from pathlib import Path

import pytest

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest  # noqa: E402

APP = str(Path(__file__).resolve().parents[1] / "app" / "streamlit_app.py")


@pytest.mark.parametrize("scenario", range(16))
def test_each_scenario_renders(scenario):
    app = AppTest.from_file(APP, default_timeout=90).run()
    app.sidebar.selectbox[0].select_index(scenario).run()
    assert not app.exception
    assert len(app.metric) == 4
    if scenario in (2, 4, 5, 6, 8, 9, 10, 11, 12, 13, 15):  # these have no voluntary baseline to choose
        assert len(app.sidebar.radio) == 1
    else:
        app.sidebar.radio[0].set_value("gross").run()
        assert not app.exception
    by_size = any("under $10 million in yearly sales" in m.value for m in app.markdown)
    assert by_size or any("Not available for this policy" in m.value for m in app.markdown)
    tables = len(app.dataframe)
    next(t for t in app.toggle if t.label.startswith("Run the tests")).set_value(True).run(timeout=240)
    assert not app.exception and len(app.dataframe) == tables + 1


def test_step_editor_shows_only_with_the_expanded_method():
    app = AppTest.from_file(APP, default_timeout=30).run()
    assert "Edit the cost of one recipe" in [e.label for e in app.expander]
    app.sidebar.radio[1].set_value("fda").run()
    assert not app.exception
    assert "Edit the cost of one recipe" not in [e.label for e in app.expander]


def test_warning_option_adds_a_response():
    app = AppTest.from_file(APP, default_timeout=30).run()
    next(c for c in app.sidebar.checkbox if c.label == "Companies may add a warning instead").check().run()
    assert not app.exception
    assert [s.label for s in app.sidebar.slider] == [
        "Months to comply", "Recipe work rushed into the last year (%)", "Sales lost to the warning (%)"]


def test_meat_switch_changes_the_count():
    app = AppTest.from_file(APP, default_timeout=60).run()
    scenarios = app.sidebar.selectbox[0]
    scenarios.select(next(s for s in scenarios.options if "10913" in s)).run()
    affected = lambda: next(m.value for m in app.metric if m.label == "Products affected")
    before = affected()
    next(c for c in app.sidebar.checkbox if c.label.startswith("Covers meat")).uncheck().run()
    assert not app.exception
    assert int(affected().replace(",", "")) < int(before.replace(",", ""))


def test_second_law_shows_the_overlap():
    app = AppTest.from_file(APP, default_timeout=60).run()
    laws = next(m for m in app.main.multiselect if m.label == "Other laws")
    laws.set_value(laws.options[:2]).run()
    assert not app.exception
    assert any("the 3 laws cost" in m.value for m in app.markdown)
    assert any("waited for the later deadline" in m.value for m in app.markdown)
    assert any("Break-even" in m.value for m in app.markdown)


def test_label_controls():
    app = AppTest.from_file(APP, default_timeout=60).run()
    app.sidebar.selectbox[0].select_index(4).run()
    before = app.metric[0].value
    app.sidebar.selectbox[1].select_index(2).run()  # only industrial additives
    assert not app.exception and app.metric[0].value != before
    assert any("packaged foods" in m.value for m in app.markdown)
    app.sidebar.checkbox[0].uncheck().run()
    assert not app.exception


def test_canada_controls():
    app = AppTest.from_file(APP, default_timeout=60).run()
    app.sidebar.selectbox[0].select_index(6).run()
    before = app.metric[0].value
    next(s for s in app.sidebar.slider if s.label.startswith("Labels done in a hurry")).set_range(100, 100).run()
    assert not app.exception and app.metric[0].value != before


def test_small_company_count():
    app = AppTest.from_file(APP, default_timeout=60).run()
    said = next(m.value for m in app.markdown if "food companies with under" in m.value)
    app.number_input(key=next(n.key for n in app.number_input if str(n.key).startswith("exempt-"))).set_value(250_000).run()
    assert not app.exception
    assert next(m.value for m in app.markdown if "food companies with under" in m.value) != said


def test_allergen_scenarios():
    app = AppTest.from_file(APP, default_timeout=60).run()
    scenarios = app.sidebar.selectbox[0]
    scenarios.select(next(s for s in scenarios.options if "9048" in s)).run()
    assert not app.exception
    assert any("share equipment" in m.value for m in app.markdown)
    before = app.metric[0].value
    next(c for c in app.sidebar.checkbox if c.label == "Wheat labels must change too").check().run()
    assert not app.exception and app.metric[0].value != before
    app.sidebar.radio[0].set_value("fda").run()
    assert not app.exception


def test_no_escaped_dollars_in_tables():
    app = AppTest.from_file(APP, default_timeout=60).run()
    app.sidebar.selectbox[0].select_index(2).run()
    counts = [d.value for d in app.dataframe if "Each year after" in d.value]
    assert counts and all(c["One-time cost"].str.startswith("$").all() for c in counts)


def test_fried_foods_can_be_set_to_change():
    app = AppTest.from_file(APP, default_timeout=60).run()
    app.sidebar.selectbox[0].select_index(12).run()
    before = app.metric[0].value
    next(c for c in app.sidebar.checkbox if c.label == "Fried foods could be made another way").check().run()
    assert not app.exception and app.metric[0].value != before
