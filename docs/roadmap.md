# Roadmap

The goal is a model for any law that makes companies change food products: ingredient bans, limits on sodium, sugar or fat, allergen rules, warning labels, and limits in one market such as schools. The dye ban and school meals cases are tests of the model, not its scope.

Last reviewed December 2026. Items marked **tested** were checked with data or a trial run. The rest are proposals.

## Done in this round

- **Core cost rebuilt.** The expanded method now adds up hours, pay and prices for seven steps, instead of adjusting RTI's total. [How](methodology.md#the-core-cost)
- **Yearly costs added, then checked.** Dyes now rest on two routes, sodium is worked out from salt prices, and costs change over time. [How](methodology.md#yearly-costs)
- **Tests run automatically** on GitHub for every change
- **Nutrient limits supported,** with FDA's draft sodium targets as the test case. [How](methodology.md#nutrient-limits)

## Do first

| | Work | Why it comes first |
|---|---|---|
| 1 | [Firm up the core cost](#1-the-core-cost-is-still-a-judgment) | Most of its hours are judgments. Doubling them raises the dye estimate by 36% |
| 2 | [Firm up yearly costs](#2-yearly-costs-rest-on-thin-evidence) | For dyes, they add up to more than the one-time cost. **Partly done** |
| 3 | [Match foods to limits better](#3-nutrient-limits-match-foods-loosely) | Products are sometimes judged against the wrong limit |
| 4 | [Let companies respond in more ways](#4-companies-have-only-two-choices) | The model allows only "fix it" or "drop it" |
| 5 | [Measure how often recipes change anyway](#5-routine-recipe-changes-are-ignored) | **Tested:** USDA's product data can show this |

### 1. The core cost is still a judgment

The cost of one recipe is now built from seven steps that anyone can inspect and change. Prices and pay come from public sources. Most of the hours do not, because no public source breaks a project down that way.

- **Get the hours checked.** Publish the step table and invite people who have run reformulation projects to correct it
- **Check the cost of major changes.** No outside figure covers them, and they drive the school meals estimate
- **Find how often projects fail.** The model adds 25% extra work for this, which is a guess. It accounts for about a fifth of the total
- **Price lost production** when a plant line stops for a trial
- Find the 2025 FoodSouth report behind Australia's figures, and the survey behind Canada's. Neither was found online
- Search public comments on past FDA and USDA rules, and company filings, for costs companies reported themselves
- Review deadline multipliers. They still come from RTI and apply to every step, including ones a deadline should not affect

### 2. Yearly costs rest on thin evidence

Dyes, sodium and the change over time were reviewed in December 2026. What is left:

- **Find a second source for the price ratio of natural to synthetic colors.** Both routes to the dye figure use Sensient's 10 to 1. Other suppliers may give one in investor calls or trade shows
- **Work out sugar and fat the way sodium is done.** Taking sugar out saves money, but replacing its bulk costs more. This needs prices for fibers and low-calorie sugars
- **Find what equipment costs.** No public figure was found in federal analyses, a UK industry survey or RTI's reports. Equipment makers' prices for pumps, chilled storage and mixers may be the best route
- **Use food prices by category for sodium.** One price now stands for all foods. USDA's [area price data](https://ers.usda.gov/data-products/food-at-home-monthly-area-prices/documentation) covers 90 food groups
- **Check the allowance for flavor and shelf life** in low-sodium foods, which is judgment and larger than the cost of the substitute

### 3. Nutrient limits match foods loosely

- FDA has 163 sodium categories, and USDA's file sorts products differently. Sorting products by name would fix cases such as parmesan being judged as ordinary cheese
- Add total sugars, trans fat and fiber
- Add FDA's lower targets for the average of each food, not only the upper limits
- Exempt foods that are mostly sugar or fat by default
- Find evidence on how much sugar or fat can come out before a recipe needs rebuilding

### 4. Companies have only two choices

Real companies also do these things:

- **Keep the recipe and accept a warning label.** In Chile, nearly all yogurts over the limit were reformulated, but [only 5% of cookies](https://business.columbia.edu/sites/default/files-efs/citation_file_upload/foodlabels_policy.pdf) were. The model expects 66% of school yogurts over the limit to be dropped, which looks doubtful beside that.
- **Add the ingredient and declare it.** After sesame became a major allergen, some companies [added sesame](https://www.cspi.org/article/sesame-allergy-food-manufacturing-shortcut-creates-new-risks) instead of keeping it out.
- **Make a separate version** for one state or for schools
- **Change the serving size,** or raise the price and pay a tax or fee
- **Swap in another product.** A dairy that stops selling schools flavored milk can sell plain milk.

### 5. Routine recipe changes are ignored

Companies change recipes all the time. If a change was coming anyway, the law did not cause its full cost. RTI's experts thought the two could rarely be combined, but nobody measured it.

USDA's file keeps past versions of each product. **Tested:** across 339,000 products with records at least a year apart, about 12% had a clearly different ingredient list after 2.8 years on average, or roughly 4 to 5% a year. That is a first look. It counts some rewording as change and misses changes that companies did not report.

- Separate real recipe changes from new wording, and check a sample by hand
- Measure rates by category and company size
- Compare with [Lee, Tuchman and Wang (2025)](https://www.kellogg.northwestern.edu/academics-research/research/detail/2025/product-reformulation-a-suitable-substitute/), who use the same USDA data with store sales

## What is flimsy

| Input | Problem | What would help |
|---|---|---|
| What a product is worth to its owner | A judgment. Moves the dye estimate from -24% to +15%, and schools from -34% to +24% | Profit by product type, resale prices of brands |
| How uneven sales are | From household goods in 2006 to 2015. Moves results by about 25 to 37% either way | Food-only sales data |
| Work shared across similar products | A judgment. Moves the dye estimate by about a third either way | Company or consultant accounts of real projects |
| Kind of ingredient change | Three levels, chosen by the user. Moves the dye estimate from $0.6B to $3.6B | A checklist: does it affect texture, safety, shelf life, taste or color? |
| Product counts | FDA's count includes discontinued products. Only dyes have been checked against sales | Test the same correction on other ingredients |
| School product counts | Mostly judgments | Published district bids and state contracts |
| Chance of failure | A judgment: 25% extra work. In a [UK industry survey](https://www.fdf.org.uk/fdf/resources/publications/reports/operational-realities-of-healthier-product-innovation/), 69% of companies had a reformulated product fail to launch or be pulled | A failure rate per project |
| Hours for each step | Mostly judgments. Half to twice the hours moves the dye estimate from -21% to +36% | Review by people who have run projects |

The reported ranges do not include most of these. They should be widened, and the app should say which input matters most for each policy.

## What is outdated

- **RTI's costs** are from 2014, and its product counts from 2012. The expanded method no longer uses the costs, but it still uses RTI's deadline multipliers and mix of firm sizes.
- **Product turnover and sales patterns** end in 2015, before the pandemic and recent inflation.
- **Pledges and state laws** change often. The dye pledge list needs a date and a regular update.
- **USDA's product file** is reissued regularly. The model uses the October 2026 release.

## What needs deeper research

1. **What reformulation actually cost, after the fact.** Trans fat, UK salt and sugar targets, Chile, Mexico and Canada are the best places to look. A review of 28 rules, many of them on pollution and worker safety, found total costs were [overestimated for 14 and underestimated for 3](https://econpapers.repec.org/RePEc:wly:jpamgt:v:19:y:2000:i:2:p:297-322).
2. **Food safety.** Salt, sugar and preservatives keep food safe. Removing them can require new safety testing, shorter shelf life or refrigeration. This may be a separate cost for preservatives, nitrites and sodium.
3. **Lost sales when taste changes.**
4. **Restaurants, cafeterias and store bakeries,** which RTI leaves out. No cost per recipe was found.
5. **Imports and ingredient suppliers.** Suppliers of a banned ingredient lose sales, and sellers of its replacement gain.
6. **Shortages when a whole industry changes at once,** in ingredients, laboratories and staff. One comment on the trans fat ban said replacement oils would need [at least three years](https://www.govinfo.gov/content/pkg/FR-2015-06-17/html/2015-14883.htm) to scale up.

## New ideas

- **Overlapping laws.** One recipe change can satisfy several rules. Adding up separate estimates counts it more than once. Let users stack laws, with dates and states, and see the added cost of each.
- **Best time to act.** FDA sets shared deadlines for label rules. The next is [January 1, 2030](https://public-inspection.federalregister.gov/2026-24517.pdf). The app could show what lining up with it would save.
- **Compare versions of a rule.** Show cost against the limit, the deadline and small business exemptions, so users can see where cost jumps.
- **Who pays.** Report cost by company size, as a share of sales. Agencies need this for small business analysis.
- **Unintended swaps.** Flag likely replacements, such as sweeteners for sugar or saturated fat for trans fat.
- **Break-even output.** Show how large the cost or benefit would have to be to change the conclusion.
- **State laws.** Decide when a state rule becomes a national one because separate versions cost too much.
- **Outside review.** Invite food scientists and economists to challenge the assumptions in public, on the repository.

## Next test cases

Dyes, school dairy and sodium exercise only part of the model. These would cover the rest:

| Case | What it tests | Benchmark |
|---|---|---|
| Canada's front-of-package label | Choosing between a label and a new recipe | Canada assumed 20% of products would be reformulated |
| A preservative ban | Food safety and shelf life | None found |
| A new allergen | Cleaning, separate production lines, adding the allergen | None found |
| Ultra-processed food limits | Several ingredients at once | None found |
| USDA's [proposed school meals rule](https://www.govinfo.gov/content/pkg/FR-2026-12-04/html/2026-24643.htm), December 2026 | Overlapping limits in one market | USDA estimates $1.5 billion a year for the whole rule, which is not a cost to manufacturers |

USDA's proposal covers grains high in added sugars, a lower weekly sugar limit, sweeteners, fried foods and more whole grains. It cites industry feedback that reformulating takes about three years. Comments close January 4, 2027. The federal [draft definition of ultra-processed food](https://www.traceone.com/resources/plm-compliance-blog/proposed-us-ultra-processed-food-definition-formulas) closes the same day.

**Tested:** a simple word search shows how many products posted since 2023 list other ingredients that laws may target:

| Ingredient | Share of products |
|---|---|
| Sorbates and benzoates | 14.0% |
| Bleached or bromated flour, azodicarbonamide | 7.8% |
| Low- and no-calorie sweeteners | 7.2% |
| Polysorbates and cellulose gum | 6.4% |
| Carrageenan | 6.3% |
| High fructose corn syrup | 5.9% |
| BHA, BHT and TBHQ | 4.2% |
| Nitrites and nitrates | 3.5% |
| Sesame | 2.7% |

## Social cost

The model answers "what does this cost companies to comply?" Social cost asks what society gives up, which is a different number. It needs:

1. **Price pass-through.** How much of the cost reaches shoppers, by category.
2. **Changes in purchases.** What shoppers lose when prices rise or products disappear.
3. **Transfers.** Some costs only move money. USDA estimated the 2024 school meals limits on cereal, yogurt and milk would cost programs about $107 million a year. Part of that pays manufacturers for the reformulation this model counts, so adding the two would double count.
4. **Lost profit from dropped products.** Much of it goes to competitors, so it is a cost to one company but not to society. The expanded method's figure should not be used as social cost.
5. **Government costs,** such as enforcement.
6. **Benefits.** Health effects belong in a separate module with their own evidence review.

## Smaller fixes

- Add separate costs for simple and complex foods, which would close two known gaps
- Correct the mix of dyed products. The model puts 58% of them in candy, but 2025 store data show 33%. **Tested:** before this round, fixing it raised the dye ban estimate by about 8%
- Add state dye laws to the baseline
- Replace school milk and yogurt judgments with district bids. [Park Hill, MO](https://boe.parkhill.k12.mo.us/attachments/bf23e34e-3247-47c3-83a1-d23104a9ee23.pdf) and [Northern Tioga, PA](https://www.ntiogasd.org/wp-content/uploads/2025/05/NTSD-Milk-Bid-25-26.pdf) post quantities by flavor
