"""Verify the static GitHub Pages (Stlite/Pyodide) build script."""
import importlib.util
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load_builder():
    spec = importlib.util.spec_from_file_location("build_pages", ROOT / "scripts" / "build_pages.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_build_pages_creates_complete_bundle(tmp_path):
    builder = _load_builder()
    out = builder.build(tmp_path / "_site")
    for name in (".nojekyll", "index.html", "streamlit_app.py", "reformcost.zip"):
        assert (out / name).is_file(), name

    html = (out / "index.html").read_text(encoding="utf-8")
    assert "@stlite/browser@" in html
    match = re.search(r"mount\((\{.*?\}), document\.getElementById", html, re.S)
    assert match, "mount() options not found in index.html"
    opts = json.loads(match.group(1))
    assert opts["entrypoint"] == "streamlit_app.py"
    assert opts["streamlitConfig"]["client.toolbarMode"] == "viewer"
    assert "vl-convert-python" not in opts["requirements"]
    assert set(opts["requirements"]) >= {"numpy", "pandas", "pyyaml", "altair"}

    with zipfile.ZipFile(out / "reformcost.zip") as zf:
        names = set(zf.namelist())
    assert "reformcost/__init__.py" in names
    assert "reformcost/data/parameters.yaml" in names
    assert "reformcost/data/fdc_nutrients.csv.gz" in names
    assert "reformcost/policies/hr5027_food_dyes.yaml" in names
    assert not any("__pycache__" in n or n.endswith(".pyc") for n in names)


def test_toml_fallback_matches_tomllib(monkeypatch):
    builder = _load_builder()
    expected = builder._streamlit_config()
    monkeypatch.setattr(builder, "tomllib", None)
    assert builder._streamlit_config() == expected
    assert expected["theme.light.primaryColor"].startswith("#")

