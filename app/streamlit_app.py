"""Run with: streamlit run app/streamlit_app.py"""
from __future__ import annotations

import altair as alt
import pandas as pd
import streamlit as st

from reformcost import Policy, companies, estimate, load_policy, overlap, scale_limits, sensitivity, social, states, steps, swaps
from reformcost.engine import READING_NAMES
from reformcost.ingredients import SUBSTANCES
from reformcost.costs import products_on_market
from reformcost.params import load
from reformcost.products import DAILY_VALUES, HIGH_IN_CANADA, MOSTLY_THE_NUTRIENT, NUTRIENTS, from_definition, hardest_foods
from reformcost.upf import READINGS

st.set_page_config(page_title="Food reformulation cost model", layout="wide")

PRESETS = {
    "H.R. 5027: ban nine dyes and titanium dioxide": "hr5027_food_dyes",
    "2024 school meals rule: yogurt and flavored milk": "school_added_sugars_2024",
    "FDA's draft sodium targets": "sodium_targets_2024",
    "West Virginia's dye ban": "wv_hb2354",
    "A label on ultra-processed foods (theoretical)": "upf_label",
    "FDA's proposed Nutrition Info box": "fda_nutrition_box_2025",
    "Canada's front-of-package symbol": "canada_front_label",
    "H.R. 10913: ban BHA, BHT and TBHQ": "hr10913_preservatives",
    "Ban on added nitrite in cured meat (theoretical)": "nitrite_ban_added",
    "Ban on nitrite from any source (theoretical)": "nitrite_ban_any_source",
    "H.R. 9048: gluten grains as a major allergen": "hr9048_gluten_grains",
    "Sesame as a major allergen (2023, looking back)": "sesame_faster_act",
    "USDA's proposed school meals rule (December 2026)": "school_meals_2026",
    "California's limits on ultra-processed school foods": "ca_ab1264_schools",
    "Your own ingredient ban": "ban",
    "Your own nutrient limit": "limit",
}
COST_ROLES = ("minor_nonfunctional", "minor_functional", "major")
BASES = {"serving": "Per serving", "100g": "Per 100 g or 100 mL", "100kcal": "Per 100 calories"}
ROLES = {
    "mix": "A mix, set by this scenario",
    "by_cut": "Set product by product",
    "minor_nonfunctional": "Minor, easy to replace",
    "minor_functional": "Minor, but affects taste, color or shelf life",
    "major": "Major ingredient",
}
BASELINES = {"incremental": "Added by the policy", "gross": "All changes, including voluntary ones"}
METHODS = {"expanded": "Expanded", "fda": "FDA method"}
STEPS = {"plan": "Decide how to respond", "manage": "Manage the project", "recipe": "Develop the recipe",
         "test": "Shelf-life, safety and lab tests", "consumer": "Taste tests", "plant": "Plant trials",
         "records": "Update records"}
GRADES = {"A": "Published statistic or statute", "B": "Published federal agency estimate",
          "C": "Derived from published figures", "D": "Judgment, little direct evidence"}
LABELS = {s: s.replace("_", " ").capitalize() if len(s) > 4 else s.upper() for s in SUBSTANCES}

dark = st.context.theme.type == "dark"
BLUE = "#338ced" if dark else "#257de0"
INK = "#efefef" if dark else "#191919"


def money(value: float) -> str:
    # The dollar sign is escaped because Streamlit reads $...$ as math.
    return rf"\${value / 1e9:,.1f}B" if abs(value) >= 9.995e8 else rf"\${value / 1e6:,.0f}M"


@st.cache_data(show_spinner="Running the model")
def run(policy: Policy, baseline: str, method: str, year: int, changes: dict, counts: str = "fda"):
    return estimate(policy, baseline, year, method=method, step_changes=changes, product_counts=counts)


@st.cache_data(show_spinner="Counting companies")
def run_companies(policy: Policy, baseline: str, method: str, year: int, changes: dict, exempt_below: float):
    return companies.count_over(run(policy, baseline, method, year, changes), exempt_below=exempt_below)


@st.cache_data(show_spinner="Working out the savings")
def run_extra_time(policy: Policy, baseline: str, method: str, year: int, changes: dict, months: int):
    return companies.extra_time(run(policy, baseline, method, year, changes), months, method=method, step_changes=changes)


@st.cache_data(show_spinner="Testing assumptions")
def run_sensitivity(policy: Policy, baseline: str, method: str, year: int, changes: dict):
    return sensitivity(policy, baseline, year, method, changes)


@st.cache_data(show_spinner="Comparing laws")
def run_overlap(first: Policy, others: list[Policy], baseline: str, method: str, year: int, deadline: str):
    return overlap(first, others[0], baseline, year, method, tuple(others[1:]), deadline)


@st.cache_data(show_spinner="Working out state laws")
def run_states(policy: Policy, names: list[str], baseline: str, year: int, changes: dict):
    return states.after_state_laws(policy, names, baseline=baseline, dollar_year=year, step_changes=changes)


@st.cache_data(show_spinner="Adding states")
def run_spread(policy: Policy, baseline: str, year: int, changes: dict):
    return states.spread(policy, baseline=baseline, dollar_year=year, step_changes=changes)


with st.sidebar:
    st.header("Policy")
    preset = PRESETS[st.selectbox("Scenario", list(PRESETS))]
    if preset == "limit":
        nutrient = st.selectbox("Nutrient", list(NUTRIENTS), format_func=lambda n: NUTRIENTS[n].capitalize())
        per = st.selectbox("Limit applies", list(BASES), format_func=BASES.get)
        unit = nutrient.rsplit("_", 1)[1]
        ceiling = st.number_input(f"Limit ({unit})", min_value=0.0, value=0.2 * DAILY_VALUES.get(nutrient, 75),
                                  help="The starting value is 20% of the daily value, which FDA calls high. FDA sets no "
                                       "daily value for total sugars, so that one is only a placeholder.",
                                  key=f"max-{nutrient}")
        foods = st.multiselect("Foods covered", sorted(load()["categories"]["values"]), placeholder="All packaged foods")
        rule = {"nutrient": nutrient, "per": per, "max": ceiling} | ({"foods": foods} if foods else {})
        kind = {"sodium_mg": "salt", "saturated_fat_g": "fat"}.get(nutrient, "sugar")
        if st.checkbox(f"Exempt foods that are mostly {kind}", value=True, key=f"exempt-{nutrient}",
                       help="Leaves out " + ", ".join(MOSTLY_THE_NUTRIENT[nutrient]) + "."):
            rule["exempt"] = MOSTLY_THE_NUTRIENT[nutrient]
        policy = Policy(name=f"Limit on {NUTRIENTS[nutrient]}: {ceiling:g} {unit} {BASES[per].lower()}",
                        compliance_months=36, ingredient_role="by_cut", limits=(rule,),
                        sources=(*{"salt": ("usgssalt", "saltsub"), "fat": ("wasde2026", "hosoy", "comtrade2025", "oleogel2022", "amstrim", "lyoner2008", "fmmo"), "sugar": ("erssugar", "barahona", "comtrade2025", "census2022materials", "iza2021")}[kind], "fmap", "pho", "fdc", "oews2025", "osufic", "fsanz2026", "canada2022", "jaenke2017", "fop", "gras",
                                 *(("uksugar",) if "sugars" in nutrient else ()), "dailyvalues"),
                        notes=("The model asks which products on sale since 2023 are over the limit. It does not predict who would "
                               "shrink a serving or accept a warning label instead.",
                               "Candy, honey-sweetened and high-fat foods are still counted. Many could not meet a tight limit "
                               "at any cost, and the model does not know which.",
                               "A label leaves out added sugars on 4 in 10 products. The model fills these in from total "
                               "sugars and the ingredient list."))
    elif preset != "ban":
        policy = load_policy(preset)
        if preset == "hr9048_gluten_grains" and st.checkbox(
                "Wheat labels must change too", key="wheat-labels",
                help="A label has to use the allergen name in the law. The bill's name is \"gluten-containing grain\", and its definition "
                     "includes wheat. Read strictly, labels that say \"wheat\" today would need new wording. This is a legal question."):
            policy = load_policy("hr9048_wheat_labels")
        if any("mean_by_food" in limit for limit in policy.limits):
            averages = st.checkbox("Also meet the targets for averages", key=f"averages-{preset}",
                                   help="FDA sets two targets for each food: an upper limit for any one product, and a lower "
                                        "target for the average of all products weighted by sales. The model uses a simple "
                                        "average, since the label data have no sales.")
            policy = policy.with_(meet_averages=averages)
        if policy.definition in READINGS:
            readings = {READING_NAMES[r]: r for r in READINGS}
            reading = st.selectbox("What counts as ultra-processed?", list(readings),
                                   help="The draft counts ingredients that add sweetness, flavor or texture. Read as written, that "
                                        "takes in sugar, spices and starch. The agencies ask whether to exempt natural herbs, spices "
                                        "and flavorings. The last choice counts colors, sweeteners, preservatives, flavors, "
                                        "emulsifiers and thickeners.")
            loss = st.slider("How much less does a labeled product sell? (%)", 0, 50, (0, 26), key="upf-loss",
                             help="Compared with an unlabeled product of the same kind. No study of real sales under this label "
                                  "was found. Chile's warnings cut sales by 10% for soft drinks and 26% for cereals. In Ecuador, "
                                  "labels had almost no effect.")
            low, high = loss[0] / 100, loss[1] / 100
            policy = policy.with_(
                definition=readings[reading], label_sales_loss=(low, min(max(low, 0.1), high), high),
                check_every_product=st.checkbox("Count the cost of checking every product", value=True,
                                                help="Every product has to be checked against the definition, including those that turn "
                                                     "out not to need the label."))
        if policy.definition == HIGH_IN_CANADA:
            loss = st.slider("How much less does a labeled product sell? (%)", 0, 50, (0, 8), key="canada-loss",
                             help="Compared with an unlabeled product of the same kind. The range comes from Canadian sales up "
                                  "to April 2026. Chile's warnings cut sales by 10% for soft drinks and 26% for cereals.")
            policy = policy.with_(label_sales_loss=(loss[0] / 100, sum(loss) / 200, loss[1] / 100))
    else:
        chosen = st.multiselect("Ingredients to ban", SUBSTANCES, default=["bha", "bht"], format_func=LABELS.get)
        if not chosen:
            st.info("Pick at least one ingredient.")
            st.stop()
        policy = Policy(name="Ban on " + ", ".join(LABELS[c] for c in chosen), compliance_months=24,
                        ingredient_role="minor_functional", substances=tuple(chosen), sources=("fdc", "fop", "gras"),
                        notes=("Counts include any ingredient that is already banned or being phased out.",))
    if not policy.product_groups and policy.definition != HIGH_IN_CANADA and not policy.allergen:
        policy = policy.with_(covers_meat=st.checkbox(
            "Covers meat and other foods USDA regulates", value=policy.covers_meat, key=f"meat-{preset}",
            help="FDA's count of products leaves these out, so the model adds about 40,000: packaged meat and poultry, and foods "
                 "such as pepperoni pizza and chicken soup. Turn this off for a rule that covers only food FDA regulates."))
    if len(policy.product_groups) > 5:
        groups = [g["name"] for g in policy.product_groups]
        kept = st.multiselect("Foods to include", groups, default=groups, key=f"groups-{preset}") or groups
        policy = policy.with_(product_groups=tuple(g for g in policy.product_groups if g["name"] in kept))
    if any(g.get("replaced") for g in policy.product_groups) and st.checkbox(
            "Fried foods could be made another way", key=f"replaced-{preset}",
            help="The scenario assumes schools buy other foods instead, such as grilled chicken for nuggets. Check this if companies "
                 "could sell a version that is not fried. They then change the recipe where it is worth it. New equipment is not included."):
        policy = policy.with_(product_groups=tuple({k: v for k, v in g.items() if k != "cannot_change"} if g.get("replaced") else g
                                                   for g in policy.product_groups))
    months = st.slider("Months to comply", max(6, policy.shortest_deadline), 60, policy.compliance_months, key=f"months-{preset}",
                       help="Costs rise as the deadline gets shorter: from 36 months for large firms and 24 months for others. How "
                            "much is uncertain. The range runs from no extra cost for recipe work to what FDA's model charges.")
    sooner = sorted({g["months_earlier"] for g in policy.product_groups if g.get("months_earlier")})
    if sooner:
        st.caption(f"This is the last deadline. Some foods are due {' or '.join(map(str, sooner))} months sooner.")
    roles = [r for r in ROLES if (r != "by_cut" or policy.limits or policy.definition) and (r != "mix" or policy.role_mix)]
    role = policy.ingredient_role if policy.allergen else st.selectbox("How hard is the change?", roles, index=roles.index("mix" if policy.role_mix else policy.ingredient_role),
                        format_func=ROLES.get, key=f"role-{preset}")
    exceptions = [g["name"] for g in policy.product_groups if g.get("role", policy.ingredient_role) != policy.ingredient_role]
    if exceptions and role == policy.ingredient_role:
        st.caption(f"{len(exceptions)} of {len(policy.product_groups)} product groups use a different role. "
                   "Choosing another role here applies it to every group.")
    policy = policy.with_(compliance_months=months)
    if (policy.definition or policy.allergen) and months > 12:
        default = load()["labeling"]["late_share"]
        late = st.slider("Labels done in a hurry in the last year (%)", 0, 100, (round(100 * default["low"]), round(100 * default["high"])),
                         key=f"late-{preset}",
                         help="Most labels done early can wait for a redesign already planned, which costs far less. The top "
                              "of the range comes from how fast FDA's 2016 Nutrition Facts label spread. The rest is judgment, since "
                              "some late labels were part of a planned redesign. Canada's government assumed 100%.")
        low, high = late[0] / 100, late[1] / 100
        policy = policy.with_(late_label_share=(low, min(max(low, default["value"]), high), high))
    if not policy.definition and not policy.allergen and months > 12:
        rushed = st.slider("Recipe work rushed into the last year (%)", 0, 100, 0, step=5, key=f"rushed-{preset}",
                           help="Rushed work is charged as if the deadline were 12 months. That adds anywhere from nothing to two "
                                "times the usual cost, depending on company size and on how much a rush really costs. UK drinks "
                                "makers finished most changes in the last year, which would support up to 60%. The default is 0 "
                                "because finishing late does not show that the work was rushed. Applies to the expanded method.")
        policy = policy.with_(rushed_recipe_share=rushed / 100)
    if not policy.product_groups and not policy.definition and not policy.allergen:
        covered = st.number_input("Share of US sales covered (%)", 0.1, 100.0, 100 * policy.market_share, step=5.0,
                                  format="%.1f", key=f"share-{preset}",
                                  help="100 for a national law. For a state law, use the state's share of the US "
                                       "population. Texas is about 9%, California about 11%.")
        policy = policy.with_(market_share=covered / 100)
        if st.checkbox("Companies may add a warning instead", key=f"warn-{preset}",
                       help="The law lets a company keep its recipe if the package carries a statement or warning."):
            sales_loss = st.slider("Sales lost to the warning (%)", 0, 50, (0, 26), key=f"loss-{preset}",
                                   help="In Chile, sales of cereals with a warning fell 26% compared with cereals without one. "
                                        "For soft drinks it was 10%. Another study found no effect for cookies and chocolate.")
            low, high = sales_loss[0] / 100, sales_loss[1] / 100
            policy = policy.with_(label_sales_loss=(low, min(max(low, 0.1), high), high))
    if role != "mix" and (policy.role_mix or role != policy.ingredient_role):
        policy = policy.with_role(role)

    st.header("Estimate")
    baseline = "incremental"
    no_pledges = policy.product_groups and not any(g.get("baseline") == "voluntary" for g in policy.product_groups)
    if not policy.limits and not policy.definition and not policy.allergen and not no_pledges:  # no data on voluntary changes
        baseline = st.radio("Count which changes?", list(BASELINES), format_func=BASELINES.get)
    method = st.radio("Method", list(METHODS), format_func=METHODS.get,
                      help="FDA method: every product is reformulated at full cost, or relabeled if the policy is a label. Expanded: changes several of "
                           "RTI's assumptions and adds yearly costs. The What changes tab shows the effect of each.")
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

changes: dict = {}
if method == "expanded":
    used = {"by_cut": list(COST_ROLES)}.get(policy.ingredient_role, list(policy.role_mix or [policy.ingredient_role]))
    if policy.product_groups:
        used = [r for r in COST_ROLES if r in {g.get("role", policy.ingredient_role) for g in policy.product_groups}]
    with st.expander("Edit the cost of one recipe", expanded=False):
        st.caption(r"Hours and bought-in costs are for a company with \$10M to \$500M in sales changing one recipe. "
                   "Costs for other company sizes, and the range around each number, move with them.")
        equipment = st.number_input(r"New equipment, average per recipe (\$)", min_value=0, step=5_000, key=f"equipment-{preset}",
                                    help="No public figure was found, so this starts at zero and the estimate leaves "
                                         "equipment out. Spread the cost of a purchase over every recipe it serves.")
        for one, holder in zip(used, st.tabs([ROLES[r] for r in used])):
            start = steps.table(one, "medium", year, redo=False)
            edited = holder.data_editor(
                pd.DataFrame({"Step": start["step"].map(STEPS), "Staff hours": start["hours"],
                              "Cost per hour ($)": start["hourly"].round(0), "Bought-in costs ($)": start["bought"].round(0)}),
                disabled=["Step", "Cost per hour ($)"], hide_index=True, width="stretch", key=f"steps-{preset}-{one}-{year}")
            entered = edited[["Staff hours", "Bought-in costs ($)"]]
            if entered.isna().any().any() or (entered < 0).any().any():
                st.error("Hours and costs cannot be blank or negative.")
                st.stop()
            for i, row in start.iterrows():
                for field, column in (("hours", "Staff hours"), ("bought", "Bought-in costs ($)")):
                    if round(row[field]) != edited.at[i, column]:
                        changes.setdefault(one, {}).setdefault(row["step"], {})[field] = float(edited.at[i, column])
            cost = {size: steps.table(one, size, year, changes.get(one))["total"].sum().round(-3) for size in ("small", "medium", "large")}
            holder.caption(rf"Cost of one recipe with these numbers: about \${cost['medium']:,.0f}. For a company under \$1M in "
                           rf"sales, \${cost['small']:,.0f}. Over \$500M, \${cost['large']:,.0f}. This includes "
                           f"{load()['steps']['redo']['value']:.0%} extra work for projects that have to start again. "
                           "The model's averages run higher, because costs can overshoot by more than they can fall short.")

    if equipment:
        policy = policy.with_(equipment_per_recipe=float(equipment))

result = run(policy, baseline, method, year, changes)
total = result.summary().loc["total"]
if total["median"] == 0:
    st.warning("No affected products were found for this policy.")
    st.stop()

cols = st.columns([1.1, 1.7, 1.2, 1])
cols[0].metric("One-time cost to industry", money(total["median"]))
cols[1].metric("5th to 95th percentile", f"{money(total['p5'])} to {money(total['p95'])}")
ongoing = result.summary().loc["ongoing"]
cols[2].metric("Added cost each year after", money(ongoing["median"]) if ongoing["median"] else "None" if policy.definition else "Not counted")
upcs = result.counts["upcs"]
cols[3].metric("Products affected", f"{round(upcs, -3 if upcs >= 10_000 else -1):,.0f}")

if not policy.has_own_counts:
    st.write("**How many products are on the market?** The figures above use FDA's count"
             + (", plus about 40,000 foods with meat that USDA regulates" if policy.covers_meat else "")
             + ". Store sales data point to almost twice as many packaged foods.")
    rows = []
    for label, counts in (("FDA's count plus meat (used above)" if policy.covers_meat else "FDA's count (used above)", "fda"), ("Store data, 2025", "store")):
        found = run(policy, baseline, method, year, changes, counts)
        cost, yearly = found.summary().loc["total"], found.summary().loc["ongoing", "median"]
        number = found.counts["upcs"]
        rows.append({"Count": label, "Products affected": f"{round(number, -3 if number >= 10_000 else -1):,.0f}",
                     "One-time cost": money(cost["median"]), "5th to 95th percentile": f"{money(cost['p5'])} to {money(cost['p95'])}",
                     "Each year after": money(yearly) if yearly else "None" if policy.definition else "Not counted"})
    plain = pd.DataFrame(rows).replace(r"\\\$", "$", regex=True)  # tables show the escape that text needs
    st.dataframe(plain, hide_index=True, width="stretch")
    st.caption("The second row assumes the extra products are affected as often as the rest and share the same total sales. That "
               "may be too many: for synthetic dyes, stores sold fewer affected products than even FDA's count implies.")

other = "fda" if method == "expanded" else "expanded"
alternative = run(policy, baseline, other, year, changes).summary().loc["total", "median"]
if policy.allergen and method == "expanded":
    pieces, n = result.summary()["median"], result.counts
    few = n["added"] < 50
    st.write(f"About **{round(n['labels'], -2):,.0f} products** would need a new label. Another **{round(n['at_risk'], -2):,.0f}** do not contain the allergen but "
             f"probably share equipment with something that does. Keeping it out of them would cost about {money(pieces['ongoing'])} a year "
             f"({money(ongoing['p5'])} to {money(ongoing['p95'])}). For {'almost none' if few else format(round(n['added'], -1), ',.0f')} of them, the model expects it to be "
             "cheaper to add the allergen on purpose and declare it, as some bakers did with sesame.")
    st.write(f"Over 10 years at a 7% discount rate, one-time and yearly costs together come to **{money(result.annualized(0.07)['median'])} a year**. "
             "Recalls, and production lost to longer cleaning, are not counted.")
elif ongoing["median"]:
    st.write(f"The yearly cost, mostly higher ingredient costs, could be {money(ongoing['p5'])} to {money(ongoing['p95'])}. "
             f"The model expects it to drift to about {money(result.summary().loc['ongoing_year_10', 'median'])} after ten years. "
             f"Over 10 years at a 7% discount rate, one-time and yearly costs together come to "
             f"**{money(result.annualized(0.07)['median'])} a year**.")
if policy.definition:
    pieces = result.summary()["median"]
    if policy.definition in (*READINGS, HIGH_IN_CANADA):
        table = from_definition(policy.definition, policy.covers_meat)
        stuck = table.loc[~table["can_change"], "upcs"].sum() / table["upcs"].sum()
        st.write(f"The label would go on **{table['upcs'].sum() / sum(products_on_market(policy.covers_meat).values()):.0%} of packaged foods**. "
                 f"For {stuck:.0%} of those, the model rules out a recipe change, because fewer than 1 in 20 products of "
                 "that kind avoids the label today.")
    if pieces["label_shift"]:
        st.write(f"Labeled products would also lose about {money(pieces['label_shift'])} in profit over their lives. Most of it would go "
                 "to unlabeled products, so it is left out of the cost to industry.")
won = result.summary().loc["won_by_rivals", "median"]
if won >= 0.05 * total["median"]:
    st.write(f"Companies that drop products would also lose about **{money(won)}** in profit to competitors. That is a cost to them but not "
             "to the industry as a whole, so it is left out of the total.")
if policy.definition:
    st.write(f"The {'FDA' if other == 'fda' else 'expanded'} method gives **{money(alternative)}** in one-time cost. The FDA method "
             "relabels every product and changes no recipe. The expanded method lets companies change a recipe to avoid the "
             "label, and leaves out products due to be retired.")
elif policy.allergen:
    st.write(f"The {'FDA' if other == 'fda' else 'expanded'} method gives **{money(alternative)}** in one-time cost. The FDA method counts only "
             "checking and new labels. The expanded method adds keeping the allergen out of other products, but leaves out labels for products due to be "
             "retired or not worth relabeling.")
else:
    st.write(f"The {'FDA' if other == 'fda' else 'expanded'} method gives **{money(alternative)}** in one-time cost. "
             "The FDA method reformulates every product at full cost. The expanded method lets companies share work "
             "across similar products and drop products not worth fixing. It also builds the cost of one recipe from staff "
             "hours, wages and posted prices, which comes to less than half of RTI's figure for all but the smallest companies.")
if policy.limits:
    cannot, foods = result.counts["cannot"], hardest_foods(policy.active_limits)
    if cannot >= 0.01 * result.counts["upcs"]:
        st.warning(f"**Some foods could not comply.** The model expects no recipe change to work for about {cannot:,.0f} products, "
                   f"{cannot / result.counts['upcs']:.0%} of those over the limit"
                   + (f", such as {', '.join(foods[:4]).lower()}" if foods else "") + ". They would "
                   + ("leave the market. " if policy.label_sales_loss is None else "carry the warning or leave the market. ")
                   + "How many could comply is uncertain, and for a tight limit it drives the estimate.")
    elif method == "fda" and foods:
        st.warning(f"**Some foods could not comply.** The FDA method assumes every product can be fixed. "
                   f"That is unlikely for {', '.join(foods[:4]).lower()}.")
if any(g.get("cannot_change") for g in policy.product_groups):
    if method == "expanded":
        cannot = result.counts["cannot"]
        st.warning(f"**Some foods could not comply.** The scenario assumes no recipe change would work for about {cannot:,.0f} products, "
                   f"{cannot / result.counts['upcs']:.0%} of those affected. They would leave the market the law covers. That share is a judgment, "
                   "and no study was found that measures it.")
    else:
        st.warning("**Some foods could not comply.** The FDA method assumes every product can be fixed, which is unlikely here.")
if policy.substances and not policy.checked_in_stores:
    st.caption("**Not checked against store data.** The count and sales of products with these ingredients come from general "
               "rules. For nine ingredients that could be checked, the count was off by up to about half and sales per product by "
               "up to about double. The range allows for errors of about that size.")
st.caption("The range covers uncertainty in unit costs and counts. It does not cover the choices in the sidebar, "
           "which often matter more.")


def bars(frame: pd.DataFrame, category: str, title: str = f"Millions of {year} dollars", tip: str = "Median cost, $M",
         decimals: int = 0) -> alt.LayerChart:
    base = alt.Chart(frame).encode(
        y=alt.Y(f"{category}:N", sort=None, title=None,
                axis=alt.Axis(labelLimit=340, ticks=False, domain=False, labelColor=INK)),
        x=alt.X("cost:Q", title=title, axis=alt.Axis(tickCount=5, format=f",.{decimals}f")),
        tooltip=[alt.Tooltip(f"{category}:N", title=category.capitalize()),
                 alt.Tooltip("cost:Q", title=tip, format=f",.{decimals + 1}f")])
    text = base.mark_text(align="left", dx=5, color=INK).encode(text=alt.Text("cost:Q", format=f",.{decimals}f"))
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


breakdown, company_size, what_if, versions, assumptions = st.tabs(
    ["Where the cost falls", "By company size", "What changes the answer", "Compare versions", "Assumptions and sources"])

with breakdown:
    by_group = result.by_group.assign(cost=result.by_group["total"] / 1e6)
    st.altair_chart(bars(by_group, "group"), width="stretch")
    table = by_group.assign(**{c: by_group[c] / 1e6 for c in ("reformulation", "labeling", "checking", *(("controls",) if policy.allergen else ()), "lost_products", "won_by_rivals", "ongoing",
                                                                  "sales_per_product", "breakeven_sales")})
    table[["share_dropped", "share_of_sales_dropped"]] *= 100
    shown = {"group": "Product group", "upcs": "Products", "reformulation": "Reformulation ($M)",
             "labeling": "Labels ($M)", "cost": "Total ($M)"}
    if method == "expanded":
        shown = {"group": "Product group", "upcs": "Products", "cost": "Total ($M)", "ongoing": "Each year after ($M)",
                 "share_dropped": "Dropped (% of products)", "share_of_sales_dropped": "Dropped (% of sales)",
                 "sales_per_product": "Sales per product ($M)", "breakeven_sales": "Break-even sales ($M)",
                 "reformulation": "Reformulation ($M)", "labeling": "Labels ($M)",
                 "lost_products": "Lost profit ($M)", "won_by_rivals": "Profit lost to rivals, not in total ($M)"}
        if policy.check_every_product or policy.allergen:
            shown["checking"] = "Checking ($M)"
        if policy.allergen:
            shown = {k: v for k, v in shown.items() if k != "breakeven_sales"} | {
                "controls": "Setting up controls ($M)", "reformulation": "Adding the allergen ($M)"}
        else:
            st.caption("Break-even sales are the average yearly sales a product needs before the change is worth making.")
        st.caption("The share of products dropped is the least certain output. Most dropped products are "
                   "very low sellers. Products due to be retired anyway are not counted. Lost profit is what "
                   "the industry gives up on the products companies drop. For school meals, sales are school sales only.")
        if len(result.by_response):
            by_response = result.by_response.assign(share_of_products=result.by_response["share_of_products"] * 100,
                                                    share_of_sales=result.by_response["share_of_sales"] * 100)
            st.dataframe(by_response.rename(columns={
                "response": "What companies do", "upcs": "Products", "share_of_products": "Share of products (%)",
                "share_of_sales": "Share of sales (%)"}).style.format(precision=0, thousands=","),
                hide_index=True, width="stretch")
    table = table[list(shown)].rename(columns=shown)
    st.dataframe(table.style.format({c: "{:,.0f}" if c == "Products" else "{:,.1f}" for c in table.columns[1:]}),
                 hide_index=True, width="stretch")
    if policy.limits or policy.definition in (*READINGS, HIGH_IN_CANADA):
        by_role = result.by_role.assign(total=result.by_role["total"] / 1e6, role=result.by_role["role"].map(ROLES),
                                        share_dropped=result.by_role["share_dropped"] * 100)
        by_role = by_role[["role", "upcs", "total", "share_dropped"]].rename(columns={
            "role": "Kind of change", "upcs": "Products", "total": "Total ($M)", "share_dropped": "Dropped (%)"})
        st.dataframe(by_role.style.format({c: "{:,.0f}" for c in by_role.columns[1:]}), hide_index=True, width="stretch")
        if policy.definition in READINGS:
            st.caption("Avoiding the label means removing every reason for it. One color, preservative, flavor or additive counts as "
                       "a minor change. Sugar, low-calorie sweeteners, or two or more reasons count as a major one. This is a "
                       "judgment.")
        elif policy.ingredient_role == "by_cut":
            st.caption("Cutting up to 10% of the nutrient counts as easy. Cutting more than 40% of the sodium, or 30% of the "
                       "sugar or saturated fat, counts as a major change. These cut-offs are judgments.")
    st.caption("Each figure is a median, so parts may not add exactly to totals.")
    st.download_button("Download table (CSV)", table.to_csv(index=False), "reformulation_costs.csv", "text/csv")

with company_size:
    if policy.product_groups:
        st.write("Not available for this policy. It uses its own count of products, and no data show which sizes of company make them.")
    else:
        sizes = result.by_size()
        little = sizes["size"].isin(["Under $1M", "$1M to $10M"])
        st.write(f"Companies with under $10 million in yearly sales make about **{sizes.loc[little, 'share_of_products'].sum():.0%}** of the "
                 f"affected products, with **{sizes.loc[little, 'share_of_sales'].sum():.0%}** of their sales. They would pay about "
                 f"**{sizes.loc[little, 'total'].sum() / sizes['total'].sum():.0%}** of the one-time cost.")
        st.altair_chart(bars(sizes.assign(cost=sizes["annual_share_of_sales"] * 100), "size",
                             "Yearly cost as % of sales, if every product a company makes is affected", "Median, % of sales", 1), width="stretch")
        sizes["average"] = sizes["annual_share_of_sales"] * sizes["share_affected"]
        sizes[[c for c in sizes if "share" in c] + ["average"]] *= 100
        sizes[["total", "ongoing"]] /= 1e6
        sizes[["cost_per_product", "sales_per_product"]] /= 1e3
        columns = {"size": "Company's yearly sales", "upcs": "Products affected", "share_affected": "Share of its products affected (%)",
                   "total": "One-time cost ($M)", "ongoing": "Each year after ($M)", "cost_per_product": "One-time cost per product ($K)",
                   "sales_per_product": "Yearly sales per product ($K)", "share_dropped": "Dropped (% of products)",
                   "annual_share_of_sales": "Yearly cost, all products affected (% of sales)",
                   "annual_share_of_sales_p95": "Same, high end (% of sales)", "average": "Yearly cost, average company (% of sales)"}
        sizes = sizes[list(columns)].rename(columns=columns)
        st.dataframe(sizes.style.format({c: "{:,.0f}" if c == "Products affected" else "{:,.1f}" for c in sizes.columns[1:]}),
                     hide_index=True, width="stretch")
        st.caption("Yearly cost spreads the one-time cost over 10 years at 3% and adds the cost each year after. It is before any price "
                   "increase. It and the cost per product include profit lost to competitors, which the one-time total leaves out. FDA's parent "
                   "department treats a cost above 3% of yearly revenue as significant for a small business.")
        st.caption("**For companies under $1 million, one-time label costs could weigh about twice as much.** Product lists of real companies show more "
                   "products for their sales than this table assumes. The count below uses those lists. "
                   "The model also gives every company the same label cost and the same ingredient prices. "
                   "Under a state law, sales are national sales.")
        st.download_button("Download table (CSV)", sizes.to_csv(index=False), "cost_by_company_size.csv", "text/csv")

        if method == "expanded":
            st.subheader("What would a later deadline save small companies?")
            extra = st.number_input("Extra months for companies with under $10 million in sales", min_value=0, max_value=36, value=0, step=6,
                                    key=f"extra-{preset}", help="FDA gave companies this size an extra year for the 2016 Nutrition Facts label.")
            if extra:
                later = run_extra_time(policy, baseline, method, year, changes, int(extra))
                st.write(f"They would save about **{money(later['saved'])}** once ({money(later['p5'])} to {money(later['p95'])}), "
                         f"out of {money(later['before'])}. Larger companies keep the original date.")

        st.subheader("How many small companies would pay more than 3% of sales?")
        if not companies.can_estimate(result):
            st.write("Not available here. It needs the expanded method, and an ingredient ban, nutrient limit or front label that covers the whole US market.")
        else:
            exempt = st.number_input(r"Exempt products that sell less than (\$ a year)", min_value=0, step=50_000, key=f"exempt-{preset}",
                                     help="FDA exempts low-volume products from nutrition labels: under 100,000 units a year, from companies "
                                          "with fewer than 100 employees, if the package carries no nutrition information. Its "
                                          "proposed Nutrition Info box would do the same. If a unit sells for $2.50, that is $250,000 a year.")
            found = run_companies(policy, baseline, method, year, changes, float(exempt))
            at_3 = found[found["level"] == 0.03].set_index("size").loc["All under $10M"]
            st.write(f"About **{at_3['share']:.1%}** of food companies with under \\$10 million in sales, or **{at_3['number']:,.0f}** of "
                     f"{at_3['companies']:,.0f}. The range is {at_3['p5']:.1%} to {at_3['p95']:.1%}. Of the small companies with an affected product, it is "
                     f"**{at_3['share_of_affected']:.0%}** ({at_3['affected_p5']:.0%} to {at_3['affected_p95']:.0%}).")
            st.write("FDA's parent department calls a rule significant if at least 5% of affected small companies pay more than 3% of revenue. "
                     f"This one passes that mark in **{at_3['chance_substantial']:.0%}** of simulations.")
            shown = found.assign(level=found["level"].map("Over {:.0%} of sales".format))
            for column in ("share", "p5", "p95", "share_affected", "share_of_affected"):
                shown[column] *= 100
            names = {"size": "Company's yearly sales", "level": "Yearly cost", "share": "Share of companies (%)", "p5": "Low (%)", "p95": "High (%)",
                     "number": "Companies", "share_affected": "Have an affected product (%)", "share_of_affected": "Share of those affected (%)"}
            st.dataframe(shown[list(names)].rename(columns=names).style.format({"Companies": "{:,.0f}"} | {
                c: "{:.1f}" for c in names.values() if "(%)" in c}), hide_index=True, width="stretch")
            st.caption(f"This works through the product lists of {len(companies.company_table()):,} real small companies, whose size is estimated from public loan "
                       "records. Costs are before any price increase.")

with what_if:
    st.write("Each row changes one assumption. The dot is the median one-time cost and the line runs from the 5th to the "
             "95th percentile.")
    if st.toggle("Run the tests (up to a minute)", key=f"tests-{preset}"):
        cases = run_sensitivity(policy, baseline, method, year, changes)
        cases[["p5", "median", "p95", "ongoing"]] /= 1e6
        cases["case"] = cases["case"].replace({"Method: fda": "FDA method", "Method: expanded": "Expanded method",
                                               "Baseline: gross": "Count voluntary changes too",
                                               "Baseline: incremental": "Leave out voluntary changes"})
        st.altair_chart(ranges(cases), width="stretch")
        st.dataframe(cases.rename(columns={"case": "Change", "p5": "5th percentile ($M)", "median": "Median ($M)",
                                           "p95": "95th percentile ($M)", "ongoing": "Each year after ($M)"}).style.format(precision=0, thousands=","),
                     hide_index=True, width="stretch")

with versions:
    kinds = {"deadline": "Time to comply"} | ({"limit": "How strict the limit is"} if policy.limits else {})
    vary = st.radio("Change", list(kinds)[::-1], format_func=kinds.get, horizontal=True) if len(kinds) > 1 else "deadline"
    if vary == "deadline":
        options = {f"{m} months": policy.with_(compliance_months=m) for m in (12, 18, 24, 30, 36, 48)
                   if m >= policy.shortest_deadline and (m != 30 or policy.shortest_deadline > 1)}
        st.write("The same law with different deadlines.")
    else:
        options = {name: scale_limits(policy, f) for name, f in {
            "40% lower": 0.6, "20% lower": 0.8, "As written": 1.0, "20% higher": 1.2, "40% higher": 1.4}.items()}
        st.write("The same law with every limit moved up or down.")
    rows = []
    for name, version in options.items():
        found = run(version, baseline, method, year, changes)
        rows.append({"case": name, **found.summary().loc["total", ["p5", "median", "p95"]] / 1e6,
                     "ongoing": found.summary().loc["ongoing", "median"] / 1e6, "upcs": found.counts["upcs"]})
    compared = pd.DataFrame(rows)
    st.altair_chart(ranges(compared), width="stretch")
    st.dataframe(compared.rename(columns={"case": "Version", "p5": "5th percentile ($M)", "median": "Median ($M)",
                                          "p95": "95th percentile ($M)", "ongoing": "Each year after ($M)",
                                          "upcs": "Products"}).style.format(precision=0, thousands=","),
                 hide_index=True, width="stretch")
    others = {k: v for k, v in PRESETS.items() if v in ("hr5027_food_dyes", "sodium_targets_2024", "hr10913_preservatives") and v != preset}
    if not policy.product_groups and not policy.definition and not policy.allergen and policy.market_share == 1 and policy.ingredient_role in ("by_cut", "minor_functional"):
        st.subheader("Several laws at once")
        st.write("A product that breaks two rules can be changed once for both. Adding up separate estimates counts it twice.")
        chosen = st.multiselect("Other laws", list(others), placeholder="None")
        if chosen:
            pair = run_overlap(policy, [load_policy(others[name]) for name in chosen], baseline, method, year, "sooner")
            alone, both = pair["median"][:-1].sum(), pair["median"].iloc[-1]
            st.write(f"Separate estimates add up to {money(alone)}. Done together, the {len(chosen) + 1} laws cost **{money(both)}**, "
                     f"or {1 - both / alone:.0%} less.")
            if len({policy.compliance_months, *(load_policy(others[name]).compliance_months for name in chosen)}) > 1:
                later = run_overlap(policy, [load_policy(others[name]) for name in chosen], baseline, method, year, "later")
                st.write(f"If everything waited for the later deadline, it would be {money(later['median'].iloc[-1])}.")
            pair[["p5", "median", "p95"]] /= 1e6
            st.altair_chart(ranges(pair), width="stretch")
            st.caption("The chart treats every law as due at the soonest deadline. These figures use general assumptions about product "
                       "counts and sales, so they differ from the estimates above. Yearly costs and any edits to the cost of "
                       "one recipe are left out.")

    if social.can_estimate(result):
        st.subheader("Cost to society, a rough first version")
        st.write("The figures above are what the law costs food companies. This view asks what everyone gives up. It sets apart money that "
                 "only changes hands, and adds what shoppers lose when a product disappears. Do not add it to the figures above: "
                 "it counts the same work and ingredients again.")
        spent = st.number_input("Government cost a year, such as enforcement ($M)", min_value=0.0, value=0.0,
                                help="None is assumed, because no public figure was found.") * 1e6
        seen, needed = social.table(result, government=spent), social.break_even(result, government=spent)
        st.dataframe(pd.DataFrame({"Each year, over 10 years at 7%": seen["item"], "Median ($M)": seen["median"] / 1e6,
                                   "5th percentile ($M)": seen["p5"] / 1e6, "95th percentile ($M)": seen["p95"] / 1e6,
                                   "In the total": seen["in_total"].map({True: "Yes", False: "No, it changes hands"})})
                     .style.format(precision=1, thousands=","), hide_index=True, width="stretch")
        st.write(f"**Break-even:** benefits would have to reach about {money(needed['yearly'])} a year, or \\${needed['per_person']:.2f} for each US "
                 "resident, to cover this cost. The model does not estimate benefits.")
        st.caption("What shoppers lose is the weakest figure here. It could be nothing, if stores fill the space with something "
                   "people like as much." if policy.bought_by_shoppers else
                   "Schools choose these foods, so no loss to shoppers is counted. Prices are paid by schools and the programs that fund them.")

    for note in swaps.likely(policy):
        st.info(f"**Possible side effect.** {note['text']} [Source]({load()['sources'][note['source']]['url']})")

    if states.can_add_states(policy) and method == "expanded":
        st.subheader("State laws")
        if policy.market_share == 1:
            st.write("If some states already have this rule, companies selling there have done part of the work, and a national law adds less.")
            named = st.multiselect("States assumed to have the same rule already", list(states.populations().index), key=f"states-{preset}",
                                   help="None are assumed unless you pick them. Several states have passed laws on dyes and additives. In December "
                                        "2026 courts were blocking the two broadest, in West Virginia and Texas, at least in part.")
            if named and len(named) < len(states.populations()):
                found = run_states(policy, named, baseline, year, changes)
                st.write(f"These states hold {found['share']:.0%} of US residents. A national law would then add **{money(found['left'])}** once "
                         f"({money(found['p5'])} to {money(found['p95'])}), not {money(found['national'])}, and {money(found['yearly_left'])} "
                         f"a year, not {money(found['yearly_national'])}.")
        if st.toggle("Show what happens as more states adopt this rule", key=f"spread-{preset}"):
            grown = run_spread(policy, baseline, year, changes)
            lines = grown.melt("share", ["everywhere_sales", "separate_sales", "left_sales"], "answer", "sales")
            lines["answer"] = lines["answer"].map({"everywhere_sales": "Change it everywhere", "separate_sales": "Make a separate version",
                                                   "left_sales": "Stop selling it there"})
            st.altair_chart(alt.Chart(lines.dropna()).mark_line(point=True).encode(
                x=alt.X("share:Q", title="Share of the country with the rule", axis=alt.Axis(format="%")),
                y=alt.Y("sales:Q", title="Share of affected sales", axis=alt.Axis(format="%")),
                color=alt.Color("answer:N", title="What companies do", scale=alt.Scale(range=[BLUE, "#e0752d", "#8a8a8a"])),
                tooltip=[alt.Tooltip("answer:N", title="Response"), alt.Tooltip("share:Q", title="Share of country", format=".0%"),
                         alt.Tooltip("sales:Q", title="Share of sales", format=".0%")]), width="stretch")
            grown[[c for c in grown if c not in ("total", "ongoing")]] *= 100
            grown[["total", "ongoing"]] /= 1e6
            st.dataframe(grown.rename(columns={"share": "Share of country (%)", "total": "One-time cost ($M)", "ongoing": "Each year after ($M)",
                                               "everywhere_sales": "Changed everywhere (% of sales)", "separate_sales": "Separate version (% of sales)",
                                               "left_sales": "Not sold there (% of sales)"}).drop(columns=[c for c in grown if c.endswith("_products")])
                         .style.format("{:,.1f}"), hide_index=True, width="stretch")
            st.caption("Every state is taken to have the same rule, due on the same date. Large stores may refuse products they cannot sell in "
                       "every state, which would push companies to change products everywhere sooner than this shows.")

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
