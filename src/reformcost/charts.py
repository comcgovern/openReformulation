"""Charts for the app, each of which can be saved as a PNG, an SVG or the numbers behind it.

Needs altair, and vl-convert-python for the images: pip install "reformcost[app]".
A chart's labels sit above its marks, not beside them, so that long ones fit on a phone.
"""
from __future__ import annotations

import io
import re
import textwrap
from collections.abc import Callable
from dataclasses import dataclass

import altair as alt
import pandas as pd

CAVEAT = "Food reformulation cost model. Early version, not peer reviewed."
LINE = 50  # characters in a row name before it wraps
WIDTH = 760  # of a saved image, in pixels before scaling
FONT = "Liberation Sans, Arial, Helvetica, sans-serif"  # the first comes with vl-convert. Without it, a PNG has no text at all


@dataclass(frozen=True)
class Colors:
    surface: str
    ink: str
    quiet: str
    grid: str
    series: tuple[str, ...]


LIGHT = Colors("#ffffff", "#191919", "#666666", "#e6e6e6", ("#257de0", "#f47230", "#00b894"))
DARK = Colors("#191919", "#efefef", "#9c9c9c", "#3a3a3a", ("#338ced", "#e76624", "#00a888"))


@dataclass(frozen=True)
class Unit:
    """How numbers are written: in labels (Python), and on an axis (Vega)."""
    write: Callable[[float], str]
    axis: str


def _dollars(millions: float) -> str:
    sign = "-" if millions < 0 else ""
    mag = abs(millions)
    if mag >= 999.5:
        return f"{sign}${mag / 1000:,.1f}B"
    if millions == 0:
        return "$0"
    return f"{sign}${mag:,.0f}M" if mag >= 9.95 else f"{sign}${mag:,.1f}M" if mag >= 0.05 else f"{sign}under $0.1M"


def _percent(value: float) -> str:
    return f"{value:.0f}%" if value >= 9.95 or value == 0 else "under 0.1%" if value < 0.05 else f"{value:.1f}".removesuffix(".0") + "%"


DOLLARS = Unit(_dollars, "datum.value == 0 ? '$0' : datum.value >= 1000 ? '$' + format(datum.value / 1000, ',~g') + 'B' : '$' + format(datum.value, ',~g') + 'M'")
PERCENT = Unit(_percent, "format(datum.value, ',~g') + '%'")


@dataclass(frozen=True)
class Figure:
    """A chart with its title and its numbers. `draw` makes it in the given colors."""
    title: str
    name: str  # for file names
    data: pd.DataFrame  # as saved, with headings a reader understands
    draw: Callable[[Colors], alt.TopLevelMixin]

    def image(self, notes: list[str], kind: str = "png") -> bytes:
        """The chart as a PNG or SVG file, on white, with its title, `notes` and a caveat."""
        lines = [line for note in notes for line in textwrap.wrap(note, 112)]
        chart = self.draw(LIGHT).properties(width=WIDTH)
        whole = alt.vconcat(chart, _footer(), spacing=14).properties(
            background=LIGHT.surface, padding=24,
            title=alt.Title(textwrap.wrap(self.title, 70), subtitle=lines, anchor="start", fontSize=20, subtitleFontSize=13,
                            subtitlePadding=8, offset=18, color=LIGHT.ink, subtitleColor=LIGHT.quiet),
        ).configure(font=FONT).configure_view(stroke=None)
        out = io.BytesIO() if kind == "png" else io.StringIO()
        whole.save(out, format=kind, **({"scale_factor": 2} if kind == "png" else {}))
        data = out.getvalue()
        return data if isinstance(data, bytes) else data.encode()

    def csv(self, notes: list[str]) -> bytes:
        """The numbers, with `notes` repeated in a last column so the file explains itself."""
        about = " ".join(note if note.endswith(".") else note + "." for note in [*notes, CAVEAT])
        return self.data.assign(About=about).to_csv(index=False).encode("utf-8-sig")

    def file_name(self, law: str, kind: str) -> str:
        words = re.sub(r"[^a-z0-9]+", "-", law.lower()).strip("-")
        return f"{words[:50].strip('-')}_{self.name}.{kind}"


def _footer() -> alt.Chart:
    return alt.Chart(pd.DataFrame({"note": [CAVEAT]})).mark_text(align="left", baseline="middle", fontSize=11, color=LIGHT.quiet).encode(
        x=alt.value(0), y=alt.value(6), text="note:N").properties(width=WIDTH, height=12)


def _rows(field: str = "case") -> alt.Y:
    return alt.Y(f"{field}:N", sort=None, title=None, axis=None)


def _amount(field: str, title: str, unit: Unit, c: Colors, top: float | None = None) -> alt.X:
    scale = alt.Scale(domain=[0, top], nice=False) if top else alt.Scale(zero=True)
    return alt.X(f"{field}:Q", title=title, scale=scale, axis=alt.Axis(
        tickCount=5, labelExpr=unit.axis, labelColor=c.quiet, titleColor=c.quiet, gridColor=c.grid, domain=False, ticks=False, titlePadding=10))


def _wrapped(names: pd.Series) -> tuple[pd.Series, int]:
    """Names broken into lines that fit a phone, and how many lines the longest takes."""
    broken = names.map(lambda name: "\n".join(line for part in name.split("\n") for line in textwrap.wrap(part, LINE)))
    count = int(broken.str.count("\n").max()) + 1
    # Lines are drawn downward from the first, so shorter names start with blank ones to end beside the mark.
    return broken.map(lambda name: "\n" * (count - 1 - name.count("\n")) + name), count


def _names(base: alt.Chart, c: Colors, dy: float, count: int) -> alt.LayerChart:
    """Row names above the marks, with a thin edge in the background color so gridlines do not run through them."""
    look = dict(align="left", baseline="bottom", dy=dy - 16 * (count - 1), fontSize=13, lineHeight=16, lineBreak="\n")
    edge = base.mark_text(stroke=c.surface, strokeWidth=5, strokeJoin="round", color=c.surface, **look).encode(x=alt.value(0), text="shown:N")
    return edge + base.mark_text(color=c.ink, **look).encode(x=alt.value(0), text="shown:N")


def bars(frame: pd.DataFrame, name: str, title: str, heading: str, axis: str, unit: Unit = DOLLARS, column: str = "") -> Figure:
    """One bar for each row of `frame`, which has `case` and `value`. `heading` names the rows, and `column` the saved numbers."""
    names, count = _wrapped(frame["case"])
    shown = frame[["case", "value"]].assign(label=frame["value"].map(unit.write), shown=names)
    down = 8 * count  # from the middle of a row to its bar

    def draw(c: Colors) -> alt.LayerChart:
        base = alt.Chart(shown).encode(y=_rows(), tooltip=[alt.Tooltip("case:N", title=heading), alt.Tooltip("label:N", title=axis)])
        x = _amount("value", axis, unit, c, 1.14 * shown["value"].max() or None)
        bar = base.mark_bar(height=14, yOffset=down, color=c.series[0], cornerRadiusEnd=4).encode(x=x)
        number = base.mark_text(align="left", baseline="middle", dx=6, dy=down, color=c.ink, fontSize=13).encode(x=x, text="label:N")
        return (_names(base, c, down - 9, count) + bar + number).properties(height=alt.Step(26 + 16 * count))

    return Figure(title, name, frame[["case", "value"]].rename(columns={"case": heading, "value": column or axis}), draw)


def pairs(frame: pd.DataFrame, name: str, title: str, heading: str, axis: str, first: str, second: str, unit: Unit = PERCENT) -> Figure:
    """Two bars for each row of `frame`, which has `case` and the columns `first` and `second`."""
    names, count = _wrapped(frame["case"])
    long = frame.assign(shown=names).melt(["case", "shown"], [first, second], "measure", "value")
    upper = 8 * count - 8  # from the middle of a row to the first of its bars
    long["label"] = long["value"].map(unit.write)

    def draw(c: Colors) -> alt.LayerChart:
        color = alt.Color("measure:N", title=None, scale=alt.Scale(domain=[first, second], range=list(c.series[:2])),
                          legend=alt.Legend(orient="top", direction="horizontal", labelColor=c.ink, labelFontSize=13, symbolType="square"))
        x = _amount("value", axis, unit, c, 1.14 * long["value"].max() or None)
        whole = alt.Chart(long).encode(y=_rows(), tooltip=[
            alt.Tooltip("case:N", title=heading), alt.Tooltip("measure:N", title="Measure"), alt.Tooltip("label:N", title="Share")])
        layers = [_names(whole.transform_filter(alt.datum.measure == first), c, upper - 9, count)]
        for measure, down in ((first, upper), (second, upper + 16)):
            part = whole.transform_filter(alt.datum.measure == measure)
            layers += [part.mark_bar(height=14, yOffset=down, cornerRadiusEnd=4).encode(x=x, color=color),
                       part.mark_text(align="left", baseline="middle", dx=6, dy=down, color=c.ink, fontSize=13).encode(x=x, text="label:N")]
        return alt.layer(*layers).properties(height=alt.Step(46 + 16 * count))

    return Figure(title, name, frame[["case", first, second]].rename(columns={"case": heading, first: f"{first} (%)", second: f"{second} (%)"}), draw)


def ranges(frame: pd.DataFrame, name: str, title: str, heading: str, axis: str, unit: Unit = DOLLARS, column: str = "") -> Figure:
    """A dot at the median and a line from the 5th to the 95th percentile. `frame` has `case`, `p5`, `median` and `p95`."""
    shown = frame[["case", "p5", "median", "p95"]].copy()
    for col in ("p5", "median", "p95"):
        shown[f"{col}_label"] = shown[col].map(unit.write)
    span = shown["median_label"] + " (" + shown["p5_label"] + " to " + shown["p95_label"] + ")"
    one_line = (shown["case"].str.len() + span.str.len()).max() < LINE - 2
    shown["shown"], count = _wrapped(shown["case"] + (":  " if one_line else "\n") + span)
    down = 8 * count

    def draw(c: Colors) -> alt.LayerChart:
        base = alt.Chart(shown).encode(y=_rows(), tooltip=[
            alt.Tooltip("case:N", title=heading), alt.Tooltip("median_label:N", title="Median"),
            alt.Tooltip("p5_label:N", title="5th percentile"), alt.Tooltip("p95_label:N", title="95th percentile")])
        x = _amount("p5", axis, unit, c, 1.04 * shown["p95"].max() or None)
        line = base.mark_rule(strokeWidth=2, yOffset=down, color=c.series[0]).encode(x=x, x2="p95:Q")
        dot = base.mark_circle(size=120, opacity=1, yOffset=down, color=c.series[0], stroke=c.surface, strokeWidth=2).encode(x="median:Q")
        return (_names(base, c, down - 9, count) + line + dot).properties(height=alt.Step(26 + 16 * count))

    return Figure(title, name, shown[["case", "p5", "median", "p95"]].rename(columns={
        "case": heading, "p5": f"{column or axis}, 5th percentile", "median": f"{column or axis}, median", "p95": f"{column or axis}, 95th percentile"}), draw)


def lines(frame: pd.DataFrame, name: str, title: str, x_title: str, y_title: str, series: dict[str, str]) -> Figure:
    """A line for each column in `series` (column: what to call it), against `share`. All are in percent."""
    long = frame.rename(columns=series).melt("share", list(series.values()), "answer", "value").dropna()
    percent = PERCENT.axis

    def draw(c: Colors) -> alt.Chart:
        look = dict(labelExpr=percent, labelColor=c.quiet, titleColor=c.quiet, gridColor=c.grid, domain=False, ticks=False, titlePadding=10)
        return alt.Chart(long).mark_line(strokeWidth=2, point=alt.OverlayMarkDef(size=70, opacity=1)).encode(
            x=alt.X("share:Q", title=x_title, axis=alt.Axis(tickCount=5, **look)),
            y=alt.Y("value:Q", title=y_title, axis=alt.Axis(tickCount=5, **look)),
            color=alt.Color("answer:N", title=None, scale=alt.Scale(domain=list(series.values()), range=list(c.series[:len(series)])),
                            legend=alt.Legend(orient="top", direction="horizontal", labelColor=c.ink, labelFontSize=13, labelLimit=300)),
            tooltip=[alt.Tooltip("answer:N", title="What companies do"), alt.Tooltip("share:Q", title=x_title, format=".0f"),
                     alt.Tooltip("value:Q", title=y_title, format=".0f")]).properties(height=320)

    return Figure(title, name, frame[["share", *series]].rename(columns={"share": f"{x_title} (%)"} | {k: f"{v} (%)" for k, v in series.items()}), draw)
