# reformulation

An open model of what it costs industry to reformulate and relabel food when a law or regulation requires it.

It starts from the reformulation and labeling cost models RTI International built for FDA, then changes assumptions that do not hold up or have better evidence today. The largest changes: companies share work across similar products, and they drop products that are not worth fixing. [Methodology](docs/methodology.md#where-the-model-departs-from-rti) lists every departure and what it does to the result.

**Status:** early version, not peer reviewed. It is not endorsed by FDA, USDA or RTI. It estimates compliance cost only.

## Results so far

One-time cost to industry, 2025 dollars. Brackets show the 5th to 95th percentile.

| Policy | Added by the policy | Including voluntary changes |
|---|---|---|
| H.R. 5027, proposed ban on nine dyes and titanium dioxide, expanded method | $3.7B ($2.3B to $5.9B) | $4.4B ($2.7B to $7.0B) |
| Same bill, FDA method | $10.9B ($6.7B to $16.2B) | $12.9B ($7.9B to $19.2B) |
| 2024 school meals rule, added sugars limits on yogurt and flavored milk, expanded method | $69M ($42M to $113M) | $87M ($53M to $139M) |
| Same rule, FDA method | $234M ($136M to $378M) | $260M ($153M to $414M) |

One choice matters more than anything in those ranges: whether swapping a dye is treated as an easy or a hard change. If easy, the dye ban costs about $1.0B under the expanded method. If it is as hard as replacing a major ingredient, about $7.8B. The base case is in between.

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
```

Python:

```python
from reformcost import estimate, load_policy

policy = load_policy("hr5027_food_dyes").with_(compliance_months=36)
print(estimate(policy, baseline="incremental", method="expanded").summary())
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
