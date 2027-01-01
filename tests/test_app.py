import re
from pathlib import Path

import pytest

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest  # noqa: E402

APP = Path(__file__).resolve().parents[1] / "app" / "streamlit_app.py"
TABS = ["Overview", "By food", "By company size", "What if", "More laws and states", "Cost to society", "Sources"]


def start(law: str = "", tab: str = "", **state) -> AppTest:
    """The app with one law picked and one tab open. The law is found by part of its name."""
    app = AppTest.from_file(str(APP), default_timeout=90)
    if tab:
        app.session_state["tab"] = tab
    app.run()
    if law:
        picker = app.selectbox(key="law")
        picker.select(next(name for name in picker.options if law in name)).run()
    assert not app.exception
    return app


def find(widgets, label: str):
    return next(w for w in widgets if w.label.startswith(label))


def said(app, text: str) -> bool:
    return any(text in element.value for kind in (app.markdown, app.caption, app.info, app.warning) for element in kind)


def charts(app) -> int:
    return len(app.get("vega_lite_chart")) + len(app.get("arrow_vega_lite_chart"))


def exports(app) -> int:
    return sum(b.proto.label in ("Image (PNG)", "Image you can edit (SVG)", "Numbers (CSV)") for b in app.get("download_button"))

# Laws with no data on changes companies already promised: limits, labels, allergens and some others.
NO_BASELINE = (3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 15, 16)


@pytest.mark.parametrize("scenario", range(17))
def test_each_scenario_renders(scenario):
    app = AppTest.from_file(str(APP), default_timeout=90).run()
    app.selectbox(key="law").select_index(scenario).run()
    assert len(app.metric) == 3
    drawn = {}
    for tab in TABS:
        app.session_state["tab"] = tab
        app.run()
        assert not app.exception, tab
        drawn[tab] = charts(app)
        assert exports(app) == 3 * drawn[tab], tab  # every chart can be saved as PNG, SVG and CSV
        assert drawn[tab] or tab == "Sources" or said(app, "Not available") or find(app.toggle, "Show what happens"), tab
    assert drawn["Overview"] >= 2 and drawn["By food"] == drawn["What if"] == 1

    app.session_state["tab"] = "What if"
    app.run()
    find(app.toggle, "Run the tests").set_value(True)
    app.session_state["tab"] = "What if"  # older versions of the test tool forget the open tab between runs
    app.run(timeout=240)
    assert not app.exception and charts(app) == 2 and exports(app) == 6

    which = [r for r in app.sidebar.radio if r.label == "Which changes count?"]
    assert bool(which) == (scenario not in NO_BASELINE)
    if which:
        which[0].set_value("gross").run()
        assert not app.exception and said(app, "You changed")


def test_every_chart_goes_through_the_export_menu():
    code = APP.read_text()
    assert code.count("st.altair_chart(") == 1 and not re.search(r"st\.(bar|line|area|scatter)_chart|st\.pyplot|st\.plotly", code)


def test_reset_puts_settings_back():
    app = start()
    before = app.metric[0].value
    find(app.sidebar.slider, "Months to comply").set_value(12).run()
    assert app.metric[0].value != before and said(app, "months to comply (12)")
    find(app.button, "Reset").click().run()
    assert app.metric[0].value == before and not said(app, "You changed")


def test_settings_stay_when_the_tab_changes():
    app = start(tab="Cost to society")
    find(app.number_input, "Government cost").set_value(500.0).run()
    for tab in ("Overview", "Cost to society"):
        app.session_state["tab"] = tab
        app.run()
    assert find(app.number_input, "Government cost").value == 500


def test_step_editor_shows_only_with_the_expanded_method():
    app = start()
    assert "What one recipe change costs" in [e.label for e in app.expander]
    find(app.sidebar.radio, "Method").set_value("fda").run()
    assert not app.exception
    assert "What one recipe change costs" not in [e.label for e in app.expander]
    assert app.metric[1].value == "Not counted"


def test_equipment_raises_the_cost_and_says_so():
    app = start()
    before = app.metric[0].value
    find(app.number_input, "New equipment").set_value(100_000).run()
    assert not app.exception and app.metric[0].value != before and said(app, "equipment per recipe")


def test_warning_option_adds_a_response():
    app = start()
    find(app.sidebar.checkbox, "Companies may add a warning instead").check().run()
    assert not app.exception
    assert {"Months to comply", "Recipe work rushed into the last year (%)", "Sales lost to the warning (%)"} == {
        s.label for s in app.sidebar.slider}


def test_meat_switch_changes_the_count():
    app = start("10913")
    affected = lambda: int(find(app.metric, "Products affected").value.replace(",", ""))  # noqa: E731
    before = affected()
    find(app.sidebar.checkbox, "Covers meat").uncheck().run()
    assert not app.exception and affected() < before


def test_second_law_shows_the_overlap():
    app = start(tab="More laws and states")
    laws = find(app.multiselect, "Combine with")
    laws.set_value(laws.options[:2]).run()
    assert not app.exception and exports(app) == 3 * charts(app) == 3
    assert said(app, "the 3 laws cost") and said(app, "waited for the later deadline")
    assert "First law" not in str(app.get("vega_lite_chart")[0].proto)  # a saved chart has to name the laws


def test_state_laws():
    app = start(tab="More laws and states")
    find(app.multiselect, "States assumed").set_value(["California", "Texas"]).run()
    assert not app.exception and said(app, "A national law would then add")
    find(app.toggle, "Show what happens").set_value(True).run()
    assert not app.exception and exports(app) == 3 * charts(app) == 3


def test_break_even_is_shown():
    assert said(start(tab="Cost to society"), "Benefits would have to reach")


def test_label_controls():
    app = start("Label: ultra")
    before = app.metric[0].value
    find(app.selectbox, "What counts as").select_index(2).run()  # only industrial additives
    assert not app.exception and app.metric[0].value != before
    assert said(app, "of packaged foods") and said(app, "rules out a recipe change")
    find(app.sidebar.checkbox, "Count the cost of checking").uncheck().run()
    assert not app.exception


def test_canada_controls():
    app = start("Canada")
    before = app.metric[0].value
    find(app.sidebar.slider, "Labels done in a hurry").set_range(100, 100).run()
    assert not app.exception and app.metric[0].value != before


def test_small_company_count():
    app = start(tab="By company size")
    sentence = lambda: next(m.value for m in app.markdown if "food companies with under" in m.value)  # noqa: E731
    before = sentence()
    find(app.number_input, "Exempt products").set_value(250_000).run()
    assert not app.exception and sentence() != before
    find(app.number_input, "Extra months").set_value(12).run()
    assert not app.exception and said(app, "Larger companies keep the original date")


def test_allergen_scenarios():
    app = start("9048")
    assert said(app, "share equipment")
    before = app.metric[0].value
    find(app.sidebar.checkbox, "Wheat labels must change too").check().run()
    assert not app.exception and app.metric[0].value != before
    find(app.sidebar.radio, "Method").set_value("fda").run()
    assert not app.exception


def test_no_escaped_dollars_in_tables():
    for tab in ("By food", "By company size", "What if"):
        for shown in start(tab=tab).dataframe:
            frame = shown.value
            text = " ".join([*map(str, frame.columns), *frame.select_dtypes(exclude="number").astype(str).to_numpy().ravel()])
            assert "\\$" not in text


def test_fried_foods_can_be_set_to_change():
    app = start("Schools: USDA")
    before = app.metric[0].value
    find(app.sidebar.checkbox, "Fried foods could be made another way").check().run()
    assert not app.exception and app.metric[0].value != before


def test_own_limit():
    app = start("nutrient limit")
    before = app.metric[2].value
    find(app.number_input, "Limit (").set_value(200.0).run()
    assert not app.exception and app.metric[2].value != before


def test_custom_product_counts():
    app = start("custom product counts")
    before = app.metric[0].value
    find(app.number_input, "Affected products").set_value(3_000).run()
    assert not app.exception and app.metric[0].value != before
    find(app.number_input, "Added yearly ingredient cost").set_value(2.0).run()
    assert not app.exception and app.metric[1].value not in ("Not counted", "None", r"\$0")


def test_sources_filter_and_overlap_with_major_role():
    app = start(tab="Sources")
    total_rows = len(app.dataframe[0].value)
    find(app.multiselect, "Filter by evidence grade").set_value(["A"]).run()
    assert not app.exception and 0 < len(app.dataframe[0].value) < total_rows
    app2 = start("ingredient ban", tab="More laws and states")
    find(app2.sidebar.selectbox, "How hard is the change?").set_value("major").run()
    assert not app2.exception and find(app2.multiselect, "Combine with").options


def test_discount_rate_selection():
    app = start()
    rates = find(app.sidebar.multiselect, "Annualized discount rates")
    assert set(rates.options) == {"2% (2023 Circular A-4)", "3% (current Circular A-4)", "7% (current Circular A-4)"}
    assert set(rates.value) == {0.03, 0.07}
    assert said(app, "at 3%") and said(app, "at 7%")

    rates.set_value([0.02]).run()
    assert not app.exception and said(app, "discount rates (2%)") and said(app, "at 2%")

    app.session_state["tab"] = "By company size"
    app.run()
    assert not app.exception and said(app, "over 10 years at 2%")

    app.session_state["tab"] = "Cost to society"
    app.run()
    assert not app.exception and said(app, "a year at 2%")

    find(app.sidebar.multiselect, "Annualized discount rates").set_value([0.02, 0.03, 0.07])
    app.session_state["tab"] = "Cost to society"  # older versions of AppTest reset the open tab between runs
    app.run()
    assert not app.exception and said(app, "Other selected discount rates:")

    # Clearing all rates falls back cleanly without error.
    find(app.sidebar.multiselect, "Annualized discount rates").set_value([]).run()
    assert not app.exception
