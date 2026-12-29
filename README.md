# reformulation

An open model of what it costs industry to reformulate and relabel food when a law or regulation requires it.

It starts from the reformulation and labeling cost models RTI International built for FDA, then changes assumptions that do not hold up or have better evidence today. The largest changes: the cost of one recipe is built up from hours, pay and posted prices, companies share work across similar products, companies drop products that are not worth fixing, and higher yearly costs are counted. [Methodology](docs/methodology.md#where-the-model-departs-from-rti) lists every departure and what it does to the result.

It can model:

- a ban on any of 17 additives
- a limit on sodium, added sugars or saturated fat, per serving, per 100 grams or per 100 calories
- any other rule, if you supply the product counts

**Status:** early version, not peer reviewed. It is not endorsed by FDA, USDA or RTI. It estimates compliance cost only.

## Results so far

Cost to industry, 2025 dollars. Brackets show the 5th to 95th percentile. These are the costs a policy adds beyond changes companies have already pledged.

| Policy | One-time | Each year after | FDA method, one-time |
|---|---|---|---|
| H.R. 5027, proposed ban on nine dyes and titanium dioxide | $2.0B ($1.0B to $3.9B) | $0.9B ($0.5B to $1.5B) | $10.9B ($6.7B to $16.2B) |
| FDA's draft sodium targets, if every packaged product over the upper limit complied | $2.1B ($1.0B to $4.3B) | $0.3B ($0.1B to $0.7B) | $12.3B ($7.3B to $18.8B) |
| 2024 school meals rule, added sugars limits on yogurt and flavored milk | $32M ($17M to $59M) | $9M ($3M to $19M) | $235M ($137M to $376M) |

Counting pledged changes too, the dye ban costs $2.3B once and $1.1B a year, and the school meals rule $40M once and $13M a year.

**Most of the staff hours behind these costs are judgments.** They are laid out [step by step](docs/methodology.md#the-core-cost) so they can be challenged, and the app lets you replace them. Doubling every hour raises the dye ban's one-time cost by 36%.

**The yearly costs rest on thin evidence.** For dyes, two estimates agree, but both use one color supplier's price ratio. They still matter: over 10 years they add up to more than the dye ban's one-time cost. The model expects them to fall about 20% over ten years.

**New equipment is not counted,** because no public figure was found. You can add your own in the app.

How hard the change is matters as much as anything in those ranges. If swapping a dye is easy, the dye ban's one-time cost is about $0.6B. If it is as hard as replacing a major ingredient, about $3.6B. The base case is in between.

For scale, products with these dyes had about $57.8 billion in US retail sales in 2025, according to an [industry-funded RTI report](https://candyusa.com/wordpress/wp-content/uploads/2026/07/Natural-Colorant-Roadmap_Digital.pdf).

The school meals estimate rests on judgments about how many processors and products are affected. Treat it as an order of magnitude. It is lower under the expanded method because many products sell too little to schools to justify the change. [Methodology](docs/methodology.md#rules-that-cover-only-part-of-a-market) explains the break-even test.

## Run it

```bash
pip install -e ".[app]"
streamlit run app/streamlit_app.py
```

Command line:

```bash
reformcost hr5027_food_dyes --sensitivity
reformcost school_added_sugars_2024 --baseline gross
reformcost sodium_targets_2024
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

A nutrient limit of your own:

```python
from reformcost import Policy, estimate

policy = Policy(name="Sodium limit on bread and meals", compliance_months=36, ingredient_role="by_cut",
                limits=({"nutrient": "sodium_mg", "per": "serving", "max": 460,
                         "foods": ["Bakery", "Main Dishes and Meals"]},))
print(estimate(policy).summary())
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

## License

Code is under the [MIT License](LICENSE). Data terms are in [Sources and licensing](docs/sources.md).
