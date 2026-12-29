# Methodology

## The calculation

For each product category:

    cost = formulas × cost per formula + products × cost per label

**Products affected.** For an ingredient ban, the model reads ingredient lists in USDA FoodData Central and finds the share of products in each category that declare a restricted ingredient. It uses products posted since 2023. That share is applied to FDA's count of 322,326 products across ten categories. For dyes, the result is then scaled by 0.72 to match products actually sold in 2025 (see the comparison below). Alcohol, supplements, infant food and unprocessed food are left out.

**Formulas.** FDA assumes 0.8 formulas per product, because one recipe can be sold in several sizes. Dyed products in FoodData Central give 0.82.

**Cost per formula.** Start from FDA's published average of $0.53 million per reformulation (2024 dollars), then multiply by:

| Factor | Values | Basis |
|---|---|---|
| Role of the ingredient | 0.15 easy minor, 0.60 functional minor, 2.25 major | RTI's cost tables, weighted by its count of formulas |
| Category | 0.76 to 1.24 | FDA's cost by category relative to the average |
| Firm size | 0.045 to 0.12 small, 1.02 medium, 2.4 to 2.6 large | RTI's cost tables. Depends on the role |
| Short deadline | At 12 months: 1.75 small, 2.25 medium, 3.0 large. At 24 months: 1.5 large only | RTI. Straight lines in between |

RTI's costs come from its [2015 report to FDA](https://downloads.regulations.gov/FDA-2012-N-1210-0882/content.pdf). FDA's $0.53 million is that report's average, updated for inflation.

**Cost per label.** A label change costs far less if it can wait for a planned redesign. FDA publishes the share that cannot wait at 12 and 36 months. The model uses a square-root curve that passes through those points.

**Uncertainty.** The model runs 10,000 simulations. Errors in unit cost are shared across all products in a simulation, because if FDA's average is too high, it is too high everywhere. Drawing errors separately for each product would make the range far too narrow.

## Two methods

**FDA method.** Every affected product is reformulated, and every formula costs the full amount. This follows RTI's assumptions.

**Expanded method.** Makes the five changes below.

## Where the model departs from RTI

RTI's costs come from a panel of seven industry experts, mostly set at a two-day meeting in May 2014. They are structured expert opinion, not records of actual projects. The report does not describe a check against real project costs. That is a reason to use it as a starting point and test each piece.

The last column shows what the dye ban estimate ($3.7B) would be without each change.

| RTI's assumption | Problem | Expanded method | Without it |
|---|---|---|---|
| Every formula costs the full amount. The report notes that savings from reformulating several products at once are "not estimated in the model." | Dyed products come in families averaging 4.75 formulas per company and category. | *Shared work.* Each further formula costs 25% to 100% of the first, most likely 60% for a functional ingredient. Tests specific to one formula are 49% of RTI's cost at a medium firm. The rest is development and management work, a quarter of which is assumed to repeat. | $4.8B |
| Updating records takes 960 staff hours for one functional ingredient swap at a medium firm, and 2,400 at a large one. | That is more time than RTI gives a medium firm to develop the new recipe for a simple food (700 hours). FDA left recordkeeping out of its brominated vegetable oil estimate. | *Recordkeeping.* Counts 0% to 50% of those hours, most likely 10%. | $4.2B |
| Every firm from $1M to $500M in sales pays the same. | Cost jumps 9 to 23 times as a firm crosses $1M. A $2M company would spend more than half its yearly sales on one major reformulation. | *Firm sizes.* Firms from $1M to $10M get their own cost, midway between small and medium on a log scale. | $3.7B |
| Every affected product is reformulated, unless the user says otherwise. | A company will not spend more on a product than it is worth. | *Product exit.* Compares each product's cost with its expected profit. If the cost is higher, the product is dropped and the lost profit counted. | $5.9B |
| All products on sale today will still be on sale at the deadline. | About 9% of household products leave the market each year. | *Turnover.* Products due to be retired cost nothing. They are taken to be the lowest sellers, so this mainly lowers the count of dropped products. | $3.8B |

The firm-size and turnover changes barely move the total, because they mostly affect products that would be dropped anyway.

**Newer evidence behind these changes:**

- *How uneven sales are, and how long products last:* [Argente, Lee and Moreira](https://economics.yale.edu/sites/default/files/paper_accessible.pdf), published in the Journal of Political Economy in 2024. It covers 2006 to 2015 and all household goods, not only food. The average product in its data sells about 20 times as much as the median one. Of products on sale in early 2006, 60% were gone by the end of 2015. The figures here come from the working paper.
- *Costs by firm size:* a [2026 survey for the UK Food and Drink Federation](https://www.fdf.org.uk/fdf/resources/publications/reports/operational-realities-of-healthier-product-innovation/) is the most recent source found with costs reported by companies. "None put direct reformulation costs below £50,000 per project" among the large firms, some of which reported £1 million to £5 million. Four of the five small and mid-size firms that answered were under £50,000. This fits the split described above. It is a trade group survey of 16 companies, with only ten giving costs, so it is a check and not an input.

**RTI assumptions that were kept, with doubts:**

- *Deadline multipliers.* No better evidence was found. They apply to every cost, including ones a deadline should not affect.
- *Ingredient role set by weight.* RTI calls anything over 2% of a recipe a major ingredient. That was written for swapping ingredients, not for using less of one. The school meals case departs from it for milk.
- *No overlap with planned changes.* RTI's experts said reformulation "rarely can be coordinated" with planned work. Its 2002 model assumed some could be.
- *Low, medium and high complexity.* FDA's category averages already reflect this. RTI also rates foods with a federal standard of identity, such as yogurt, as simple because they have "limited ability for reformulation." Fewer options could just as easily make a change harder, so the model does not use the lower yogurt cost.
- *The cost range.* RTI's low and high figures reflect differences in workers' pay and an assumed 20% either way on hours. They do not measure how wrong the average might be, so the ranges reported here are probably too narrow.

**What RTI leaves out, and so does this model:** equipment, lasting ingredient costs, failed reformulations, and shortages when a whole industry changes at once. The first two are named in RTI's report. In the UK survey, 69% of companies had a reformulated product fail to launch or be pulled afterward. All of these push the true cost higher.

### Why products are dropped

Average sales per product come from BEA consumer spending, or from scanner data where it exists, as it does for dyes. The model spreads sales unevenly across products and assigns small firms' costs to the lowest sellers. Under the dye ban it drops about 59% of affected products, but those account for only about 8% of the affected products' value.

FDA has recognized this effect without costing it. Its trans fat analysis says "it is also possible that some small businesses will choose to stop producing their affected foods, rather than paying the costs of this rule" ([source](https://www.fda.gov/media/170845/download)).

An October 2026 working paper from the University of Chicago reaches a similar conclusion for a different policy. It finds that "at FDA's cost, a product with average sales would never be reformulated for sales reasons alone" ([Philipson, Fisher and Zhang](https://bpb-us-w2.wpmucdn.com/voices.uchicago.edu/dist/d/3128/files/2026/10/Economic-Costs-of-UPF-Labels-Oct-18th.pdf), section 5.2). Its margin and discount rate imply a product is worth about 0.63 times its yearly sales. This model uses 0.5.

### Rules that cover only part of a market

Exit matters most when a rule covers one channel, such as school meals. A company that finds the change too costly can stop selling to schools and keep selling everywhere else. So the model compares the cost with the product's sales *in the regulated market*, not its total sales.

This gives a break-even point: the yearly sales a product needs in that market before the change is worth making.

    break-even sales = compliance cost ÷ (lost profit as a multiple of yearly sales)

The multiple is centered on 0.5, which is a 6.7% operating margin over 10 years at a 7% discount rate. It ranges from 0.25 to 1.4. For the 2024 school meals rule:

| Product group | Average yearly school sales per product | Needed to break even | Share dropped |
|---|---|---|---|
| School yogurt | $2.4M | $2.6M | 84% |
| Flavored milk, processors outside the pledge | $0.8M | $0.7M | 76% |
| Flavored milk, processors in the pledge | $7.6M | $0.7M | 42% |

The average hides how uneven sales are. A few products sell far more than average and most sell less, so many fall short even where the average clears the bar.

This lowers the cost to industry, but the cost does not vanish. Schools lose choices, and suppliers with compliant products gain sales. Those effects belong in the social cost module.

To apply this to another partial market, give a policy file's product group an `annual_sales` entry. Groups without one have no exit.

## Two baselines

**Added by the policy** leaves out changes companies have already pledged to make. For dyes, that means companies on [FDA's tracker](https://www.fda.gov/food/color-additives-information-consumers/tracking-food-industry-pledges-remove-petroleum-based-food-dyes) whose pledge covers their retail portfolio. For school milk, it means the 37 processors in the 2023 industry commitment. Pledges are treated as fully kept, which understates the policy's cost if some are not.

**All changes** counts them.

## Comparison with published figures

| Check | Model | Published | Used to set parameters? |
|---|---|---|---|
| Front-of-package rule, reformulation in nine categories | within 3% in each | $59M to $698M | Yes |
| Products sold with Red 40, 2025 | 27,100 (37,700 before scaling) | 27,253 | Yes |
| Products sold with Yellow 5, 2025 | 23,900 (33,200 before scaling) | 25,201 | Yes |
| Infant formula, large firm, functional ingredient | $798,000 | $850,000 | No |
| Infant formula, small firm, functional ingredient | $29,000 | $43,000 | No |
| Brominated vegetable oil, cost per formula, matching FDA's scope | $103,000 | $88,000 | No |
| Trans fat, one company's reported average | $149,000 | $134,000 | No |
| Canada's front-of-package label rule, one reformulation | $324,000 per formula | about $100,000 per product line | No |
| Canada's front-of-package label rule, one label | $7,600 | about $21,600 | No |

The product counts come from 2025 scanner data in RTI's [report for the National Confectioners Association](https://candyusa.com/wordpress/wp-content/uploads/2026/07/Natural-Colorant-Roadmap_Digital.pdf). Before scaling, the model was about 40% too high for the four most common dyes.

The first three show the model is set up as intended. The infant formula and vegetable oil figures were not used to set anything, but FDA got them from RTI's model. They test whether this model reproduces RTI's costs, not whether RTI is right. **The trans fat and Canadian figures are the only checks against costs that companies reported.** The trans fat figure is one company, from about 2013, and the comparison assumes a mix of easy and functional changes.

[Canada's figures](https://gazette.gc.ca/rp-pr/p2/2022/2022-07-20/html/sor-dors168-eng.html) come from a 2017 industry survey, converted here to 2025 US dollars at about 1.25 Canadian dollars to one. They suggest this model may be too high on recipes and too low on labels. The [roadmap](roadmap.md#1-the-core-cost-may-be-too-high) covers why the comparison is loose and what to do about it.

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
7. **The cost of cutting sugar is uncertain.** Yogurt is treated as a major reformulation and milk as a functional one. The model still says 42% of pledged processors' products over the limit are not worth fixing, yet those companies pledged to fix them. If yogurt and milk were both functional, the estimate would fall from $69M to about $36M.
8. **Dropped school sales are not all lost.** A processor can sell schools plain milk instead. The model ignores this, which overstates lost profit.
9. **Ongoing costs are left out.** Natural colors usually cost more than synthetic ones, but no reliable public price series was found.
10. **Restaurants and other food service are not counted,** except for school yogurt and milk.
11. **Only the first round is modeled.** The model does not cover price changes, shifts in what people buy, or health benefits.
12. **The core costs are from 2014.** They are updated with general inflation. Food scientists' pay appears to have risen faster, which would make current costs somewhat higher. No newer US cost study was found.
