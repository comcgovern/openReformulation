# Roadmap

The goal is a model for any law that makes companies change food products: ingredient bans, limits on sodium, sugar or fat, allergen rules, warning labels, and limits in one market such as schools. The dye ban and school meals cases are tests of the model, not its scope.

Last reviewed December 2026. Items marked **tested** were checked with data or a trial run. The rest are proposals.

## Do first

| | Work | Why it comes first |
|---|---|---|
| 1 | [Recheck the core cost per formula](#1-the-core-cost-may-be-too-high) | The best outside figure is about a third of ours |
| 2 | [Add ongoing costs](#2-ongoing-costs-are-missing) | They could be larger than everything the model counts now |
| 3 | [Support nutrient limits](#3-nutrient-limits-need-hand-entered-counts) | Sodium, sugar and fat rules need product counts typed in by hand today. **Tested:** free USDA data can supply them |
| 4 | [Let companies respond in more ways](#4-companies-have-only-two-choices) | The model allows only "fix it" or "drop it" |
| 5 | [Measure how often recipes change anyway](#5-routine-recipe-changes-are-ignored) | **Tested:** the same USDA data can show this |

### 1. The core cost may be too high

Every estimate rests on RTI's 2014 expert panel. Halving that cost lowers the dye ban estimate by 40% and the school meals estimate by 30%. Doubling it raises them by 54% and 28%.

Canada collected costs from industry for its front-of-package label rule. It [reports](https://gazette.gc.ca/rp-pr/p2/2022/2022-07-20/html/sor-dors168-eng.html) that reformulation "can range from $75,000 and $100,000 (2017 CAD) per product line," and used $107,093 in 2021 Canadian dollars. In 2025 US dollars:

| | Canada | This model, without a deadline rush |
|---|---|---|
| Reformulation | about $100,000 per product line | $324,000 per formula, functional ingredient. $1.2 million, major ingredient |
| Label change | about $21,600 per product | $7,600 per product |

So the model may be too high on recipes and too low on labels. The comparison is loose. Canada's figures come from a 2017 industry survey, its companies are smaller, a product line can cover several products, and the label figure is the top of its range.

- Rebuild the cost range so it covers both sources, not just RTI's
- Find the survey behind Canada's figures, and look for others from the UK, Australia, the EU and Latin America
- Search public comments on past FDA and USDA rules for costs companies reported themselves
- Search company filings for reformulation spending

### 2. Ongoing costs are missing

The model counts one-time costs only. A new recipe can also cost more to make every year.

Economists who studied Chile's warning labels made the opposite choice. They counted no one-time cost, because cereal makers replaced sugar "with little cost in research and development," while ingredient costs rose by more than 20%. They estimate the change added about 5.4% of the average cereal price to the cost of making it ([Barahona, Otero and Otero, working paper, section 5](https://mpra.ub.uni-muenchen.de/114597/)).

For scale, the dye ban's one-time cost, spread over 10 years, equals about 2.1% of affected manufacturers' sales. A lasting cost increase of that size would double the estimate.

- Add a yearly cost per product, as a share of sales, with a source for each kind of change
- Add equipment, which RTI also leaves out
- Collect price evidence by ingredient. For salt, comments to FDA say substitutes cost [1.1 to 14.6 times](https://www.fda.gov/media/195699/download) as much
- Include the yearly cost when deciding whether a product is worth keeping

### 3. Nutrient limits need hand-entered counts

The model can count products for a ban on 17 listed additives. For anything else, the user must supply the counts.

**Tested** on 152,605 products posted since 2023:

| Nutrient | Products with data | At or above 20% of the daily value per serving | Of those, less than a quarter over that line | At least double it |
|---|---|---|---|---|
| Sodium | nearly all | 14% | 35% | 17% |
| Saturated fat | 90% | 24% | 28% | 24% |
| Added sugars | 60% | 30% | 24% | 29% |

The last two columns matter most. A product just over a limit needs trimming. One at double the limit may need a new recipe. The model charges both the same.

- Let a policy set a limit per serving, per 100 grams or per 100 calories, with different limits by food
- Make cost depend on how far a product is from the limit
- Find out what missing added sugars data means before relying on it

### 4. Companies have only two choices

Real companies also do these things:

- **Keep the recipe and accept a warning label.** In Chile, nearly all yogurts over the limit were reformulated, but [only 5% of cookies](https://business.columbia.edu/sites/default/files-efs/citation_file_upload/foodlabels_policy.pdf) were. The model expects 84% of school yogurts over the limit to be dropped, which looks doubtful beside that.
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
| What a product is worth to its owner | A judgment. Moves the dye estimate from -32% to +21%, and schools from -48% to +43% | Profit by product type, resale prices of brands |
| How uneven sales are | From household goods in 2006 to 2015. Moves results by about 30 to 40% either way | Food-only sales data |
| Work shared across similar products | A judgment. Moves the dye estimate by about 30% either way | Company or consultant accounts of real projects |
| Kind of ingredient change | Three levels, chosen by the user. Moves the dye estimate from $1.0B to $7.8B | A checklist: does it affect texture, safety, shelf life, taste or color? |
| Product counts | FDA's count includes discontinued products. Only dyes have been checked against sales | Test the same correction on other ingredients |
| School product counts | Mostly judgments | Published district bids and state contracts |
| Chance of failure | Not modeled. In a [UK industry survey](https://www.fdf.org.uk/fdf/resources/publications/reports/operational-realities-of-healthier-product-innovation/), 69% of companies had a reformulated product fail to launch or be pulled | A failure rate per project |

The reported ranges do not include most of these. They should be widened, and the app should say which input matters most for each policy.

## What is outdated

- **RTI's costs** are from 2014, and its product counts from 2012.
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

Dyes and school dairy exercise only part of the model. These would cover the rest:

| Case | What it tests | Benchmark |
|---|---|---|
| FDA's voluntary sodium targets | Nutrient limits, many foods, two steps | [Collins et al. 2019](https://www.milbank.org/wp-content/uploads/mq/Volume-97/Issue-03/COLLINS_et_al-2019-The_Milbank_Quarterly.pdf) estimate $7.4 billion for the first targets and $16.6 billion for both. They used RTI's model, so this checks our math, not RTI's costs |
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
- Correct the mix of dyed products. The model puts 58% of them in candy, but 2025 store data show 33%. **Tested:** fixing this raises the dye ban estimate from $3.7B to about $4.0B
- Add state dye laws to the baseline
- Replace school milk and yogurt judgments with district bids. [Park Hill, MO](https://boe.parkhill.k12.mo.us/attachments/bf23e34e-3247-47c3-83a1-d23104a9ee23.pdf) and [Northern Tioga, PA](https://www.ntiogasd.org/wp-content/uploads/2025/05/NTSD-Milk-Bid-25-26.pdf) post quantities by flavor
