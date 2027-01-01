"""Run with: streamlit run app/streamlit_app.py

The page runs from top to bottom: pick a law, adjust settings in the sidebar, then the answer and its tabs.
Only the open tab is worked out. Every chart goes through `show`, which adds the export menu.
"""
from __future__ import annotations

from dataclasses import fields
import importlib.util
import math

import pandas as pd
import streamlit as st
import yaml

from reformcost import Policy, charts, companies, estimate, load_policy, overlap, scale_limits, sensitivity, social, states, steps, swaps
from reformcost.engine import READING_NAMES
from reformcost.ingredients import SUBSTANCES
from reformcost.costs import products_on_market
from reformcost.params import load
from reformcost.products import DAILY_VALUES, HIGH_IN_CANADA, MOSTLY_THE_NUTRIENT, NUTRIENTS, from_definition, hardest_foods
from reformcost.upf import READINGS


st.set_page_config(page_title="Food reformulation cost model", layout="wide")

PRESETS = {
    "Ban: nine synthetic dyes and titanium dioxide (H.R. 5027, proposed)": "hr5027_food_dyes",
    "Ban: the preservatives BHA, BHT and TBHQ (H.R. 10913, proposed)": "hr10913_preservatives",
    "Ban: West Virginia's law on dyes and two preservatives": "wv_hb2354",
    "Ban: added nitrite in cured meat (theoretical)": "nitrite_ban_added",
    "Ban: nitrite from any source in cured meat (theoretical)": "nitrite_ban_any_source",
    "Limit: FDA's draft sodium targets, if they were required": "sodium_targets_2024",
    "Label: ultra-processed foods (theoretical)": "upf_label",
    "Label: FDA's Nutrition Info box (proposed)": "fda_nutrition_box_2025",
    "Label: Canada's front-of-package symbol (in force)": "canada_front_label",
    "Allergen: gluten grains (H.R. 9048, proposed)": "hr9048_gluten_grains",
    "Allergen: sesame (in force since 2023, looking back)": "sesame_faster_act",
    "Schools: 2024 rule on yogurt and flavored milk": "school_added_sugars_2024",
    "Schools: USDA's December 2026 proposal": "school_meals_2026",
    "Schools: California's law on ultra-processed foods": "ca_ab1264_schools",
    "Build your own: ingredient ban": "ban",
    "Build your own: nutrient limit": "limit",
    "Build your own: custom product counts": "custom",
}
COST_ROLES = ("minor_nonfunctional", "minor_functional", "major")
BASES = {"serving": "Per serving", "100g": "Per 100 g or 100 mL", "100kcal": "Per 100 calories"}
ROLES = {
    "mix": "A mix, set by this law",
    "by_cut": "Set for each product",
    "minor_nonfunctional": "Easy to replace",
    "minor_functional": "Affects taste, color or shelf life",
    "major": "A main ingredient",
}
BASELINES = {"incremental": "Only those this law adds", "gross": "Voluntary ones too"}
METHODS = {"expanded": "This model", "fda": "FDA's method"}
STEPS = {"plan": "Decide how to respond", "manage": "Manage the project", "recipe": "Develop the recipe",
         "test": "Shelf-life, safety and lab tests", "consumer": "Taste tests", "plant": "Plant trials",
         "records": "Update records"}
GRADES = {"A": "Published statistic or statute", "B": "Published federal agency estimate",
          "C": "Derived from published figures", "D": "Judgment, little direct evidence"}
LABELS = {s: s.replace("_", " ").capitalize() if len(s) > 4 else s.upper() for s in SUBSTANCES}
FOODS = {  # shorter names for FDA's product groups
    "Confectionary/Dessert/Sweeteners and Sugars": "Candy, desserts and sweeteners",
    "Dressings/Sauce/Seasoning/Savory and Sweet Spreads": "Dressings, sauces, seasonings and spreads",
    "Snacks and Soup": "Snacks and soup", "Breakfast Cereal": "Breakfast cereal", "Beverages": "Drinks",
    "Main Dishes and Meals": "Main dishes and meals", "Packaged fruit/vegetable": "Packaged fruit and vegetables",
    "Processed fish/meat/egg": "Processed fish, meat and eggs"}
PARTS = {"reformulation": "Changing recipes", "labeling": "New labels", "checking": "Checking products",
         "controls": "Setting up allergen controls", "lost_products": "Profit lost on dropped products"}
DISCOUNT_RATES = {
    0.02: "2% (2023 Circular A-4)",
    0.03: "3% (current Circular A-4)",
    0.07: "7% (current Circular A-4)",
}
DEFAULT_DISCOUNT_RATES = (0.03, 0.07)
TABS = ["Overview", "By food", "By company size", "What if", "More laws and states", "Cost to society", "Sources"]

COLORS = charts.DARK if getattr(st.context.theme, "type", "light") == "dark" else charts.LIGHT
HAS_VL_CONVERT = importlib.util.find_spec("vl_convert") is not None
changed: list[str] = []  # settings moved from where they start


def money(value: float) -> str:
    # The dollar sign is escaped because Streamlit reads $...$ as math.
    if abs(value) < 5e5:
        return r"\$0"
    sign = "-" if value < 0 else ""
    mag = abs(value)
    return rf"{sign}\${mag / 1e9:,.1f}B" if mag >= 9.995e8 else rf"{sign}\${mag / 1e6:,.0f}M"


def rounded(count: float) -> str:
    return f"{round(count, -3 if count >= 10_000 else -1):,.0f}"


def key(name: str) -> str:
    """A widget's key. It changes with the law and when settings are reset, which puts the widget back to its start."""
    return f"{name}-{preset}-{st.session_state.get('resets', 0)}"


def track(name: str, value, start, shown=None):
    """Note a setting that was moved from where it starts, and what it is now."""
    if value != start:
        if isinstance(value, bool):
            shown = shown or ("on" if value else "off")
        elif isinstance(value, tuple):
            shown = shown or f"{value[0]:g} to {value[1]:g}"
        changed.append(f"{name} ({shown or (value if isinstance(value, str) else format(value, 'g'))})")
    return value


def show(figure: charts.Figure, *notes: str) -> None:
    """Draw a chart, with a menu to save it. Saved images say which law and settings they came from."""
    st.markdown(f"**{figure.title}**")
    st.altair_chart(figure.draw(COLORS), width="stretch")
    said = [policy.name, *about, *notes]
    with st.popover("Export chart", icon=":material/download:", type="tertiary"):
        kinds = (
            (("png", "Image (PNG)", "image/png"), ("svg", "Image you can edit (SVG)", "image/svg+xml"))
            if HAS_VL_CONVERT else ()
        ) + (("csv", "Numbers (CSV)", "text/csv"),)
        for kind, what, mime in kinds:
            st.download_button(what, (lambda kind=kind: figure.csv(said) if kind == "csv" else figure.image(said, kind)),
                               figure.file_name(policy.name, kind), mime, key=f"{figure.name}-{kind}", on_click="ignore", width="stretch")
        if not HAS_VL_CONVERT:
            st.caption("Save PNG or SVG from the chart's ⋯ menu in the top-right corner.")


def table(frame: pd.DataFrame, formats: dict | None = None, column_config: dict | None = None) -> None:
    formats = formats or {c: "{:,.0f}" if c in ("Products", "Companies", "Products affected") else "{:,.1f}" for c in frame.columns[1:]}
    st.dataframe(frame.style.format(formats), hide_index=True, width="stretch", column_config=column_config)


def save_table(frame: pd.DataFrame, name: str) -> None:
    st.download_button("Download table (CSV)", frame.to_csv(index=False), f"{name}.csv", "text/csv", icon=":material/table:", type="tertiary",
                       on_click="ignore", key=f"table-{name}")


def policy_yaml(policy: Policy) -> str:
    """Serialize the current scenario to a YAML file compatible with `reformcost <file.yaml>`."""
    out = {}
    for f in fields(Policy):
        val = getattr(policy, f.name)
        if f.name in ("name", "compliance_months", "ingredient_role") or val != f.default:
            out[f.name] = list(val) if isinstance(val, tuple) else val
    return yaml.safe_dump(out, sort_keys=False, allow_unicode=True)


@st.cache_data(show_spinner="Running the model")
def run(policy: Policy, baseline: str, method: str, year: int, changes: dict, counts: str = "fda"):
    return estimate(policy, baseline, year, method=method, step_changes=changes, product_counts=counts)


@st.cache_data(show_spinner="Counting companies")
def run_companies(policy: Policy, baseline: str, method: str, year: int, changes: dict, exempt_below: float, rate: float = 0.03):
    return companies.count_over(run(policy, baseline, method, year, changes), exempt_below=exempt_below, rate=rate)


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


# Choices made inside a tab are forgotten when it closes unless they are set again on each run.
for held in [k for k in st.session_state if str(k).startswith("keep-")]:
    st.session_state[held] = st.session_state[held]

st.title("What would a food law cost industry?")
st.caption("An open model of what it costs to change recipes, labels and products, building on and extending the framework of "
           "RTI International's 2015 FDA Reformulation and Labeling Cost Models (Muth et al.). Early version, not peer reviewed, "
           "and not endorsed by FDA, USDA or RTI International.")
preset = PRESETS[st.selectbox("Pick a law, or build your own", list(PRESETS), key="law")]
builder = st.container()
basic = st.sidebar.container()
more = st.sidebar.expander("More settings")
basic.header("Settings")

# --- The law, and settings that belong to it ---
if preset == "limit":
    with builder:
        one, two, three = st.columns(3)
        nutrient = one.selectbox("Nutrient", list(NUTRIENTS), format_func=lambda n: NUTRIENTS[n].capitalize())
        per = two.selectbox("Limit applies", list(BASES), format_func=BASES.get)
        unit = nutrient.rsplit("_", 1)[1]
        ceiling = three.number_input(f"Limit ({unit})", min_value=0.0, value=0.2 * DAILY_VALUES.get(nutrient, 75),
                                     help="The starting value is 20% of the daily value, which FDA calls high. FDA sets no "
                                          "daily value for total sugars, so that one is only a placeholder.",
                                     key=f"max-{nutrient}")
        foods = st.multiselect("Foods covered", sorted(load()["categories"]["values"]), placeholder="All packaged foods",
                               format_func=lambda f: FOODS.get(f, f))
    rule = {"nutrient": nutrient, "per": per, "max": ceiling} | ({"foods": foods} if foods else {})
    kind = {"sodium_mg": "salt", "saturated_fat_g": "fat"}.get(nutrient, "sugar")
    if track(f"exemption for foods that are mostly {kind}", basic.checkbox(
            f"Exempt foods that are mostly {kind}", value=True, key=key(f"exempt-{nutrient}"),
            help="Leaves out " + ", ".join(MOSTLY_THE_NUTRIENT[nutrient]) + "."), True):
        rule["exempt"] = MOSTLY_THE_NUTRIENT[nutrient]
    policy = Policy(name=f"Limit on {NUTRIENTS[nutrient]}: {ceiling:g} {unit} {BASES[per].lower()}",
                    compliance_months=36, ingredient_role="by_cut", limits=(rule,),
                    sources=(*{"salt": ("usgssalt", "saltsub"),
                               "fat": ("wasde2026", "hosoy", "comtrade2025", "oleogel2022", "amstrim", "lyoner2008", "fmmo"),
                               "sugar": ("erssugar", "barahona", "comtrade2025", "census2022materials", "iza2021")}[kind],
                             "fmap", "pho", "fdc", "oews2025", "osufic", "fsanz2026", "canada2022", "jaenke2017", "fop", "gras",
                             *(("uksugar",) if "sugars" in nutrient else ()), "dailyvalues"),
                    notes=("The model asks which products on sale since 2023 are over the limit. It does not predict who would "
                           "shrink a serving or accept a warning label instead.",
                           "Candy, honey-sweetened and high-fat foods are still counted. Many could not meet a tight limit "
                           "at any cost, and the model does not know which.",
                           "A label leaves out added sugars on 4 in 10 products. The model fills these in from total "
                           "sugars and the ingredient list."))
elif preset == "ban":
    chosen = builder.multiselect(
        "Ingredients to ban", SUBSTANCES, default=["bha", "bht"], format_func=LABELS.get,
        help="Pick one or more additives tracked in USDA's product file. Custom bans use general count and sales "
             "assumptions rather than store scanner calibration, so uncertainty ranges are wider.")
    if not chosen:
        st.info("Pick at least one ingredient.")
        st.stop()
    builder.caption("Custom bans are not calibrated against store scanner data, so the model applies wider count and sales ranges.")
    policy = Policy(name="Ban on " + ", ".join(LABELS[c] for c in chosen), compliance_months=24,
                    ingredient_role="minor_functional", substances=tuple(chosen), sources=("fdc", "fop", "gras"),
                    notes=("Counts include any ingredient that is already banned or being phased out.",))
elif preset == "custom":
    with builder:
        one, two, three = st.columns(3)
        cat = one.selectbox("Kind of food", sorted(load()["categories"]["values"]), format_func=lambda f: FOODS.get(f, f), key=key("custom-cat"))
        n_upcs = two.number_input("Affected products (UPCs)", min_value=1, value=1_000, step=100, key=key("custom-upcs"),
                                  help="Central count of barcoded products that must change. Uses ±25% for the low/high range "
                                       "(editable under \"How many products there are\" below).")
        avg_sales_k = three.number_input(r"Yearly sales per product (\$K)", min_value=0, value=500, step=50, key=key("custom-sales"),
                                         help="Average yearly manufacturer sales per product, used to estimate which slow sellers companies "
                                              "drop instead of fixing. Set to 0 to skip product exit.")
        four, five = st.columns(2)
        ongoing_pct = four.number_input("Added yearly ingredient cost (% of sales)", min_value=0.0, max_value=50.0, value=0.0, step=0.5,
                                        format="%.1f", key=key("custom-ongoing"),
                                        help="Optional ongoing cost increase as a share of manufacturer sales (range: half to 1.5× central). Leave 0 if none.")
        cannot_pct = five.number_input("Products that cannot comply (%)", min_value=0.0, max_value=95.0, value=0.0, step=5.0,
                                       format="%.0f", key=key("custom-cannot"),
                                       help="Optional share of products where no workable recipe change exists (they leave the market). Needs yearly sales above 0.")
    fpu = load()["formulas_per_upc"]
    group: dict = {
        "name": FOODS.get(cat, cat), "category": cat, "baseline": "incremental",
        "formulas": {"affected products": [round(0.75 * n_upcs, 1), float(n_upcs), round(1.25 * n_upcs, 1)]},
        "recipes_per_product": [fpu["low"], fpu["value"], fpu["high"]],
    }
    if avg_sales_k > 0:
        total_sales = float(n_upcs) * float(avg_sales_k) * 1_000.0
        group["annual_sales"] = {"yearly sales ($)": [round(0.75 * total_sales, 0), total_sales, round(1.25 * total_sales, 0)]}
        if cannot_pct > 0:
            group["cannot_change"] = [round(cannot_pct / 200, 4), round(cannot_pct / 100, 4), min(0.99, round(cannot_pct * 1.5 / 100, 4))]
    elif cannot_pct > 0:
        builder.caption("Enter yearly sales per product above 0 to apply the share of products that cannot comply.")
    ongoing_bounds = (
        (round(ongoing_pct / 200, 4), round(ongoing_pct / 100, 4), min(0.99, round(ongoing_pct * 1.5 / 100, 4)))
        if ongoing_pct > 0 else (0.0, 0.0, 0.0)
    )
    policy = Policy(
        name=f"Custom rule: {n_upcs:,.0f} {FOODS.get(cat, cat).lower()} products",
        compliance_months=24, ingredient_role="minor_functional", product_groups=(group,), ongoing_cost_share=ongoing_bounds,
        sources=("oews2025", "osufic", "fsanz2026", "canada2022", "fop", "gras"),
        notes=("Product counts and sales come from your custom inputs above (with ±25% default uncertainty, editable below).",))
else:
    policy = load_policy(preset)
    if preset == "hr9048_gluten_grains" and track("wheat labels", basic.checkbox(
            "Wheat labels must change too", key=key("wheat-labels"),
            help="A label has to use the allergen name in the law. The bill's name is \"gluten-containing grain\", and its definition "
                 "includes wheat. Read strictly, labels that say \"wheat\" today would need new wording. This is a legal question."), False):
        policy = load_policy("hr9048_wheat_labels")
    if any("mean_by_food" in limit for limit in policy.limits):
        policy = policy.with_(meet_averages=track("targets for averages", basic.checkbox(
            "Also meet the targets for averages", key=key("averages"),
            help="FDA sets two targets for each food: an upper limit for any one product, and a lower "
                 "target for the average of all products weighted by sales. The model uses a simple "
                 "average, since the label data have no sales."), False))
    if policy.definition in READINGS:
        readings = {READING_NAMES[r]: r for r in READINGS}
        reading = track("what counts as ultra-processed", builder.selectbox(
            "What counts as ultra-processed?", list(readings), key=key("reading"),
            help="The draft counts ingredients that add sweetness, flavor or texture. Read as written, that "
                 "takes in sugar, spices and starch. The agencies ask whether to exempt natural herbs, spices "
                 "and flavorings. The last choice counts colors, sweeteners, preservatives, flavors, "
                 "emulsifiers and thickeners."), next(iter(readings)))
        loss = track("% of sales lost to the label", more.slider(
            "How much less does a labeled product sell? (%)", 0, 50, (0, 26), key=key("upf-loss"),
            help="Compared with an unlabeled product of the same kind. No study of real sales under this label "
                 "was found. Chile's warnings cut sales by 10% for soft drinks and 26% for cereals. In Ecuador, "
                 "labels had almost no effect."), (0, 26))
        low, high = loss[0] / 100, loss[1] / 100
        policy = policy.with_(
            definition=readings[reading], label_sales_loss=(low, min(max(low, 0.1), high), high),
            check_every_product=track("cost of checking every product", more.checkbox(
                "Count the cost of checking every product", value=True, key=key("check-all"),
                help="Every product has to be checked against the definition, including those that turn "
                     "out not to need the label."), True))
    if policy.definition == HIGH_IN_CANADA:
        loss = track("% of sales lost to the label", more.slider(
            "How much less does a labeled product sell? (%)", 0, 50, (0, 8), key=key("canada-loss"),
            help="Compared with an unlabeled product of the same kind. The range comes from Canadian sales up "
                 "to April 2026. Chile's warnings cut sales by 10% for soft drinks and 26% for cereals."), (0, 8))
        policy = policy.with_(label_sales_loss=(loss[0] / 100, sum(loss) / 200, loss[1] / 100))

if any(g.get("replaced") for g in policy.product_groups) and track("fried foods made another way", basic.checkbox(
        "Fried foods could be made another way", key=key("replaced"),
        help="The estimate assumes schools buy other foods instead, such as grilled chicken for nuggets. Check this if companies "
             "could sell a version that is not fried. They then change the recipe where it is worth it. New equipment is not included."), False):
    policy = policy.with_(product_groups=tuple({k: v for k, v in g.items() if k != "cannot_change"} if g.get("replaced") else g
                                               for g in policy.product_groups))
months = track("months to comply", basic.slider(
    "Months to comply", max(6, policy.shortest_deadline), 60, policy.compliance_months, key=key("months"),
    help="Costs rise as the deadline gets shorter: from 36 months for large firms and 24 months for others. How "
         "much is uncertain. The range runs from no extra cost for recipe work to what FDA's model charges."), policy.compliance_months)
sooner = sorted({g["months_earlier"] for g in policy.product_groups if g.get("months_earlier")})
if sooner:
    basic.caption(f"This is the last deadline. Some foods are due {' or '.join(map(str, sooner))} months sooner.")
covered = 100 * policy.market_share
if not policy.product_groups and not policy.definition and not policy.allergen:
    covered = track("% of US sales covered", basic.number_input(
        "Share of US sales covered (%)", 0.1, 100.0, covered, step=5.0, format="%.1f", key=key("share"),
        help="100 for a national law. For a state law, use the state's share of the US "
             "population. Texas is about 9%, California about 11%."), covered)
picked_rates = basic.multiselect(
    "Annualized discount rates", list(DISCOUNT_RATES), default=list(DEFAULT_DISCOUNT_RATES),
    format_func=DISCOUNT_RATES.get, key=key("discounts"),
    help="Rates used to spread one-time and yearly costs over 10 years. Current OMB Circular A-4 (2003, restored in 2025) "
         "uses 3% and 7%. The 2023 Biden-era Circular A-4 used a single 2% rate.")
if not picked_rates:
    basic.caption("Pick at least one rate; showing 3% and 7%.")
    picked_rates = list(DEFAULT_DISCOUNT_RATES)
discount_rates = tuple(sorted(picked_rates))
track("discount rates", discount_rates, DEFAULT_DISCOUNT_RATES, ", ".join(f"{r:.0%}" for r in discount_rates))

# --- Settings few people need ---
with more:
    if not policy.product_groups and policy.definition != HIGH_IN_CANADA and not policy.allergen:
        policy = policy.with_(covers_meat=track("foods USDA regulates", st.checkbox(
            "Covers meat and other foods USDA regulates", value=policy.covers_meat, key=key("meat"),
            help="FDA's count of products leaves these out, so the model adds about 40,000: packaged meat and poultry, and foods "
                 "such as pepperoni pizza and chicken soup. Turn this off for a rule that covers only food FDA regulates."), policy.covers_meat))
    if len(policy.product_groups) > 5:
        groups = [g["name"] for g in policy.product_groups]
        kept = track("foods included", st.multiselect("Foods to include", groups, default=groups, key=key("groups")) or groups, groups, "some left out")
        policy = policy.with_(product_groups=tuple(g for g in policy.product_groups if g["name"] in kept))
    roles = [r for r in ROLES if (r != "by_cut" or policy.limits or policy.definition) and (r != "mix" or policy.role_mix)]
    usual = "mix" if policy.role_mix else policy.ingredient_role
    role = policy.ingredient_role if policy.allergen else st.selectbox(
        "How hard is the change?", roles, index=roles.index(usual), format_func=ROLES.get, key=key("role"),
        help="Easy: no effect on taste, color, texture or shelf life. Affects taste, color or shelf life: functional "
             "ingredient swap (default for most bans). Main ingredient: major recipe overhaul or large cut in sugar, salt or fat.")
    track("how hard the change is", role, policy.ingredient_role if policy.allergen else usual, ROLES[role])
    exceptions = [g["name"] for g in policy.product_groups if g.get("roles") or g.get("role", policy.ingredient_role) != policy.ingredient_role]
    if exceptions and role == policy.ingredient_role:
        st.caption(f"{len(exceptions)} of {len(policy.product_groups)} kinds of food use a different level. "
                   "Choosing another level here applies it to all of them.")
    policy = policy.with_(compliance_months=months)
    if (policy.definition or policy.allergen) and months > 12:
        default = load()["labeling"]["late_share"]
        start = (round(100 * default["low"]), round(100 * default["high"]))
        late = track("% of labels done in a hurry", st.slider(
            "Labels done in a hurry in the last year (%)", 0, 100, start, key=key("late"),
            help="Most labels done early can wait for a redesign already planned, which costs far less. The top "
                 "of the range comes from how fast FDA's 2016 Nutrition Facts label spread. The rest is judgment, since "
                 "some late labels were part of a planned redesign. Canada's government assumed 100%."), start)
        low, high = late[0] / 100, late[1] / 100
        policy = policy.with_(late_label_share=(low, min(max(low, default["value"]), high), high))
    if not policy.definition and not policy.allergen and months > 12:
        rushed = track("% of recipe work rushed", st.slider(
            "Recipe work rushed into the last year (%)", 0, 100, 0, step=5, key=key("rushed"),
            help="Rushed work is charged as if the deadline were 12 months. That adds anywhere from nothing to two "
                 "times the usual cost, depending on company size and on how much a rush really costs. UK drinks "
                 "makers finished most changes in the last year, which would support up to 60%. The default is 0 "
                 "because finishing late does not show that the work was rushed. Does not apply to FDA's method."), 0)
        policy = policy.with_(rushed_recipe_share=rushed / 100)
    if not policy.product_groups and not policy.definition and not policy.allergen:
        policy = policy.with_(market_share=covered / 100)
        if track("a warning instead of a new recipe", st.checkbox(
                "Companies may add a warning instead", key=key("warn"),
                help="The law lets a company keep its recipe if the package carries a statement or warning."), False):
            sales_loss = track("% of sales lost to the warning", st.slider("Sales lost to the warning (%)", 0, 50, (0, 26), key=key("loss"),
                                   help="In Chile, sales of cereals with a warning fell 26% compared with cereals without one. "
                                        "For soft drinks it was 10%. Another study found no effect for cookies and chocolate."), (0, 26))
            low, high = sales_loss[0] / 100, sales_loss[1] / 100
            policy = policy.with_(label_sales_loss=(low, min(max(low, 0.1), high), high))
    if role != "mix" and (policy.role_mix or role != policy.ingredient_role):
        policy = policy.with_role(role)

    baseline = "incremental"
    no_pledges = policy.product_groups and not any(g.get("baseline") == "voluntary" for g in policy.product_groups)
    if not policy.limits and not policy.definition and not policy.allergen and not no_pledges:  # no data on voluntary changes
        baseline = st.radio(
            "Which changes count?", list(BASELINES), format_func=BASELINES.get, key=key("baseline"),
            help="Some companies have already pledged to make this change. Their products are left out unless you count them here.")
        track("which changes count", baseline, "incremental", BASELINES[baseline])
    method = st.radio(
        "Method", list(METHODS), format_func=METHODS.get, key=key("method"),
        help="FDA's method (based on RTI International's 2015 FDA Reformulation and Labeling Cost Models): every product gets a new recipe "
             "at full cost, or a new label if the law is about labels. This model changes several of those assumptions and adds yearly costs. "
             "The What if tab can show the effect of each.")
    track("method", method, "expanded", METHODS[method])
    years = sorted(load()["deflator"]["values"], reverse=True)
    year = track("dollar year", st.selectbox(
        "Dollar year", years, key=key("year"),
        help="Adjusts all costs and sales for inflation using the US GDP deflator."), years[0])

# The page is laid out in this order, but the numbers people can edit have to be read before the model runs.
answer, body, bottom = st.container(), st.container(), st.container()

changes: dict = {}
with bottom:
    st.divider()
    st.markdown("**Edit the numbers behind this estimate**")
    if policy.product_groups:
        with st.expander("How many products there are, and what they sell"):
            st.caption("Counts and sales are each built by multiplying the factors shown for a group.")
            rows = [{"Group": g["name"], "Factor": f, "Low": float(v[0]), "Central": float(v[1]), "High": float(v[2])}
                    for g in policy.product_groups for f, v in (g["formulas"] | g.get("annual_sales", {})).items()]
            before = pd.DataFrame(rows)
            edited = st.data_editor(before, disabled=["Group", "Factor"], hide_index=True, width="stretch", key=key("products"),
                                    column_config={"Group": st.column_config.Column(width=170),
                                                   "Factor": st.column_config.Column(width=330)})
            values = edited[["Low", "Central", "High"]]
            if values.isna().any().any() or (values < 0).any().any() or not (
                    (edited["Low"] <= edited["Central"]) & (edited["Central"] <= edited["High"])).all():
                answer.error("Each row under \"How many products there are\" needs low ≤ central ≤ high, with no blanks or negatives.")
                st.stop()
            track("product counts and sales", edited.equals(before), True, "edited")
            new = {(r.Group, r.Factor): [r.Low, r.Central, r.High] for r in edited.itertuples()}
            policy = policy.with_(product_groups=tuple(
                g | {part: {f: new[g["name"], f] for f in g[part]} for part in ("formulas", "annual_sales") if part in g}
                for g in policy.product_groups))
    if method == "expanded":
        used = {"by_cut": list(COST_ROLES)}.get(policy.ingredient_role, list(policy.role_mix or [policy.ingredient_role]))
        if policy.product_groups:
            group_roles = {r for g in policy.product_groups for r in (g["roles"] if "roles" in g else (g.get("role", policy.ingredient_role),))}
            used = [r for r in COST_ROLES if r in group_roles]
        with st.expander("What one recipe change costs"):
            st.caption(r"Hours and bought-in costs are for a company with \$10M to \$500M in sales changing one recipe. "
                       "Costs for other company sizes, and the range around each number, move with them.")
            equipment = track("equipment per recipe, in dollars", st.number_input(
                r"New equipment, average per recipe (\$)", min_value=0, step=5_000, key=key("equipment"),
                help="No public figure was found, so this starts at zero and the estimate leaves "
                     "equipment out. Spread the cost of a purchase over every recipe it serves."), 0)
            holders = [st.container()] if len(used) == 1 else st.tabs([ROLES[r] for r in used])
            for one, holder in zip(used, holders):
                start = steps.table(one, "medium", year, redo=False)
                edited = holder.data_editor(
                    pd.DataFrame({"Step": start["step"].map(STEPS), "Staff hours": start["hours"],
                                  "Cost per hour ($)": start["hourly"].round(0), "Bought-in costs ($)": start["bought"].round(0)}),
                    disabled=["Step", "Cost per hour ($)"], hide_index=True, width="stretch", key=key(f"steps-{one}-{year}"))
                entered = edited[["Staff hours", "Bought-in costs ($)"]]
                if entered.isna().any().any() or (entered < 0).any().any():
                    answer.error("Hours and costs under \"What one recipe change costs\" cannot be blank or negative.")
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
        if changes:
            changed.append("cost of one recipe (edited)")
        if equipment:
            policy = policy.with_(equipment_per_recipe=float(equipment))
with more:
    st.download_button(
        "Download scenario (YAML)", lambda: policy_yaml(policy),
        charts.Figure("", "policy", pd.DataFrame(), lambda _: None).file_name(policy.name, "yaml"),
        "text/yaml", icon=":material/code:", type="tertiary", on_click="ignore", key=key("export-yaml"),
        help="Save this law and its settings as a YAML file you can run with `reformcost <file.yaml>` or share.")

# --- The answer ---
result = run(policy, baseline, method, year, changes)
summary, upcs = result.summary(), result.counts["upcs"]
total, ongoing = summary.loc["total"], summary.loc["ongoing"]
about = [f"{months} months to comply. {year} dollars. Method: {'this model' if method == 'expanded' else 'FDA'}."]
if changed:
    about.append("Changed from the starting settings: " + ", ".join(changed) + ".")
dollars = f"{year} dollars"
once = dict(axis=f"One-time cost, {dollars}", column=f"One-time cost, millions of {dollars}")

with answer:
    if policy.description:
        st.write(policy.description)
    if changed:
        left, right = st.columns([5, 1], vertical_alignment="center")
        left.info("**You changed:** " + ", ".join(changed) + ".")
        right.button("Reset", on_click=lambda: st.session_state.update(resets=st.session_state.get("resets", 0) + 1), width="stretch")
    if total["median"] == 0:
        st.warning("No affected products were found for this law.")
        st.stop()
    cards = st.columns(3)
    with cards[0].container(border=True):
        st.metric("One-time cost to industry", money(total["median"]))
        st.caption(f"Likely between {money(total['p5'])} and {money(total['p95'])}")
    with cards[1].container(border=True):
        st.metric("Added cost each year after", money(ongoing["median"]) if ongoing["median"] else "Not counted" if method == "fda" else "None")
        st.caption(f"Likely between {money(ongoing['p5'])} and {money(ongoing['p95'])}" if ongoing["median"] else
                   "FDA's method leaves yearly costs out" if method == "fda" else
                   "New labels add no yearly cost here" if policy.definition else "No added yearly cost in this scenario")
    with cards[2].container(border=True):
        st.metric("Products affected", rounded(upcs))
        st.caption("Uses a count made for this law" if policy.has_own_counts or policy.product_groups or policy.products_on_market else
                   f"About {upcs / sum(products_on_market(policy.covers_meat).values()):.0%} of packaged foods")

with body:
    overview, by_food, by_company, what_if, together, society, sources = st.tabs(TABS, key="tab", on_change="rerun")

if overview.open:
    with overview:
        here = " to those schools" if policy.market_share < 1 and not policy.bought_by_shoppers else (
            " to schools" if not policy.bought_by_shoppers else " there" if policy.market_share < 1 else "")
        names = {"Reformulated everywhere": "Change the recipe" + (" everywhere" if policy.market_share < 1 else ""),
                 "Separate version for the regulated market": "Make a separate version for that market",
                 "Recipe kept, with the required statement": "Keep the recipe and add the label",
                 "Taken off the regulated market": "Stop selling it" + here,
                 "Drop the product": "Stop selling it",
                 "Due to be retired anyway": "Already due to be retired", "Leaves the market anyway": "Already due to be retired"}
        did = result.by_response.copy()
        if len(did):
            did = did[did["share_of_products"] > 0.0005]
            stopped = did[did["response"].isin(["Taken off the regulated market", "Drop the product"])]
            if len(stopped) and stopped["share_of_products"].iloc[0] >= 0.01:
                few, sold = stopped[["share_of_products", "share_of_sales"]].iloc[0]
                small = sold < few / 2
                st.write(f"Companies would stop selling about **{few:.0%}** of the affected products{here}. Those bring in "
                         f"{'only ' if small and sold >= 0.005 else ''}**{'under 1%' if sold < 0.005 else format(sold, '.0%')}** of the sales"
                         f"{', because most are slow sellers' if small else ''}. This split is the least certain result.")
        left, right = st.columns(2, gap="large")
        with left:
            pieces = [(name, summary.at[part, "median"] / 1e6) for part, name in PARTS.items() if part in summary.index and summary.at[part, "median"] > 0]
            if policy.allergen:
                pieces = [("Adding the allergen on purpose" if name == PARTS["reformulation"] else name, value) for name, value in pieces]
            show(charts.bars(pd.DataFrame(pieces, columns=["case", "value"]).sort_values("value", ascending=False), "parts",
                             "Where the one-time cost comes from", "Part of the cost", **once),
                 "Each bar is a median, so the parts may not add up exactly to the total.")
        if len(did):
            with right:
                show(charts.pairs(pd.DataFrame({"case": did["response"].replace(names), "Share of products": 100 * did["share_of_products"],
                                                "Share of sales": 100 * did["share_of_sales"].clip(lower=0)}),
                                  "responses", "What companies would do", "What companies do", "Share of affected products or their sales",
                                  "Share of products", "Share of sales"))

        if policy.limits:
            cannot, foods = result.counts["cannot"], hardest_foods(policy.active_limits)
            if cannot >= 0.01 * upcs:
                st.warning(f"**Some foods could not comply.** The model expects no recipe change to work for about {rounded(cannot)} products, "
                           f"{cannot / upcs:.0%} of those over the limit"
                           + (f", such as {', '.join(foods[:4]).lower()}" if foods else "") + ". They would "
                           + ("leave the market. " if policy.label_sales_loss is None else "carry the warning or leave the market. ")
                           + "How many could comply is uncertain, and for a tight limit it drives the estimate.")
            elif method == "fda" and foods:
                st.warning(f"**Some foods could not comply.** FDA's method assumes every product can be fixed. "
                           f"That is unlikely for {', '.join(foods[:4]).lower()}.")
        if any(g.get("cannot_change") for g in policy.product_groups):
            if method == "expanded":
                cannot = result.counts["cannot"]
                st.warning(f"**Some foods could not comply.** The estimate assumes no recipe change would work for about {rounded(cannot)} products, "
                           f"{cannot / upcs:.0%} of those affected. They would leave the market the law covers. That share is a judgment, "
                           "and no study was found that measures it.")
            else:
                st.warning("**Some foods could not comply.** FDA's method assumes every product can be fixed, which is unlikely here.")
        for note in swaps.likely(policy):
            st.info(f"**Possible side effect.** {note['text']} [Source]({load()['sources'][note['source']]['url']})")

        st.subheader("Good to know")
        points = []
        annual_by_rate = {r: result.annualized(r) for r in discount_rates}
        if len(discount_rates) == 1:
            r = discount_rates[0]
            ann = annual_by_rate[r]
            level = (f"Over 10 years at {r:.0%}, one-time and yearly costs together come to **{money(ann['median'])} a year** "
                     f"(likely between {money(ann['p5'])} and {money(ann['p95'])}).")
        else:
            each = [f"**{money(annual_by_rate[r]['median'])}** at {r:.0%}" for r in discount_rates]
            level = f"Over 10 years, one-time and yearly costs together come to {', '.join(each[:-1])} and {each[-1]} a year."
        if policy.allergen and method == "expanded":
            n = result.counts
            added = "almost none" if n["added"] < 50 else f"{round(n['added'], -1):,.0f}"
            points.append(f"About **{round(n['labels'], -2):,.0f} products** would need a new label. Another **{round(n['at_risk'], -2):,.0f}** do not contain "
                        "the allergen but probably share equipment with something that does.")
            points.append(f"Keeping the allergen out of those makes up the yearly cost. For {added} of them, the model expects it to be "
                        "cheaper to add the allergen on purpose and declare it, as some bakers did with sesame.")
            points.append(f"{level} Recalls, and production lost to longer cleaning, are not counted.")
        elif ongoing["median"]:
            points.append(f"The yearly cost is mostly higher ingredient costs. The model expects it to drift to about "
                        f"{money(summary.loc['ongoing_year_10', 'median'])} after ten years.")
            points.append(level)
        else:
            points.append(level)
        if policy.definition in (*READINGS, HIGH_IN_CANADA):
            labeled = from_definition(policy.definition, policy.covers_meat)
            stuck = labeled.loc[~labeled["can_change"], "upcs"].sum() / labeled["upcs"].sum()
            points.append(f"For **{stuck:.0%}** of the products that would need the label, the model rules out a recipe change. Fewer than 1 in 20 "
                          "products of those kinds avoid the label today.")
        if policy.definition and summary.at["label_shift", "median"]:
            points.append(f"Labeled products would also lose about {money(summary.at['label_shift', 'median'])} in profit over their lives. Most of it "
                        "would go to unlabeled products, so it is left out of the cost to industry.")
        won = summary.loc["won_by_rivals", "median"]
        if won >= 0.05 * total["median"]:
            points.append(f"Companies that drop products would also lose about **{money(won)}** in profit to competitors. That is a cost to them but not "
                        "to the industry as a whole, so it is left out of the total.")
        if policy.substances and not policy.checked_in_stores:
            points.append("**Not checked against store data.** The count and sales of products with these ingredients come from general "
                        "rules. For nine ingredients that could be checked, the count was off by up to about half and sales per product by "
                        "up to about double. The range allows for errors of about that size.")
        points.append("The likely range holds 9 in 10 of the model's simulations. It covers doubt about costs and counts. It does not cover the choices in the settings, which often matter more.")
        st.markdown("\n".join(f"- {point}" for point in points))
        with st.expander("Annualized and 10-year present-value costs by discount rate"):
            pv_rows = []
            for r in discount_rates:
                ann, pv = annual_by_rate[r], result.present_value(r)
                pv_rows.append({
                    "Discount rate": DISCOUNT_RATES[r],
                    "Annualized median ($M/yr)": ann["median"] / 1e6,
                    "Annualized 5th–95th ($M/yr)": f"{ann['p5'] / 1e6:,.1f} to {ann['p95'] / 1e6:,.1f}",
                    "10-year present value ($M)": pv["median"] / 1e6,
                })
            table(pd.DataFrame(pv_rows), {"Annualized median ($M/yr)": "{:,.1f}", "10-year present value ($M)": "{:,.1f}"})

        st.subheader("How sure is this?")
        other = "fda" if method == "expanded" else "expanded"
        rows = [(f"{METHODS[method]}, used here", result)]
        if not policy.has_own_counts:
            rows.append(("The same, with a count of products from stores", run(policy, baseline, method, year, changes, "store")))
        rows.append((METHODS[other], run(policy, baseline, other, year, changes)))
        show(charts.ranges(pd.DataFrame([{"case": name, **found.summary().loc["total", ["p5", "median", "p95"]] / 1e6} for name, found in rows]),
                           "methods", "The same law, estimated other ways", "Estimate", **once),
             "Dots are medians. Lines run from the 5th to the 95th percentile.")
        if not policy.has_own_counts:
            st.caption("The estimate uses FDA's count of packaged foods" + (", plus about 40,000 foods with meat that USDA regulates" if policy.covers_meat else "")
                       + ". Store sales data point to almost twice as many. The second row assumes the extra products are affected as often as the "
                       "rest and share the same total sales. That may be too many: for synthetic dyes, stores sold fewer affected products than "
                       "even FDA's count implies.")
        if policy.definition:
            st.caption("FDA's method relabels every product and changes no recipe. This model lets companies change a recipe to avoid the "
                       "label, and leaves out products due to be retired.")
        elif policy.allergen:
            st.caption("FDA's method counts only checking and new labels. This model adds keeping the allergen out of other products, but leaves out "
                       "labels for products due to be retired or not worth relabeling.")
        else:
            st.caption("FDA's method gives every product a new recipe at full cost. This model lets companies share work "
                       "across similar products and drop products not worth fixing. It also builds the cost of one recipe from staff "
                       "hours, wages and posted prices, which comes to less than half of the figure FDA uses for all but the smallest companies.")

if by_food.open:
    with by_food:
        groups = result.by_group.assign(group=result.by_group["group"].replace(FOODS), cost=result.by_group["total"] / 1e6)
        show(charts.bars(groups.rename(columns={"group": "case", "cost": "value"}), "foods", "One-time cost by kind of food", "Kind of food", **once),
             "Each bar is a median, so the parts may not add up exactly to the total.")
        in_millions = ["reformulation", "labeling", "checking", *(("controls",) if policy.allergen else ()), "lost_products", "won_by_rivals", "ongoing",
                       "sales_per_product", "breakeven_sales"]
        groups[in_millions] /= 1e6
        groups[["share_dropped", "share_of_sales_dropped"]] *= 100
        short = {"group": "Kind of food", "upcs": "Products", "cost": "One-time ($M)"}
        rest = {"reformulation": "Recipes ($M)", "labeling": "Labels ($M)"}
        if method == "expanded":
            short |= {"ongoing": "Each year ($M)", "share_dropped": "Dropped (%)", "share_of_sales_dropped": "Sales dropped (%)"}
            rest |= {"lost_products": "Lost profit ($M)", "won_by_rivals": "Profit lost to rivals, not in total ($M)", "sales_per_product": "Sales per product ($M)"}
            if policy.check_every_product or policy.allergen:
                rest["checking"] = "Checking ($M)"
            if policy.allergen:
                rest |= {"controls": "Setting up controls ($M)", "reformulation": "Adding the allergen ($M)"}
            else:
                rest["breakeven_sales"] = "Break-even sales ($M)"
        food_cols = {"Kind of food": st.column_config.TextColumn(width="large"),
                     "Products": st.column_config.Column(width="small"),
                     "One-time ($M)": st.column_config.Column(width="small"),
                     "Each year ($M)": st.column_config.Column(width="small"),
                     "Dropped (%)": st.column_config.Column(width="small"),
                     "Sales dropped (%)": st.column_config.Column(width="small")}
        table(groups[list(short)].rename(columns=short), column_config=food_cols)
        if method == "expanded":
            st.caption("Dropped products are ones companies would stop selling because of the law. Most are very low sellers. Products due to be retired "
                       "anyway are not counted." + (" Sales are school sales only." if not policy.bought_by_shoppers else ""))
        with st.expander("More columns"):
            table(groups[["group", *rest]].rename(columns=short | rest))
            if method == "expanded":
                st.caption("Lost profit is what the industry gives up on dropped products." + ("" if policy.allergen else
                           " Break-even sales are the average yearly sales a product needs before the change is worth making."))
        save_table(groups[[*short, *rest]].rename(columns=short | rest), "cost_by_food")
        if len(result.by_role) > 1 or policy.limits or policy.definition in (*READINGS, HIGH_IN_CANADA):
            st.subheader("By how hard the change is")
            by_role = result.by_role.assign(total=result.by_role["total"] / 1e6, role=result.by_role["role"].map(ROLES),
                                            share_dropped=result.by_role["share_dropped"] * 100)
            table(by_role[["role", "upcs", "total", "share_dropped"]].rename(columns={
                "role": "Kind of change", "upcs": "Products", "total": "One-time ($M)", "share_dropped": "Dropped (% products)"}))
            if policy.definition in READINGS:
                st.caption("Avoiding the label means removing every reason for it. One color, preservative, flavor or additive counts as "
                           "a minor change. Sugar, low-calorie sweeteners, or two or more reasons count as a major one. This is a "
                           "judgment.")
            elif policy.ingredient_role == "by_cut":
                st.caption("Cutting up to 10% of the nutrient counts as easy. Cutting more than 40% of the sodium, or 30% of the "
                           "sugar or saturated fat, counts as a major change — except for sugar in bakery and candy/desserts, where "
                           "sugar supplies bulk and cuts over 10% already count as major. These cut-offs are judgments.")

if by_company.open:
    with by_company:
        if policy.product_groups:
            st.write("Not available for this law. It uses its own count of products, and no data show which sizes of company make them.")
        else:
            rate_key = "keep-" + key("company-rate")
            if rate_key in st.session_state and st.session_state[rate_key] not in discount_rates:
                del st.session_state[rate_key]
            company_rate = (discount_rates[0] if len(discount_rates) == 1 else st.radio(
                "Discount rate for company-size figures", discount_rates, index=0, format_func=DISCOUNT_RATES.get,
                horizontal=True, key=rate_key))
            sizes = result.by_size(rate=company_rate)
            little = sizes["size"].isin(["Under $1M", "$1M to $10M"])
            st.write(rf"Companies with under \$10 million in yearly sales make about **{sizes.loc[little, 'share_of_products'].sum():.0%}** of the "
                     f"affected products, with **{sizes.loc[little, 'share_of_sales'].sum():.0%}** of their sales. They would pay about "
                     f"**{sizes.loc[little, 'total'].sum() / sizes['total'].sum():.0%}** of the one-time cost.")
            show(charts.bars(sizes.rename(columns={"size": "case"}).assign(value=sizes["annual_share_of_sales"] * 100), "company_size",
                             "Yearly cost by company size, if every product a company makes is affected", "Company's yearly sales",
                             "Yearly cost as a share of sales", charts.PERCENT, "Yearly cost (% of sales)"),
                 f"One-time costs are spread over 10 years at {company_rate:.0%}. Before any price increase.")
            sizes["average"] = sizes["annual_share_of_sales"] * sizes["share_affected"]
            sizes[[c for c in sizes if "share" in c] + ["average"]] *= 100
            sizes[["total", "ongoing"]] /= 1e6
            sizes[["cost_per_product", "sales_per_product"]] /= 1e3
            short = {"size": "Yearly sales", "upcs": "Products affected", "share_affected": "Affected (% of its products)",
                     "total": "One-time ($M)", "ongoing": "Each year ($M)", "share_dropped": "Dropped (% of products)"}
            rest = {"cost_per_product": "One-time cost per product ($K)", "sales_per_product": "Yearly sales per product ($K)",
                    "annual_share_of_sales": "Yearly cost, all products affected (% of sales)",
                    "annual_share_of_sales_p95": "Same, high end (% of sales)", "average": "Yearly cost, average company (% of sales)"}
            table(sizes[list(short)].rename(columns=short))
            with st.expander("More columns"):
                table(sizes[["size", *rest]].rename(columns=short | rest))
            save_table(sizes[[*short, *rest]].rename(columns=short | rest), "cost_by_company_size")
            st.caption(f"Yearly cost spreads the one-time cost over 10 years at {company_rate:.0%} and adds the cost each year after. It is before any price "
                       "increase. It and the cost per product include profit lost to competitors, which the one-time total leaves out.")
            st.caption(r"**For companies under \$1 million, one-time label costs could weigh about twice as much.** Product lists of real companies show more "
                       "products for their sales than this table assumes. The count below uses those lists. "
                       "The model also gives every company the same label cost and the same ingredient prices. "
                       "Under a state law, sales are national sales.")

            st.subheader("How many small companies would pay more than 3% of sales?")
            if not companies.can_estimate(result):
                st.write("Not available here. It needs this model's method, and a ban, nutrient limit or front label that covers the whole US market.")
            else:
                exempt = st.number_input(r"Exempt products that sell less than (\$ a year)", min_value=0, step=50_000, key="keep-" + key("exempt"),
                                         help="FDA exempts low-volume products from nutrition labels: under 100,000 units a year, from companies "
                                              "with fewer than 100 employees, if the package carries no nutrition information. Its "
                                              r"proposed Nutrition Info box would do the same. If a unit sells for \$2.50, that is \$250,000 a year.")
                found = run_companies(policy, baseline, method, year, changes, float(exempt), rate=company_rate)
                all_small = found[found["size"] == "All under $10M"]
                at_3 = all_small.set_index("level").loc[0.03]
                st.write(f"About **{at_3['share']:.1%}** of food companies with under \\$10 million in sales, or **{at_3['number']:,.0f}** of "
                         f"{at_3['companies']:,.0f}. Of the small companies with an affected product, it is "
                         f"**{at_3['share_of_affected']:.0%}** ({at_3['affected_p5']:.0%} to {at_3['affected_p95']:.0%}).")
                st.write("FDA's parent department calls a rule significant if at least 5% of affected small companies pay more than 3% of revenue. "
                         f"This one passes that mark in **{at_3['chance_substantial']:.0%}** of simulations.")
                levels = all_small.assign(case=all_small["level"].map("Pay over {:.0%} of sales".format))
                levels[["p5", "median", "p95"]] = 100 * levels[["p5", "share", "p95"]].to_numpy()
                show(charts.ranges(levels, "small_companies", "Small companies by how much they would pay each year", "Yearly cost",
                                   "Share of food companies with under $10 million in sales", charts.PERCENT, "Share of small companies (%)"),
                     f"Dots are central estimates. Lines run from the 5th to the 95th percentile. One-time costs spread over 10 years at {company_rate:.0%}. Before any price increase.",
                     *([f"Products that sell under ${exempt:,.0f} a year are exempt."] if exempt else []))
                shown = found.assign(level=found["level"].map("Over {:.0%} of sales".format))
                for column in ("share", "p5", "p95", "share_affected", "share_of_affected"):
                    shown[column] *= 100
                columns = {"size": "Yearly sales", "level": "Yearly cost", "share": "Share of companies (%)", "p5": "Low (%)", "p95": "High (%)",
                           "number": "Companies", "share_affected": "Have an affected product (%)", "share_of_affected": "Share of those affected (%)"}
                with st.expander("Breakdown by size and threshold"):
                    table(shown[list(columns)].rename(columns=columns), {"Companies": "{:,.0f}"} | {c: "{:.1f}" for c in columns.values() if "(%)" in c})
                st.caption(f"This works through the product lists of {len(companies.company_table()):,} real small companies, whose size is estimated "
                           "from public loan records. Costs are before any price increase.")

            if method == "expanded":
                st.subheader("What would a later deadline save small companies?")
                extra = st.number_input(r"Extra months for companies with under \$10 million in sales", min_value=0, max_value=36, step=6,
                                        key="keep-" + key("extra"), help="FDA gave companies this size an extra year for the 2016 Nutrition Facts label.")
                if extra:
                    later = run_extra_time(policy, baseline, method, year, changes, int(extra))
                    st.write(f"They would save about **{money(later['saved'])}** once ({money(later['p5'])} to {money(later['p95'])}), "
                             f"out of {money(later['before'])}. Larger companies keep the original date.")
                else:
                    st.caption("Enter extra months (for example, 12) to see how much a later deadline would save small companies.")

if what_if.open:
    with what_if:
        kinds = {"deadline": "The deadline"} | ({"limit": "How strict the limit is"} if policy.limits else {})
        vary = st.radio("What if this changed?", list(kinds)[::-1], format_func=kinds.get, horizontal=True, key="keep-" + key("vary")) if len(kinds) > 1 else "deadline"
        if vary == "deadline":
            options = {f"{m} months": policy.with_(compliance_months=m) for m in (12, 18, 24, 30, 36, 48)
                       if m >= policy.shortest_deadline and (m != 30 or policy.shortest_deadline > 1)}
            title = "One-time cost with other deadlines"
        else:
            options = {name: scale_limits(policy, f) for name, f in {
                "40% lower": 0.6, "20% lower": 0.8, "As written": 1.0, "20% higher": 1.2, "40% higher": 1.4}.items()}
            title = "One-time cost if every limit moved up or down"
        rows = []
        for name, version in options.items():
            found = run(version, baseline, method, year, changes)
            rows.append({"case": name, **found.summary().loc["total", ["p5", "median", "p95"]] / 1e6,
                         "ongoing": found.summary().loc["ongoing", "median"] / 1e6, "upcs": found.counts["upcs"]})
        compared = pd.DataFrame(rows)
        show(charts.ranges(compared, "deadlines" if vary == "deadline" else "strictness", title, "Version", **once),
             "Dots are medians. Lines run from the 5th to the 95th percentile.")
        with st.expander("Table"):
            table(compared.rename(columns={"case": "Version", "p5": "5th percentile ($M)", "median": "Median ($M)",
                                           "p95": "95th percentile ($M)", "ongoing": "Each year ($M)", "upcs": "Products"}))

        st.subheader("Which assumptions matter most?")
        st.write("This changes one assumption at a time and runs the model again.")
        if st.toggle("Run the tests (up to a minute)", key="keep-" + key("tests")):
            cases = run_sensitivity(policy, baseline, method, year, changes)
            cases[["p5", "median", "p95", "ongoing"]] /= 1e6
            cases["case"] = cases["case"].replace(
                {"Base case": "This estimate", "Method: fda": "FDA's method", "Method: expanded": "This model's method",
                 "Baseline: gross": "Count voluntary changes too", "Baseline: incremental": "Leave out voluntary changes"}
                | {f"Ingredient role: {role.replace('_', ' ')}": f"How hard the change is: {name[0].lower() + name[1:]}" for role, name in ROLES.items()}
            ).str.replace("Compliance period", "Deadline")
            moved = (cases["median"] / cases["median"].iloc[0]).clip(lower=1e-9).map(math.log).abs()
            most = moved.iloc[1:][~cases["case"].iloc[1:].str.endswith("method")].sort_values(ascending=False, kind="stable").index[:12]
            show(charts.ranges(cases.loc[[cases.index[0], *most]].reset_index(drop=True), "assumptions",
                               "What moves the one-time cost most", "Change", **once),
                 f"The largest of {len(cases) - 1} changes tested, one at a time. Dots are medians. Lines run from the 5th to the 95th percentile.")
            with st.expander(f"All {len(cases) - 1} changes"):
                listed = cases.rename(columns={"case": "Change", "p5": "5th percentile ($M)", "median": "Median ($M)",
                                               "p95": "95th percentile ($M)", "ongoing": "Each year ($M)"})
                table(listed)
                save_table(listed, "assumptions")

if together.open:
    with together:
        st.subheader("Several laws at once")
        others = {k: v for k, v in PRESETS.items()
                  if v in ("hr5027_food_dyes", "sodium_targets_2024", "hr10913_preservatives") and v != preset
                  and not (policy.limits and v == "sodium_targets_2024" and policy.ingredient_role != "by_cut")}
        if policy.product_groups or policy.definition or policy.allergen or policy.market_share < 1:
            st.write("Not available for this law. Only national bans and nutrient limits can be combined.")
        else:
            st.write("A product that breaks two rules can be changed once for both. Adding up separate estimates counts it twice.")
            chosen = st.multiselect("Combine with", list(others), placeholder="Pick one or two", key="keep-" + key("laws"))
            if chosen:
                added = [load_policy(others[name]) for name in chosen]
                pair = run_overlap(policy, added, baseline, method, year, "sooner")
                alone, both = pair["median"][:-1].sum(), pair["median"].iloc[-1]
                st.write(f"Separate estimates add up to {money(alone)}. Done together, the {len(chosen) + 1} laws cost **{money(both)}**, "
                         f"or {1 - both / alone:.0%} less.")
                if len({policy.compliance_months, *(p.compliance_months for p in added)}) > 1:
                    later = run_overlap(policy, added, baseline, method, year, "later")
                    st.write(f"If everything waited for the later deadline, it would be {money(later['median'].iloc[-1])}.")
                pair[["p5", "median", "p95"]] /= 1e6
                pair["case"] = [policy.name, *(p.name for p in added), "All together" if len(added) > 1 else "Both together"]
                show(charts.ranges(pair, "laws_together", "Laws on their own and together", "Law", **once),
                     "Every law is treated as due at the soonest deadline. Uses general assumptions about product counts and sales.")
                st.caption("The chart treats every law as due at the soonest deadline. These figures use general assumptions about product "
                           "counts and sales, so they differ from the estimates above. Yearly costs and any edits to the cost of "
                           "one recipe are left out.")

        st.subheader("State laws")
        if not states.can_add_states(policy) or method != "expanded":
            st.write("Not available here. It needs this model's method, and a ban or nutrient limit without its own product count.")
        else:
            if policy.market_share == 1:
                st.write("If some states already have this rule, companies selling there have done part of the work, and a national law adds less.")
                named = st.multiselect("States assumed to have the same rule already", list(states.populations().index), key="keep-" + key("states"),
                                       help="None are assumed unless you pick them. Several states have passed laws on dyes and additives. In December "
                                            "2026 courts were blocking the two broadest, in West Virginia and Texas, at least in part.")
                if named and len(named) < len(states.populations()):
                    found = run_states(policy, named, baseline, year, changes)
                    st.write(f"These states hold {found['share']:.0%} of US residents. A national law would then add **{money(found['left'])}** once "
                             f"({money(found['p5'])} to {money(found['p95'])}), not {money(found['national'])}, and {money(found['yearly_left'])} "
                             f"a year, not {money(found['yearly_national'])}.")
            if st.toggle("Show what happens as more states adopt this rule", key="keep-" + key("spread")):
                grown = run_spread(policy, baseline, year, changes)
                grown[[c for c in grown if c not in ("total", "ongoing")]] *= 100
                grown[["total", "ongoing"]] /= 1e6
                show(charts.lines(grown, "states", "What companies do as more states adopt this rule", "Share of the country with the rule",
                                  "Share of affected sales", {"everywhere_sales": "Change it everywhere", "separate_sales": "Make a separate version",
                                                              "left_sales": "Stop selling it there"}))
                with st.expander("Table"):
                    table(grown.rename(columns={"share": "Share of country (%)", "total": "One-time ($M)", "ongoing": "Each year ($M)",
                                                "everywhere_sales": "Changed everywhere (% of sales)", "separate_sales": "Separate version (% of sales)",
                                                "left_sales": "Not sold there (% of sales)"}).drop(columns=[c for c in grown if c.endswith("_products")]))
                st.caption("Every state is taken to have the same rule, due on the same date. Large stores may refuse products they cannot sell in "
                           "every state, which would push companies to change products everywhere sooner than this shows.")

if society.open:
    with society:
        if not social.can_estimate(result):
            st.write("Not available here. It needs this model's method and a US law.")
        else:
            st.write("The other tabs show what the law costs food companies. This one asks what everyone gives up. It sets apart money that "
                     "only changes hands (such as profit won by rivals), and adds what shoppers lose when a product disappears. "
                     "**It is a rough first version. Do not add it to the cost to industry:** it counts the same work and ingredients again.")
            spent = st.number_input(r"Government cost a year, such as enforcement (\$M)", min_value=0.0, key="keep-" + key("government"),
                                    help="None is assumed by default because no public figure exists for these specific laws. For reference, "
                                         r"studies of federal and state food-label monitoring estimate roughly \$0.5M to \$20M a year.") * 1e6
            s_rate_key = "keep-" + key("social-rate")
            if s_rate_key in st.session_state and st.session_state[s_rate_key] not in discount_rates:
                del st.session_state[s_rate_key]
            social_rate = (discount_rates[0] if len(discount_rates) == 1 else st.radio(
                "Discount rate for chart", discount_rates, index=len(discount_rates) - 1, format_func=DISCOUNT_RATES.get,
                horizontal=True, key=s_rate_key))
            seen = social.table(result, rate=social_rate, government=spent)
            needed = social.break_even(result, rate=social_rate, government=spent)
            st.write(f"**Benefits would have to reach about {money(needed['yearly'])} a year at {social_rate:.0%}, or \\${needed['per_person']:.2f} "
                     "for each US resident, to cover this cost.** The model does not estimate benefits.")
            if len(discount_rates) > 1:
                others_be = [
                    f"**{money(be['yearly'])}** at {r:.0%} (\\${be['per_person']:.2f}/person)"
                    for r in discount_rates if r != social_rate
                    for be in (social.break_even(result, rate=r, government=spent),)
                ]
                st.caption("Other selected discount rates: " + "; ".join(others_be) + ".")
            seen["case"] = seen["item"].where(seen["in_total"], seen["item"] + " (not in the total)")
            seen[["p5", "median", "p95"]] /= 1e6
            show(charts.ranges(seen, "society", "Cost to society each year", "Item", f"Each year over 10 years at {social_rate:.0%}, {dollars}",
                               column=f"Each year over 10 years at {social_rate:.0%}, millions of {dollars}"),
                 "Dots are medians. Lines run from the 5th to the 95th percentile. Do not add this to the cost to industry.",
                 *([f"Includes ${spent / 1e6:,.1f}M a year in government costs entered by the user."] if spent else []))
            st.caption("What shoppers lose is the weakest figure here. It could be nothing, if stores fill the space with something "
                       "people like as much." if policy.bought_by_shoppers else
                       "Schools choose these foods, so no loss to shoppers is counted. Prices are paid by schools and the programs that fund them.")

if sources.open:
    with sources:
        if policy.notes:
            st.subheader("What this estimate assumes")
            for note in policy.notes:
                st.markdown("- " + note.replace("$", r"\$"))
        st.subheader("Sources for this law")
        for name in policy.sources:
            source = load()["sources"][name]
            st.markdown(f"- [{source['title']}]({source['url']})")
        st.subheader("Attribution and acknowledgments")
        st.markdown(
            "This open-source model builds on and extends the conceptual framework developed by **RTI International** under contract to FDA:\n"
            "- Muth et al., [*Reformulation Cost Model*](https://downloads.regulations.gov/FDA-2012-N-1210-0882/content.pdf), RTI International for FDA (August 2015).\n"
            "- Muth et al., [*2014 FDA Labeling Cost Model*](https://downloads.regulations.gov/FDA-2016-N-2527-2681/content.pdf), RTI International for FDA (August 2015).\n"
            "- White et al., [*Cost of Reformulating Foods and Cosmetics*](https://www.foodrisk.org/files/reformulating_cost_FR.pdf), RTI International for FDA (2002).\n\n"
            "No RTI tables, prose, spreadsheet macros, or licensed Nielsen datasets are copied here; this model uses public federal figures, derived ratios, "
            "and its own bottom-up step costs. This project is independent and is **not endorsed by FDA, USDA, or RTI International**.\n\n"
            "Open datasets used include [USDA FoodData Central](https://fdc.nal.usda.gov/) (CC0 1.0), the "
            "[World Bank US GDP deflator](https://data.worldbank.org/indicator/NY.GDP.DEFL.ZS?locations=US) (CC BY 4.0), and "
            "[Open Food Facts](https://world.openfoodfacts.org/) (ODbL)."
        )
        st.subheader("Every number in the model")
        st.caption("Evidence grades: " + "; ".join(f"{k}, {v.lower()}" for k, v in GRADES.items()) + ".")
        rows = []

        def collect(node: dict, path: str = "") -> None:
            for field, child in node.items():
                if isinstance(child, dict):
                    label = field.replace("_", " ")
                    name = f"{path} — {label}" if path else label.capitalize()
                    if "grade" in child:
                        rows.append({"Parameter": name, "Grade": child["grade"],
                                     "Source": load()["sources"][child["source"]]["title"], "Note": child.get("note", "")})
                    collect(child, name)

        collect({k: v for k, v in load().items() if k != "sources"})
        params_df = pd.DataFrame(rows)
        left, right = st.columns([2, 3])
        picked_grades = left.multiselect(
            "Filter by evidence grade", list(GRADES), default=list(GRADES),
            format_func=lambda g: f"Grade {g}", key="keep-source-grades")
        query = right.text_input("Search parameters, sources or notes", key="keep-source-search",
                                 placeholder="e.g. label, turnover, dye, small")
        shown_params = params_df[params_df["Grade"].isin(picked_grades)]
        if query:
            mask = shown_params.apply(lambda col: col.astype(str).str.contains(query, case=False, na=False)).any(axis=1)
            shown_params = shown_params[mask]
        st.dataframe(
            shown_params, hide_index=True, width="stretch",
            column_config={
                "Parameter": st.column_config.TextColumn(width="medium"),
                "Grade": st.column_config.TextColumn(width="small"),
                "Source": st.column_config.TextColumn(width="medium"),
                "Note": st.column_config.TextColumn(width="large"),
            })
