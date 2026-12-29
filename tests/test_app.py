from pathlib import Path

import pytest

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest  # noqa: E402

APP = str(Path(__file__).resolve().parents[1] / "app" / "streamlit_app.py")


@pytest.mark.parametrize("scenario", range(6))
def test_each_scenario_renders(scenario):
    app = AppTest.from_file(APP, default_timeout=30).run()
    app.sidebar.selectbox[0].select_index(scenario).run()
    assert not app.exception
    assert len(app.metric) == 4
    if scenario in (2, 5):  # nutrient limits have no voluntary baseline to choose
        assert len(app.sidebar.radio) == 1
    else:
        app.sidebar.radio[0].set_value("gross").run()
        assert not app.exception


def test_step_editor_shows_only_with_the_expanded_method():
    app = AppTest.from_file(APP, default_timeout=30).run()
    assert "Edit the cost of one recipe" in [e.label for e in app.expander]
    app.sidebar.radio[1].set_value("fda").run()
    assert not app.exception
    assert "Edit the cost of one recipe" not in [e.label for e in app.expander]


def test_warning_option_adds_a_response():
    app = AppTest.from_file(APP, default_timeout=30).run()
    app.sidebar.checkbox[0].check().run()
    assert not app.exception
    assert len(app.sidebar.slider) == 2


def test_second_law_shows_the_overlap():
    app = AppTest.from_file(APP, default_timeout=60).run()
    app.main.selectbox[0].select_index(1).run()
    assert not app.exception
    assert any("Done together" in m.value for m in app.markdown)
