import io

import pandas as pd
import pytest

pytest.importorskip("altair")
pytest.importorskip("vl_convert")
Image = pytest.importorskip("PIL.Image")
from reformcost import charts  # noqa: E402

LONG = "Pizza, burritos, sandwiches and other meals with refined flour and more words than fit on one line"
RANGE = pd.DataFrame({"case": ["As written", LONG], "p5": [100, 631], "median": [900, 1200], "p95": [1500, 2300]})
FIGURES = {
    "bars": charts.bars(pd.DataFrame({"case": ["New labels", LONG], "value": [58, 954]}), "parts", "Where it goes", "Part",
                        "One-time cost, 2025 dollars", column="One-time cost, millions of 2025 dollars"),
    "pairs": charts.pairs(pd.DataFrame({"case": ["Change it", LONG], "Products": [33, 54], "Sales": [94, 5.6]}), "did", "What they do",
                          "What", "Share", "Products", "Sales"),
    "ranges": charts.ranges(RANGE, "methods", "Other ways", "Estimate", "One-time cost, 2025 dollars"),
    "lines": charts.lines(pd.DataFrame({"share": [10, 50, 100], "a": [5, 60, 100], "b": [20, 30, 0]}), "states", "As states join",
                          "Share of the country", "Share of sales", {"a": "Change it everywhere", "b": "Separate version"}),
}


@pytest.mark.parametrize("kind", FIGURES)
def test_every_chart_exports_to_three_formats(kind):
    figure, notes = FIGURES[kind], ["Ban on two dyes", "24 months to comply."]
    image = Image.open(io.BytesIO(figure.image(notes, "png"))).convert("L")
    assert image.width > 1400
    # An image made without a usable font has no text at all, and no error. The title sits in the top strip.
    title = image.crop((0, 0, image.width, 110))
    assert sum(title.histogram()[:80]) > 500
    svg = figure.image(notes, "svg").decode()
    for text in (figure.title, *notes, "not peer reviewed"):
        assert text in svg
    saved = pd.read_csv(io.BytesIO(figure.csv(notes)))
    assert len(saved) >= 2 and "About" in saved and "24 months" in saved["About"].iloc[0]


def test_file_names_are_plain():
    assert FIGURES["bars"].file_name("H.R. 5027, a ban (proposed)", "png") == "h-r-5027-a-ban-proposed_parts.png"


def test_long_names_wrap_and_end_beside_their_mark():
    names, count = charts._wrapped(pd.Series(["Short", LONG]))
    assert count == 2 and names[0] == "\nShort"
    assert max(len(line) for name in names for line in name.split("\n")) <= charts.LINE


def test_numbers_in_the_file_match_the_chart():
    saved = pd.read_csv(io.BytesIO(FIGURES["bars"].csv(["x"])))
    assert saved["One-time cost, millions of 2025 dollars"].tolist() == [58, 954]


def test_ranges_csv_keeps_column_header_and_negative_dollars():
    fig = charts.ranges(RANGE, "methods", "Other ways", "Estimate", "One-time cost, 2025 dollars",
                        column="One-time cost, millions of 2025 dollars")
    saved = pd.read_csv(io.BytesIO(fig.csv(["x"])))
    assert "One-time cost, millions of 2025 dollars, median" in saved.columns
    assert "p95, median" not in saved.columns
    assert charts._dollars(-50.0) == "-$50M" and charts._dollars(-1200.0) == "-$1.2B"
