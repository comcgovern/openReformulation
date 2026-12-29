# reformulation

An open model of what it costs industry to reformulate and relabel food when a law or regulation requires it.

It starts from the reformulation and labeling cost models RTI International built for FDA, then changes assumptions that do not hold up or have better evidence today. The largest changes: unit costs are centered on half of RTI's, companies share work across similar products, companies drop products that are not worth fixing, and higher yearly costs are counted. [Methodology](docs/methodology.md#where-the-model-departs-from-rti) lists every departure and what it does to the result.

It can model:

- a ban on any of 17 additives
- a limit on sodium, added sugars or saturated fat, per serving, per 100 grams or per 100 calories
- any other rule, if you supply the product counts

**Status:** early version, not peer reviewed. It is not endorsed by FDA, USDA or RTI. It estimates compliance cost only.

## Results so far

Cost to industry, 2025 dollars. Brackets show the 5th to 95th percentile. These are the costs a policy adds beyond changes companies have already pledged.

| Policy | One-time | Each year after | FDA method, one-time |
|---|---|---|---|
| H.R. 5027, proposed ban on nine dyes and titanium dioxide | $2.1B ($1.0B to $4.3B) | $0.9B ($0.5B to $1.5B) | $10.9B ($6.7B to $16.2B) |
| FDA's draft sodium targets, if every packaged product over the upper limit complied | $2.5B ($1.2B to $5.4B) | $0.6B ($0.2B to $1.2B) | $12.3B ($7.3B to $18.8B) |
| 2024 school meals rule, added sugars limits on yogurt and flavored milk | $44M ($23M to $83M) | $8M ($2M to $17M) | $235M ($137M to $376M) |

Counting pledged changes too, the dye ban costs $2.5B once and $1.1B a year, and the school meals rule $53M once and $12M a year.

**The yearly costs rest on thin evidence.** For dyes they come mainly from one color supplier's statements to investors. They still matter: over 10 years they add up to more than the dye ban's one-time cost.

How hard the change is matters as much as anything in those ranges. If swapping a dye is easy, the dye ban's one-time cost is about $0.5B. If it is as hard as replacing a major ingredient, about $5.1B. The base case is in between.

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
```

Python:

```python
from reformcost import estimate, load_policy

policy = load_policy("hr5027_food_dyes").with_(compliance_months=36)
print(estimate(policy, baseline="incremental", method="expanded").summary())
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

One test is marked as an expected failure. It records a known gap: the model is about a third below FDA's cost figure for small infant formula firms.

## License

Code is under the [MIT License](LICENSE). Data terms are in [Sources and licensing](docs/sources.md).
