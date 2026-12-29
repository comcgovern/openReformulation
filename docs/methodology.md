# Methodology

## The calculation

For each product category:

    cost = formulas × cost per formula + products × cost per label

**Products affected.** For an ingredient ban, the model reads ingredient lists in USDA FoodData Central and finds the share of products in each category that declare a restricted ingredient. It uses products posted since 2023. That share is applied to FDA's count of 322,326 products across ten categories. Alcohol, supplements, infant food and unprocessed food are left out.

**Formulas.** FDA assumes 0.8 formulas per product, because one recipe can be sold in several sizes. Dyed products in FoodData Central give 0.82.

**Cost per formula.** Start from FDA's published average of $0.53 million per reformulation (2024 dollars), then multiply by:

| Factor | Values | Basis |
|---|---|---|
| Role of the ingredient | 0.13 easy minor, 0.65 functional minor, 2.22 major | Fitted to three published FDA figures |
| Category | 0.76 to 1.24 | FDA's cost by category relative to the average |
| Firm size, where known | 0.045 small, 0.79 medium, 1.98 large | FDA's published cost by size |
| Short deadline | 1.5 if 24 months or less | FDA |

**Cost per label.** A label change costs far less if it can wait for a planned redesign. FDA publishes the share that cannot wait at 12 and 36 months. The model uses a square-root curve that passes through those points.

**Uncertainty.** The model runs 10,000 simulations. Errors in unit cost are shared across all products in a simulation, because if FDA's average is too high, it is too high everywhere. Drawing errors separately for each product would make the range far too narrow.

## Two methods

**FDA method.** Every affected product is reformulated, and every formula costs the full amount. FDA uses these conventions in its published analyses.

**Expanded method.** Two additions:

1. *Shared work.* Dyed products in FoodData Central fall into families averaging 4.75 formulas per company and category. The first formula costs the full amount. Each further one costs 25% to 100% of it, most likely 50%. No public source was found that measures this.
2. *Product exit.* A company will not spend more on a product than the product is worth to it. Average sales per product come from BEA consumer spending. The model spreads sales unevenly across products, assigns small firms' costs to the lowest sellers, and compares each product's cost with its expected profit. If the cost is higher, the product is dropped and the lost profit is counted instead.

FDA has recognized the second effect without costing it. Its trans fat analysis says "it is also possible that some small businesses will choose to stop producing their affected foods, rather than paying the costs of this rule" ([source](https://www.fda.gov/media/170845/download)).

### Rules that cover only part of a market

Exit matters most when a rule covers one channel, such as school meals. A company that finds the change too costly can stop selling to schools and keep selling everywhere else. So the model compares the cost with the product's sales *in the regulated market*, not its total sales.

This gives a break-even point: the yearly sales a product needs in that market before the change is worth making.

    break-even sales = compliance cost ÷ (lost profit as a multiple of yearly sales)

The multiple is centered on 0.5, which is a 6.7% operating margin over 10 years at a 7% discount rate. It ranges from 0.2 to 1.4. For the 2024 school meals rule:

| Product group | Average yearly school sales per product | Needed to break even | Share dropped |
|---|---|---|---|
| School yogurt | $2.4M | $2.2M | 73% |
| Flavored milk, processors outside the pledge | $0.6M | $1.8M | 93% |
| Flavored milk, processors in the pledge | $6.0M | $2.2M | 37% |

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
| Brominated vegetable oil, cost per formula | $103,000 | $106,000 | Yes |
| Infant formula, large firm | $700,000 | $850,000 | Partly |
| Trans fat, one company's reported average | $156,000 | $134,000 | No |
| Infant formula, small firm | $16,000 | $43,000 | No |

The first three mostly show the model is set up as intended. Only the last two are independent tests. The trans fat check passes, though it assumes a mix of easy and functional changes and a dollar year. The small-firm check fails. FDA's infant formula analysis defines small as under $10 million in sales, a broader group than the under $1 million cutoff FDA describes elsewhere for its reformulation model, which may explain part of the gap.

The front-of-package *labeling* total was not reproduced exactly. It depends on private-label shares by category that FDA did not publish. With private label at 33% of products, the model comes to about $1.2B against FDA's $1.3B.

## Known weaknesses

1. **The role of dyes is a judgment.** It moves the answer more than any other input. FDA's figures do not cover dyes directly.
2. **Counts may be too high.** FDA says of its product count that "we are potentially overestimating the number of products on the market," because discontinued products stay in the data ([source](https://www.fda.gov/media/185202/download)).
3. **Counts may be out of date.** FoodData Central is voluntary and lags the market. Dye use has been falling as companies act on pledges and state laws.
4. **State laws are not in the baseline.** Several states restrict certain dyes. Counting those laws would lower the cost added by a federal ban, but some are in court. A federal judge has [halted enforcement](https://nationalaglawcenter.org/preliminary-injunction-halts-enforcement-of-west-virginias-food-dye-ban/) of West Virginia's statewide ban.
5. **The share of products dropped is weak.** The model drops about two thirds of dyed candy and dessert products. That depends on assumed margins, an assumed spread of sales, and a product count that includes some products no longer sold.
6. **School products are not in any open database.** The number of processors outside the milk commitment, their products, their sales and the share over the limit are mostly judgments.
7. **Cutting sugar in milk is probably cheaper than assumed.** The model says 37% of pledged processors' products over the limit are not worth fixing, yet those companies pledged to fix them. Treating the change as a minor ingredient lowers the estimate from $91M to about $46M.
8. **Dropped school sales are not all lost.** A processor can sell schools plain milk instead. The model ignores this, which overstates lost profit.
9. **Ongoing costs are left out.** Natural colors usually cost more than synthetic ones, but no reliable public price series was found.
10. **Restaurants and other food service are not counted,** except for school yogurt and milk.
11. **Only the first round is modeled.** The model does not cover price changes, shifts in what people buy, or health benefits.
