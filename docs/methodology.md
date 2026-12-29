# Methodology

## The calculation

For each product category:

    one-time cost = formulas × cost per formula + products × cost per label
    yearly cost   = sales of the affected products × added cost as a share of sales

**Products affected.** For an ingredient ban, the model reads ingredient lists in USDA FoodData Central and finds the share of products in each category that declare a restricted ingredient. It uses products posted since 2023. That share is applied to FDA's count of 322,326 products across ten categories. For dyes, the result is then scaled by 0.72 to match products actually sold in 2025 (see the comparison below). Alcohol, supplements, infant food and unprocessed food are left out.

For a nutrient limit, the model reads the nutrition label instead. See [Nutrient limits](#nutrient-limits).

**Formulas.** FDA assumes 0.8 formulas per product, because one recipe can be sold in several sizes. Dyed products in FoodData Central give 0.82.

**Cost per formula.** Start from FDA's published average of $0.53 million per reformulation (2024 dollars), then multiply by:

| Factor | Values | Basis |
|---|---|---|
| Role of the ingredient | 0.15 easy minor, 0.60 functional minor, 2.25 major | RTI's cost tables, weighted by its count of formulas |
| Category | 0.76 to 1.24 | FDA's cost by category relative to the average |
| Firm size | 0.045 to 0.12 small, 1.02 medium, 2.4 to 2.6 large | RTI's cost tables. Depends on the role |
| Short deadline | At 12 months: 1.75 small, 2.25 medium, 3.0 large. At 24 months: 1.5 large only | RTI. Straight lines in between |

RTI's costs come from its [2015 report to FDA](https://downloads.regulations.gov/FDA-2012-N-1210-0882/content.pdf). FDA's $0.53 million is that report's average, updated for inflation.

The table applies to the FDA method. The expanded method keeps the category and deadline factors, but builds the cost itself [step by step](#the-core-cost).

**Cost per label.** A label change costs far less if it can wait for a planned redesign. FDA publishes the share that cannot wait at 12 and 36 months. The model uses a square-root curve that passes through those points.

**Uncertainty.** The model runs 10,000 simulations. Errors in unit cost are shared across all products in a simulation, because if FDA's average is too high, it is too high everywhere. Drawing errors separately for each product would make the range far too narrow.

## Two methods

**FDA method.** Every affected product is reformulated, and every formula costs the full amount. This follows RTI's assumptions.

**Expanded method.** Makes the six changes below, and adds [yearly costs](#yearly-costs).

## Where the model departs from RTI

RTI's costs come from a panel of seven industry experts, mostly set at a two-day meeting in May 2014. They are structured expert opinion, not records of actual projects. The report does not describe a check against real project costs. That is a reason to use it as a starting point and test each piece.

The last column shows what the dye ban's one-time cost ($2.0B) would be without each change.

| RTI's assumption | Problem | Expanded method | Without it |
|---|---|---|---|
| The average reformulation costs $0.53 million (2024 dollars). | Figures from outside RTI's panel are mostly lower, and some of RTI's hours are hard to defend. See [below](#the-core-cost). | *Costs built up step by step.* Adds up hours, pay and bought-in costs for seven steps. | $4.0B |
| Every formula costs the full amount. The report notes that savings from reformulating several products at once are "not estimated in the model." | Dyed products come in families averaging 4.75 formulas per company and category. | *Shared work.* Each step has its own share that repeats for a further formula, from 10% for deciding how to respond to 100% for records. Overall, a further formula costs about 60% of the first. The shares are judgments. | $2.6B |
| Every firm from $1M to $500M in sales pays the same. | Cost jumps 9 to 23 times as a firm crosses $1M. A $2M company would spend more than half its yearly sales on one major reformulation. | *Firm sizes.* Firms from $1M to $10M get their own cost, about half of a larger medium firm's. | $2.0B |
| Every affected product is reformulated, unless the user says otherwise. | A company will not spend more on a product than it is worth. | *Product exit.* Compares each product's cost with its expected profit. If the cost is higher, the product is dropped and the lost profit counted. | $2.8B |
| All products on sale today will still be on sale at the deadline. | About 9% of household products leave the market each year. | *Turnover.* Products due to be retired cost nothing. They are taken to be the lowest sellers, so this mainly lowers the count of dropped products. | $2.0B |
| Companies face no lasting costs. | New ingredients can cost more every year. | *Yearly costs in the choice to keep a product.* A yearly cost the company cannot recover makes a product worth less. | $2.0B |

The firm-size and turnover changes barely move the total, because they mostly affect products that would be dropped anyway.

### The core cost

Everything rests on the cost of changing one recipe. The expanded method builds it from seven steps. This is a functional ingredient change at a firm with $10 million to $500 million in sales, in 2025 dollars, with no deadline rush:

| Step | Staff hours (low, likely, high) | Pay and overhead per hour | Bought-in costs (low, likely, high) | Basis |
|---|---|---|---|---|
| Decide how to respond | 10, 30, 100 | $137 | none | An Australian [cost study](https://www.foodstandards.gov.au/sites/default/files/food-standards-code/proposals/Documents/P293%20Health%20Claims%20FAR%20Attach%2011%20FINAL.pdf) allowed 5 management days and half a day of legal advice |
| Manage the project | 40, 120, 400 | $91 | none | Judgment |
| Develop the recipe | 80, 250, 1,000 | $76 | none | Development prices at [Oregon State](https://foodsci.oregonstate.edu/foodsci/food-industry-services), turned into hours |
| Shelf-life, safety and lab tests | 20, 80, 500 | $70 | $2,500, $8,000, $40,000 | A [vendor's price guide](https://labs.addjoi.com/guide/beverage-formulation-cost/). Hours are judgment |
| Taste tests | 5, 20, 60 | $88 | $0, $10,000, $45,000 | Oregon State prices. Hours are judgment |
| Plant trials | 24, 100, 1,200 | $61 | $5,000, $15,000, $50,000 | Oregon State prices and the vendor's guide. Hours are judgment |
| Update records | 2, 16, 160 | $67 | none | [FDA](https://www.govinfo.gov/content/pkg/FR-2019-04-19/html/2019-07929.htm) estimated 1 hour per product to keep records for new nutrition labels |

The likely values add up to about $98,000, including the extra rounds described below. The model's median is higher, $137,000, because each step can overshoot by more than it can fall short. Easy and major changes have their own hours and prices. The app lets you change any of them, and `reformcost <policy> --steps` prints them.

**Most of the hours are judgments.** They are informed by prices and descriptions of real projects, but no public source gives hours for each step. That is the main weakness of this approach. Its advantage is that anyone who has run a project can see a number and say it is wrong.

- *Pay* is the [Bureau of Labor Statistics](https://www.bls.gov/oes/) average for each job in food manufacturing in May 2025, doubled for benefits and overhead. Doubling is FDA's convention.
- *Recipe hours* come from prices. Oregon State charges $7,500 to $30,000 for a standard development project. The [University of Minnesota](https://fscn.cfans.umn.edu/research/pilot-plant) charges up to $111 an hour for pilot plant staff. Together those imply roughly 70 to 340 hours.
- *Extra rounds.* Recipe work, tests and trials get 0 to 100% more work, most likely 25%, for projects that fail or start again. In a [2026 UK survey](https://www.fdf.org.uk/fdf/resources/publications/reports/operational-realities-of-healthier-product-innovation/), 69% of companies had a reformulated product fail to launch or be pulled. The survey does not say what share of projects failed, so 25% is a judgment. Leaving it out lowers the three estimates by 18% to 22%.
- *Firm size.* Costs scale by 0.3 for firms under $1 million, 0.5 up to $10 million, and 2 above $500 million. The smallest firms run no paid taste tests. Australia's figures put a large firm at 1.5 times a medium one. RTI puts it at 2.4 times.
- *Records.* RTI gives a medium firm 960 hours for this step. The likely value here is 16, and the high end is 160. Even ten times the hours would raise the dye estimate by only 9%.
- *Uncertainty.* Errors in the steps are partly linked. If one was guessed too low, the others probably were too. Treating them as unrelated would make the range too narrow.

#### How it compares with other figures

All in 2025 US dollars, without a deadline rush.

| Source | Published | This model, median (5th to 95th percentile) | RTI's model |
|---|---|---|---|
| Australia and New Zealand, 2026, small firm | $20,000 | $29,000 ($11,000 to $76,000) | $29,000 |
| Same, medium firm | $157,000 | $137,000 ($65,000 to $282,000) | $337,000 |
| Same, large firm | $239,000 | $314,000 ($133,000 to $723,000) | $798,000 |
| Canada, 2022, one product line | $100,000 | $125,000 ($59,000 to $260,000) | $324,000 |
| US trans fat, one large company's average | $200,000 | $190,000 ($79,000 to $439,000) | $498,000 |
| Australia and New Zealand infant formula, 2026 | $135,000 | $125,000 ($59,000 to $260,000) | $324,000 |
| UK retail trade group, 2009 | $59,000 | $125,000 ($59,000 to $260,000) | $324,000 |

**This is a check, not proof.** No hour or price was adjusted to match these figures. But they were known when the hours were chosen, and the Australian ones helped set the scaling by firm size. The list also has no figure for a major change, so the model's $323,000 for a medium firm and $727,000 for a large one have no outside check. RTI's figures for a major change are about four times as high.

The model may be too low for the biggest projects. In the UK survey, some large firms reported £1 million to £5 million a project, which is near or above the top of the range here.

Two other checks agree:

- In the UK survey, indirect costs, mainly staff time, "make up around half the total cost." Here staff time is 58% for a functional change.
- The food scientists and technicians in food manufacturing could do the work. If 9% of formulas were new each year, about 600 of their hours would be available for each one. The model uses about 500 for a functional change.

Where the figures come from:

- *Australia and New Zealand.* The food regulator [published](https://oia.pmc.gov.au/sites/default/files/posts/2026/10/Publish%20Version%20-%20P1067%20SD3%20Consultation%20Regulation%20Impact%20Statement.pdf) costs of A$30,500, A$243,000 and A$370,900 for "substitution of a minor functional ingredient for a food of medium complexity" (Appendix B). The label for this change is RTI's own category name, and the regulator commissioned a report from FoodSouth in 2025, which was not found. So this looks like RTI's framework with new local numbers, not a fully separate method.
- *Canada.* From an [industry consultation](https://gazette.gc.ca/rp-pr/p2/2022/2022-07-20/html/sor-dors168-eng.html). Its companies are smaller, and a product line can cover several products.
- *Trans fat.* FDA [cites](https://www.fda.gov/media/170845/download) a producer that spent "$25 million for 187 product lines, or $134,000 per product" in under a year. The source is a report on a 2006 conference, so this treats the figure as 2007 dollars. The mix of easy and functional changes is assumed.
- *Infant formula.* The regulator used [A$200,000 per product](https://www.foodstandards.gov.au/sites/default/files/2026-05/P1066_Supporting%20Document%205%20-%20Preliminary%20consideration%20of%20costs%20and%20benefits.pdf) and says "a number of submitters" supported it. One said its own cost would be higher.
- *UK.* The British Retail Consortium gave the food regulator [£25,000 per product line](https://researchonline.gcu.ac.uk/ws/files/3796757/UK_Salt_Paper_resubmission_2_with_tables_H._Mason_.pdf) for cutting salt. This is reported secondhand.

RTI's own [2002 model](https://www.foodrisk.org/files/reformulating_cost_FR.pdf) put a functional change at $85,719, or about $153,000 today.

Company figures may leave out staff time. Companies giving figures to a regulator also have a reason to report high costs, not low ones.

#### Why RTI's costs are high

RTI's cost is mostly staff time. One functional ingredient swap in a medium-complexity food takes a medium firm about 4,300 hours, or two people for a year. At a large firm it takes about 10,800 hours.

**The work around the recipe grew, not the recipe work.** RTI's 2002 and 2014 models can be compared step by step, in 2014 dollars, for a functional ingredient:

| Step | Share of the increase from 2002 to 2014 |
|---|---|
| Recordkeeping, not a separate step in 2002 | 32% |
| Product, package and consumer tests | 26% |
| Plant trials and scale-up | 25% |
| Project management | 13% |
| Packaging and planning | 6% |
| Developing the recipe | -2% |

The 2014 column is a medium firm. Some tests were optional extras in 2002, so part of the testing increase is a change in what is counted. RTI says its 2002 model "likely overstated the costs for the vast majority of products," yet the 2014 cost for a medium firm is more than twice as high.

**The large-firm hours are not a separate estimate.** For every activity they are 2.5 times the medium-firm hours, or 2 times for deciding how to respond. RTI set the smallest and largest cases first, then "the cost estimates between these extremes."

**No check against real projects is described.** The panel's agenda lists finding manufacturers for "validation of the model results." The report does not say this happened.

**The costs look too high for the industry as a whole.** These are rough tests, not proof:

- US food, beverage and tobacco makers spent [$7.9 billion on research and development in 2022](https://ncses.nsf.gov/pubs/nsf24335/assets/data-tables/tables/nsf24335-tab017.pdf). At RTI's functional cost, that pays for about 25,000 recipe changes, or 4% of the 589,000 formulas RTI counts. New products alone are probably more than that. The total leaves out companies with fewer than 10 workers, retailers and ingredient suppliers, and some of RTI's cost is not research.
- RTI's hours for the dye ban would take about 55 million hours of food scientists' time. That is two years of work for all [13,060 in the country](https://www.bls.gov/oes/) in May 2025, or four years for the 6,330 who work in food manufacturing. RTI's job category is somewhat broader.

**Where RTI may be right.** Large firms running a full project with consumer tests do report costs this high (see the UK survey below). RTI also leaves out equipment, failed projects and lasting ingredient costs. Its costs for the smallest firms are close to this model's.

**Labels were left alone.** Canada's figure is higher than the model's $7,600 (about $12,600 to $21,600 per product). A [2025 survey](https://www.foodstandards.gov.au/sites/default/files/2025-04/P1059%20-%20Supporting%20document%201_0.pdf) for Australia's food regulator is lower, at about $1,200 to $7,800 depending on the size of the change. The model sits between them, and labels are a small part of every estimate here.

**Newer evidence behind these changes:**

- *How uneven sales are, and how long products last:* [Argente, Lee and Moreira](https://economics.yale.edu/sites/default/files/paper_accessible.pdf), published in the Journal of Political Economy in 2024. It covers 2006 to 2015 and all household goods, not only food. The average product in its data sells about 20 times as much as the median one. Of products on sale in early 2006, 60% were gone by the end of 2015. The figures here come from the working paper.
- *Costs by firm size:* a [2026 survey for the UK Food and Drink Federation](https://www.fdf.org.uk/fdf/resources/publications/reports/operational-realities-of-healthier-product-innovation/) is the most recent source found with costs reported by companies. "None put direct reformulation costs below £50,000 per project" among the large firms, some of which reported £1 million to £5 million. Four of the five small and mid-size firms that answered were under £50,000. This fits the split described above. It is a trade group survey of 16 companies, with only ten giving costs, so it is a check and not an input.

**RTI assumptions that were kept, with doubts:**

- *Deadline multipliers.* No better evidence was found. They apply to every cost, including ones a deadline should not affect.
- *Ingredient role set by weight.* RTI calls anything over 2% of a recipe a major ingredient. That was written for swapping ingredients, not for using less of one. The school meals case departs from it for milk.
- *No overlap with planned changes.* RTI's experts said reformulation "rarely can be coordinated" with planned work. Its 2002 model assumed some could be.
- *Low, medium and high complexity.* FDA's category averages already reflect this. RTI also rates foods with a federal standard of identity, such as yogurt, as simple because they have "limited ability for reformulation." Fewer options could just as easily make a change harder, so the model does not use the lower yogurt cost.
- *The cost range.* RTI's low and high figures reflect differences in workers' pay and an assumed 20% either way on hours. They do not measure how wrong the average might be, so the FDA method's ranges are probably too narrow.

**What RTI leaves out, and so does this model:** [equipment](#equipment), unless you add it, and shortages when a whole industry changes at once. Both push the true cost higher. RTI also leaves out failed projects and lasting ingredient costs. The expanded method adds both, though the allowance for failed projects is a judgment.

### Why products are dropped

Average sales per product come from BEA consumer spending, or from scanner data where it exists, as it does for dyes. The model spreads sales unevenly across products and assigns small firms' costs to the lowest sellers. Under the dye ban it drops about 48% of affected products, but those account for only about 3% of the affected products' value.

FDA has recognized this effect without costing it. Its trans fat analysis says "it is also possible that some small businesses will choose to stop producing their affected foods, rather than paying the costs of this rule" ([source](https://www.fda.gov/media/170845/download)).

An October 2026 working paper from the University of Chicago reaches a similar conclusion for a different policy. It finds that "at FDA's cost, a product with average sales would never be reformulated for sales reasons alone" ([Philipson, Fisher and Zhang](https://bpb-us-w2.wpmucdn.com/voices.uchicago.edu/dist/d/3128/files/2026/10/Economic-Costs-of-UPF-Labels-Oct-18th.pdf), section 5.2). Its margin and discount rate imply a product is worth about 0.63 times its yearly sales. This model uses 0.5.

### Rules that cover only part of a market

Exit matters most when a rule covers one channel, such as school meals. A company that finds the change too costly can stop selling to schools and keep selling everywhere else. So the model compares the cost with the product's sales *in the regulated market*, not its total sales.

This gives a break-even point: the yearly sales a product needs in that market before the change is worth making.

    break-even sales = compliance cost ÷ (lost profit as a multiple of yearly sales)

The multiple is centered on 0.5, which is a 6.7% operating margin over 10 years at a 7% discount rate. It ranges from 0.25 to 1.4. For the 2024 school meals rule:

| Product group | Average yearly school sales per product | Needed to break even | Share dropped |
|---|---|---|---|
| School yogurt | $2.4M | $0.9M | 66% |
| Flavored milk, processors outside the pledge | $0.8M | $0.3M | 68% |
| Flavored milk, processors in the pledge | $7.6M | $0.3M | 23% |

The average hides how uneven sales are. A few products sell far more than average and most sell less, so many fall short even where the average clears the bar.

This lowers the cost to industry, but the cost does not vanish. Schools lose choices, and suppliers with compliant products gain sales. Those effects belong in the social cost module.

To apply this to another partial market, give a policy file's product group an `annual_sales` entry. Groups without one have no exit.

## Yearly costs

A new recipe can cost more to make every year. The model counts this as a share of the affected products' manufacturer sales. It is reported separately and is never part of the one-time figure.

| Change | Low | Most likely | High | Basis |
|---|---|---|---|---|
| Replacing dyes | 1.5% | 3.5% | 7% | Two routes, below |
| Easy minor ingredient | 0 | 0.2% | 1% | Judgment |
| Functional minor ingredient | 0 | 1% | 4% | Judgment |
| Major ingredient | 0 | 2% | 5.5% | High end from Chile, below |
| Sodium, easy cut | 0 | 0.01% | 0.2% | Worked out from salt removed, below |
| Sodium, functional cut | 0 | 0.2% | 1.2% | Same |
| Sodium, major cut | 0 | 0.6% | 2.8% | Same |
| School yogurt | 0 | 3% | 12% | High end from USDA's price gap |
| School milk | 0 | 1% | 3% | Judgment |

**Dyes.** No public price series for natural colors was found. Two routes give similar answers.

*From a supplier.* Sensient, a large color company, told investors in [July 2025](https://s202.q4cdn.com/397383768/files/doc_events/2025/Jul/25/SXT-Q2-2025-Call-Transcript.pdf) that natural colors cost "10 to 1 or 8 to 10" times the synthetic color replaced, and called that "an average case." In [October 2026](https://www.fool.com/earnings/call-transcripts/2026/10/30/sensient-sxt-q3-2026-earnings-call-transcript/), after a year of real conversions, it said "10x is a good average." It sells about $110 million a year of synthetic colors for food and drink. Ten times that is about $1 billion more a year, or 2.6% of what makers earn on dyed products. That is one supplier. Its share of the market is not public, and at half the market the figure would be 5.3%.

*From FDA's records.* FDA must certify every batch of synthetic dye. It certified [15.0 million pounds](https://www.fda.gov/industry/color-certification-reports/report-certification-color-additives-4th-quarter-fiscal-year-2025-july-1-september-30) of these dyes in fiscal year 2025, and [13.5 million](https://www.fda.gov/industry/color-certification-reports/report-certification-color-additives-4th-quarter-fiscal-year-2026-july-1-september-30) in 2026. A [supplier](https://www.binmei-color.com/insight/why-replacing-synthetic-food-dyes-is-so-challenging-is-cost-in-use-the-real-barrier/) puts bulk prices at $5 to $40 a kilogram. At $20 and a ratio of 10, the 2025 total gives an added cost of $1.2 billion, or 3.3% of what makers earn on dyed products. At $40 it is 6.5%, and at $5 it is 0.8%.

The second route is not fully independent, because the ratio of 10 still comes from Sensient. Some certified dye also goes into drugs, cosmetics and restaurant food. And a company selling the replacement has a reason to talk up demand. So the range stays wide.

**Sodium.** The model works this out for each limit:

    added cost = salt removed × salt price × (substitute price ÷ salt price − 1) ÷ food price, plus an allowance

- *Salt removed* comes from product labels. For FDA's draft targets, the typical product must lose 0.7 grams of salt per kilogram of food for an easy cut, 3.7 for a functional one and 18 for a major one.
- *Salt* sells for about [$260 a metric ton](https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-salt.pdf), or 26 cents a kilogram.
- *Substitutes* cost "between 1.1 to 14.6 times that of regular salt," according to comments [FDA quotes](https://www.fda.gov/media/195699/download). The model uses 7 as the center.
- *Food price* is $7.90 a kilogram to the maker, from the median of seven average retail prices published by the Bureau of Labor Statistics ([bread](https://fred.stlouisfed.org/series/APU0000702111), for example). Cheap foods such as bread would see about three times the percentage increase.
- *The allowance* covers flavor boosters, shorter shelf life and lower yields. It is mostly judgment, and it is larger than the cost of the substitute itself. The high end for a functional cut is 1%, a figure FDA tested in its [trans fat analysis](https://www.fda.gov/media/170845/download) for lost value from changed products.

An earlier version used a flat 0.5%, up to 2%, by judgment. That was too high. The new figures cut the yearly cost of the sodium scenario from about $0.6 billion to $0.3 billion.

**Other changes.** The evidence conflicts:

- Economists who studied Chile's warning labels found that replacing sugar added about 5.4% of the average price to the cost of making cereal ([Barahona, Otero and Otero](https://mpra.ub.uni-muenchen.de/114597/), section 5).
- A [study of 5,774 Canadian products](https://www.cambridge.org/core/journals/public-health-nutrition/article/investigating-reformulation-in-the-canadian-food-supply-between-2017-and-2020-and-its-impact-on-food-prices/AC7F77359B3D66851625E62AB4922C04) found no significant overall link between nutrient changes and price.

**Costs change over time.** The model lets the yearly cost move in a straight line for ten years after a rule takes effect. The likely change is a 20% fall, within a range from a 40% fall to a 20% rise.

- FDA's trans fat analysis assumes replacement ingredients get cheaper "due to improving technologies." Its figures fall 18% by year ten.
- Sensient hopes to bring its ratio "down to 8x and 7x," which would cut the added cost by 22% to 33%. It says the ratio was "probably like 35x" fifteen years ago.
- Prices could also rise at first. RTI's [report for the candy industry](https://candyusa.com/wordpress/wp-content/uploads/2026/07/Natural-Colorant-Roadmap_Digital.pdf) expects some crops used for color to become much more expensive if demand jumps.

**Who bears it.** The yearly figure is the added cost before any price increase. Companies often pass such costs on. A [2026 study](https://www.nber.org/digest/202608/when-input-prices-rise-cheaper-varieties-see-higher-inflation) of US store data found that coffee makers passed on higher bean prices "cent-for-cent." When deciding whether to keep a product, the model assumes companies recover 50% to 100%, most likely 90%.

**Combining the two.** To put one-time and yearly costs on one scale, the model adds up 10 years from enactment at a 3% or 7% discount rate. One-time costs are spread over the compliance period, and yearly costs start when it ends.

The FDA method leaves yearly costs out.

### Equipment

New equipment is not in the base estimate, because no public dollar figure was found. RTI leaves it out too. It is clearly a real cost. In the [UK survey](https://www.fdf.org.uk/fdf/resources/publications/reports/operational-realities-of-healthier-product-innovation/), 63% of companies said healthier products need changes to manufacturing "at least 'sometimes'." RTI's candy report says some plants need new storage, pumps or mixing equipment for natural colors.

You can add your own figure in the app, as an average per recipe. For scale, $25,000 per recipe would raise the dye ban's one-time cost from $2.0B to $2.3B and the sodium scenario's from $2.1B to $2.6B.

## Nutrient limits

A policy can limit sodium, added sugars or saturated fat, per serving, per 100 grams or per 100 calories, with different limits by food. The model reads the labels of 152,605 products posted to USDA FoodData Central since 2023. It finds the share over the limit in each category and applies that to FDA's product count.

**The size of the cut sets the cost.** A product just over a limit is easier to fix than one far above it.

| Amount that must come out | Treated as |
|---|---|
| Up to 10% | Easy minor change |
| 10% to 40% for sodium, 10% to 30% for sugar and fat | Functional minor change |
| More than that | Major change |

These cut-offs are judgments. According to PubMed, a [review of 50 studies](https://doi.org/10.1080/10408398.2015.1118009) found that salt "could be reduced by approximately 40% in breads" and about 70% in processed meats without significantly hurting acceptance, and that "results varied for other products." Nothing similar was found for sugar and fat, which also add bulk.

**Missing data.** Four in ten labels in the file have no added sugars entry. The model fills these in: zero if no sweetener is listed, otherwise total sugars times the usual added share for that kind of food. On 91,721 products that do report added sugars, this method gave the right answer 96% of the time at a limit of 10 grams per serving. Products that leave the entry blank may differ, so the true accuracy could be lower. Missing saturated fat and sodium are read as zero.

**The sodium scenario.** It asks what it would cost if every packaged product above FDA's [2024 draft upper limit](https://www.fda.gov/media/180794/download) for its food came down to it. FDA's targets are voluntary, so this is not a forecast. It also leaves out FDA's lower target for the average of each food, and restaurants. FDA and USDA group foods differently, so limits were matched by hand to 63 USDA categories. Naturally salty types, such as parmesan or pretzels, are more likely to be counted by mistake.

[Collins et al.](https://www.milbank.org/wp-content/uploads/mq/Volume-97/Issue-03/COLLINS_et_al-2019-The_Milbank_Quarterly.pdf) used RTI's model for FDA's 2016 draft targets and got $7.4 billion ($3.3 billion to $13.6 billion). This model's FDA method gives $12.3 billion, inside that range but toward the top. The targets, product counts and dollar years differ, so this only checks the order of magnitude.

## Two baselines

**Added by the policy** leaves out changes companies have already pledged to make. For dyes, that means companies on [FDA's tracker](https://www.fda.gov/food/color-additives-information-consumers/tracking-food-industry-pledges-remove-petroleum-based-food-dyes) whose pledge covers their retail portfolio. For school milk, it means the 37 processors in the 2023 industry commitment. Pledges are treated as fully kept, which understates the policy's cost if some are not.

**All changes** counts them.

Nutrient limits have one baseline, because there is no list of pledges for them.

## Comparison with published figures

| Check | Model | Published | Used to set parameters? |
|---|---|---|---|
| Front-of-package rule, reformulation in nine categories | within 3% in each | $59M to $698M | Yes |
| Products sold with Red 40, 2025 | 27,100 (37,700 before scaling) | 27,253 | Yes |
| Products sold with Yellow 5, 2025 | 23,900 (33,200 before scaling) | 25,201 | Yes |
| Infant formula, large firm, functional ingredient | $798,000 | $850,000 | No |
| Infant formula, small firm, functional ingredient | $29,000 | $43,000 | No |
| Brominated vegetable oil, cost per formula, matching FDA's scope | $103,000 | $88,000 | No |
| FDA's sodium targets, FDA method | $12.3B | $7.4B (3.3 to 13.6), different targets | No |
| Canada's front-of-package label rule, one label | $7,600 | about $21,600 | No |

The product counts come from 2025 scanner data in RTI's [report for the National Confectioners Association](https://candyusa.com/wordpress/wp-content/uploads/2026/07/Natural-Colorant-Roadmap_Digital.pdf). Before scaling, the model was about 40% too high for the four most common dyes.

The first three show the model is set up as intended. The infant formula and vegetable oil figures were not used to set anything, but FDA got them from RTI's model. They test whether this model reproduces RTI's costs, not whether RTI is right. [The core cost](#the-core-cost) compares it with figures from elsewhere. All costs in this table are RTI's, before the expanded method lowers them.

[Canada's label figure](https://gazette.gc.ca/rp-pr/p2/2022/2022-07-20/html/sor-dors168-eng.html) is the top of its range, converted to 2025 US dollars at about 1.25 Canadian dollars to one.

The gaps on vegetable oil and small infant formula firms have the same cause. RTI has separate costs for simple and complex foods. This model uses an average.

FDA's vegetable oil total is $106,000. The table leaves out $18,000 of extra tests that FDA added to RTI's defaults.

**A labeling problem in FDA's GRAS analysis.** [Table 24](https://www.fda.gov/media/194138/download) is marked as 2024 dollars, but all nine figures match averages of RTI's costs in 2014 dollars. FDA's text applies the inflation update afterward, to reach $0.53 million. An earlier version of this model mixed the two and understated costs by firm size.

The front-of-package *labeling* total was not reproduced exactly. It depends on private-label shares by category that FDA did not publish. With private label at 33% of products, the model comes to about $1.2B against FDA's $1.3B.

## Evidence considered and not used

**"$50,000 to $500,000 per product" for replacing dyes.** News coverage credits this range to RTI. RTI's report cites other sources for it. The one that could be checked is a [chemical supplier's blog](https://elchemy.com/blogs/food-nutrition/understanding-the-us-food-dye-ban-what-it-means-for-suppliers-and-manufacturers) that gives no basis for the figure. Most of the model's costs fall inside the range, but that should not be read as support.

## Known weaknesses

1. **The role of dyes is a judgment.** It moves the answer more than any other input. FDA's figures do not cover dyes directly.
2. **Counts may be too high for other ingredients.** Scanner data corrected the count for dyes. Nothing similar was found for other ingredients. FDA says of its product count that "we are potentially overestimating the number of products on the market," because discontinued products stay in the data ([source](https://www.fda.gov/media/185202/download)).
3. **Counts may be out of date.** FoodData Central is voluntary and lags the market. Dye use has been falling as companies act on pledges and state laws.
4. **State laws are not in the baseline.** Several states restrict certain dyes. Counting those laws would lower the cost added by a federal ban, but some are in court. A federal judge has [halted enforcement](https://nationalaglawcenter.org/preliminary-injunction-halts-enforcement-of-west-virginias-food-dye-ban/) of West Virginia's statewide ban.
5. **The share of products dropped is uncertain.** It depends on what a product is worth to its owner, which is mostly judgment, and on how uneven sales are.
6. **School products are not in any open database.** The number of processors outside the milk commitment, their products, most of their sales inputs and the share over the limit are mostly judgments.
7. **The cost of cutting sugar is uncertain.** Yogurt is treated as a major reformulation and milk as a functional one. The model still says 23% of pledged processors' products over the limit are not worth fixing, yet those companies pledged to fix them. If yogurt and milk were both functional, the estimate would fall from $32M to about $20M.
8. **Dropped school sales are not all lost.** A processor can sell schools plain milk instead. The model ignores this, which overstates lost profit.
9. **Yearly costs rest on thin evidence.** One supplier's price ratio for dyes and one cereal study for major changes. For sodium, the price of salt is solid but the allowance for flavor and shelf life is judgment. For other changes, all judgment.
10. **Restaurants and other food service are not counted,** except for school yogurt and milk.
11. **Only the first round is modeled.** The model does not cover price changes, shifts in what people buy, or health benefits.
12. **The core cost is built from judgments.** Prices and pay are current, but most of the hours are estimates. Doubling every hour raises the dye ban's one-time cost by 36%. Halving them lowers it by 21%.
13. **The three levels of difficulty are RTI's.** They were written for swapping an ingredient. Using them for nutrient cuts is a stretch.
14. **Nutrient limits count foods no one would reformulate,** such as table sugar or butter, unless the policy names the foods it covers.
