# Open Reformulation

An open model of what it costs industry to reformulate and relabel food when a law or regulation requires it.

It starts from the reformulation and labeling cost models RTI International built for FDA, then changes assumptions that do not hold up or have better evidence today. The largest changes: the cost of one recipe is built up from hours, pay and posted prices, companies share work across similar products, companies can drop products that are not worth fixing or respond in other ways, and higher yearly costs are counted. [Methodology](docs/methodology.md#where-the-model-departs-from-rti) lists every departure and what it does to the result.

It can model:

- a ban on any of 17 additives
- a limit on sodium, added sugars, total sugars or saturated fat, per serving, per 100 grams or per 100 calories
- a state law, given the share of US sales it covers
- a law that lets companies add a warning instead of changing the recipe
- a label on the front of the package, for every product, for ultra-processed foods or for foods high in fat, sugars or sodium
- a new major allergen, including products that only share equipment with it
- several laws at once, without counting the same product twice
- a rule on food sold to schools, in one state or the whole country
- any other rule, if you supply the product counts

**Status:** early version, not peer reviewed. It is not endorsed by FDA, USDA or RTI. It estimates the cost to industry. A [cost to society](docs/methodology.md#cost-to-society) is shown apart, as a rough first version. Benefits are not estimated.

## Results so far

Cost to industry, 2025 dollars. Brackets show the 5th to 95th percentile. These are the costs a policy adds beyond changes companies have already pledged. When a company drops a product, only the profit that no competitor picks up is counted. The rest is [shown separately](docs/methodology.md#profit-that-competitors-win).

| Policy | One-time, base count | One-time, store count | Each year after | FDA method, one-time |
|---|---|---|---|---|
| H.R. 5027, proposed ban on nine dyes and titanium dioxide | $1.2B ($0.6B to $2.3B) | already used | $1.0B ($0.6B to $1.5B) | $11.4B ($7.0B to $16.9B) |
| H.R. 10913, proposed ban on the preservatives BHA, BHT and TBHQ | $0.5B ($0.2B to $1.0B) | own count | $0.1B ($0B to $0.2B) | $3.0B ($1.7B to $4.8B) |
| *Theoretical:* a ban on [added nitrite](docs/methodology.md#testing-the-model-on-nitrites) in cured meat, in stores and restaurants. Celery powder still allowed | $0.6B ($0.3B to $1.1B) | own count | $0.7B ($0.4B to $1.2B) | $3.5B ($2.1B to $5.3B) |
| *Theoretical:* the same, with celery powder and every other source banned too | $1.5B ($0.8B to $2.9B) | own count | $1.9B ($0.9B to $3.2B) | $14.7B ($8.9B to $22.5B) |
| FDA's draft sodium targets, if every packaged product over the upper limit complied | $1.5B ($0.7B to $2.9B) | $2.1B ($1.1B to $3.9B) | $0.2B ($0B to $0.4B) | $14.0B ($8.3B to $21.8B) |
| The same, if each food also met FDA's lower target for its average | $2.9B ($1.5B to $5.6B) | $4.0B ($2.1B to $7.7B) | $0.3B ($0.1B to $0.8B) | $30.5B ($18.0B to $47.5B) |
| 2024 school meals rule, added sugars limits on yogurt and flavored milk | $12M ($6M to $24M) | own count | $9M ($3M to $19M) | $234M ($137M to $374M) |
| USDA's December 2026 [school meals proposal](docs/methodology.md#testing-the-model-on-school-meals): sugar, whole grain, fried food and snack limits | $233M ($117M to $447M) | own count | $101M ($32M to $195M) | $3.9B ($2.4B to $5.7B) |
| California's limits on [ultra-processed school foods](docs/methodology.md#testing-the-model-on-ultra-processed-school-foods), broadest reading | $49M ($22M to $98M) | own count | $37M ($10M to $72M) | $2.2B ($1.3B to $3.3B) |
| West Virginia's dye ban, if it takes effect | $20M ($9M to $42M) | already used | $2M ($0M to $7M) | $10.1B ($6.2B to $15.0B) |
| *Theoretical:* a front-of-package label on [ultra-processed foods](docs/methodology.md#front-of-package-labels) | $2.5B ($1.5B to $4.5B) | $4.1B ($2.6B to $6.5B) | $0.9B ($0B to $3.5B) | $1.5B ($1.0B to $2.2B) |
| H.R. 9048, proposed: [gluten grains as a major allergen](docs/methodology.md#testing-the-model-on-allergens) | $155M ($102M to $225M) | $299M ($196M to $438M) | $9M ($4M to $17M) | $177M ($113M to $260M) |
| The same, if labels on wheat products had to change too | $418M ($266M to $625M) | $787M ($497M to $1,190M) | $9M ($4M to $17M) | $492M ($306M to $740M) |
| Sesame as a major allergen, in force since 2023, looking back | $55M ($36M to $80M) | $101M ($66M to $147M) | $13M ($7M to $25M) | $48M ($31M to $69M) |
| FDA's proposed front-of-package Nutrition Info box, labels only | $1.6B ($0.9B to $2.4B) | $2.7B ($1.6B to $4.2B) | none | $1.0B ($0.6B to $1.6B) |

The base count is FDA's, plus about 40,000 foods with meat that FDA leaves out. FDA's own box and the allergen laws cover only the foods FDA regulates.

Counting pledged changes too, the dye ban costs $1.6B once and $1.4B a year, and the 2024 school meals rule $17M once and $13M a year.

**Small companies pay more for their size, but the gap depends on the law.** The figures below are the yearly cost as a share of sales, for a company whose products are all affected. They spread one-time costs over 10 years, include profit lost to competitors, and come before any price increase.

| Company's yearly sales | Dye ban | Preservative ban | Sodium targets | *Theoretical* ultra-processed label | FDA's Nutrition Info box |
|---|---|---|---|---|---|
| Under $1M | 3.7% | 1.2% | 1.1% | 0.7% | 0.2% |
| $1M to $10M | 3.8% | 1.2% | 1.1% | 0.5% | 0.2% |
| $10M to $500M | 3.5% | 0.9% | 0.8% | 0.4% | 0.1% |
| Over $500M | 3.4% | 0.7% | 0.5% | 0.2% | under 0.1% |

The dye ban costs a similar share at every size because most of it is the price of natural colors, which the model takes to be the same for everyone. The one-time cost alone weighs about twice as much on small companies as on the largest. For companies under $1 million, one-time label costs could be about double what the model shows, because they have more products for their sales than it assumes. [Details](docs/methodology.md#how-much-small-companies-sell)

**Few small companies would pay more than 3% of sales a year, a mark used in federal reviews.** Of about 14,600 food companies with under $10 million in sales:

| | Dye ban | Sodium targets | *Theoretical* ultra-processed label | FDA's Nutrition Info box |
|---|---|---|---|---|
| Share of small companies over 3% | 2.1% (0.4% to 3.7%) | 1.8% (0.1% to 4.1%) | 14% (8% to 20%) | 8% (0% to 14%) |
| Share of *affected* small companies over 3% | 34% (7% to 53%) | 9% (0% to 20%) | 14% (8% to 20%) | 8% (0% to 14%) |

The preservative ban would put almost none over 3%. Only about 1.3% of small companies use those preservatives.

Few small companies use synthetic dyes, but a ban would hit those that do hard. The label costs fall on companies under $1 million, and an exemption for products that sell little would remove nearly all of them. These counts rest on about 900 companies whose size was estimated from public loan records. [Details](docs/methodology.md#how-many-small-companies-would-pay-more-than-3-of-sales)

**Most of the staff hours behind these costs are judgments.** They are laid out [step by step](docs/methodology.md#the-core-cost) so they can be challenged, and the app lets you replace them. Doubling every hour raises the dye ban's one-time cost by 23%.

**The yearly costs rest on thin evidence.** For dyes, two competing color suppliers put natural colors at about 10 times the cost of synthetic ones. Over 10 years, yearly costs add up to more than the dye ban's one-time cost. The model expects them to fall about 20% over that time. For sugar, the cost comes from cereal makers in Chile, checked against US census data. For salt and saturated fat, it comes from ingredient prices. No price was found for a commercial firm fat low in saturated fat.

**The number of products on the market is uncertain,** so the table shows two counts. The base count is about 362,000 packaged foods: FDA's 322,000, plus 40,000 with meat. Store data from 2025 point to about 660,000. The second may be too high here: for synthetic dyes, stores sold fewer affected products than even the base count implies. The dye bans are already matched to store sales, and the school rule has its own count. [Details](docs/methodology.md#how-many-products-there-are)

**Estimates for a ban built in the app are rougher.** The dye and preservative bans have settings checked against outside counts. Any other ban uses general settings, which were tested against store data for eight other ingredients. Counts came out about a fifth too high and are now scaled down. Sales per product had been about twice too high, and that is fixed. With general settings the dye ban would still cost $1.7B, not $1.2B, so read such an estimate as good to within a factor of about two. The app says when a ban has not been checked. [Details](docs/methodology.md#settings-for-any-ban)

**California's school law reaches most school foods, but costs little,** because most makers would stop selling those products there and not change them. About 80% of products sold to schools meet the law's definition. The state has until June 2028 to decide which ones must go, and the cost falls in step if it names fewer.

**Do not add the school rules together.** They cover many of the same foods.

**About 40,000 products had these dyes in 2025.** No public source prints the number. It is worked out from store data and USDA's file, and could be 36,000 to 44,000. [How](docs/methodology.md#how-many-products-have-dyes)

**New equipment is not counted,** because no public figure was found. You can add your own in the app.

How hard the change is matters as much as anything in those ranges. If swapping a dye is easy, the dye ban's one-time cost is about $0.5B. If it is as hard as replacing a major ingredient, about $1.8B. The base case is in between.

For scale, products with these dyes had about $57.8 billion in US retail sales in 2025, according to an [industry-funded RTI report](https://candyusa.com/wordpress/wp-content/uploads/2026/07/Natural-Colorant-Roadmap_Digital.pdf).

**No bill would ban nitrites in cured meat.** That case tests how the model handles food safety. The cost depends on whether celery powder, which supplies the same nitrite, would still be allowed. If not, some products might have no safe recipe. The model takes that as 1 in 10 for most cured meat, which is a judgment. It leaves out lost demand, which USDA studies from the 1970s suggest could cost more than changing the recipes. Restaurants and store delis now count for about a third of the one-time cost. No public count of the products made for them was found, so that part is the least certain.

**Foods with meat are now counted.** FDA's count leaves them out, because USDA regulates them. The model adds about 40,000, and the true number could be 28,000 to 68,000. Without them the sodium estimate would be 20% lower and the ultra-processed label 14% lower. For the preservative ban, whether the bill would reach meat is a legal question. If not, it would cost $0.4B once. [Details](docs/methodology.md#fdas-count-leaves-out-meat)

**West Virginia's cost is small because most companies would stop selling there,** not because the change is cheap. The model expects them to take products worth about 84% of affected sales out of the state and make separate versions of the rest. They would lose about $40M in profit to competitors there, which is not in the total. The FDA method assumes every product is changed nationwide. The law is [on hold in court](https://nationalaglawcenter.org/preliminary-injunction-halts-enforcement-of-west-virginias-food-dye-ban/).

**Allergen laws are mostly about labels and equipment, not recipes.** The sesame law reached far more products than contain sesame. The model expects about 5,600 needed a new label, and about 27,000 more shared equipment with something that has sesame. Some bakers found it cheaper to add sesame on purpose: in USDA's file, 2.3% of the at-risk bakery products had it added, and 0.1% of other foods. The model was set to match that, so the match does not prove its costs right. For H.R. 9048, the wording matters most. If "wheat" on labels had to become "gluten-containing grain", three times as many labels would change. Recalls, lost production and restaurants are not counted. [Details](docs/methodology.md#testing-the-model-on-allergens)

**No one has proposed the ultra-processed label.** It applies the December 2026 federal draft definition, which the agencies say is for research and should not be used in state laws. Read as drafted, the definition covers about four in five packaged foods, since sugar and spices count. Most companies would carry the label instead of changing the recipe. The result depends mostly on how much less a labeled product sells, which no study has measured. If the label moves no sales, the one-time cost is $2.1B and nothing after. If it costs 26% of sales, as Chile's warnings did for cereal, it is $3.8B and $2.2B a year.

**When companies change their labels matters a lot for label rules.** Labels done in a hurry cost about six times as much as those folded into a planned redesign. The model has 0% to 60% done in a hurry, most likely 30%. The top of the range comes from how fast FDA's 2016 Nutrition Facts label spread. The 30% fits a check of package photos, where 61% of label changes came with no visible change to the front. No data show what late labels cost. The model also assumes some labels have no redesign due before the deadline, about 16% of national brands at three years. That comes from FDA's own description of a two- to five-year cycle. FDA's model uses 0%. [Evidence](docs/methodology.md#when-companies-change-their-labels)

**What a short deadline costs is uncertain.** RTI's experts say recipe work due in a year costs two to three times as much. Newer evidence, from oil projects and one food company, suggests it may cost no more at all. The model covers both, so its range includes this doubt. A dye ban due in one year instead of two would cost $1.5B, and anywhere from $1.2B to $1.8B on this point alone. Work that companies put off by choice is not in the base estimate. If 60% of it were rushed, the dye ban would cost $1.4B and the sodium targets $1.8B. [Evidence](docs/methodology.md#what-a-short-deadline-costs)

**Tested against Canada's front-of-package symbol, the model looks right on recipes and less sure on labels.** Canada's government assumed 20% of affected products would be reformulated. The model says about 1%, and surveys up to 2025 found little change. The model puts the cost at $0.2B, against the government's $1.9B in US dollars. If every company left its labels to the last year, as the government expected, the model says $0.4B. No one has published what companies actually paid. [Details](docs/methodology.md#testing-the-model-on-canada)

**Small changes in a limit can matter a lot.** If FDA's sodium limits were 20% lower, the one-time cost would be about three times as high, at $4.5B. Nearly half of that is profit the industry loses on dropped products, including the 16% or so that [could not comply](docs/methodology.md#products-that-cannot-meet-a-limit) at any price. Another $4.9B in profit would move to competitors and is not in the total. How many products could comply is uncertain.

The 2024 school meals estimate rests on judgments about how many processors and products are affected. Treat it as an order of magnitude. It is lower under the expanded method because many products sell too little to schools to justify the change. [Methodology](docs/methodology.md#rules-that-cover-only-part-of-a-market) explains the break-even test.

## Run it

```bash
pip install -e ".[app]"
streamlit run app/streamlit_app.py
```

Pick a law and the app shows its one-time cost, its yearly cost and how many products it touches. Tabs break that down by food and by company size, test other versions of the law, combine laws, and give a rough cost to society. Less common settings are under "More settings".

Every chart can be saved as an image (PNG), an image you can edit (SVG) or a table of its numbers (CSV). Saved files name the law and any settings you changed.

To publish the app on **GitHub Pages** (running fully in the browser via [Stlite](https://stlite.net/) / Pyodide with no server), enable **Settings → Pages → Source: GitHub Actions**; `.github/workflows/pages.yml` builds and deploys it automatically on pushes to `main`. To test the static bundle locally:

```bash
python scripts/build_pages.py _site
python -m http.server --directory _site 8000
```

Command line:

```bash
reformcost hr5027_food_dyes --sensitivity
reformcost school_added_sugars_2024 --baseline gross
reformcost hr10913_preservatives
reformcost nitrite_ban_added
reformcost nitrite_ban_any_source
reformcost sodium_targets_2024
reformcost wv_hb2354
reformcost upf_label --sensitivity
reformcost fda_nutrition_box_2025
reformcost canada_front_label
reformcost ca_ab1264_schools
reformcost hr5027_food_dyes --with sodium_targets_2024    # laws together, with one or more named
reformcost hr5027_food_dyes --social    # rough cost to society, and break-even benefits
reformcost hr5027_food_dyes --companies    # small companies over 1%, 3% and 5% of sales
reformcost hr5027_food_dyes --steps    # hours and costs behind one recipe change
```

Python:

```python
from reformcost import estimate, load_policy

policy = load_policy("hr5027_food_dyes").with_(compliance_months=36)
print(estimate(policy, baseline="incremental", method="expanded").summary())
```

Your own hours or prices, for a firm with $10M to $500M in sales:

```python
changes = {"minor_functional": {"recipe": {"hours": 400}, "plant": {"bought": 25_000}}}
print(estimate(policy, step_changes=changes).summary())
```

A ban of your own, with a mix of easy and hard changes:

```python
from reformcost import Policy, estimate

policy = Policy(name="Ban on propylparaben", compliance_months=24, ingredient_role="minor_functional", substances=("propylparaben",),
                role_mix={"minor_nonfunctional": 0.3, "minor_functional": 0.7})
print(estimate(policy).summary())
```

A nutrient limit of your own:

```python
from reformcost import Policy, estimate

policy = Policy(name="Sodium limit on bread and meals", compliance_months=36, ingredient_role="by_cut",
                limits=({"nutrient": "sodium_mg", "per": "serving", "max": 460,
                         "foods": ["Bakery", "Main Dishes and Meals"]},))
print(estimate(policy).summary())
```

A state law, or a law that allows a warning:

```python
policy = load_policy("hr5027_food_dyes").with_(market_share=0.09)                  # a state with 9% of US sales
policy = load_policy("hr5027_food_dyes").with_(label_sales_loss=(0.0, 0.1, 0.26))  # share of sales a warning costs
```

What a national law adds when some states already have the same rule:

```
reformcost hr5027_food_dyes --states "West Virginia, Texas"
```

A new major allergen. `relabel` is the share of products that need a new label, and `beside` the share made by a company that uses the allergen in the same kind of food:

```python
policy = Policy(name="Mustard as a major allergen", compliance_months=24, ingredient_role="minor_nonfunctional", covers_meat=False,
                allergen={"avoided_by": (0.001, 0.003, 0.01),
                          "products": {"Dressings/Sauce/Seasoning/Savory and Sweet Spreads": {"relabel": 0.10, "beside": 0.40}}})
```

The shares above are made up. `scripts/allergen_count.py` shows how to measure them.

A front-of-package label. `definition` can be `as_written`, `spices_exempt`, `additives`, `every_product` or `high_in_canada`:

```python
policy = load_policy("upf_label").with_(definition="additives", label_sales_loss=(0.0, 0.05, 0.1))
```

To model another policy, copy a file in `src/reformcost/policies/`, edit it, and pass its path to `reformcost`.

## Documentation

- [Methodology](docs/methodology.md): how the estimate is built, how it compares with published figures, and where it is weak
- [Sources and licensing](docs/sources.md): where every input comes from and why it can be shared
- [Roadmap](docs/roadmap.md): what is missing, weak or outdated, and what comes next

Every parameter is in [`parameters.yaml`](src/reformcost/data/parameters.yaml) with its source and an evidence grade.

## Test

```bash
pip install -e ".[dev,app]"
pytest
```

GitHub runs the same tests on every push and pull request, on Python 3.10 and 3.13.

One test is marked as an expected failure. It records a known gap: the FDA method is about a third below FDA's cost figure for small infant formula firms.

## Attribution

This project builds on and extends the regulatory cost modeling framework developed by **RTI International** under contract to the U.S. Food and Drug Administration:

- Muth et al., [*Reformulation Cost Model*](https://downloads.regulations.gov/FDA-2012-N-1210-0882/content.pdf), RTI International for FDA, August 2015.
- Muth et al., [*2014 FDA Labeling Cost Model*](https://downloads.regulations.gov/FDA-2016-N-2527-2681/content.pdf), RTI International for FDA, August 2015.
- White et al., [*Cost of Reformulating Foods and Cosmetics*](https://www.foodrisk.org/files/reformulating_cost_FR.pdf), RTI International for FDA, 2002.

No RTI tables, text, VBA code, or licensed Nielsen datasets are reproduced in this repository (see [Sources and licensing](docs/sources.md#what-was-left-out-and-why)); the model relies on public federal analyses, derived ratios, and its own bottom-up step costs. This project is independent and is not affiliated with or endorsed by FDA, USDA, or RTI International.

Open-licensed datasets used with attribution: [World Bank U.S. GDP deflator](https://data.worldbank.org/indicator/NY.GDP.DEFL.ZS?locations=US) (CC BY 4.0) and [Open Food Facts](https://world.openfoodfacts.org/) ([ODbL](https://opendatacommons.org/licenses/odbl/1-0/)). Product ingredient and nutrition extracts are built from [USDA FoodData Central](https://fdc.nal.usda.gov/) (CC0 1.0).

## License

Code is under the [MIT License](LICENSE). Data terms are in [Sources and licensing](docs/sources.md).
