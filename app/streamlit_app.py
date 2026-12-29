"""Run with: streamlit run app/streamlit_app.py"""
from __future__ import annotations

import altair as alt
import pandas as pd
import streamlit as st

from reformcost import Policy, estimate, load_policy, sensitivity
from reformcost.ingredients import SUBSTANCES
from reformcost.params import load

st.set_page_config(page_title="Food reformulation cost model", layout="wide")

PRESETS = {
    "H.R. 5027: ban nine dyes and titanium dioxide": "hr5027_food_dyes",
    "2024 school meals rule: yogurt and flavored milk": "school_added_sugars_2024",
    "Your own ingredient ban": None,
}
ROLES = {
    "minor_nonfunctional": "Minor, easy to replace",
    "minor_functional": "Minor, but affects taste, color or shelf life",
    "major": "Major ingredient",
}
BASELINES = {"incremental": "Added by the policy", "gross": "All changes, including voluntary ones"}
METHODS = {"expanded": "Expanded", "fda": "FDA method"}
GRADES = {"A": "Published statistic or statute", "B": "Published federal agency estimate",
          "C": "Derived from published figures", "D": "Judgment, little direct evidence"}
LABELS = {s: s.replace("_", " ").capitalize() if len(s) > 4 else s.upper() for s in SUBSTANCES}

dark = st.context.theme.type == "dark"
BLUE = "#338ced" if dark else "#257de0"
INK = "#efefef" if dark else "#191919"


def money(value: float) -> str:
    # The dollar sign is escaped because Streamlit reads $...$ as math.
    return rf"\${value / 1e9:,.1f}B" if abs(value) >= 1e9 else rf"\${value / 1e6:,.0f}M"


@st.cache_data(show_spinner="Running the model")
def run(policy: Policy, baseline: str, method: str, year: int):
    return estimate(policy, baseline, year, method=method)


@st.cache_data(show_spinner="Testing assumptions")
def run_sensitivity(policy: Policy, baseline: str, method: str, year: int):
    return sensitivity(policy, baseline, year, method)


with st.sidebar:
    st.header("Policy")
    preset = PRESETS[st.selectbox("Scenario", list(PRESETS))]
    if preset:
        policy = load_policy(preset)
    else:
        chosen = st.multiselect("Ingredients to ban", SUBSTANCES, default=["bha", "bht"], format_func=LABELS.get)
        if not chosen:
            st.info("Pick at least one ingredient.")
            st.stop()
        policy = Policy(name="Ban on " + ", ".join(LABELS[c] for c in chosen), compliance_months=24,
                        ingredient_role="minor_functional", substances=tuple(chosen), sources=("fdc", "fop", "gras"),
                        notes=("Counts include any ingredient that is already banned or being phased out.",))
    months = st.slider("Months to comply", 6, 60, policy.compliance_months, key=f"months-{preset}",
                       help="Costs rise as the deadline gets shorter: from 36 months for large firms and 24 months for others.")
    role = st.selectbox("Role of the ingredient", list(ROLES), index=list(ROLES).index(policy.ingredient_role),
                        format_func=ROLES.get, key=f"role-{preset}")
    exceptions = [g["name"] for g in policy.product_groups if g.get("role", policy.ingredient_role) != policy.ingredient_role]
    if exceptions and role == policy.ingredient_role:
        st.caption(f"{len(exceptions)} of {len(policy.product_groups)} product groups use a different role. "
                   "Choosing another role here applies it to every group.")
    policy = policy.with_(compliance_months=months)
    if role != policy.ingredient_role:
        policy = policy.with_role(role)

    st.header("Estimate")
    baseline = st.radio("Count which changes?", list(BASELINES), format_func=BASELINES.get)
    method = st.radio("Method", list(METHODS), format_func=METHODS.get,
                      help="FDA method: every product is reformulated at full cost. Expanded: changes five of RTI's "
                           "assumptions. The What changes tab shows the effect of each.")
    year = st.selectbox("Dollar year", sorted(load()["deflator"]["values"], reverse=True))

st.caption("Food reformulation cost model. Early version, not peer reviewed.")
st.title(policy.name)
if policy.description:
    st.write(policy.description)

if policy.product_groups:
    with st.expander("Edit product counts and sales", expanded=False):
        st.caption("Counts and sales are each built by multiplying the factors shown for a group.")
        rows = [{"Group": g["name"], "Factor": f, "Low": float(v[0]), "Central": float(v[1]), "High": float(v[2])}
                for g in policy.product_groups for f, v in (g["formulas"] | g.get("annual_sales", {})).items()]
        edited = st.data_editor(pd.DataFrame(rows), disabled=["Group", "Factor"], hide_index=True, width="stretch",
                                column_config={"Group": st.column_config.Column(width=170),
                                               "Factor": st.column_config.Column(width=330)})
        values = edited[["Low", "Central", "High"]]
        if values.isna().any().any() or (values < 0).any().any() or not (
                (edited["Low"] <= edited["Central"]) & (edited["Central"] <= edited["High"])).all():
            st.error("Each row needs low ≤ central ≤ high, with no blanks or negatives.")
            st.stop()
        new = {(r.Group, r.Factor): [r.Low, r.Central, r.High] for r in edited.itertuples()}
        policy = policy.with_(product_groups=tuple(
            g | {part: {f: new[g["name"], f] for f in g[part]} for part in ("formulas", "annual_sales") if part in g}
            for g in policy.product_groups))

result = run(policy, baseline, method, year)
total = result.summary().loc["total"]
if total["median"] == 0:
    st.warning("No affected products were found for this policy.")
    st.stop()

cols = st.columns([1.1, 1.7, 1.2, 1])
cols[0].metric("One-time cost to industry", money(total["median"]))
cols[1].metric("5th to 95th percentile", f"{money(total['p5'])} to {money(total['p95'])}")
cols[2].metric("Per year over 10 years, at 7%", money(result.annualized(0.07)["median"]))
upcs = result.counts["upcs"]
cols[3].metric("Products affected", f"{round(upcs, -3 if upcs >= 10_000 else -1):,.0f}")

other = "fda" if method == "expanded" else "expanded"
alternative = run(policy, baseline, other, year).summary().loc["total", "median"]
st.write(f"The {'FDA' if other == 'fda' else 'expanded'} method gives **{money(alternative)}**. "
         "The FDA method reformulates every product at full cost. The expanded method lets companies share work "
         "across similar products and drop products not worth fixing, and changes a few other assumptions.")
st.caption("The range covers uncertainty in unit costs and counts. It does not cover the choices in the sidebar, "
           "which often matter more. Costs exclude any lasting change in ingredient prices.")


def bars(frame: pd.DataFrame, category: str) -> alt.LayerChart:
    base = alt.Chart(frame).encode(
        y=alt.Y(f"{category}:N", sort=None, title=None,
                axis=alt.Axis(labelLimit=340, ticks=False, domain=False, labelColor=INK)),
        x=alt.X("cost:Q", title=f"Millions of {year} dollars", axis=alt.Axis(tickCount=5, format=",.0f")),
        tooltip=[alt.Tooltip(f"{category}:N", title=category.capitalize()),
                 alt.Tooltip("cost:Q", title="Median cost, $M", format=",.1f")])
    text = base.mark_text(align="left", dx=5, color=INK).encode(text=alt.Text("cost:Q", format=",.0f"))
    return (base.mark_bar(size=16, color=BLUE, cornerRadiusEnd=4) + text).properties(height=alt.Step(30))


def ranges(frame: pd.DataFrame) -> alt.LayerChart:
    y = alt.Y("case:N", sort=None, title=None,
              axis=alt.Axis(labelLimit=340, ticks=False, domain=False, labelColor=INK))
    tips = [alt.Tooltip("case:N", title="Change"), alt.Tooltip("median:Q", title="Median, $M", format=",.0f"),
            alt.Tooltip("p5:Q", title="5th percentile", format=",.0f"),
            alt.Tooltip("p95:Q", title="95th percentile", format=",.0f")]
    base = alt.Chart(frame).encode(y=y, tooltip=tips)
    line = base.mark_rule(strokeWidth=2, color=BLUE).encode(
        x=alt.X("p5:Q", title=f"Millions of {year} dollars", axis=alt.Axis(tickCount=5, format=",.0f")), x2="p95:Q")
    dot = base.mark_circle(size=110, opacity=1, color=BLUE).encode(x="median:Q")
    return (line + dot).properties(height=alt.Step(30))


breakdown, what_if, assumptions = st.tabs(["Where the cost falls", "What changes the answer", "Assumptions and sources"])

with breakdown:
    by_group = result.by_group.assign(cost=result.by_group["total"] / 1e6)
    st.altair_chart(bars(by_group, "group"), width="stretch")
    table = by_group.assign(**{c: by_group[c] / 1e6 for c in ("reformulation", "labeling", "lost_products",
                                                                  "sales_per_product", "breakeven_sales")})
    table["share_dropped"] *= 100
    shown = {"group": "Product group", "upcs": "Products", "reformulation": "Reformulation ($M)",
             "labeling": "Labels ($M)", "cost": "Total ($M)"}
    if method == "expanded":
        shown = {"group": "Product group", "upcs": "Products", "cost": "Total ($M)", "share_dropped": "Dropped (%)",
                 "sales_per_product": "Sales per product ($M)", "breakeven_sales": "Break-even sales ($M)",
                 "reformulation": "Reformulation ($M)", "labeling": "Labels ($M)",
                 "lost_products": "Lost profit ($M)"}
        st.caption("Break-even sales are the average yearly sales a product needs before the change is worth making.")
        st.caption("The share of products dropped is the least certain output. Most dropped products are "
                   "very low sellers. Products due to be retired anyway are not counted. Lost profit is what "
                   "companies give up on the products they drop. For school meals, sales are school sales only.")
    table = table[list(shown)].rename(columns=shown)
    st.dataframe(table.style.format({c: "{:,.0f}" if c == "Products" else "{:,.1f}" for c in table.columns[1:]}),
                 hide_index=True, width="stretch")
    st.caption("Each figure is a median, so parts may not add exactly to totals.")
    st.download_button("Download table (CSV)", table.to_csv(index=False), "reformulation_costs.csv", "text/csv")

with what_if:
    st.write("Each row changes one assumption. The dot is the median and the line runs from the 5th to the 95th percentile.")
    cases = run_sensitivity(policy, baseline, method, year)
    cases[["p5", "median", "p95"]] /= 1e6
    cases["case"] = cases["case"].replace({"Method: fda": "FDA method", "Method: expanded": "Expanded method",
                                           "Baseline: gross": "Count voluntary changes too",
                                           "Baseline: incremental": "Leave out voluntary changes"})
    st.altair_chart(ranges(cases), width="stretch")
    st.dataframe(cases.rename(columns={"case": "Change", "p5": "5th percentile ($M)", "median": "Median ($M)",
                                       "p95": "95th percentile ($M)"}).style.format(precision=0, thousands=","),
                 hide_index=True, width="stretch")

with assumptions:
    for note in policy.notes:
        st.markdown("- " + note.replace("$", r"\$"))
    st.subheader("Parameters")
    st.caption("Evidence grades: " + "; ".join(f"{k}, {v.lower()}" for k, v in GRADES.items()) + ".")
    rows = []

    def collect(node: dict, path: str = "") -> None:
        for key, child in node.items():
            if isinstance(child, dict):
                name = f"{path} {key}".strip().replace("_", " ")
                if "grade" in child:
                    rows.append({"Parameter": name, "Grade": child["grade"],
                                 "Source": load()["sources"][child["source"]]["title"], "Note": child.get("note", "")})
                collect(child, name)

    collect({k: v for k, v in load().items() if k != "sources"})
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
    st.subheader("Sources for this policy")
    for key in policy.sources:
        source = load()["sources"][key]
        st.markdown(f"- [{source['title']}]({source['url']})")
