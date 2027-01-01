# Roadmap

The goal is a model for any law that makes companies change food products: ingredient bans, limits on sodium, sugar or fat, allergen rules, warning labels, and limits in one market such as schools. The dye ban and school meals cases are tests of the model, not its scope.

Last reviewed December 2026. Items marked **tested** were checked with data or a trial run. The rest are proposals.

## Done

- **Core cost rebuilt** from hours, pay and prices for seven steps. [How](methodology.md#the-core-cost)
- **Yearly costs** added and checked. [How](methodology.md#yearly-costs)
- **Tests run automatically** on GitHub for every change
- **Nutrient limits** matched to foods by product name, with total sugars, average targets and exemptions. [How](methodology.md#nutrient-limits)
- **More ways to respond:** separate versions, warnings, and sales kept after dropping a product. [How](methodology.md#what-companies-can-do)
- **State laws,** with West Virginia's dye ban as the test case. You can also pick states that already have a rule, to see [what a national one adds](methodology.md#counting-state-laws-before-a-national-one)
- **Recipe changes already planned** measured from USDA's product history. The effect is small. [How](methodology.md#recipe-changes-already-planned)
- **Overlapping laws** and **versions of a rule** can be compared in the app, under "More laws and states" and "What if". [How](methodology.md#overlapping-laws)
- **Sugar and fat** now have yearly costs built from ingredient prices, as sodium did. [How](methodology.md#yearly-costs)
- **Food prices by category** now set the yearly cost of cutting sodium. The total barely moved
- **Mix of dyed products** corrected. Candy had too much weight
- **Front-of-package labels:** FDA's proposed box, and a theoretical label on ultra-processed foods. [How](methodology.md#front-of-package-labels)
- **Label timing** measured from FDA's 2016 Nutrition Facts label. [How](methodology.md#when-companies-change-their-labels)
- **Products that cannot meet a nutrient limit** counted, using what happened in four other countries. [How](methodology.md#products-that-cannot-meet-a-limit)
- **Cost by company size,** as a share of sales, a count of small companies over 3%, and what a later deadline would save them. [How](methodology.md#cost-by-company-size)
- **General settings for any ban** tested on eight ingredients that are not dyes, and sales per product corrected. [How](methodology.md#settings-for-any-ban)
- **A preservative ban,** the first with a mix of easy and hard changes. [Results](methodology.md#testing-the-model-on-preservatives)
- **A ban on nitrites in cured meat,** the first case about food safety. It is theoretical. Some products can now be set as impossible to make safely. [Results](methodology.md#testing-the-model-on-nitrites)
- **Foods with meat,** which FDA's count leaves out, added to the count of products. Meat sold to restaurants and store delis added to the nitrite cases. [How](methodology.md#fdas-count-leaves-out-meat)
- **A new allergen:** sesame since 2023, looking back, and a bill on gluten grains. Covers labels, controls on shared equipment, and adding the allergen on purpose. [Results](methodology.md#testing-the-model-on-allergens)
- **California's law on ultra-processed school foods:** several ingredients at once, two ways to comply, and no label option. 80% of school products meet the law's definition. [Results](methodology.md#testing-the-model-on-ultra-processed-school-foods)
- **USDA's December 2026 school meals proposal:** several limits on the same foods, with a deadline for each. Found two public lists of school products. [Results](methodology.md#testing-the-model-on-school-meals)
- **Checked for double counting,** with tests on every built-in case and a separate simulation that rebuilds two of them. [How](methodology.md#nothing-is-counted-twice)
- **A test against Canada's label rule.** [Results](methodology.md#testing-the-model-on-canada)

## Do first

| | Work | Why it comes first | What it needs |
|---|---|---|---|
| 1 | [Get the hours checked](#1-the-core-cost-is-still-a-judgment) | Doubling them raises the dye estimate by 23% | **People** who have run reformulation projects |
| 2 | [Refine which products cannot comply](#2-some-products-cannot-meet-a-limit) | At tight limits, it sets most of the total | Evidence on fat, food safety and what shoppers buy instead |
| 3 | [Firm up yearly costs](#3-yearly-costs-rest-on-thin-evidence) | For dyes, they add up to more than the one-time cost | Public prices |
| 4 | [Keep state laws current](#4-state-laws-are-an-option) | Counting them would lower the cost of a federal ban | Court rulings expected in 2027 |
| 5 | [Firm up costs for small companies](#5-costs-for-small-companies-are-uncertain) | Agencies need them for small business analysis | Public data on what small food companies make and sell |

### 1. The core cost is still a judgment

Prices and pay come from public sources. Most of the hours do not, because no public source breaks a project down that way. Public sources have now been searched four times, and the last search added only single facts. What is left needs people or records that are not public:

- **Get the hours checked.** Publish the step table and invite people who have run reformulation projects to correct it. A [one-page version](check-our-hours.md) is ready. This is the most useful next step for the whole model
- **What a major change really cost.** The model has [five outside figures](methodology.md#major-changes). A cost study is about half the model's, and most industry statements are two to three times as high. None is a record of a real project. Doubling the cost raises the school meals estimate by 19%
- **How often recipe projects fail.** The model's 25% extra work matches a [Belgian count of food companies' projects](methodology.md#how-often-projects-fail). That covers all innovation, not only recipes, and misses repeat work inside projects that succeed
- **How long plant trials take.** An hour on a line is [priced from Census data](methodology.md#lost-production), and the model's figure fits about two shifts. One finished project needed two trials. Doubling the cost of trials adds 4% to 10%
- **Whether the model uses too many staff hours.** Comments, filings and press reports were [searched](methodology.md#what-companies-reported-themselves). Most reported hours are below the model's. But moving cost from staff time to outside spending changes no total by more than 7%
- **What a simple change costs.** Outside figures run from a few hours of work to about $106,000, and the highest come from RTI's model. The model uses $29,000 for a medium company. [Halving it](methodology.md#small-companies-and-simple-changes) lowers the preservative and sodium totals by 6%. No count was found of how often a supplier's replacement leaves the food maker with almost no work
- **What a rushed recipe change really costs.** The model's range [covers both](methodology.md#what-a-short-deadline-costs) RTI's view and newer evidence of no extra cost, centered halfway, which is a judgment. For a dye ban due in a year, that alone runs from $1.2B to $1.8B
- **Reports that could not be found online:** the 2025 study behind Australia's figures and the survey behind Canada's. *(RTI's August 2015 labeling cost model report has now been located on [Regulations.gov](https://downloads.regulations.gov/FDA-2016-N-2527-2681/content.pdf) and should be reviewed to verify its redesign-cycle and firm-size assumptions.)*

### 2. Some products cannot meet a limit

The model now [estimates how many](methodology.md#products-that-cannot-meet-a-limit), from how many similar products meet the limit today and what happened in Chile, Mexico, South Africa and the UK. FDA's draft sodium limits stay mostly within reach. Tighter ones cost much more. Profit that competitors win is left out of the total and shown separately. The industry's share of lost profit now rises as more of a food leaves. [How](methodology.md#profit-that-competitors-win) Public sources on these points look used up. What is left:

- **Find what shoppers do when a law removes products.** The split between competitors and the industry comes from studies of empty shelves, and price studies agree with the center. Neither is about a law. For sodium limits 20% below FDA's draft, it moves the estimate from $2.9B to $6.3B. Natural experiments on large assortment cuts — such as [Borle et al. (2005)](https://pubsonline.informs.org/doi/10.1287/mksc.1050.0121), which found 24%–91% SKU reductions lowered shopping frequency and purchase quantity especially in less-frequently bought categories — offer an upper benchmark beyond single-item stockouts
- **Test the multiple on more strict laws.** Only South Africa's ban on sale and the UK's tax gave a strong reason to change. The rule misses by 29 points on a typical food, barely better than a flat share. A study that follows the same products over time would help
- **Find how far saturated fat can fall, product by product.** Averages fell 19% to 30% in cookies in four European countries, and hardly at all in most foods
- **Find how many cured meats could be made safely without nitrite.** The model uses judgments. Going from none to half moves the one-time cost of a full ban from $1.1B to $2.8B. In France, 14% of newer dry sausages and 29% of newer cooked hams list no added nitrite. Safety studies were found for single recipes only

**Closed.** No table of safe salt minimums exists: the UK's expert committee says each food must be judged separately. Using this rule for front-of-package labels was tested. It lowers the ultra-processed label from $2.5B to as little as $2.2B, and was not adopted

### 3. Yearly costs rest on thin evidence

Recipes changed to escape a label now [pay for the sugar, salt or fat they take out](methodology.md#yearly-costs). Public prices have been searched twice. What is left needs data that companies or suppliers hold:

- **What synthetic dye costs food makers.** Two rival suppliers agree that natural colors cost about 10 times as much, and [IACM (March 2025)](https://iacmcolor.org/documents/2025/03/technical-challenges-and-regulatory-considerations-for-color-reformulation.pdf/) notes 3–10× higher dosage rates ("cost-in-use") alongside cold-storage and refrigeration capex. What the price ratio is multiplied by is less certain
- **A measured cost for cutting sugar outside cereal.** The center follows Chile's cereal makers. Market prices for two sugar replacements fall on either side of it
- **The price of a commercial firm fat** that is low in saturated fat. The model uses oil set with wax, which works in the lab. Real-world commercial bakery replacements predominantly use enzymatically interesterified (IE) soybean/high-oleic blends (see [AOCS](https://www.aocs.org/resource/trans-fat-replacements-in-foods/)), though bulk wholesale contract pricing remains non-public. Lower yields from low-fat cheese are not counted either
- **What equipment costs.** No public figure was found in federal analyses, a UK industry survey, RTI's reports or the trade press (though IACM 2025 highlights cold-storage/refrigeration needs for natural colors). You can add your own in the app
- **The allowance for flavor and shelf life** in low-sodium foods, which is judgment and larger than the cost of the substitute

### 4. State laws are an option

You can now [pick states](methodology.md#counting-state-laws-before-a-national-one) that already have a rule. None is picked at the start, because no statewide limit on the main dyes is clearly in force. What is left:

- **Recheck the status** when two appeals courts rule on West Virginia's ban and the Texas warning. Both were argued in December 2026
- **Let states have different lists and dates.** The option treats each state as having the national rule
- **Find how many products really leave a small state.** Vermont's 2016 label law suggests fewer than the model expects

### 5. Costs for small companies are uncertain

The model now [reports costs for four sizes of company](methodology.md#cost-by-company-size). Its share of sales for small companies [now fits both FDA and Census data](methodology.md#how-much-small-companies-sell). What is left:

- **Count the self-employed.** About 65,000 food businesses have no employees. Surveys of cottage food producers ([O'Hara et al., 2020](https://foodsystems.colostate.edu/wp-content/uploads/2020/07/aepp.13047.pdf)) show they sell overwhelmingly direct-to-consumer (farmers markets, home, community events) under state revenue caps, suggesting only a small share sell barcoded packaged food in retail stores, though exact store counts remain unmeasured
- **Find what small companies pay** for labels and ingredients compared with large ones. The model uses one price for all. A November 2026 [FSANZ expert elicitation](https://www.foodstandards.gov.au/sites/default/files/2026-11/FSANZ_SEJ_label_change_cost_model%20report.pdf) ([summary](https://www.foodstandards.gov.au/node/7339)) found experts generally estimated **higher** per-SKU label costs for smaller firms (less in-house capacity, smaller print runs, and minimum order quantities), plus 30%–50% higher expediting effort on a 2-year vs. 3-year transition and packaging write-offs for slow-moving SKUs
- **Find a small company's full cost of a finished recipe change.** A [search](methodology.md#small-companies-and-simple-changes) found only partial figures, from almost nothing to about $13,000. The model uses $29,000 for a functional change, which may be somewhat high. Halving the cost for companies under $10 million lowers the totals tested by 2% at most, and the sodium share of small companies over 3% of sales from 1.8% to 1.2%

## What is flimsy

| Input | Problem | What would help |
|---|---|---|
| What a product is worth to its owner | A judgment. Moves the dye estimate from -39% to +36%, the 2024 school rule by about half either way, and the 2026 school proposal from -52% to +68% | Profit by product type, resale prices of brands |
| How uneven sales are | From household goods in 2006 to 2015. Moves the ban and limit results by about 30% to 60% either way | Food-only sales data |
| Work shared across similar products | A judgment. Moves the dye estimate by about a fifth either way | Company or consultant accounts of real projects |
| Kind of ingredient change | Three levels, chosen by the user, or a mix. The shares in a mix are a judgment. Moves the dye estimate from $0.5B to $1.8B. [Evidence](methodology.md#how-hard-a-change-is) | A checklist: does it affect texture, safety, shelf life, taste or color? |
| Product counts | Store data suggest 660,000 packaged foods, not 362,000. That would raise the ultra-processed label from $2.5B to $4.1B. For dyes and eight other ingredients, though, the lower count came closer | Shares of store products affected by each kind of rule |
| Foods with meat | [FDA's count leaves them out](methodology.md#fdas-count-leaves-out-meat). The model adds 40,000, from 28,000 to 68,000 | A recent store count without fresh meat |
| Cured meat sold to restaurants | [Sales are pieced together](methodology.md#restaurants-and-store-delis), from $5B to $11B. The number of products is a judgment, from 2,200 to 8,800 | A distributor's or trade group's count of products |
| Yearly cost of curing without nitrite | Pieced together from a few prices. From 3% to 18% of sales. At 6% or 12.5% for cured meat, a full ban costs $1.3B or $2.5B a year | Bulk prices for celery powder and other replacements, and how much more food is thrown out |
| Sales per product, for laws without their own store data | Typical error of about 40% for eight ingredients. How much store data miss is a guess: 15%, from 0% to 33% | Store sales for more ingredients |
| How companies respond to state laws | Depends on the cost of a separate version, which is a judgment. [Vermont's label law](methodology.md#what-companies-can-do) suggests fewer products leave, and more change nationwide. West Virginia's ban costs $20M here, but would cost $1.1B if every company treated it as national | Counts of products pulled from a state after a ban |
| Sales kept after dropping a product | From peanut butter. Moves the dye estimate by 16% to 19% either way | The same study for other foods |
| Profit that competitors win | From studies of empty shelves, and price studies agree. Moves the dye estimate by about 10% either way, and tight limits far more | Sales after a product was banned or recalled |
| Sales lost to an ultra-processed label | No study of real sales. Moves the one-time cost from $2.1B to $3.8B | A study of real purchases |
| Which foods could avoid that label | A rule of thumb: at least 1 in 20 products does today | Food science evidence by food |
| School products | For milk, fries, chips and frozen desserts, mostly judgments. Sales by food are from 2009-10, scaled up by all school food service spending | Published district bids and state contracts, or a newer USDA purchase study |
| What replaces fried school foods, and who sells it | Partly checked. In New York City's purchase records, 5% of roasted and grilled chicken came from the makers of its breaded chicken. If companies kept 25% of sales, the proposal would cost $245M once. At 80%, $191M | Records from a district that stopped buying breaded foods, or from several more cities |
| Making school grain foods 100% whole grain | The largest part of the school meals estimate. 281 of 282 school breads and similar foods checked still have refined flour. The yearly cost, 4% of sales (0 to 12%), is a judgment. It comes to $72M a year. [School bids](methodology.md#yearly-costs) for both kinds of bread range from no gap to 46% | Bakery recipes, yields and costs for half and 100% whole wheat, or bids that price both for buns, pizza crust and pasta |
| Size of each brand owner | Ranked by number of products, which is only loosely tied to sales. Dyes are corrected with loan records, which moved the estimate by 7%. Sodium and ultra-processed foods [need no correction](methodology.md#whether-company-size-matters-for-other-laws). For three preservatives it would add 3% to 8% | Loan or store records for more brand owners |
| How many products have dyes | About 40,000 in 2025, [worked out four ways](methodology.md#how-many-products-have-dyes) that range from 37,000 to 44,000. Moves the dye estimate by about 10% either way | A printed total, or store data for 2026 |
| How much small companies sell | Public data point to 3% to 7% of sales, and the model uses 5% to 6%. Each product listed for a small company stands for 2.5 real ones, which is partly a judgment. At 1.5 or 3.3, the box puts 5% or 10% of them over 3% of sales | Store sales by size of company |
| Chance of failure | 25% extra work, which matches a [Belgian survey](methodology.md#how-often-projects-fail) of all innovation projects at food companies. Moves the dye estimate from $1.02B with none to $1.31B if it could reach 200% | A failure rate for recipe changes, and how much a failed one costs |
| What allergen controls cost | FDA's figure for a plant leaves out lost production, and how many products share a line is a guess. Moves the sesame estimate from $46M to $76M | What longer cleaning costs at real plants, or a survey of plants after 2023 |
| Hours to check a product for an allergen | A judgment, from 15 minutes to 2 hours. Moves the sesame estimate from $40M to $78M | Accounts from companies that checked spices and flavors for sesame |
| Hours for each step | Mostly judgments. Half to twice the hours moves the dye estimate from -15% to +23% | Review by people who have run projects |

The reported ranges cover some of these, but not the kind of change, the count of all products, or the staff hours as a whole. The app's test table now varies each of the largest ones on its own.

## What is outdated

- **RTI's costs** are from 2014, and its product counts from 2012. The expanded method no longer uses the costs, but it still uses RTI's mix of firm sizes, and its deadline multipliers as an upper limit.
- **Product turnover and sales patterns** end in 2015, before the pandemic and recent inflation.
- **Pledges and state laws** change often. The dye pledge list is from October 16, 2026, which was still FDA's latest version on January 1, 2027.
- **USDA's product file** is reissued regularly. The model uses the October 2026 release.

## What needs deeper research

1. **When companies change labels.** Three label rules now show that most labels change late. Package photos show 61% of label changes came with no visible change to the front. What is unknown is what those cost, and how many were folded into routine reprinting. FDA says labels are redone every two to five years, which suggests about 16% of national brands have no planned change within 36 months. The model now uses that instead of FDA's 0%. A direct count of how often companies relabel would settle it. [RTI's 2015 labeling report](https://downloads.regulations.gov/FDA-2016-N-2527-2681/content.pdf) and the November 2026 [FSANZ label cost elicitation](https://www.foodstandards.gov.au/sites/default/files/2026-11/FSANZ_SEJ_label_change_cost_model%20report.pdf) are worth checking on this. If all cost the full amount, even those changed on time, the ultra-processed label would cost $3.0B, not $2.5B. [Evidence](methodology.md#when-companies-change-their-labels) The same question matters more for recipes: companies finish them late, but whether they rush, and what that costs, is unknown. If 60% were rushed, the sodium scenario would cost $1.8B, not $1.5B. [Evidence](methodology.md#when-companies-change-their-recipes)
2. **What reformulation actually cost, after the fact.** Trans fat, UK salt and sugar targets, Chile, Mexico and Canada are the best places to look. A review of 28 rules, many of them on pollution and worker safety, found total costs were [overestimated for 14 and underestimated for 3](https://econpapers.repec.org/RePEc:wly:jpamgt:v:19:y:2000:i:2:p:297-322).
3. **Food safety.** Salt, sugar and preservatives keep food safe. Removing them can require new safety testing, shorter shelf life or refrigeration. The [nitrite case](methodology.md#testing-the-model-on-nitrites) now counts this roughly. Sodium does not yet. For HACCP reassessment hours, USDA FSIS's [breaded stuffed chicken CBA](https://www.fsis.usda.gov/sites/default/files/media_file/documents/NRTE_Stuffed_Chicken_CBA_FSIS-2022-0013.pdf) cites 30 hours for small plants and 60 hours for large plants (range 15–90 hours).
4. **Lost sales when taste changes.** [One study](sources.md) (Lee, Tuchman and Wang, 2025) found little change in sales after most recipe changes, but companies chose those changes. Evidence on forced ones is missing. For nitrite in bacon, USDA's [1970s studies](methodology.md#what-older-studies-found) put hog farmers' lost sales at about $3B in today's dollars.
5. **Restaurants, cafeterias and store bakeries,** which RTI leaves out. No cost per recipe was found. Only the nitrite cases count meat made for restaurants.
6. **Imports and ingredient suppliers.** Suppliers of a banned ingredient lose sales, and sellers of its replacement gain.
7. **Shortages when a whole industry changes at once,** in ingredients, laboratories and staff. One comment on the trans fat ban said replacement oils would need [at least three years](https://www.govinfo.gov/content/pkg/FR-2015-06-17/html/2015-14883.htm) to scale up.

## New ideas

**Done:** [any number of overlapping laws, with different deadlines](methodology.md#overlapping-laws), what lining up label dates would save, [notes on likely swaps](methodology.md#what-companies-may-use-instead), and [break-even benefits](methodology.md#cost-to-society).

**Left out on purpose:** [smaller servings and paying a fee](methodology.md#responses-the-model-leaves-out). Neither is a real way out under the laws tested here.

- **Overlap with state laws and school rules.** Only national bans and limits can be combined
- **When a state rule becomes a national one.** The app shows how this changes as more states join. The model still has each company decide alone. Add large stores that refuse products they cannot sell everywhere
- **Outside review.** Invite food scientists and economists to challenge the assumptions in public, on the repository

## Next test cases

**No more work on dyes for now.** What is left there moves the total by 10% or less, or needs data that are not public. Dyes, school meals, sodium, BHA, BHT and TBHQ, nitrites, and allergens exercise only part of the model. The [school law on ultra-processed foods](methodology.md#testing-the-model-on-ultra-processed-school-foods) was the last case on this list, and is now done. It should be rerun when California says which foods are "of concern", due by June 1, 2028.

The federal [draft definition of ultra-processed food](https://www.traceone.com/resources/plm-compliance-blog/proposed-us-ultra-processed-food-definition-formulas) is open for comment into early 2027. Published closing dates disagree, from January 4 to February 4. The label case should be rerun if the final version differs, and so should the school meals case after USDA's final rule. Its comments close February 2, 2027.

**To rerun:** Canada, when surveys of products after January 2026 are published.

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

A [rough first version](methodology.md#cost-to-society) is done and kept apart from the cost to industry. It separates real costs from money that changes hands, shows who pays, and gives the benefits needed to break even. Next:

1. **What shoppers lose when a product disappears.** The weakest figure. It needs estimates by food, and evidence on what stores put in the empty space
2. **Price increases by food,** and the small loss when people buy less
3. **Government costs,** such as enforcement. None was found for the specific bans here; for warning-label monitoring benchmarks, [Lee et al. (2024)](https://pmc.ncbi.nlm.nih.gov/articles/PMC10841536/) review federal and state compliance monitoring estimates ranging from $0.5M/yr (added-sugar labels) to $4.5M–$8.7M/yr (50–100 state FTEs plus 2 FDA FTEs) and up to ~$20M/yr
4. **Suppliers** that lose or gain sales
5. **Benefits.** Health effects belong in a separate module with their own evidence review

## Smaller fixes

- Fiber would need a minimum, not a maximum. No law in view sets one for packaged food, so it was not built. Trans fat was not added either, because few labels still show any
- Weight FDA's average targets by sales, if public sales data turn up
- Separate costs for simple and complex foods would close two known gaps. No public source says how many products are in each group, or how their costs differ outside RTI's model, so the model [keeps an average](methodology.md#comparison-with-published-figures)
- Replace school milk and yogurt judgments with district bids. [Park Hill, MO](https://boe.parkhill.k12.mo.us/attachments/bf23e34e-3247-47c3-83a1-d23104a9ee23.pdf) and [Northern Tioga, PA](https://www.ntiogasd.org/wp-content/uploads/2025/05/NTSD-Milk-Bid-25-26.pdf) post quantities by flavor. A Minnesota district's [July 2026 minutes](https://content.myconnectsuite.com/api/documents/2c0113345bf2490b835d3f52e7ff9d74.pdf) price a half pint of 1% chocolate milk at $0.42, and white at $0.41. Single districts do not show the national market, and the whole 2024 rule costs $12M, so this is low priority
