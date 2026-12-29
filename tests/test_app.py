from pathlib import Path

import pytest

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest  # noqa: E402

APP = str(Path(__file__).resolve().parents[1] / "app" / "streamlit_app.py")


@pytest.mark.parametrize("scenario", [0, 1, 2])
def test_each_scenario_renders(scenario):
    app = AppTest.from_file(APP, default_timeout=30).run()
    app.sidebar.selectbox[0].select_index(scenario).run()
    assert not app.exception
    assert len(app.metric) == 4
    app.sidebar.radio[0].set_value("gross").run()
    assert not app.exception
