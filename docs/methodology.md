# Methodology

## The calculation

For each product category:

    one-time cost = formulas × cost per formula + products × cost per label
    yearly cost   = sales of the affected products × added cost as a share of sales

**Products affected.** For an ingredient ban, the model reads ingredient lists in USDA FoodData Central and finds the share of products in each category that declare a restricted ingredient. It uses products posted since 2023. That share is applied to a count of products in ten categories: FDA's 322,326, plus about 40,000 [foods with meat](#fdas-count-leaves-out-meat). For dyes, the result is then scaled by about 0.77 to match products actually sold in 2025 ([how](#how-many-products-have-dyes)), and spread across categories as in USDA's file. In that file, candy, gum and chocolate are 31% of dyed products, close to the 33% in 2025 store data. FDA's counts would put 58% in candy and desserts. Alcohol, supplements, infant food and unprocessed food are left out.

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

The table applies to the FDA method. The expanded method keeps the category factors and part of the deadline factors ([how much](#what-a-short-deadline-costs)), but builds the cost itself [step by step](#the-core-cost).

**Cost per label.** A label change costs far less if it can wait for a planned redesign. FDA publishes the share that cannot wait at 12 and 36 months. The model uses a square-root curve that passes through those points. The expanded method raises FDA's figure where it looks [too low](#how-often-labels-change-anyway).

**Uncertainty.** The model runs 10,000 simulations. Errors in unit cost are shared across all products in a simulation, because if FDA's average is too high, it is too high everywhere. Drawing errors separately for each product would make the range far too narrow.

## Two methods

**FDA method.** Every affected product is reformulated, and every formula costs the full amount. This follows RTI's assumptions.

**Expanded method.** Makes the thirteen changes below (plus the logit adjustment for fewer rivals, counted under Competitors), and adds [yearly costs](#yearly-costs).

## Where the model departs from RTI

RTI's costs come from a panel of seven industry experts, mostly set at a two-day meeting in May 2014. They are structured expert opinion, not records of actual projects. The report does not describe a check against real project costs. That is a reason to use it as a starting point and test each piece.

The last column shows what the dye ban's one-time cost ($1.2B) would be without each change.

| RTI's assumption | Problem | Expanded method | Without it |
|---|---|---|---|
| The average reformulation costs $0.53 million (2024 dollars). | Figures from outside RTI's panel are mostly lower, and some of RTI's hours are hard to defend. See [below](#the-core-cost). | *Costs built up step by step.* Adds up hours, pay and bought-in costs for seven steps. | $1.9B |
| Every formula costs the full amount. The report notes that savings from reformulating several products at once are "not estimated in the model." | Products come in families. For dyes, each company has 4.7 affected formulas in a food group on average. The model works this out from USDA's file for any ban or limit. | *Shared work.* Each step has its own share that repeats for a further formula, from 10% for deciding how to respond to 100% for records. Overall, a further formula costs about 60% of the first. The shares are judgments. | $1.4B |
| Every firm from $1M to $500M in sales pays the same. | Cost jumps 9 to 23 times as a firm crosses $1M. A $2M company would spend more than half its yearly sales on one major reformulation. | *Firm sizes.* Firms from $1M to $10M get their own cost, about half of a larger medium firm's. | $1.2B |
| Every affected product is reformulated, unless the user says otherwise. | A company will not spend more on a product than it is worth. | *Product exit.* Compares each product's cost with its expected profit. If the cost is higher, the product is dropped and the lost profit counted. | $3.1B |
| Profit on a dropped product is lost, if it is counted at all. | Shoppers mostly buy a competitor's product instead. | *Competitors.* Only the profit that no competitor wins is counted. See [below](#profit-that-competitors-win). | $1.7B |
| Any product can be reformulated. | Some foods cannot meet a tight limit on salt, sugar or fat. | *Technical limits.* Products too far from what similar foods achieve cannot be fixed. This applies only to nutrient limits. See [below](#products-that-cannot-meet-a-limit). | $1.2B |
| All products on sale today will still be on sale at the deadline. | About 9% of household products leave the market each year. | *Turnover.* Products due to be retired cost nothing. They are taken to be the lowest sellers, so this mainly lowers the count of dropped products. | $1.2B |
| A required change can rarely be combined with one already planned. | About 4% of recipes change each year anyway. | *Planned changes.* Part of the cost is saved for those recipes. See [below](#recipe-changes-already-planned). | $1.2B |
| Companies face no lasting costs. | New ingredients can cost more every year. | *Yearly costs in the choice to keep a product.* A yearly cost the company cannot recover makes a product worth less. | $1.3B |
| A company can only reformulate, or drop the product if the user says so. | Companies also make separate versions, add warnings, or keep sales on their other products. | *Other responses.* See [below](#what-companies-can-do). | $1.4B |
| With two years' notice, national brands fold every new label into a planned redesign. | FDA also says labels are redone every two to five years, so some have no redesign due in time. | *Redesign cycle.* At 24 months, 39% of national brands' labels cost the full amount. At 36 months, 16%. See [below](#how-often-labels-change-anyway). | $1.2B |
| Companies use the whole period they are given. | Many labels are changed later than an even pace would put them. | *Late labels.* 0% to 60% of labels, most likely 30%, are done in a hurry in the last year. See [below](#when-companies-change-their-labels). | $1.2B |
| Affected products are spread across companies in the same way as all products. | Small companies use synthetic dyes less. The biggest have already pledged to stop. | *Makers of affected products.* Counts which sizes of company make them. See [below](#cost-by-company-size). | $1.2B |

The firm-size and turnover changes barely move the total, because they mostly affect products that sell little. Some of the others matter more for other laws. Without the other responses, West Virginia's ban would cost $27M instead of $20M.

### The core cost

Everything rests on the cost of changing one recipe. The expanded method builds it from seven steps. This is a functional ingredient change at a firm with $10 million to $500 million in sales, in 2025 dollars, with no deadline rush:

| Step | Staff hours (low, likely, high) | Pay and overhead per hour | Bought-in costs (low, likely, high) | Basis |
|---|---|---|---|---|
| Decide how to respond | 10, 30, 100 | $137 | none | An Australian [cost study](https://www.foodstandards.gov.au/sites/default/files/food-standards-code/proposals/Documents/P293%20Health%20Claims%20FAR%20Attach%2011%20FINAL.pdf) allowed 5 management days and half a day of legal advice |
| Manage the project | 40, 120, 400 | $91 | none | Judgment |
| Develop the recipe | 80, 250, 1,000 | $76 | none | Development prices at [Oregon State](https://foodsci.oregonstate.edu/foodsci/food-industry-services), turned into hours |
| Shelf-life, safety and lab tests | 20, 80, 500 | $70 | $2,500, $8,000, $40,000 | A [vendor's price guide](https://labs.addjoi.com/guide/beverage-formulation-cost/). Hours are judgment |
| Taste tests | 5, 20, 60 | $88 | $0, $10,000, $45,000 | Oregon State prices. Hours are judgment |
| Plant trials | 24, 100, 1,200 | $61 | $5,000, $15,000, $50,000 | Oregon State prices and the vendor's guide, [checked against Census plant data](#lost-production). Hours are judgment |
| Update records | 2, 16, 160 | $67 | none | [FDA](https://www.govinfo.gov/content/pkg/FR-2019-04-19/html/2019-07929.htm) estimated 1 hour per product to keep records for new nutrition labels |

The likely values add up to about $98,000, including the extra rounds described below. The model's median is higher, $137,000, because each step can overshoot by more than it can fall short. Easy and major changes have their own hours and prices. The app lets you change any of them, and `reformcost <policy> --steps` prints them.

**Most of the hours are judgments.** They are informed by prices and descriptions of real projects, but no public source gives hours for each step. That is the main weakness of this approach. Its advantage is that anyone who has run a project can see a number and say it is wrong.

- *Pay* is the [Bureau of Labor Statistics](https://www.bls.gov/oes/) average for each job in food manufacturing in May 2025, doubled for benefits and overhead. Doubling is FDA's convention.
- *Recipe hours* come from prices. Oregon State charges $7,500 to $30,000 for a standard development project. The [University of Minnesota](https://fscn.cfans.umn.edu/research/pilot-plant) charges up to $111 an hour for pilot plant staff. Together those imply roughly 70 to 340 hours.
- *Extra rounds.* Recipe work, tests and trials get 0 to 100% more work, most likely 25%, for projects that fail or start again. [Why 25%](#how-often-projects-fail).
- *Firm size.* Costs scale by 0.3 for firms under $1 million, 0.5 up to $10 million, and 2 above $500 million. The smallest firms run no paid taste tests. Australia's figures put a large firm at 1.5 times a medium one. RTI puts it at 2.4 times. [How this compares with what small companies report](#small-companies-and-simple-changes).
- *Records.* RTI gives a medium firm 960 hours for this step. The likely value here is 16, and the high end is 160. Even ten times the hours would raise the dye estimate by only 6%.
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

**This is a check, not proof.** No hour or price was adjusted to match these figures. But they were known when the hours were chosen, and the Australian ones helped set the scaling by firm size. The list covers easy and functional changes. [Major changes](#major-changes) are checked separately below.

The model may be too low for the biggest projects. In the UK survey, some large firms reported £1 million to £5 million a project, which is near or above the top of the range here.

Two other checks agree:

- In the UK survey, indirect costs, mainly staff time, "make up around half the total cost." Here staff time is 58% for a functional change. A federal survey of food makers' research spending [gives 50% to 57%](#what-companies-reported-themselves).
- The food scientists and technicians in food manufacturing could do the work. If 9% of formulas were new each year, about 600 of their hours would be available for each one. The model uses about 500 for a functional change.

Where the figures come from:

- *Australia and New Zealand.* The food regulator [published](https://oia.pmc.gov.au/sites/default/files/posts/2026/10/Publish%20Version%20-%20P1067%20SD3%20Consultation%20Regulation%20Impact%20Statement.pdf) costs of A$30,500, A$243,000 and A$370,900 for "substitution of a minor functional ingredient for a food of medium complexity" (Appendix B). The label for this change is RTI's own category name, and the regulator commissioned a report from FoodSouth in 2025, which was not found. So this looks like RTI's framework with new local numbers, not a fully separate method.
- *Canada.* From an [industry consultation](https://gazette.gc.ca/rp-pr/p2/2022/2022-07-20/html/sor-dors168-eng.html). Its companies are smaller, and a product line can cover several products.
- *Trans fat.* FDA [cites](https://www.fda.gov/media/170845/download) a producer that spent "$25 million for 187 product lines, or $134,000 per product" in under a year. The source is a report on a 2006 conference, so this treats the figure as 2007 dollars. The mix of easy and functional changes is assumed.
- *Infant formula.* The regulator used [A$200,000 per product](https://www.foodstandards.gov.au/sites/default/files/2026-05/P1066_Supporting%20Document%205%20-%20Preliminary%20consideration%20of%20costs%20and%20benefits.pdf) and says "a number of submitters" supported it. One said its own cost would be higher.
- *UK.* The British Retail Consortium gave the food regulator [£25,000 per product line](https://researchonline.gcu.ac.uk/ws/files/3796757/UK_Salt_Paper_resubmission_2_with_tables_H._Mason_.pdf) for cutting salt. This is reported secondhand.

RTI's own [2002 model](https://www.foodrisk.org/files/reformulating_cost_FR.pdf) put a functional change at $85,719, or about $153,000 today. RTI's 2026 report for the candy industry [is quoted](https://www.confectionerynews.com/Article/2026/09/01/us-food-dye-phase-out-puts-natural-color-supply-chain-under-pressure/) as saying that replacing dyes costs $50,000 to $500,000 a product. The model's medians, $63,000 for a company with $1 million to $10 million in sales and $314,000 for the largest, sit inside that.

Company figures may leave out staff time. Companies giving figures to a regulator also have a reason to report high costs, not low ones.

#### Major changes

A major change replaces a main ingredient or makes a large cut in sugar. The model's median is $323,000 for a medium firm ($154,000 to $709,000) and $727,000 for a large one ($308,000 to $1.7M). These are the outside figures found, in 2025 US dollars:

| Source | Published figure | Against the model |
|---|---|---|
| [Cost study](https://www.foodstandards.gov.au/sites/default/files/food-standards-code/proposals/Documents/P293%20Health%20Claims%20FAR%20Attach%2011%20FINAL.pdf) for Australia's food regulator, 2008, a "large reformulation" | $150,000 to $180,000 | About half the medium firm's median |
| [School food manufacturer](https://rollcall.com/2026/03/18/defining-ultraprocessed-could-spur-research-school-lunch-rules/), 2026, passing on figures it heard | $250,000 to more than $1M | Covers both medians |
| Advocacy group, [quoted by USDA](https://www.govinfo.gov/content/pkg/FR-2024-04-25/html/2024-08098.htm) in its 2024 school meals rule | As much as $790,000 | Near the large firm's median |
| US [snack trade group](https://downloads.regulations.gov/FDA-2014-D-0055-0429/attachment_1.pdf) to FDA on sodium, 2016 | $660,000 to $920,000 | Near the large firm's median, two to three times the medium firm's |
| [UK industry survey](https://www.fdf.org.uk/fdf/resources/publications/reports/operational-realities-of-healthier-product-innovation/), 2026, some large firms | $1.3M to $6.6M | Mostly above the large firm's range |
| [RTI's 2002 model](https://www.foodrisk.org/files/reformulating_cost_FR.pdf), a major ingredient. Not an outside check | $470,000 ($160,000 to $1.2M), of which $125,000 is market tests | Between the two medians |

**The model sits between the cost study and the industry's own figures.** The hours and prices were not changed, because the evidence points both ways and none of it is a record of what projects cost:

- *The cost study is itemized but old.* It allows A$142,920 to develop and test a new recipe for a product selling A$5 million a year. Two ways of converting that give the range above. It also lists A$388,000 for marketing, most of it advertising, which is left out here. With that and a few smaller items, the total would be $590,000 to $690,000. The model already uses this study for the time spent deciding how to respond, so the check is not fully independent.
- *The industry figures are statements, not accounts.* They come from groups with a reason to report high costs. Most do not say what is included, and "as much as" gives a maximum. The snack group was passing on another trade group's estimate, which counts packaging and consumer research. Its letter blocks automated reading, so that figure was read in search results. It is about salt, and the model counts salt cuts of up to 40% as functional changes, at $137,000 for a medium firm. Against that, the gap is wider.
- *Large projects can cost much more.* A UK biscuit maker spent [£6 million](https://www.talkingretail.com/products-news/crisps-snacks/united-biscuits-reduces-saturated-fat-by-50-on-three-mcvities-ranges-09-12-2008/) to halve the saturated fat in three products in 2008, including advertising. The UK survey describes a £13 million factory investment to change one snack brand. This cost leaves out advertising and equipment.

Some health studies use far lower figures. An Australian [study of salt limits](https://www.thelancet.com/journals/lanpub/article/PIIS2468-2667%2824%2900219-6/fulltext) assumed A$20,290 a product for major changes, or about $13,000. That was read in search results, which do not show where it came from. It is also far below the A$243,000 that Australia's food regulator uses for a smaller change at a medium firm, so it is not used here.

**If major changes cost twice as much,** the totals would rise by about a fifth. Labels and most lost profit stay the same, and companies would drop more products instead of changing them:

| Case | Now | Major changes at twice the cost |
|---|---|---|
| 2026 school meals proposal | $233M | $277M |
| 2024 school yogurt and milk limits | $12M | $15M |
| Nitrite ban, any source | $1.5B | $1.8B |

The school cases may be low. Most school recipes cost about $250,000 to $300,000 each in the model, near the bottom of the school manufacturer's range. RTI's figures for a major change are about four times the model's.

#### What companies reported themselves

This looked for companies' own figures in comments on FDA and USDA rules, in Federal Register notices, court records, financial filings, other countries' rule analyses and the trade press. **The dollar figures do not show the model is wrong. Most reported staff hours are lower than the model's, but that hardly changes the totals.**

**Staff hours.** Two large companies gave totals for taking trans fat out of their products in the 2000s:

| Source | Reported | Per product |
|---|---|---|
| [Large packaged food company](https://foodnavigator.com/Article/2005/12/23/Kraft-slashes-trans-fats-in-time-for-labeling-deadline), 2005 | More than 100,000 "people-hours" for about 650 products | About 154 hours |
| [Large snack company](https://www.aocs.org/resource/trans-fat-replacements-in-foods/), cited from a 2007 paper | 7,200 "man hours" for 187 products | 39 hours |
| [One famous cookie](https://www.foodprocessing.com/product-development/rd/article/11371574/regulatory-compliance-how-food-processors-removed-trans-fats-ahead-of-deadline), part of the first company's work, reported in the press | 30,000 hours and 125 plant trials over two years | 30,000 hours |
| [Industry figures for tortilla chips](https://www.govinfo.gov/content/pkg/FR-1999-11-17/html/99-29537.htm), used by FDA in 1999 | 5,000 hours | 5,000 hours |

The 100,000 hours were the company's "research and development teams alone," according to [its press release](http://www.bantransfats.com/transfatnews.html), reposted by a campaign group. The closest match in the model is the recipe and testing steps. For a large firm, with half the changes easy, half functional and three similar recipes sharing work, those take about 490 hours a product (190 to 1,310). **That is about three times the 154 reported.** Counting every step, the model uses about 940.

These totals were given to show how hard the company had worked, so they are unlikely to be too low. But nobody says what was counted, and both cases changed one kind of fat across many products, which shares more work than most bans would. The last two rows show that a single hard product can take far more.

Governments have used figures at both ends:

| Source | Hours per product | Where they came from |
|---|---|---|
| Australia's medicines regulator, [2020](https://oia.pmc.gov.au/sites/default/files/posts/2020/09/ris_-_sports_supplements_-_final_.pdf), sports foods | 16 for a simple change, 36 for a complex one | "Industry stakeholders estimate" |
| Australia's food regulator, [2025](https://www.foodstandards.gov.au/sites/default/files/2025-03/P1056%20SD5%202nd%20CFS%20Analysis%20of%20Costs%20and%20Benefits.pdf), citing the same consultant's report | 56 for a complex change | "Interviews with industry stakeholders." The two agencies give different hours and the report itself was not found |
| [EU trans fat study](https://food.ec.europa.eu/system/files/2019-04/fs_labelling-nutrition_transfats_is-study-report.pdf), 2018 | 20 for fresh baked goods, 100 for complex foods | The authors' assumption. They add that "a small proportion may demand hundreds of hours" |
| [FDA's "healthy" rule](https://www.fda.gov/media/184576/download), 2024, from RTI's model | 112 for a small company, 3,876 for a medium one, 9,708 for a large one | "Discussions with manufacturers." This covers only planning, project management and records |

The model's recipe step alone takes a medium firm about 60 hours for an easy change and 250 for a functional one. All steps together take about 220 and 970. That is above the Australian and EU figures, which seem to leave out plant work and testing, and far below RTI's. For the tasks FDA lists, the model uses about 170 hours for a functional change at a medium firm, not 3,876.

**Staff share of the cost.** The snack company's figures imply that staff time was a few percent of its cost. Better evidence says it is usually a third to a little over half:

| Source | Staff share |
|---|---|
| [Federal survey](https://ncses.nsf.gov/pubs/nsf25354/assets/data-tables/tables/nsf25354-tab010.pdf) of research and development by US food makers, 2023 | 57% |
| [Same survey, 2022](https://ncses.nsf.gov/pubs/nsf24335/assets/data-tables/tables/nsf24335-tab010.pdf) | 50% |
| [UK industry survey](https://www.fdf.org.uk/fdf/resources/publications/reports/operational-realities-of-healthier-product-innovation/), 2026, indirect costs, mainly staff | About half |
| Industry figures for tortilla chips, as [FDA broke them down](https://www.govinfo.gov/content/pkg/FR-2005-09-29/html/05-19511.htm) | 34%: $150,000 of $440,000 |
| **This model** | 67% for an easy change, 58% for a functional one, 62% for a major one |

The survey covers all research and development, not only recipe changes, and staff pay there includes stock awards. It also gives a check on pay. Food makers spent $3.3 billion on about [23,000 full-time research staff](https://ncses.nsf.gov/pubs/nsf25354/assets/data-tables/tables/nsf25354-tab052.pdf), or about $70 an hour. The model uses $76 for recipe work, which includes overhead.

**Dollars.** Converted to 2025 dollars:

| Source | Reported | In 2025 dollars | Against the model |
|---|---|---|---|
| The same [snack company](https://www.fda.gov/media/170845/download) | $134,000 a product | $200,000 | Close: $190,000 for a large firm |
| [Ingredient supplier to FDA](https://www.regulations.gov/comment/FDA-2006-P-0033-0034), 2011, on adjusting products to keep a health claim | $60,000 a product, for about 300 products | $85,000 | Between an easy and a functional change at a medium firm, $29,000 and $137,000 |
| [Industry figures for tortilla chips](https://www.govinfo.gov/content/pkg/FR-1999-11-17/html/99-29537.htm), used by FDA in 1999 | $440,000 a product, of which $100,000 is market testing | $800,000 | Above the large firm's range for a functional change, $133,000 to $723,000 |
| Frozen [pizza](https://www.regulations.gov/comment/FDA-2013-N-1317-0189) and [food](https://www.regulations.gov/comment/FDA-2013-N-1317-0166) trade groups to FDA on trans fat, 2014 | Testing "upwards of $500,000 for any given alternative" | $670,000 | Much higher, for testing alone. It says what testing can cost, not what it usually costs |
| [Frozen meal brand to FDA](https://www.govinfo.gov/content/pkg/FR-2003-02-20/html/03-4100.htm) on sodium, before 2003 | Early testing "well over $1 million" | More than $1.7M | Covers a brand, not a recipe |
| [Dairy trade group to FDA](https://www.regulations.gov/comment/FDA-2017-N-5094-0040), 2018 | "One reformulation of a major brand can cost over $5 million" | More than $6.3M | Same |
| [Snack maker in the UK](https://www.foodmanufacture.co.uk/Article/2026/06/19/mondelez-ceo-warns-shaky-uk-regulations-threaten-future-investment/), 2026 | £40 million to meet rules on fat, sugar and salt | About $53M | Number of products not given |
| [Soft drink company's audited accounts](https://www.agbarr.co.uk/media/zw1gvhlv/annual-report-and-accounts-fy-2017_18.pdf), UK, year to January 2018 | £1.4 million to cut sugar across nearly its whole range, £0.5 million of it discarded stock | About $2.3M | Number of recipes not given. The company set it apart because it "significantly exceeded" normal recipe spending |
| [Cereal and snack companies](https://www.foodstandards.gov.au/sites/default/files/food-standards-code/applications/Documents/A1101%20Commencement%20of%20dietary%20fibre%20claim%20provisions%202CFS.pdf), Australia, 2014 | A$50,000 for 12 products, to keep a fiber claim | About $5,000 each | Well below an easy change, $29,000. The regulator calls it a "partial cost" |

FDA used the $440,000 figure for years. In [2003](https://www.govinfo.gov/content/pkg/FR-2003-07-11/html/03-17525.htm) it noted that "no comments contradicted" it or offered a better one.

**Filings say little.** US food companies' filings warn that recipe changes could raise costs, but almost none gives an amount. One diet food company's profit margin fell by [2.2 percentage points](https://finviz.com/news/407684/medifast-announces-third-quarter-2026-financial-results) in a quarter with $89 million in sales, from "costs to reformulate" one product line. That is about $2 million. Its [release a year earlier](https://businesswire.com/news/home/20251103877853/en/Medifast-Announces-Third-Quarter-2025-Financial-Results) said 1.8 points, or $1.6 million, and called it a reserve. Neither says how many products were in the line.

**Labels.** Bakers told FDA in 2017 that new nutrition labels cost [$250 to $6,000](https://www.regulations.gov/comment/FDA-2012-N-1210-2097) each, or $320 to $7,700 today. A large grocer said [about $2,000](https://www.regulations.gov/comment/FDA-2012-N-1210-0398) in 2014, or $2,700. The model uses about $840 for a label folded into a redesign and $7,600 for one that is not, which fits.

In a [2014 court case](https://www.courtlistener.com/docket/4408485/docket/) over Vermont's label law for genetically engineered food, three food makers that gave statements for the state reported of $300 to $400, $500, and $500 to $1,950 for each package change, or $400 to $2,600 today (opinion of April 27, 2015, footnote 7). These companies had a reason to report low costs, and one of them was describing a change of four to six words. The companies fighting the law called its costs "significant" but "difficult or impossible to quantify." So the model's low figure fits a simple change that can wait, and its high figure is well above theirs.

In a [2025 case](https://www.courtlistener.com/docket/72001665/docket/) over a Texas warning label, trade groups gave sworn statements. The grocers' group said the average cost "could be as high as $9000-$10,000 per label, depending on the extent of the redesign required." That is above the model's $7,600 for a label done in a hurry. It also said reformulating takes "anywhere from 9–20 months." The drinks group put a new label at "approximately 6-9 months," and said the whole change would "collectively run several million dollars" for its members. The candy group said companies "might order a year's worth of label inventory at a time." These groups had a reason to report high costs, and most amounts were given as "as high as," not typical.

**Court records.** One other case gave amounts. A [food coloring maker](https://www.courtlistener.com/docket/72183287/docket/) with 18 workers told a court in 2025 that a state dye ban would strand over $2 million of equipment and over $1 million of bottles. It sells colors, not food, so this is not a cost per recipe. In the model, [equipment](#equipment) is a separate setting and is not in the totals.

**A parallel outside food.** In 1998 the Environmental Protection Agency [compared](https://www.govinfo.gov/content/pkg/FR-1998-09-11/html/98-22659.htm) its own estimate for changing a paint formula, $250,000, with costs reported in public comments. Figures ran from $576 to $272,000, with a mean of about $87,000 in 1991 dollars, counting its own estimate as one of them. It concluded that it had "significantly overstated the average cost." A few hard products can make the typical one look expensive.

**What this means for the model.** Nothing was changed. The model probably uses somewhat too many staff hours and somewhat too little outside spending. But if the cost per product is about right, the split between them barely matters:

| Case | Now | 15% fewer hours, 15% more outside spending | Half the hours, 60% more outside spending |
|---|---|---|---|
| Dye ban | $1.20B | $1.20B | $1.22B |
| Preservative ban | $474M | $471M | $477M |
| Nitrite ban, any source | $1.52B | $1.50B | $1.49B |
| 2026 school meals proposal | $233M | $230M | $226M |
| 2024 school yogurt and milk limits | $12M | $12M | $12M |

The middle column puts the staff share of a functional change near 50%, the last near 30%. Neither moves a total by more than 4%. An earlier version of this table was wrong: in three of the steps it raised the spending but did not cut the hours.

The split would matter only if the hours are too high and the outside spending is right. Then the cost per product is too high as well. Cutting only the hours to a fifth would lower the cost for a large firm from $190,000 to $109,000 a product, well under the $200,000 the snack company paid. These are the totals with fewer hours and nothing else changed:

| Case | Now | Half the hours | One-fifth of the hours |
|---|---|---|---|
| Dye ban | $1.20B | $1.02B | $0.89B |
| Preservative ban | $474M | $394M | $338M |
| Nitrite ban, any source | $1.52B | $1.33B | $1.19B |
| 2026 school meals proposal | $233M | $208M | $188M |
| 2024 school yogurt and milk limits | $12M | $10M | $9M |

So even a large error in the hours lowers the totals by 19% to 29%, which is well inside the ranges shown.

**Limits of this search.** It was repeated more widely in January 2027. All 89 USDA notices and 330 FDA, trade and environmental notices that a Federal Register search returned for reformulation were scanned for amounts and hours. USDA's gave one reported cost, already used [above](#major-changes). A search of court opinions and filings found no company's hours for a recipe.

Gaps remain. The comment website blocks automated reading of letters, so comments marked regulations.gov were read only as search excerpts, and its search limit ran out before USDA's comments could be checked. The Vermont companies' sworn statements are not free to read, so their figures come from the court's opinion. Companies commenting on a rule have a reason to report high costs. No source is an accounting of hours and spending for a set of finished recipe changes, which is what would settle this.

#### Small companies and simple changes

These two costs rest on the least evidence, so they were checked on their own in January 2027. A small company here sells under $1 million a year. A simple change swaps an ingredient that does little in the recipe.

**Small companies.** The model's median for a functional change is $29,000 ($11,000 to $76,000), and $6,400 ($2,400 to $17,000) for an easy one. In 2025 US dollars:

| Source | What it says | Against the model |
|---|---|---|
| A small US cookie bakery, [2017](https://www.atlasobscura.com/articles/berger-cookie-baltimore-health-regulations) | "I have spent $10,000 trying to get this worked out," after about a year of failed trials without trans fat. About $13,000 today | Low end of a functional change, but the work was not finished. Its sales are not given |
| A small Austrian bakery, in an [EU study](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX%3A52019SC0162), 2018 | Costs "were minimal." Its supplier carried them, and "only a few man hours were needed" | Below the range |
| [Scottish grants](https://www.fdf.org.uk/wales/fdf/news-media/press-releases/2025/scottish-food-producers-awarded-funding-to-make-their-recipes-healthier/) for companies with fewer than 250 employees, 2025 | Up to £5,000, and applicants "must provide at least 50% of the total project costs." A full grant means a project of at least $13,000 | Near the low end of a functional change |
| [Earlier rounds](https://www.fdf.org.uk/globalassets/resources/case-studies/fdf-scotland/reformulation-case-study-compilation.pdf) of the same grants | About £1,100 to £4,200 a company on average. If the same rule applied, projects cost at least $3,000 to $11,000 | Between an easy and a functional change |
| [UK industry survey](https://www.fdf.org.uk/fdf/resources/publications/reports/operational-realities-of-healthier-product-innovation/), 2026 | Four of the five small and mid-size companies that answered put a project below £50,000, or $66,000 | Fits, but it is a wide bracket |

**Why small companies can pay less.** Canadian officials told the [EU study](https://food.ec.europa.eu/system/files/2019-04/fs_labelling-nutrition_transfats_is-study-report.pdf) that small companies tended "to copy these reformulated products rather than spending money on their own research and development." The EU also expected many to switch by "accepting alternative ingredients developed by their suppliers." The US bakery's problem ended the same way: its [fudge supplier](https://www.overlawyered.com/2017/11/baltimore-cookie-drama-two-acts/) had already replaced the fat. Against that, the head of Canada's baking association said small companies' costs "were not out of line with those of larger producers."

**Simple changes.** The model's median for a medium company is $29,000 ($12,000 to $61,000):

| Source | What it says | Independent of RTI? |
|---|---|---|
| [FDA on trans fat](https://www.fda.gov/media/170845/download), 2023 | About $50,000 for "a relatively simple ingredient substitution," before updating for inflation | No, from RTI's model |
| [FDA on brominated vegetable oil](https://www.fda.gov/media/179832/download), 2024 | About $106,000, though replacements "have been in place for decades" | No, from RTI's model |
| [RTI for FDA](https://www.foodrisk.org/files/reformulating_cost_FR.pdf), 2002, a "noncritical minor" change | $39,790 ($9,305 to $81,927) a formula, or about $71,000 ($17,000 to $146,000) today. No plant trial or safety test | No, RTI's own |
| [Cost study](https://www.foodstandards.gov.au/sites/default/files/food-standards-code/proposals/Documents/P293%20Health%20Claims%20FAR%20Attach%2011%20FINAL.pdf) for Australia's food regulator, 2008 | A small reformulation costs "approximately 50 per cent" of a large one. Half of its [recipe cost](#major-changes) is $75,000 to $90,000 today. It does not say what counts as small | Yes, from talks with companies |
| [A large family bakery in Chicago](https://www.chicagobusiness.com/article/20070106/ISSUE01/100027053/fearing-a-fat-ban-bakers-mix-it-up), 2006 | $40,000 to $50,000 to take trans fat out of its muffins and cookies, or $64,000 to $80,000 today. That covers several products. Read only in a search excerpt | Yes, one company's estimate |
| [Canada's supplemented food proposal](https://gazette.gc.ca/rp-pr/p1/2021/2021-06-26/html/reg3-eng.html), 2021, for products over its new maximum levels | C$75,000 to C$100,000 a product, or about $68,000 to $91,000 | Yes. Companies' own estimates |
| [Packaging vendor's guide](https://perishly.com/blog/clean-label-compliance-fda-synthetic-dye-bans/), 2026 | $5,000 to $25,000 to swap a color, as 30% to 50% of the total. $3,000 to $15,000 more for shelf-life tests | Yes, but no method is given |
| Australian sports foods, 2020, [above](#what-companies-reported-themselves) | 16 hours, or about A$1,400 of staff time | Yes, but staff time only |

The model sits inside this spread. It is below FDA, RTI, Canada and the 2008 Australian study, and above the sports food figure. So if the cost of a simple change is wrong, it is more likely too low than too high. The exceptions are changes a supplier makes, which cost the food company little.

**What this means for the model.** Nothing was changed. The small-company cost may be somewhat high, perhaps by up to half, but each source that suggests so leaves something out. The bakery had not finished, the grants give a minimum, and the Austrian bakery's supplier paid. The evidence on simple changes leans the other way, toward a somewhat higher cost.

It would also matter little for most results:

| Case | Now | Companies under $10M pay half | Easy changes cost half | Easy changes cost double | Easy changes cost nothing |
|---|---|---|---|---|---|
| Dye ban | $1.20B | $1.18B | same | same | same |
| Preservative ban | $474M | $470M | $445M | $521M | $410M |
| Nitrite ban, any source | $1.52B | $1.49B | same | same | same |
| 2026 school meals proposal | $233M | $231M | same | same | same |
| Sodium targets | $1.47B | $1.43B | $1.38B | $1.60B | $1.28B |

The dye, nitrite and school cases have no easy changes in them. The last column is a limit on what supplier-made replacements could save. It applies most to the preservative ban, where over a third of affected products hold the preservative only inside another ingredient.

Small companies' own results move more. This is the share of all small companies that would pay [over 3% of sales](#how-many-small-companies-would-pay-more-than-3-of-sales):

| Case | Now | Half the cost | 1.6 to 2 times the cost |
|---|---|---|---|
| Dye ban | 2.1% | 1.9% | 2.3% |
| Sodium targets | 1.8% | 1.2% | 2.5% |

How much these companies sell matters as much or more. Halving their sales takes the sodium figure from 1.8% to 2.8%.

**Limits.** No source gives a finished project's full cost at a company known to sell under $1 million. The two bakeries are single cases, and the US one is what its owner told a reporter. News, grant programs, government analyses in the US, Canada, the UK, the EU and Australia, and medical journals were searched. The journals gave four papers on small food makers, none with a cost. State hearing records and court filings were searched too, and gave no cost for a single project. An EU project, SALUX, surveyed small companies in 12 countries about changing recipes, but its reports were not online.

#### Lost production

A trial on a real production line costs a company in two ways. The food made may have to be thrown away, and the line is not making food to sell. The model's plant trial step is meant to cover both.

**What an hour is worth.** `scripts/line_hour.py` works it out from [Census counts of food plants](https://www2.census.gov/programs-surveys/economic-census/data/2022/sector00/EC2200SIZEEMPEST.zip) in 2022. It assumes 3 to 18 lines a plant, which is [FDA's expert estimate](https://www.fda.gov/media/94731/download), and 85 hours a week. Census finds [66 to 103 hours](https://www2.census.gov/programs-surveys/qpc/tables/2026/2026-qtr-table-final-q3.xlsx) for most food groups. In 2025 dollars, for one line:

| Workers at the plant | Food made in an hour | Ingredients, packaging and energy | Margin after the crew's pay | One 8-hour shift: materials only | Materials and margin |
|---|---|---|---|---|---|
| 20 to 99 | $640 | $370 | $220 | $3,000 | $4,700 |
| 100 to 499 | $2,590 | $1,530 | $900 | $12,200 | $19,500 |
| 500 or more | $6,390 | $3,500 | $2,470 | $28,000 | $47,700 |

This covers sweets, fruit and vegetables, frozen meals, dairy, seafood, bakery, snacks and sauces. Slaughterhouses, mills and animal feed are left out, because they handle far more material an hour. An earlier version included them and ran 20% to 95% higher for materials. Drinks are left out because Census counts breweries with them. Bakeries are lower than the table, and dairies higher.

At 66 hours a week every figure is 29% higher, and at 103 hours it is 17% lower. The crew's pay is left out because the model counts staff hours separately. Companies with $10 million to $500 million in sales mostly run plants like the first two rows. Bigger companies run plants like the last two.

**The margin is often not lost.** It is lost only if the line would have been busy. In Census's survey for the third quarter of 2026, 58% of food plants that gave a reason for running below capacity named [too few orders](https://www2.census.gov/programs-surveys/qpc/tables/2026/2026-qtr-table-final-q3.xlsx). Those plants can probably fit many trials into idle time.

**How long trials take is the weak point.** No study was found. One finished project gives a count: a Scottish meat company that cut the fat in a best-selling product said ["We carried out two trials"](https://www.fdf.org.uk/globalassets/resources/case-studies/fdf-scotland/reformulation-case-study-compilation.pdf), and called itself "very lucky". A trade journal says a trial means [running the line "at full operating conditions"](https://www.ift.org/food-technology-magazine/formulating-for-new-product-scale-up), and that the food "may not be sellable". One consultant says to [budget for at least two trials](https://zane.marketing/reformulation-downstream-consequences-india/). Two full shifts would cost:

| Company sales | Two full shifts | The model's bought-in cost for a major change |
|---|---|---|
| $10 million to $500 million | $6,000 to $39,000 | $35,000 ($10,000 to $120,000) |
| Over $500 million | $24,000 to $95,000 | $70,000 |

The model's figures also include a pilot run, at $5,000 to $15,000. So they fit about two shifts, and they were kept. The figure for large companies would be low if their trials run in their biggest plants.

**If the bought-in cost of trials were twice as high,** the dye estimate would rise from $1.20 billion to $1.32 billion, the sodium estimate from $1.47 billion to $1.61 billion, and the 2026 school meals estimate from $233 million to $242 million.

**Why not use the well-known figures?** Surveys of managers give far higher numbers, such as an [average of $169,889 an hour](https://www.foodengineeringmag.com/articles/103472-how-much-is-food-manufacturing-downtime-costing-you) across all industries. The average food plant makes about $8,800 of food an hour on all its lines together. Those surveys describe sudden breakdowns, and probably lean toward big plants. A trial is planned, and stops one line.

Two figures from the food industry are closer:

- A trade journal quotes a processing expert who says testing a drink in a production plant ["may cost $20,000 or more per day"](https://www.bevindustry.com/articles/91707-lab-test-trials-save-beverage-makers-time-money), for one or two batches
- The UK food regulator's [2009 salt analysis](https://www.legislation.gov.uk/ukia/2009/86/pdfs/ukia_20090086_en.pdf) lists £20,000 for a factory run, as the "opportunity cost of not running the factory." That is about $47,000 today. The site was down in December 2026, so this was read only in a search excerpt

These roughly fit the model's figure for a major change if it takes one run. If it takes two, the model's central figure is low, though still inside its range.

#### How often projects fail

**The best evidence is a count of real projects.** A government innovation survey in Belgium asked companies how many projects they finished, dropped or still had under way, over 2010 to 2014. At 129 food, drink and tobacco companies, [14% were dropped and 57% finished](https://www.ecoom.be/downloads/publications/722) on average (Table 8). That is one dropped project for every four finished, or 25% extra work if a dropped project costs as much as a finished one. Across the other manufacturing groups, the same sum gives 16% to 33%. The study is [published](https://link.springer.com/article/10.1007/s10961-025-10261-3) in the Journal of Technology Transfer.

The model used 25% before this was found, so the center did not change. It is now based on evidence instead of judgment, with limits:

- The survey covers all innovation projects, not only recipe changes, in one region more than ten years ago
- Many dropped projects stop early and cost less than a finished one. That would make 25% too high
- It does not count repeat work inside projects that succeed, or products pulled after launch. That would make 25% too low. In a [2026 UK survey](https://www.fdf.org.uk/fdf/resources/publications/reports/operational-realities-of-healthier-product-innovation/), 69% of companies had a reformulated product fail to launch or be pulled, but it does not say what share of projects that was
- A company facing a legal deadline cannot simply drop a project. It must try again or drop the product

So the range stays wide, from none to 100%. Because it stretches further up than down, the model's average is 42%, not 25%. The low end has support too: at one large food company, "almost all projects" went on to launch once development was approved, and ["only few are killed"](https://edepot.wur.nl/146454).

Higher failure rates are often quoted, such as [three in four projects](https://bptrends.info/wp-content/publicationfiles/07-06-ART-Stage-GateForProductDev-Cooper-Edgett1.pdf). They count new products that missed sales goals, in all industries. A recipe changed to meet a law does not have to win new sales, so they are not used.

| Extra work | Dye ban | Sodium limits | 2026 school meals |
|---|---|---|---|
| None | $1.02B | $1.25B | $214M |
| Exactly 25% | $1.14B | $1.39B | $227M |
| **0 to 100%, most likely 25% (used)** | **$1.20B** | **$1.47B** | **$233M** |
| 0 to 200%, most likely 25% | $1.31B | $1.60B | $244M |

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
- RTI's hours for the dye ban would take about 60 million hours of food scientists' time. That is over two years of work for all [13,060 in the country](https://www.bls.gov/oes/) in May 2025, or four and a half years for the 6,330 who work in food manufacturing. RTI's job category is somewhat broader.

**Where RTI may be right.** Large firms running a full project with consumer tests do report costs this high (see the UK survey below). RTI also leaves out equipment, failed projects and lasting ingredient costs. Its costs for the smallest firms are close to this model's.

**Labels were left alone.** Canada's figure is higher than the model's $7,600 (about $12,600 to $21,600 per product). A [2025 survey](https://www.foodstandards.gov.au/sites/default/files/2025-04/P1059%20-%20Supporting%20document%201_0.pdf) for Australia's food regulator is lower, at about $1,200 to $7,800 depending on the size of the change. The model sits between them. Figures from [bakers and a grocer](#what-companies-reported-themselves) also fit.

**Newer evidence behind these changes:**

- *How uneven sales are, and how long products last:* [Argente, Lee and Moreira](https://economics.yale.edu/sites/default/files/paper_accessible.pdf), published in the Journal of Political Economy in 2024. It covers 2006 to 2015 and all household goods, not only food. The average product in its data sells about 20 times as much as the median one. Of products on sale in early 2006, 60% were gone by the end of 2015. The figures here come from the working paper.
- *Costs by firm size:* a [2026 survey for the UK Food and Drink Federation](https://www.fdf.org.uk/fdf/resources/publications/reports/operational-realities-of-healthier-product-innovation/) is the most recent source found with costs reported by companies. "None put direct reformulation costs below £50,000 per project" among the large firms, some of which reported £1 million to £5 million. Four of the five small and mid-size firms that answered were under £50,000. This fits the split described above. It is a trade group survey of 16 companies, with only ten giving costs, so it is a check and not an input.

**RTI assumptions that were kept, with doubts:**

- *Deadline multipliers.* These are still RTI's. The evidence for them is mixed, and leans toward a smaller cost (see [below](#what-a-short-deadline-costs)).
- *Ingredient role set by weight.* RTI calls anything over 2% of a recipe a major ingredient. That was written for swapping ingredients, not for using less of one. The school meals case departs from it for milk.
- *No overlap with planned changes.* RTI's experts said reformulation "rarely can be coordinated" with planned work. Its 2002 model assumed some could be.
- *Low, medium and high complexity.* FDA's category averages already reflect this. RTI also rates foods with a federal standard of identity, such as yogurt, as simple because they have "limited ability for reformulation." Fewer options could just as easily make a change harder, so the model does not use the lower yogurt cost.
- *The cost range.* RTI's low and high figures reflect differences in workers' pay and an assumed 20% either way on hours. They do not measure how wrong the average might be, so the FDA method's ranges are probably too narrow.

**What RTI leaves out, and so does this model:** [equipment](#equipment), unless you add it, and shortages when a whole industry changes at once. Both push the true cost higher. RTI also leaves out failed projects and lasting ingredient costs. The expanded method adds both, though the allowance for failed projects is a judgment.

### Why products are dropped

Average sales per product come from [store data](#settings-for-any-ban), or from store data on the same ingredient where it exists, as it does for dyes. The model spreads sales unevenly across products. Under the dye ban it drops about 54% of affected products, but those account for only about 6% of the affected products' sales.

**Large firms' products sell more, but not always.** Large firms pay more to change a recipe, so it matters which products are theirs. An earlier version gave all the best sellers to the largest firms and all the slowest to the smallest. That cannot be right. It implied that large firms' 10% of products hold 82% of sales, when store brands alone hold [21.3% of dollar sales](https://plma.com/article/us-private-label-industry-reached-2828-billion-sales-2025). It also gave the products of the smallest half of firms 1.3% of sales. [Hottman, Redding and Weinstein](https://www.princeton.edu/~reddings/papers/SourcesFirmSuccess.pdf) found 11.8% in US household purchases. The model now fits a looser link to eleven points in their tables. Large firms' products get about 46% of sales, and many of their products sell little. That cut the dye ban's one-time cost by about a quarter, because fewer of the products worth fixing belong to large firms. The data cover household goods in general, not only food.

FDA has recognized this effect without costing it. Its trans fat analysis says "it is also possible that some small businesses will choose to stop producing their affected foods, rather than paying the costs of this rule" ([source](https://www.fda.gov/media/170845/download)).

An October 2026 working paper from the University of Chicago reaches a similar conclusion for a different policy. It finds that "at FDA's cost, a product with average sales would never be reformulated for sales reasons alone" ([Philipson, Fisher and Zhang](https://bpb-us-w2.wpmucdn.com/voices.uchicago.edu/dist/d/3128/files/2026/10/Economic-Costs-of-UPF-Labels-Oct-18th.pdf), section 5.2). Its margin and discount rate imply a product is worth about 0.63 times its yearly sales. This model uses 0.5.

### Profit that competitors win

When one company's bread leaves the shelf, many shoppers buy another company's bread. The first company loses, but the industry as a whole does not. So the model splits the lost profit in two:

- *Lost to the industry* is in the total
- *Won by competitors* is shown separately and is not in the total

A company still weighs its whole loss when it decides whether to drop a product. Only the accounting changes.

**The split.** No study was found that measures what shoppers do when a law removes products. The model borrows from studies of products that are out of stock. A [University of Regensburg paper](https://epub.uni-regensburg.de/21309/1/Diskussionsbeitrag_Stock-out__management.pdf) lists ten earlier results. Three of them separate people who switched brands from people who stayed with the brand, and count people who bought nothing:

| Study | Switched to another brand | Bought nothing | Share lost to the industry |
|---|---|---|---|
| Sloot and others, 2005, groceries | 36% | 3% | 8% |
| Gruen and others, 2002, a review across products | 26% | 9% | 26% |
| Schary and Christopher, 1979, groceries | 17% | 19% | 52% |

The last column compares only those two groups. The other shoppers bought the same brand, waited, or went to another store. After a law, waiting or changing stores does not help. The model assumes those shoppers would split the same way.

The model uses 26%, within a range of 8% to 52%. For the dye ban, 8% gives $1.1B and 52% gives $1.4B. For sodium limits 20% below FDA's draft it matters much more: $2.9B to $6.3B.

**A second kind of evidence agrees.** In the standard model of shopper choice, this share equals two price responses divided: how much total sales of a food fall when all its prices rise, over how much one product's sales fall when only its own price rises. A [review of 160 US studies](https://media.ruddcenter.uconn.edu/wp-content/uploads/sites/2909/2024/06/FoodPricesElasticity_AJPH_2_10.pdf) puts the first at 0.34 for sweets, 0.44 for cheese, 0.60 for cereals and up to about 0.8 for other foods. A [review of 1,851 estimates](https://doi.org/10.1509/jmkr.42.2.141.62288) puts the second at 2.62 on average. That gives 13% to 30%. It still does not show what shoppers do after a law.

**This may be too high when only some products go.** When a Dutch store chain cut 25% of its detergents, the authors found ["substantive short-term category sales losses but only a weak negative long-term category sales effect"](https://repub.eur.nl/pub/11409/). Only the abstract was read, and it gives no figure for the loss. That case is closer to a dye ban, where most rival products stay. If the most likely share were 8% instead of 26%, within 0 to 52%, the dye ban would cost about 5% less, and sodium limits 20% tighter would cost $3.9B instead of $4.7B.

**When much of a food goes, the industry loses more.** Fewer rivals are left to buy from. The share above is for one product leaving on its own. The same model of shopper choice shows how it grows ([Conlon and Mortimer](https://www.nber.org/papers/w24816) set out the math):

> share lost = first share ÷ (1 − part of the food's sales that leaves × (1 − first share))

| Part of the food's sales that leaves | 0% | 25% | 50% | 75% | 100% |
|---|---|---|---|---|---|
| Share lost to the industry | 26% | 32% | 41% | 58% | 100% |

An earlier version used the same share either way. The change adds $3.2B to limits 40% below FDA's draft, $0.2B to limits 20% below, and almost nothing to any law the app starts with. It works on whole food categories, such as all bread. If every white loaf goes but rye stays, shoppers may see fewer good substitutes than the model assumes. It is not used for the nitrite and school cases, which set their own shares.

**Labels are treated differently.** When a label moves shoppers, the model assumes a rival gains the whole amount, because Chile's cereal sales as a whole held up. The labeled product is also still on sale.

This treats competitors as earning the same margin, and as other food companies. If you want the cost to the companies that lose the sales, add the two parts together.

### What companies can do

For each product, the model compares the choices open to the company and picks the cheapest:

| Response | One-time cost | Lasting cost |
|---|---|---|
| Change the recipe everywhere | Reformulation and a new label | Yearly ingredient cost on all sales |
| Make a separate version for the regulated market | The same | Yearly ingredient cost, plus 1% to 20% (most likely 5%) of sales there for extra stock and shorter runs |
| Add a warning, if the law allows it | A new label | Sales lost to the warning |
| Stop selling in the regulated market | None | Profit on those sales, less what the company's other products win back |

*Sales won back.* A [working paper](https://nmummalaneni.people.wm.edu/Product_removal.pdf) studied 87,844 removals of peanut butter from US stores. The brand kept about half the sales of products with at least 5% of the category, and much less for small ones. The model uses 25%, within a range of 0 to 50%.

*Warnings.* In Chile, sales of cereals with a warning fell 26% compared with cereals without one, and soft drinks 10% ([Barahona et al.](https://business.columbia.edu/sites/default/files-efs/citation_file_upload/foodlabels_policy.pdf)). The authors cite another study that found no effect for chocolate and cookies.

*Separate versions.* The 5% is a judgment. The high end is an [industry-funded study](https://americansforingredienttransparency.com/wp-content/uploads/2026/02/COSTS-OF-RECENT-STATE-NUTRITION-LAWS.pdf) that applies the whole cost of distribution, 20% of sales.

*Sales after a recipe change.* The model assumes none are lost. That fits [slides by Lee, Tuchman and Wang](https://www.ftc.gov/system/files/ftc_gov/pdf/lee-product-reformulation-a-suitable-substitute.pdf), who tracked US store sales for a year before and after recipe changes. They found "no statistically significant change in 73% of products" and a median change close to zero. Companies chose those changes, so a forced one could go worse.

**State laws.** For West Virginia's ban, the model expects about 79% of products to leave the state. Those hold 84% of affected sales. Separate versions cover the other 16%. No company changes its national recipe for 0.5% of the country. As the share of US sales covered grows, that changes:

| Share of US sales covered | One-time cost | Reformulated everywhere | Separate version | Taken off the market |
|---|---|---|---|---|
| 5% | $0.2B | 0% of sales | 47% | 53% |
| 10% | $0.3B | 0% | 57% | 43% |
| 30% | $0.6B | 35% | 42% | 23% |
| 50% | $0.8B | 78% | 10% | 12% |
| 100% | $1.1B | 95% | not an option | 5% |

This is where the model is most likely to be wrong. RTI's candy report expects companies to reformulate everywhere rather than make versions for single states. Large stores may also refuse products they cannot sell in every state. The model treats each company as deciding alone.

**Evidence that a small state can move the whole country.** Two cases suggest the model expects too many products to leave:

- *Vermont, 2016.* A label law for genetically engineered food covered 0.2% of the country. Several large companies changed their labels [nationwide](https://www.food-safety.com/articles/4852-vermonte28099s-gmo-labeling-law-starts-july-1). One chain said makers would stop sending about [3,000 products](https://extension.illinois.edu/blogs/cattle-blog/2016-07-18-over-3000-grocery-items-pulled-vermont-due-new-gmo-law), of the 35,000 an average store sells. That is about 9% of the store. For a law of that size that allows a label, the model has 29% to 39% of affected sales leave
- *Texas, 2025.* Trade groups gave [sworn statements](https://www.courtlistener.com/docket/72001665/docket/) against a state warning label. The drinks group said it is "likely that Texas labeling would ultimately need to be deployed nationwide at least for some" products. The candy group said it would be "extremely difficult, if not impossible," to keep unlabeled products out of one state. These groups were trying to stop the law

Both are label laws, which cost less to meet than a ban. If every company treated West Virginia's ban as national, it would cost about $1.1B, not $20M. The truth is somewhere between, and public evidence does not say where.

### Counting state laws before a national one

If states already have a rule, a national law adds less. The model can now take that off. Pick the states in the app under "More laws and states", or use `--states` on the command line. It subtracts:

- recipes and labels already changed for those states
- profit already lost there on products that are later dropped everywhere

It treats every state picked as having the same rule as the national one, due on the same date. Sales are split by [Census population](https://www.census.gov/data/tables/time-series/demo/popest/2020s-state-total.html). What a proposed dye ban would add:

| States that already ban the same dyes | Share of US | One-time cost added | Yearly cost added |
|---|---|---|---|
| None (used) | 0% | $1.2B ($0.6B to $2.3B) | $1.0B |
| West Virginia | 0.5% | $1.2B ($0.6B to $2.3B) | $1.0B |
| West Virginia and Texas | 10% | $1.1B ($0.5B to $2.1B) | $0.8B |
| Those and California | 21% | $0.9B ($0.4B to $1.8B) | $0.5B |
| Those, Florida, New York and Michigan | 37% | $0.7B ($0.3B to $1.4B) | $0.2B |

These are examples. Only West Virginia has passed such a ban.

**It is off unless you turn it on,** because no statewide limit on the main dyes is clearly in force. As of late December 2026:

| Law | What it does | Status |
|---|---|---|
| West Virginia [HB 2354](https://www.courtlistener.com/docket/71590337/docket/) | Bans seven dyes and two preservatives in all food from 2028, and in school meals since August 2025 | Statewide part halted by a judge in December 2025. On appeal. The school part is in force |
| Texas [SB 25](https://capitol.texas.gov/tlodocs/89R/billtext/html/SB00025F.htm) | Warning on food with any of 44 ingredients, for labels developed from January 1, 2027 | Halted in February 2026, [only for the trade groups that sued and their members](https://www.courtlistener.com/docket/72001665/docket/). On appeal. A federal law on an ingredient would cancel it for that ingredient |
| California AB 418 | Bans Red 3, brominated vegetable oil, potassium bromate and propylparaben from January 1, 2027 | Takes effect January 1, 2027. FDA's own rules also end the first two, Red 3 on January 15, 2027 |
| Arkansas Act 622 | Bans potassium bromate and propylparaben from 2028 | Passed |
| Louisiana SB 14 | A code on the package that links to ingredient warnings | Delayed to the end of 2028 |
| About a dozen states | Bans in school food only | Mostly in force or phasing in |

The status of most of these comes from law-tracking sites ([one](https://regbase.com/state-food-additive-tracker), [two](https://www.trytruli.com/blog/state-food-dye-additive-laws-tracker), [three](https://www.mdrxlaw.com/news-and-alerts/state-food-additive-laws-warning-labels/)). The Texas law and both court orders were read directly. This changes month to month, so check before relying on it.

**What it leaves out.** Different ingredient lists, different dates, and warning laws are not handled. Companies may also have changed early because of a state law that was later halted. That money is spent, but the model counts it only as a pledge.

### Recipe changes already planned

If a recipe was going to change anyway, the law did not cause its full cost. RTI's experts said the two can rarely be combined, but the report gives no measurement of how often recipes change.

USDA's file keeps past versions of each product. For this project, the first and last ingredient lists were compared for 336,501 products with records at least a year apart, 2.8 years on average:

- About 80% of lists were identical, and another 9% differed only in wording
- The other 12% had a different word that could be an ingredient. In a hand check of 80 of those, about half were real changes. The rest were new wording or text that had been cut off
- That leaves about 6% changed, or 2% a year. Breakfast cereals were highest, at 4%, and canned and packaged produce lowest, at 1%

Popular products change more. Lee, Tuchman and Wang found that changed products were "1.7% (UPCs), 25.8% (units sold)" of the market from 2018 to 2023. Since good sellers are the ones worth reformulating, the model uses 4% a year, within a range of 2% to 8%. It assumes a combined change saves 40% of the cost, within a range of 0 to 80%. That second number is a judgment.

FDA's [2014 figures](https://www.govinfo.gov/content/pkg/FR-2014-08-12/html/2014-19004.htm) fit. It put new products at 8% a year, and new or reformulated ones at 10%. That implies about 2% reformulated, and is close to the 9% a year of products leaving the market that the model uses.

The effect is small: 2% off the dye ban and 3% off the sodium targets.

### Rules that cover only part of a market

Exit matters most when a rule covers one channel, such as school meals. A company that finds the change too costly can stop selling to schools and keep selling everywhere else. So the model compares the cost with the product's sales *in the regulated market*, not its total sales.

This gives a break-even point: the yearly sales a product needs in that market before the change is worth making.

    break-even sales = compliance cost ÷ (profit truly lost by leaving, as a multiple of yearly sales)

The multiple is centered on 0.5, which is a 6.7% operating margin over 10 years at a 7% discount rate. It ranges from 0.25 to 1.4. Sales the company wins back, and yearly costs it cannot recover, both raise the break-even point. For the 2024 school meals rule:

| Product group | Average yearly school sales per product | Needed to break even | Share of products dropped | Share of sales dropped |
|---|---|---|---|---|
| School yogurt | $2.4M | $0.9M | 64% | 6% |
| Flavored milk, processors outside the pledge | $0.8M | $0.3M | 68% | 6% |
| Flavored milk, processors in the pledge | $7.6M | $0.3M | 24% | under 1% |

The average hides how uneven sales are. A few products sell far more than average and most sell less, so many fall short even where the average clears the bar. The share of sales dropped is the better measure. It also fits Chile, where Barahona et al. found that nearly all yogurt over the limit, weighted by sales, was reformulated.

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
| Sodium, easy cut | 0 | up to 0.04% | 0.2% to 0.3% | Worked out from salt removed, below |
| Sodium, functional cut | 0 | 0.2% to 0.4% | 1.2% to 1.6% | Same |
| Sodium, major cut | 0 | 0.5% to 1.2% | 2.6% to 4.2% | Same |
| Added sugars, major cut | 0 to 0.2% | 0.3% to 12% | 2% to 20% | Worked out from sugar removed, below. For a limit of 10 grams a serving |
| Saturated fat, major cut | 0 to 1.9% | 0.3% to 3.3% | 3% to 9.3% | Same, for a limit of 4 grams a serving |
| School yogurt | 0 | 3% | 12% | High end from USDA's price gap. The sugar cost below would give about 2% to 4% |
| School milk | 0 | 1% | 3% | Judgment |

**Dyes.** No public price series for natural colors was found. Two routes give similar answers.

*From a supplier.* Sensient, a large color company, told investors in [July 2025](https://s202.q4cdn.com/397383768/files/doc_events/2025/Jul/25/SXT-Q2-2025-Call-Transcript.pdf) that natural colors cost "10 to 1 or 8 to 10" times the synthetic color replaced, and called that "an average case." In [October 2026](https://www.fool.com/earnings/call-transcripts/2026/10/30/sensient-sxt-q3-2026-earnings-call-transcript/), after a year of real conversions, it said "10x is a good average." It sells about $110 million a year of synthetic colors for food and drink. Ten times that is about $1 billion more a year, or 2.6% of what makers earn on dyed products. That is one supplier. Its share of the market is not public, and at half the market the figure would be 5.3%.

*From FDA's records.* FDA must certify every batch of synthetic dye. It certified [15.0 million pounds](https://www.fda.gov/industry/color-certification-reports/report-certification-color-additives-4th-quarter-fiscal-year-2025-july-1-september-30) of these dyes in fiscal year 2025, and [13.5 million](https://www.fda.gov/industry/color-certification-reports/report-certification-color-additives-4th-quarter-fiscal-year-2026-july-1-september-30) in 2026. A [supplier](https://www.binmei-color.com/insight/why-replacing-synthetic-food-dyes-is-so-challenging-is-cost-in-use-the-real-barrier/) puts bulk prices at $5 to $40 a kilogram. At $20 and a ratio of 10, the 2025 total gives an added cost of $1.2 billion, or 3.3% of what makers earn on dyed products. At $40 it is 6.5%, and at $5 it is 0.8%.

Another supplier, Vivify, gives only a maximum: natural colors "can cost up to 15 times more" ([trade press, August 2026](https://www.foodingredientsfirst.com/news/us-brands-weigh-higher-costs-with-consumer-expectations-in-the-fdc-dye-shift.html)). That fits an average near 10.

A rival supplier now backs the ratio. In 2010 Overseal, a British color maker, told [Food Manufacture](https://www.foodmanufacture.co.uk/Article/2010/02/05/Showdown-of-the-six/) that "we usually work on a 10-fold difference in cost-in-use compared with synthetic colours." In the same article Sensient's UK arm said "12 or 20 times higher." So two competitors, 16 years apart, both land near 10. Both sell natural colors, and no food company has published its own figure.

Overseal also said this means "an increase of a few pence on a case of finished product." That sounds like less than 1% of a case's price, below the model's low end of 1.5%. It is one remark about British food in 2010, so it was not used, but it is a reason to think the center could be too high.

An [engineering firm](https://www.haskell.com/insights/the-real-cost-of-moving-from-artificial-to-natural-flavors-and-colors/) says natural colors and flavors cost "two to five times as much" as raw materials. That is before counting the larger amounts they need, and it names no source, so the model does not use it.

*Food companies say less.* One large soup and snack maker called the cost of its switch ["immaterial"](https://www.inquirer.com/business/campbells-synthetic-colors-removed-fda-2026-20250909.html) in 2025, on $10.3 billion in sales. Few of its products used dyes, so this does not contradict the model, but no food company has reported a large cost.

What is still uncertain is how much synthetic dye costs food makers in the first place. Some certified dye also goes into drugs, cosmetics and restaurant food. So the range stays wide.

**Sodium.** The model works this out for each limit:

    added cost = salt removed × salt price × (substitute price ÷ salt price − 1) ÷ food price, plus an allowance

- *Salt removed* comes from product labels. For FDA's draft targets, a functional cut takes out 2 to 6 grams of salt per kilogram of food, depending on the category, and a major one 11 to 24.
- *Salt* sells for about [$260 a metric ton](https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-salt.pdf), or 26 cents a kilogram.
- *Substitutes* cost "between 1.1 to 14.6 times that of regular salt," according to comments [FDA quotes](https://www.fda.gov/media/195699/download). The model uses 7 as the center.
- *Food price* is what makers receive per kilogram in each category, from $2.60 for packaged produce to $9.40 for cheese. It comes from [USDA prices](https://www.ers.usda.gov/data-products/food-at-home-monthly-area-prices) for 2018, raised 34% for food inflation, times 65%, the share that reaches the maker. The cost is a bigger share of the price of cheap, salty foods, so sauces and canned vegetables are hit hardest.
- *The allowance* covers flavor boosters, shorter shelf life and lower yields. It is mostly judgment, and it is larger than the cost of the substitute itself. The high end for a functional cut is 1%, a figure FDA tested in its [trans fat analysis](https://www.fda.gov/media/170845/download) for lost value from changed products.

An earlier version used a flat 0.5%, up to 2%, by judgment. That was too high. The new figures cut the yearly cost of the sodium scenario by about half.

**Sugar and saturated fat.** These work the same way as sodium. A limit on several nutrients adds up the cost of each.

    added cost = weight removed × added cost per kilogram removed ÷ food price, plus the same allowance

Prices are averages for about the 12 months to November 2026.

| Added cost for each kilogram removed | Low | Center | High |
|---|---|---|---|
| Sugar | $0.04 | $2.80 | $4.10 |
| Saturated fat: oils | $0.50 | $1.40 | $1.70 |
| Saturated fat: firm fats, as in cookies and candy | $0.50 | $2.30 | $3.20 |
| Saturated fat: meat | $3.80 | $6.10 | $14.70 |
| Saturated fat: milk | $0 | $0 | $2.90 |

*Sugar.* The center comes from Chile, where cereal makers changed recipes to avoid warning labels.

- An [economic study](https://www.cristobalotero.com/files/ECTA_labels.pdf) (Barahona, Otero and Otero, 2023, section 5.4) estimates the added cost at "2.8¢ per 100 grams, which is equivalent to 4.4% of the average price of cereal." Products that cut sugar took out 82 grams a kilogram. That is $3.41 for each kilogram of sugar.
- Sugar cost $0.45 a kilogram in Chile, going by [its imports](https://comtradeplus.un.org/). So the replacement cost about $3.86. US makers save more by dropping sugar, because it costs them [$1.07](https://www.ers.usda.gov/data-products/sugar-and-sweeteners-yearbook-tables). That leaves $2.80.
- The high end raises the $3.86 by 34%, the rise in US food prices since 2018. The low end is sorbitol, a cheap sugar alcohol, at $1.11.
- Ingredient prices alone give about $1.40. That uses maltitol, which 47% of the changed cereals in Chile added, at the import price of $2.51 for its customs group. It leaves out strong sweeteners, flavors and processing.
- *Drinks* are different. Water fills the space, and a study of the UK sugar tax notes that sugar "is typically a more expensive input cost than sweeteners" ([Dickson and others, 2021](https://docs.iza.org/dp14528.pdf)). The model counts no ingredient cost and no saving.

*A check on sugar.* The study's [appendix](https://www.cristobalotero.com/files/ECTA_labels_app.pdf) reports that product managers said replacing sugar "raises the cost of cereal ingredients by more than 20%." In the [2022 US census of manufacturers](https://www2.census.gov/programs-surveys/economic-census/data/2022/sector31/), named food ingredients were 23.5% of cereal makers' sales. Together that is at least 4.7% of sales. For the same cut the model gives 4.0%, with a high of 7.5%.

*A check on other foods.* No measured cost was found for baked goods, candy or yogurt. Market reports put bulk [erythritol](https://www.indexbox.io/store/united-states-allulose-market-analysis-forecast-size-trends-and-insights/) at $2.00 to $3.50 a kilogram and allulose, which browns like sugar, at $4.50 to $7.00. Less the $1.07 saved on sugar, that is $0.90 to $2.40 and $3.40 to $5.90. The model's $2.80 sits between them. These are market reports, not trades, and only search excerpts were read.

*Evidence that points lower.* These are estimates from a model of the market and from interviews, not from company books. Two studies of prices found no rise after recipes changed: [Paraje and others](https://doi.org/10.1136/bmjgh-2022-011312) in Chile, and [Ziraldo and others](https://www.cambridge.org/core/journals/public-health-nutrition/article/investigating-reformulation-in-the-canadian-food-supply-between-2017-and-2020-and-its-impact-on-food-prices/AC7F77359B3D66851625E62AB4922C04) for 5,774 Canadian products. Companies may have absorbed the cost, or it may have been small.

*Saturated fat* depends on which fat comes out.

- **Oils.** The center is high oleic soybean oil in place of palm oil. Soybean oil averaged [64.1 cents a pound](https://www.usda.gov/oce/commodity/wasde/wasde1226.pdf) in the year to September 2026, and high oleic costs "$.10 to $.20 per pound" more, according to the [soybean industry](https://ussec.org/wp-content/uploads/2025/08/HOSO-Sourcing-Guide-2025.pdf). Imported palm oil averaged 56 cents. Removing a kilogram of saturated fat means swapping about 2.7 kilograms of oil.
- **Firm fats.** A liquid oil cannot hold up a cookie or a coating. Wax can set it. In [one study](https://doi.org/10.3390/gels9010013), oil with 6% rice bran wax replaced 70% of the shortening in cookies with similar results. The wax adds about 36 cents a kilogram of fat. This works in the lab but is not yet a common product. No price was found for one that is.
- **Meat.** The center is leaner pork. [USDA prices](https://mpr.datamart.ams.usda.gov/) put trimmings that are 72% lean at 95 cents a pound, and 42% lean at 64 cents. Beef costs far more: $4.19 for 90% lean and $1.43 for 50%. The high end mixes in 26% beef.
- **Milk.** Butterfat sold for [$1.62 a pound](https://www.ams.usda.gov/mnreports/dymclassprices.pdf) and nonfat milk solids for $1.43. So taking fat out of milk or ice cream usually saves money. The model does not count the saving. The high end replaces all the fat with milk protein, at $2.48.
- **Meals** take the plain average of meat, milk and firm fat. **Snacks and soups** average oil and firm fat. Both are judgment.

*A check on meat.* A [Swiss government trial](https://digicomst.ie/wp-content/uploads/2020/05/2008_03_27.pdf) cut the fat in sausages by 43% to 52%. Production cost rose 1.4% to 2.6% with inulin, a fiber, and 4.8% with leaner meat. That works out to $3.80 to $7 and $12 for each kilogram of saturated fat. The model's center, from US meat prices, falls in the inulin range. The trial made one batch of each recipe.

*Chocolate.* An earlier version said the model might understate its cost. The bigger problem is a different one. For the fat in milk chocolate, [US rules](https://www.law.cornell.edu/cfr/text/21/163.130) allow cocoa butter and milk fat, not other oils. So a maker who swaps the fat loses the name, and many chocolates cannot meet a tight limit at all. The model handles that [separately](#products-that-cannot-meet-a-limit). For those that do change, it uses the firm fat figure, which is a stand-in.

What this means for a limit at 20% of the daily value per serving, on all packaged foods except those that are mostly sugar or fat:

| Limit | Added cost for a major change, by category | Yearly cost, all foods |
|---|---|---|
| Added sugars, 10 grams | 0.2% for drinks, 2.2% to 12% for the rest | $2.4B ($0.7B to $4.8B) |
| Saturated fat, 4 grams | 0.2% for dairy, 1.1% to 3.3% for the rest | $1.1B ($0.4B to $2.2B) |

**Oil prices matter.** Soybean oil jumped in 2026 as more went into fuel. With 2025 prices, the cost of swapping oils would be about half as large. USDA expects 68 cents for the year to September 2027, so the gap may stay wide.

**Recipes changed to escape a label.** These now pay for what comes out, in the same way as a limit. For Canada's symbol, that is enough sodium, sugar or saturated fat to get under the line. For the ultra-processed label, it is all the added sugar, where sugar is a reason for the label, plus the flat share below for everything else that has to go. An earlier version used the flat share for all of it. When it was made, the change lowered the ultra-processed label's yearly cost by about a tenth and moved its one-time cost by 1%. Candy and cereal now cost far more, at 15% and 10% of sales, so fewer of them change. For Canada it adds 6% to the one-time cost, because small cuts turn out to be cheap.

**Everything else.** Bans with no figure of their own still use flat shares. A ban combined with a nutrient limit does too. For a major change the share is 2%, and up to 5.5%. Chile's 28 cents a kilogram is 4.6% to 6.8% of what cereal makers get, depending on how it is converted.

**Costs change over time.** The model lets the yearly cost move in a straight line for ten years after a rule takes effect. The likely change is a 20% fall, within a range from a 40% fall to a 20% rise.

- FDA's trans fat analysis assumes replacement ingredients get cheaper "due to improving technologies." Its figures fall 18% by year ten.
- Sensient hopes to bring its ratio "down to 8x and 7x," which would cut the added cost by 22% to 33%. It says the ratio was "probably like 35x" fifteen years ago.
- Prices could also rise at first. RTI's [report for the candy industry](https://candyusa.com/wordpress/wp-content/uploads/2026/07/Natural-Colorant-Roadmap_Digital.pdf) expects some crops used for color to become much more expensive if demand jumps.

**Who bears it.** The yearly figure is the added cost before any price increase. Companies often pass such costs on. A [2026 study](https://www.nber.org/digest/202608/when-input-prices-rise-cheaper-varieties-see-higher-inflation) of US store data found that coffee makers passed on higher bean prices "cent-for-cent." When deciding whether to keep a product, the model assumes companies recover 50% to 100%, most likely 90%. This hardly matters for a ban, but it matters for the ultra-processed label. If companies recover only half, the one-time cost falls from $2.5B to $2.2B, because fewer change recipes. If they recover everything, it rises to $3.3B.

**Combining the two.** To put one-time and yearly costs on one scale, the model adds up 10 years from enactment at a 3% or 7% discount rate. One-time costs are spread over the compliance period, and yearly costs start when it ends.

The FDA method leaves yearly costs out.

### Equipment

New equipment is not in the base estimate, because no public dollar figure was found. RTI leaves it out too. It is clearly a real cost. A new search in December 2026 found only what color suppliers are spending on their own plants. In the [UK survey](https://www.fdf.org.uk/fdf/resources/publications/reports/operational-realities-of-healthier-product-innovation/), 63% of companies said healthier products need changes to manufacturing "at least 'sometimes'." RTI's candy report says some plants need new storage, pumps or mixing equipment for natural colors.

You can add your own figure in the app, as an average per recipe. For scale, $25,000 per recipe would raise the dye ban's one-time cost from $1.2B to $1.4B and the sodium scenario's from $1.5B to $1.8B.

## Nutrient limits

A policy can limit sodium, added sugars, total sugars or saturated fat, per serving, per 100 grams or per 100 calories, with different limits by food. The model reads the labels of 152,605 products posted to USDA FoodData Central since 2023. It finds the share over the limit in each category and applies that to the count of products on the market.

**The size of the cut sets the cost.** A product just over a limit is easier to fix than one far above it.

| Amount that must come out | Treated as |
|---|---|
| Up to 10% | Easy minor change |
| 10% to 40% for sodium, 10% to 30% for sugar and fat | Functional minor change |
| More than that | Major change |

In baked goods, candy and desserts, sugar gives the food its bulk. There, any sugar cut up to 10% is a functional change and anything larger is major.

These cut-offs are judgments. According to PubMed, a [review of 50 studies](https://doi.org/10.1080/10408398.2015.1118009) found that salt "could be reduced by approximately 40% in breads" and about 70% in processed meats without significantly hurting acceptance, and that "results varied for other products." Nothing similar was found for saturated fat.

For sugar, the UK gives a test. Its government asked companies to cut sugar by 20% between 2015 and 2020. Sugar per 100 grams [fell](https://assets.publishing.service.gov.uk/media/6388cd71d3bf7f328c0ded27/Sugar-reduction-and-reformulation-progress-report-2015-to-2020.pdf) 14.9% in breakfast cereals and 13.5% in yogurts, but 3.1% in cookies, 2.8% in candy and 0.9% in chocolate. These are averages weighted by sales. Chile shows the same split: nearly all yogurt over the limit was reformulated, but only 5% of cookies. Some products cannot meet a tight limit at any price. See [below](#products-that-cannot-meet-a-limit).

**Foods a limit leaves out.** A limit can exempt foods. The app exempts table sugar, honey and syrup from sugar limits, butter and oils from fat limits, and salt and seasoning from sodium limits, unless you turn that off.

**Missing data.** Four in ten labels in the file have no added sugars entry. The model fills these in: zero if no sweetener is listed, otherwise total sugars times the usual added share for that kind of food. On 91,721 products that do report added sugars, this method gave the right answer 96% of the time at a limit of 10 grams per serving. Products that leave the entry blank may differ, so the true accuracy could be lower. Missing saturated fat and sodium are read as zero.

**The sodium scenario.** It asks what it would cost if every packaged product above FDA's [2024 draft upper limit](https://www.fda.gov/media/180794/download) for its food came down to it. FDA's targets are voluntary, so this is not a forecast. Restaurants are left out.

FDA sets separate limits for 163 kinds of food, and USDA's file has one group for all cheese. So the model sorts products by name into 103 finer types that follow FDA's list, such as parmesan, bagels or hot sauce. In a random sample of 150, about 92% were sorted correctly, and the most common errors were then fixed. Where a name does not settle it, which happens for about a quarter of products in the mixed groups, the limit for the whole group applies. An earlier version used only USDA's groups. The total hardly moved, but which products count changed: parmesan is no longer judged as ordinary cheese.

**Average targets.** FDA also sets a lower target for the average of each food. Meeting it raises the count from about 48,000 products to 81,000 and doubles the cost, to $2.9B. The model assumes the saltiest products are cut until the average is met, which touches the fewest products. FDA weights its averages by sales. The label data have no sales, so the model's are simple averages.

**Cost rises fast as limits tighten:**

| Limits compared with FDA's draft | Products over a limit | One-time cost |
|---|---|---|
| 40% higher | 12,000 | $0.3B |
| 20% higher | 23,000 | $0.6B |
| As drafted | 48,000 | $1.5B |
| 20% lower | 91,000 | $4.5B |
| 40% lower | 123,000 | $13.0B |

The last two rows rise sharply because some products [cannot comply](#products-that-cannot-meet-a-limit) and leave the market.

[Collins et al.](https://www.milbank.org/wp-content/uploads/mq/Volume-97/Issue-03/COLLINS_et_al-2019-The_Milbank_Quarterly.pdf) used RTI's model for FDA's 2016 draft targets and got $7.4 billion ($3.3 billion to $13.6 billion). Those are 2017 dollars. In the same dollars, this model's FDA method gives $10.9 billion, inside that range but toward the top. The targets and product counts differ, so this only checks the order of magnitude.

### Products that cannot meet a limit

Some products cannot meet a tight limit at any price. The expanded method now estimates how many. They leave the market, or carry a warning if the law allows one. The FDA method still assumes every product can be fixed.

**The rule.** The best evidence that a food can meet a limit is that similar products on sale already do.

- A small cut can always be made: up to 25% of the salt or sugar, or 10% of the saturated fat
- For a bigger cut, look at the share of that food's products that meet the limit today. Of the rest, 2.1 times that share can follow, within a range of 0.9 to 4.5 times. Products needing the smallest cuts go first
- If no product of that food meets the limit, no big cut works

For example, if 10% of a food's products meet the limit, 21% of the others can follow. The rest cannot, unless their cut is small.

**Where the numbers come from.** Chile put warning labels on foods high in sugar, salt or fat in 2016 and tightened the cut-offs until 2019. According to PubMed, [Rebolledo et al.](https://doi.org/10.1186/s12916-025-03878-6) tracked best sellers over four years:

| Food | Met the final cut-off before the law | Of the rest, share gone after four years |
|---|---|---|
| Yogurt (sugar) | 67% | 100% |
| Milk drinks (sugar) | 54% | 85% |
| Bread and crackers (salt) | 47% | 77% |
| Sweet spreads (sugar) | 42% | 76% |
| Breakfast cereal (sugar) | 16% | 48% |
| Cheese (salt) | 29% | 12% |
| Cookies and cakes (sugar) | 2% | 7% |
| Sausages (salt) | 2% | 7% |
| Candy (sugar) | 12% | 5% |

The last column is worked out from the paper's Table 2. Across 15 pairs of food and nutrient, the share gone was typically 1.5 times the share that already complied. It is a floor, because companies in Chile could keep the recipe and carry the label. It is also imprecise: the study compared best sellers each year, not the same products, so some of the change is products coming and going.

South Africa is a better test, because its salt limits ban sale. They were set in 2013 and tightened in 2019. According to PubMed, [one study](https://doi.org/10.3390/nu9040404) gives salt levels in 2015 and 2016, and [another](https://doi.org/10.1017/S1368980023000757) gives compliance after the final limits. These are the foods where both can be compared:

| Food | Met the final limit in 2015 to 2016 | After it took effect | Multiple |
|---|---|---|---|
| Bread | about 25% | at least 70% | at least 2.4 |
| Potato chips | about 25% | at least 70% | at least 2.4 |
| Instant noodles | about 40% | over 90% | at least 2.1 |
| Salt and vinegar snacks | about 29% | at least 70% | at least 2.0 |
| Stock | about 71% | over 90% | at least 0.9 |
| Dry soup powder | about 33% | about 50% | about 0.7 |
| Fat spreads | about 56% | at least 70% | at least 0.6 |
| Other salty snacks | about 65% | at least 70% | at least 0.2 |
| Gravy powder | about 40% | 3% | 0 |
| Uncured meat | about 52% | 23% | 0 |

The first column is read off published quartiles, and some companies had already started cutting by then. The 70% is an inference: the study says nine of 13 foods passed that mark and names the other four as problems. Gravy and uncured meat rest on 35 and 26 products, and the authors urge caution. Raw sausages are left out because only three were sampled later. Cereals and cured meats are left out because at least 75% already complied. Enforcement was weak: the authors knew of no penalties. Some products may have been withdrawn rather than changed.

Two more laws add to this, both via PubMed:

- *The UK drinks tax.* Drinks over 5 grams of sugar per 100 mL ["fell from an expected level of 49% to 15%"](https://doi.org/10.1371/journal.pmed.1003025). Among branded drinks about 71% of those expected to be over got under, a multiple of 1.8. It could not have been much above 2.6, because 39% already complied
- *Mexico's warning labels.* [Salgado et al.](https://doi.org/10.1371/journal.pmed.1004533) compared top products before and some months after the labels began. Bread and cereals over the salt cut-off fell from 93.0% to 29.5%, a multiple of 9.8 and the highest found. Sugar hardly moved in most foods

**Setting the multiple.** An earlier version used 3, within 1.5 to 10, by judgment. It is now fitted to 37 results for sugar and salt from the four countries, in `scripts/peer_multiple.py`:

| Results used | Middle of the results | Top quarter |
|---|---|---|
| Chile (16) | 1.6 | 1.6 |
| Chile, South Africa and the UK (27) | 1.0 | **2.1** |
| Chile, Mexico and the UK (27) | 1.2 | 1.6 |
| All four (37) | **0.9** | 1.6 |

- *Low, 0.9:* the middle of all 37
- *Center, 2.1:* the top quarter without Mexico, whose data end too soon
- *High, 4.5:* about the highest results in Chile. Those come from foods where only 2% complied at the start, so they are imprecise

**The center depends on two choices.** The first is using the top quarter. Most of these companies could keep the recipe and pay a tax or carry a label, so the results understate what was possible. The second is leaving out Mexico. With it, the top quarter is 1.6. South Africa also matters: without it, the top quarter is 1.8, or 1.6 if Mexico is put back. If the foods are redrawn at random, the 2.1 ranges from 1.6 to 2.4.

**The rule is rough, and barely beats a flat guess for a single food.** When each result is predicted from the others, the typical miss is 29 points. Assuming the same share for every food misses by 31. The rule does better at ranking foods within one country, as shown next. Treat the split between foods, and any one total for a tight limit, as uncertain.

One country was checked and left out. Argentina also bans sale, but 85% of its products [already met the limits](https://doi.org/10.3978/j.issn.2223-3652.2015.04.01) at the start, so it cannot show a multiple much above 1.


**How well it works.** The rule was run on US labels with Chile's cut-offs for 16 groups of foods. At the center, its ranking of foods matched Chile's closely (rank correlation 0.85). It put sausages, candy, cheese, cookies and soup at the bottom, and yogurt and milk at the top. It was too hopeful about ready meals: it expected 61% to follow, and 18% did. This is a partial test, since Chile also helped set the multiple.

**Saturated fat is weaker.** In Chile it hardly fell, and the pattern does not hold. Many of those foods would have kept a label for sugar or calories anyway, so companies had little reason to try. A UK food science body says replacing it in chocolate is [difficult or impossible](https://ifst.org/sites/default/files/IFST%20Reformulation%20for%20Fats%20TB.pdf).

Europe shows more is possible in some foods. According to PubMed, a [study of packaged food in 22 countries](https://doi.org/10.3390/nu13072416) found that saturated fat in sweet biscuits, averaged by sales, fell 30% in the UK and 19% to 20% in Ireland, the Netherlands and Sweden between 2015 and 2018. In Dutch processed meat it fell 19%. Part of that could be shoppers changing brands. Most other foods hardly moved, and in [New Zealand](https://doi.org/10.1186/s12916-024-03567-w) there were "no significant changes in mean sodium or saturated fat contents" from 2015 to 2019. So the model's 10% looks cautious for cookies and sausages, and about right elsewhere. It was not changed, because these are averages and not counts of products that met a limit. None of the laws the app starts with limits saturated fat across the market.

**Small cuts.** For salt, 25% is a cautious reading of the review above. For sugar, a [trial with cookies](https://doi.org/10.1016/j.foodres.2024.115524) found that "a 25 % reduction in sucrose was generally acceptable to consumers, whereas a 50 % reduction led to product rejection" (via PubMed). For fat, 10% is judgment.

**Food safety.** Salt also keeps food safe. According to PubMed, a [2010 review](https://doi.org/10.1080/10408391003626207) by a meat company scientist points to "the inhibition of growth and toxin production by *Clostridium botulinum* in processed meats and cheeses." It can sometimes be managed: a [study of Edam cheese](https://doi.org/10.1186/s13568-021-01188-7) with less sodium found "no increase in spoilage or potentially pathogenic bacterial growth." No table of safe minimums by food exists. The UK's expert committee on food safety looked for one and [concluded](https://www.3tres3.com/3tres3_common/art/3tres3/44226/fitxers/acm740a.pdf) that "it is therefore not possible to make overall recommendations on safe levels of salt. Each food must be considered separately." Its one general figure is for chilled foods with a long shelf life: 3.5% salt in the water part of the food, and only if no other safeguard is used. The rule covers this only indirectly, because products already on sale at a lower level are presumably safe. It does not cover bans on preservatives such as nitrites.

**What it changes.** FDA's draft sodium limits stay mostly within reach, so that estimate rises only from $1.4B to $1.5B. Tighter limits cost much more:

| Limits compared with FDA's draft | Cannot comply | One-time cost | Of that, profit lost to the industry | Not counted: profit won by competitors | Cost if every product could comply |
|---|---|---|---|---|---|
| As drafted | 2% | $1.5B | $0.2B | $0.5B | $1.4B |
| 20% lower | 16% | $4.5B | $2.0B | $4.9B | $3.1B |
| 40% lower | 47% | $13.0B | $10.7B | $20.7B | $5.2B |

At 40% lower, the products that cannot comply include white bread, cheddar and frozen dinners. A cap of 10 grams of added sugars per 100 grams would put about 60% of over-limit products out of reach, mostly candy, cookies and ice cream.

**Read the large totals with care.** The multiple and the share won by competitors both matter a great deal here, and both are uncertain. For limits 20% lower, the cost is $7.1B at a multiple of 0.9 and $3.5B at 4.5. For FDA's draft limits, it is $2.5B and $1.4B. At 40% lower, the 90% range runs from $5.9B to $28.9B.

**Averages are different.** An average can be met by many small cuts, so FDA's average targets put no more products out of reach.

## When companies change their labels

A new label costs about $14,000 on its own, but only $2,300 if it is folded into a redesign that was coming anyway. So the cost of a label rule depends on when companies act. FDA's method assumes they use the whole period. Health Canada assumed they would ["opt to wait until the final year"](https://gazette.gc.ca/rp-pr/p2/2022/2022-07-20/html/sor-dors168-eng.html). The evidence falls in between.

**What companies did.** The best case is FDA's 2016 Nutrition Facts label. Large companies had until January 2020 and small ones until January 2021.

| Switched before | Brands, by their first product | Products |
|---|---|---|
| July 2018 | about 50% | 21% (12% to 26%) |
| January 2019 | about 66% | 37% (28% to 55%) |
| January 2020 | 87% | 68% (62% to 68%) |

- *Brands* come from a [study](https://doi.org/10.1001/jamahealthforum.2026.1253) (via PubMed) of 1,647 brands. The 87% is in the text. The others were read off a chart in its supplement, so they are approximate. Brands switched steadily, with no rush at the end.
- *Products* come from USDA's file, using `scripts/label_timing.py`. The three figures use records updated in the past 6, 12 and 3 months. In that file too, companies had switched at least one product well before most of their products.
- Label Insight, a data company, put it at [nearly 1 in 10 products](https://ers.usda.gov/sites/default/files/_laserfiche/publications/112646/ERR-345.pdf) by early 2018. USDA's file gives 8% to 17%.

**How the model uses it.** At an even pace over the 43 months, 28% of labels would change in the last year. The count was 34% for brands and 45% to 72% for products. Taking out the even pace leaves about 10% to 60% that waited, most likely 50%.

But some of those were probably part of a redesign planned for that year, and cost no more. So the model charges 0% to 60%, most likely 30%, as if they had 12 months. Moving the middle from 50% to 30% began as a judgment. The photo check below supports it. The rest have the whole period. This applies to every policy with more than a year to comply, and can be changed in the app for label rules.

**A check against two other label rules.** Both had fixed deadlines, and in both most labels changed late. The samples are too small to set the number.

- *Bioengineered food disclosure.* USDA [published the rule](https://www.govinfo.gov/content/pkg/FR-2018-12-21/html/2018-27283.htm) in December 2018, and it became mandatory on January 1, 2022. Dated package photos from [Open Food Facts](https://world.openfoodfacts.org) show when labels changed, using `scripts/label_timing_bioengineered.py`. A year before the deadline, about 24% of the labels that would change had done so (12% to 39%). An even pace would give 67%. By the method above, 41% to 81% waited, most likely 65%. But photos show what is on the shelf, which trails what is being printed. If the lag is six months, it is 22% to 75%, most likely 53%.
- *EU food labels.* The rules were adopted in October 2011 and [applied from December 13, 2014](https://www.legislation.gov.uk/eur/2011/1169/article/55). In checks of 20 UK products, [4 complied in April 2014, 8 in July and 11 in the final report](https://www.gs1uk.org/insights/press-releases/171114-final-picture-of-fic-compliance-emerging). Some of the rest may have changed their label and still made a mistake. The report says brand owners "wish to minimise unwelcome wastage and are therefore giving themselves as much time as possible."

The bioengineered figure rests on 8 labels among 162 products, and one volunteer took over half the photos. The way products were chosen was settled after a first look at the data. The share also counts labels that never needed the disclosure, or gave it by text message or a scan code, as not changed. That matters only if their number shifted over time.

So late changes look typical, not a result of FDA moving its deadline. Neither check shows whether late labels cost more. The EU quote is a reason to doubt it: waiting to use up old packaging saves money.

**Did the rest of the package change too?** If late labels usually changed as part of a redesign, they cost little extra. To check, the fronts of 231 US products were compared in dated Open Food Facts photos from 2016 to 2022. In 118 the Nutrition Facts label went from the old format to the new one. In the other 113 it did not change. An AI model judged each pair in shuffled order, without knowing the group, under rules written beforehand. 29 pairs could not be judged.

| Front of the package | Label changed (101) | Label did not (101) |
|---|---|---|
| Redesigned | 23% (16% to 30%) | 12% (7% to 17%) |
| Any visible change | 39% (31% to 46%) | 16% (10% to 22%) |

- Labels and designs do change together more often than chance, but most label changes came with no visible change to the front.
- The same holds for late changes. Among 85 products still showing the old label in 2019 or later, 20% were redesigned and 39% had any visible change.
- About 50% of labels waited, and about 61% of late ones showed no change on the front. Together that gives about 30%, the figure the model already used.

This supports the 30% but does not prove it:

- A front that looks the same does not mean the label cost more. The company may have changed it when it was reprinting or replacing printing plates anyway.
- The front may have changed at a different time from the label. The photos are about 21 months apart, so 39% may be too high.
- Only one reviewer judged the photos, and the products are those that volunteers chose to photograph.

It also raises a doubt about labels changed on time, which the next section takes up. If every label with no visible front change cost the full amount, whenever it changed, the ultra-processed label would cost $3.0B, not $2.5B. The judgments are in `scripts/label_photos.csv`, and `scripts/label_photos.py` explains the method.

### How often labels change anyway

The cost of an on-time label depends on this. FDA assumes that with two or three years' notice, every national brand can fold a new label into one it already planned. The evidence says most can, but not all.

| Source | What it says |
|---|---|
| [FDA's 2025 front-of-package analysis](https://www.fda.gov/media/185202/download) | "Most products that voluntarily relabel do so in a two- to five-year cycle, with private-label products less likely to be relabeled in any given year" |
| [UK Food and Drink Federation](https://www.fdf.org.uk/fdf/business-guidance-hubs/food-safety-labelling/food-labelling/changing-food-and-drink-labels/) | Label updates usually start "every 18 months, although this can be as infrequent as every 5 years for certain products." Full brand refreshes come about every 3 years |
| [Survey of Australian and New Zealand alcohol makers](https://www.foodstandards.gov.au/sites/default/files/2023-12/Longer-Report-Survey-Alcoholic-Beverages.pdf), figure 16 | About 43% of bottles and 85% of cans go 3 to 5 years between label changes |
| USDA's file, for makers that report directly | After about 3 years, 54% of products had a new ingredient list, and 82% had some change that would need a new label |
| Package photos, above | Over about 20 months, 16% of fronts changed when the Nutrition Facts label did not |

- **FDA's two figures do not fit together.** If cycles are spread evenly from two to five years, 39% of labels would have no planned change within 24 months, and 16% within 36 months. FDA's model uses 0% for national brands in both cases. The cycle also leaves out products that never relabel by choice, so 16% could be low. FDA says the model was built on [discussions with trade associations and product manufacturers](https://www.fda.gov/media/90042/download). RTI's August 2015 labeling report ([PDF on Regulations.gov](https://downloads.regulations.gov/FDA-2016-N-2527-2681/content.pdf)) was not available when this section was written and has not yet been checked for its underlying redesign-cycle details.
- **USDA's count is probably too high.** Records are often sent because something changed, and some changes are only a new way of reporting. It also misses changes to the design alone. `scripts/label_changes.py` has the details.
- **Printing plates do not settle it.** Plates wear out from use, not age, and a trade group says there is ["no standard to the predictability of plate life"](https://www.flexography.org/industry-news/plate-sleeve-life-factors-influencing-longevity-extend-duration). No public count of how often food companies replace them was found. A worn plate also saves only the plate, not the design work. The UK federation puts plates at £600 to £3,500 and cylinders at about £10,000.

**How the model uses it.** The expanded method spreads redesign cycles evenly from two to five years, and puts each label at a random point in its cycle. A label with no redesign due before the deadline costs the full amount. The model uses this share or FDA's, whichever is higher:

| Time to comply | National brands, FDA | National brands, this model | Store brands, both |
|---|---|---|---|
| 12 months | 89% | 89% | 95% |
| 24 months | 0% | 39% | 74% |
| 36 months | 0% | 16% | 43% |
| 48 months | 0% | 4% | 0% FDA, 4% this model |

The even spread is an assumption. Store brands relabel less often, so at 48 months 4% is probably low for them. The FDA method keeps FDA's figures.

This is what the share does to the one-time cost, with everything else the same:

| National brands with no planned change in time | Ultra-processed label | FDA's Nutrition Info box | Canada's symbol |
|---|---|---|---|
| 0% (FDA) | $2.4B | $1.3B | $194M |
| 16%, or 9% for Canada's 41 months (used here) | $2.5B | $1.6B | $212M |
| 40% (a high case) | $2.8B | $1.9B | $265M |

It matters much less where recipes change. The dye ban and the sodium targets each rise by 1% or less.

### Cautions and research on deadlines

**Three cautions about late labels:**

- FDA moved the deadline. It was July 2018 until an extension was proposed in 2017. Some companies probably paused, so a fixed date might show less waiting. The two checks above suggest it would not.
- Small companies had an extra year, so some that look late were not.
- A label changed in the last year may still have been part of a planned redesign, and then it cost no more. In the photos above, most came with no visible change to the front, but that does not show what they cost.

**What research on deadlines says.** It supports some delay, but not that everyone waits:

- *Businesses filing taxes* in Pakistan used [70% of any extension](https://ora.ox.ac.uk/objects/uuid:532cac0c-46c2-4020-9265-4c1b267d0b99/files/sx920fx32h) they were given. The author concludes that "time is not a binding constraint."
- *Accounting rules:* only [30 of 3,397](https://business.columbia.edu/sites/default/files-efs/imce-uploads/CEASA/Events%20Page/Effects_asc_606_revenue_recognition.pdf) US-listed firms adopted a new revenue standard early in 2017. But that rule had a set start date and little reason to go early.
- *Enforcement:* a [study of farm rules](https://ideas.repec.org/a/kap/regeco/v57y2020i3d10.1007_s11149-020-09405-0.html) predicts that a firm unlikely to face enforcement "will delay compliance." Only the abstract was read.
- *Work teams:* the best-known study, of [eight project teams](https://web.mit.edu/curhan/www/docs/Articles/15341_Readings/Group_Dynamics/Gersick_1988_Time_and_transition.pdf), found they changed course halfway to the deadline, not at the end.
- *Individuals* do rush. The classic "deadline rush" study had [fewer than 30 students](https://physicstoday.aip.org/letters/a-universal-law-of-procrastination), so it says little about companies.

None of these is about food labels, so none is used to set the number.

## When companies change their recipes

A rush could cost more here. RTI charges 1.75 to 3 times as much for recipe work with 12 months to go. The model charges [part of that](#what-a-short-deadline-costs), and only when the law itself gives little time.

**Companies do finish late.**

- *UK sugar levy.* This is the best evidence. It was announced in March 2016 and began in April 2018. The share of drinks over the sugar limit fell ["only slowly at first but with rapid changes just prior to the implementation"](https://doi.org/10.1371/journal.pmed.1003025) (via PubMed). Reading the paper's chart, about 80% of the drop before the start date came in the last 12 months. An even pace would put about half there. The rates were not confirmed until 13 months before the start.
- *Chile's warning labels.* The rules were [published in June 2015](https://cambridge.org/core/journals/european-journal-of-risk-regulation/article/chiles-black-stop-sign-for-foods-high-in-fat-salt-or-sugar/1FDF4956DC819D121C3CFBDF7E542214) and began a year later. Four months before they began, [fewer than 2% of products](https://doi.org/10.1111/obr.12870) had changed enough to avoid a warning. Seven months after, products with a warning-level nutrient had fallen [from 51% to 44%](https://doi.org/10.1371/journal.pmed.1003220) (both via PubMed).

**But finishing late is not the same as rushing.**

- Recipe work takes time. A trade article on dyes says two of the steps alone ["normally eat six months to two years"](https://foodindustryexecutive.com/2026/08/wk-kellogg-pulled-artificial-colors-a-year-early-heres-what-that-costs-a-line/) per product. A project started on day one of a two-year deadline can easily finish in the last year.
- Rushing is expensive, so a company with enough time has good reason to avoid it. Waiting a year saves perhaps 7% in financing. By RTI's figures, rushing adds 75% to 200%.
- Twelve months may not be a rush. When FDA ended the use of partially hydrogenated oils, it noted that ["Industry has indicated that 12 months could be a reasonable timeframe for reformulation activities."](https://www.govinfo.gov/content/pkg/FR-2018-05-21/html/2018-10714.htm)

**How the model uses it.** The base estimate has no rushed work when the law gives enough time. The app has a slider, and the "What if" tab shows a test at 60%. That is the UK's excess over an even pace, treated as if all of it were rushed, so it is an upper bound on the share. Rushed work is charged like work under a 12-month deadline:

| | Base | 60% rushed | All rushed |
|---|---|---|---|
| Dye ban | $1.2B | $1.4B | $1.5B |
| Sodium targets | $1.5B | $1.8B | $2.0B |
| 2024 school meals rule | $12M | $13M | $13M |

**What would settle it.** Start dates for real projects, or actual costs for the same change at different speeds. Neither was found. USDA's file cannot help. Many of its records still listed partially hydrogenated oils years after the deadline, and too few records are updated after 2023 to follow Red 3, whose deadline is January 2027.

**Why labels are treated differently.** A late label costs about $12,000 more, which a company might accept to use up old stock. Rushing a recipe costs far more. This is a judgment.

### What a short deadline costs

RTI's panel of food industry experts [set these factors](https://downloads.regulations.gov/FDA-2012-N-1210-0882/content.pdf) in 2014. Costs rise for "overtime labor, additional staffing, and rush charges with vendors and suppliers," and for discarded ingredients and packaging. The report gives no data behind them.

**Older research agrees with RTI.** Studies of industrial projects in the 1970s and 1980s found that finishing 1% sooner [cost 1% to 2% more](https://marriott.byu.edu/upload/event/event_368/_doc/Hawk.%20Cost%20of%20Accelerating%20Tech%20Transfer.pdf). RTI's factors work out to 0.8% to 1.2%, at the low end. But most of those studies asked managers to guess, had few projects, and none was about food.

**Newer and more direct evidence points lower.**

- *A much larger study.* It covered [459 real oil and gas projects](https://ebslgwp.hhs.se/heccah/abs/heccah1283.htm). For about 88% of them, going faster would have cut costs. Delays cost money too. Oil projects are far from recipe work, and these companies chose their own schedules
- *The one real rushed food case found.* A large company [changed 187 product lines](https://www.fda.gov/media/170845/download) in under a year for $134,000 each, about $200,000 today. The model's cost with no rush, for a large company and an even mix of easy and functional changes, is about $190,000. With RTI's factor of 3 it would be about $570,000. This is one company, reported secondhand

**FDA once gave a different reason.** A 2013 FDA memo put the one-time cost of replacing partially hydrogenated oils at [$2.7 billion with one year, $2.3 billion with two and $1.3 billion with three](https://food.ec.europa.eu/system/files/2019-04/fs_labelling-nutrition_transfats_is-study-report.pdf) (page 389 of an EU study; the memo itself is no longer online). That is about twice as much at one year as at three. But the reason it gave was that more time lets companies combine the work with changes already planned. It did not mention rushing. These were estimates, not actual costs. The model counts combined work [separately](#recipe-changes-already-planned), so using this ratio as well would count it twice.

**The factors apply to every step.** Deciding what to do and keeping records should not cost more in a hurry, but they are only 4% to 9% of the cost. Leaving them out would barely matter.

**How the model uses this.** RTI's factors set the most a short deadline can add, because nothing better gives numbers for food at each deadline. The expanded method then charges only part of the extra cost. The part is drawn from 0% to 100% in each simulation, most likely 50%. So the range runs from "a deadline costs nothing extra" to "RTI is right". The two ends come from the evidence above. The middle is a judgment, because nothing shows where the truth lies between them. The FDA method keeps RTI's factors in full.

This table shows the middle estimate if the part were fixed instead. The "What if" tab has the same tests:

| | Months | No extra cost | **Used here** | All of RTI's extra | Twice RTI's extra |
|---|---|---|---|---|---|
| Dye ban | 24 | $1.15B | **$1.20B** | $1.25B | $1.33B |
| Dye ban, if due in a year | 12 | $1.18B | **$1.54B** | $1.82B | $2.19B |
| Preservative ban | 24 | $442M | **$474M** | $506M | $560M |
| Nitrite ban, any source | 24 | $1.47B | **$1.52B** | $1.56B | $1.63B |
| 2024 school meals rule | 14 | $10M | **$12M** | $14M | $17M |
| 2026 school meals proposal | 31 | $227M | **$233M** | $238M | $246M |

The sodium targets do not change, because they allow three years. So the factors matter little at two years or more, and a great deal at one. At two years they apply only to the largest companies, so results for small companies do not change.

An earlier version charged all of RTI's extra cost. The change lowered the estimates above by 2% to 14%, and by 15% for a dye ban due in a year. It does not cover the chance that RTI's factors are too low. The older studies above leave room for that, since RTI sits at the low end of their range, but they are weak evidence for food. The last column shows what it would mean.

## Front-of-package labels

A policy can require a label on the front of the package, for every product or for those that meet a definition. Three are built in. The third, Canada's, is a [test of the model](#testing-the-model-on-canada).

**FDA's proposed Nutrition Info box (2025).** Every product gets a new label. FDA put this at [$1.3 billion](https://www.fda.gov/media/185202/download), or $0.9 to $1.8 billion, in 2023 dollars. The model's FDA method gives $1.0 billion in the same dollars. The expanded method gives $1.6 billion in 2025 dollars, because it assumes some labels are done in a hurry and some have no redesign due in time. The gap in the FDA method is mostly store brands, whose labels are harder to change on schedule. The model counts 23% of products as store brands, from USDA's file. FDA used shares from its labeling model that it did not publish. The model leaves out recipe changes made to escape a "high" rating.

**A label on ultra-processed foods.** This one is theoretical. No one has proposed it.

### The definition

HHS and USDA [proposed a research definition](https://www.foodsafetynews.com/2026/12/link-available-to-file-comments-on-proposed-definition-of-ultra-processed-foods/) in December 2026. A processed food is ultra-processed if it:

- (a) "contains a certified color" or "a nonnutritive sweetener", or
- (b) contains "a chemical preservative" or "an added ingredient with the physical or technical functional effects described in 21 CFR 170.3(o) that imparts sweetness, flavor, or texture to a food."

Four kinds of food are let off (b), but not (a): infant and medical formula, foods that meet FDA's definition of "healthy", whole foods and combinations of them, and foods with a single ingredient.

The agencies say the definition is for research. According to [Covington](https://www.cov.com/en/news-and-insights/insights/2026/12/hhs-and-usda-propose-federal-research-definition-of-ultra-processed-food), they say it does not by itself establish that a food is harmful, and that states should not rely on it in laws. Comments are open into early 2027, and published closing dates disagree, so it may change. The docket's own copy could not be opened. The text above is from a news site that printed it in full.

**The draft can be read more than one way.** Sugar is a "nutritive sweetener" and spices are "flavoring agents" under [21 CFR 170.3(o)](https://www.ecfr.gov/current/title-21/chapter-I/subchapter-B/part-170/subpart-A/section-170.3), so both seem to count. The agencies also ask whether to exempt "natural herbs, spices, and flavorings", which suggests they do. Others [read it more narrowly](https://www.marlerblog.com/case-news/the-federal-definition-of-ultra-processed-food-is-out-it-is-for-research-only-it-counts-every-sucralose-soda-and-keeps-nitrite-cured-meat-in-and-it-will-not-say-the-word-harm-here-is-the-scorecard/), so that a food made of refined starch, oil, sugar and salt is not ultra-processed. The model offers three readings:

| Reading | What counts | Products covered | One-time cost | Each year after |
|---|---|---|---|---|
| As drafted (base case) | Certified colors, low-calorie sweeteners, preservatives, flavors, emulsifiers, thickeners and other texture additives, sugars and syrups, spices, plain starch | 81% | $2.5B | $0.9B |
| Spices exempt | The same, without spices, herbs and natural flavors | 78% | $2.5B | $1.0B |
| Additives only | The same, without sugars, spices and plain starch | 73% | $2.6B | $1.4B |

Covering fewer foods does not lower the cost, because more companies then find it possible to escape the label.

**How products are sorted.** The model searches the ingredient lists of 152,605 products. Three calls matter:

- *Not counted:* salt, vinegar, citric acid, cultures, enzymes, natural colors, vitamins, minerals and baking powder. A strict reader might count acids as flavoring.
- *Whole foods:* the model has no separate test. A food with none of the ingredients above passes by default. Plain bread, cheese and milk do.
- *Healthy:* the model uses FDA's limits on added sugars, sodium and saturated fat, and requires a whole food first on the list. Labels do not show how much of each food group a product holds, so it lets off somewhat too many.

**Checks.** With additives only, 71% of products in USDA's file are covered. The Chicago paper below found 72% in the same file, using an earlier definition of that kind. In 70 random products read by hand, 2 were clearly sorted wrong. Both causes are fixed. That sample is small, and one person's reading is not a test of the law.

### What companies do

A company can carry the label, change the recipe to avoid it, or drop the product.

**Avoiding the label means removing every reason for it.** Only 10% of covered products have a single reason. One color, preservative, flavor or additive counts as a functional change. Sugar, low-calorie sweeteners, or two or more reasons count as a major one. This is a judgment.

**Some foods cannot avoid it.** Where fewer than 1 in 20 products goes without the label today, the model rules out a recipe change. That covers 57% of labeled products, such as cookies, candy, ice cream and flavored chips. The cut-off is a judgment. For nutrient limits the model uses a [stricter rule](#products-that-cannot-meet-a-limit). Using that here would lower the cost, because fewer companies would try to change:

| Who could avoid the label | Products that could | One-time cost | Each year after |
|---|---|---|---|
| Any food where 1 in 20 products does (used) | 42% | $2.5B | $0.9B |
| 4.5 times the share that does today | 32% | $2.5B | $0.7B |
| 2.1 times | 22% | $2.4B | $0.5B |
| 0.9 times | 10% | $2.2B | $0.2B |

The looser rule stays for labels. Here a product that cannot change only carries the label, so little depends on it, and no law of this kind has been tried.

**How much less a labeled product sells** drives the choice. No study of real sales under an ultra-processed label was found. The model uses 0 to 26%, most likely 10%, compared with an unlabeled product of the same kind:

- In Chile, warnings on sugar, calories, sodium and saturated fat cut sales by 26% for cereal and 10% for soft drinks ([Barahona et al.](https://business.columbia.edu/sites/default/files-efs/citation_file_upload/foodlabels_policy.pdf)).
- In Ecuador, labels had almost no effect on what people bought, according to the Chicago paper.
- Trials measure what people say they would buy. A warning lowered that among 4,107 US Latino adults ([DOI](https://doi.org/10.1016/j.amepre.2026.108643)). Adding one to existing nutrient warnings made no significant difference in Brazil ([DOI](https://doi.org/10.1186/s12966-024-01664-w)). Both are from PubMed.

| Labeled products sell | One-time cost | Each year after | Sales reformulated |
|---|---|---|---|
| The same | $2.1B | none | 0% |
| 5% less | $2.1B | $0.04B | 6% |
| 10% less | $2.4B | $0.7B | 14% |
| 26% less | $3.8B | $2.2B | 29% |

**Lost sales are not in the total.** When a label moves shoppers from one cereal to another, one company's loss is another's gain. In the base case labeled products lose about $2.3B in profit over their lives. The model shows this separately. It assumes people still buy as much cereal, which is what Barahona et al. found in Chile. Once most rivals carry the label too, a labeled product loses less compared with today, but escaping the label is still worth as much.

**Checking every product.** Companies must work out which products need the label, including those that do not. The model uses $1,500 per product, from $376 to $3,084. The range is USDA's for simple cases under its bioengineered food rule, as reported in the Chicago paper. USDA's own document was not checked. This adds about $0.6B, and is probably high for companies with many similar recipes.

### Comparison with the Chicago estimate

[Philipson, Fisher and Zhang](https://bpb-us-w2.wpmucdn.com/voices.uchicago.edu/dist/d/3128/files/2026/10/Economic-Costs-of-UPF-Labels-Oct-18th.pdf) (October 2026) estimated a similar label before the federal draft came out. They got $14.2 billion a year, or $6.7 to $7.7 billion at first-year rates of change. This model gives $0.9 billion a year on the same terms (10 years at 3%), with a range of $0.2 to $2.6 billion. Two things explain most of the gap:

- **Cost per recipe.** They use FDA's $1.2 million. This model's average is about $290,000. [Why](#why-rtis-costs-are-high)
- **How many recipes change.** They apply Chile's rate, 26% of labeled products, to all of about 260,000 recipes. That rate comes from [a study](https://doi.org/10.1186/s12916-025-03878-6) (via PubMed) of "the best-selling packaged foods and beverages". This model has about 1% of products changing, but they hold 16% of sales. The two may be closer than they look, since both say it is best sellers that change.

If 26% of all recipes did change, at this model's cost, recipe changes alone would come to about $18 billion once, or $2.1 billion a year over 10 years, plus higher ingredient costs. So the count of recipes matters a great deal, and this model could be too low. Chile's limits could often be met by cutting one nutrient. This label would mean removing every trigger, which points the other way.

## How hard a change is

The model has three levels of difficulty, from RTI. The user picks one level for every product, or a mix. This matters for any ban. Here is the evidence for dyes:

- *By RTI's own definition, dyes sit in the middle.* A minor functional ingredient is ["used at low levels with functional or food safety effects (e.g., micro-component or less than 2% by weight"](https://downloads.regulations.gov/FDA-2012-N-1210-0882/content.pdf). Dyes are far below 2%.
- *Some replacements are close to the top level.* A manufacturer told RTI that natural colors are used at ["1%–2% compared to 0.01%–0.1%. When you are adding an ingredient at 2%, it affects the viscosity of the mass."](https://candyusa.com/wordpress/wp-content/uploads/2026/07/Natural-Colorant-Roadmap_Digital.pdf) That report was paid for by the candy industry.
- *Difficulty varies a lot by product.* Scotland's food agency [asked small food makers](https://www.foodstandards.gov.scot/downloads/Final_Report_-_Evaluation_of_the_progress_made_by_Scottish_SMEs.pdf) about dropping six dyes. Of nine that had done it, three found no product hard to change. The other six named items such as red icing, cake decorations and preserved cherries. One dessert maker found gels over fruit easy and gel swirls harder. A candy maker said it could not change, because the other colors "could not withstand the temperatures" of boiling sugar.
- *It gets easier.* In 2016 a large cereal maker [dropped blue and green pieces](https://www.foodprocessing.com/business-of-food-beverage/business-strategies/news/11314609/trix-cereal-returns-to-artificial-colors) because it had no natural replacement, then brought the dyes back in 2017. In August 2026 it said [all its US cereals](https://abc7ny.com/post/lucky-charms-trix-go-au-naturel-general-mills-ditches-artificial-colors/19745485/) were free of artificial colors.

**What the model does.** The middle level stays. It is the best single choice, but no source measures the share of easy and hard products. The dye ban costs $0.5B if every product is easy and $1.8B if every one is hard. Neither is likely. If a fifth were easy and a fifth hard, the cost would stay close to $1.2B. If half were easy it would be about $0.8B, and if half were hard about $1.5B. A law can now have a mix of levels, and the [preservative ban](#testing-the-model-on-preservatives) uses one. The dye ban does not, because nothing shows what the shares should be.

**FDA has gone lower for another additive.** Its [analysis of the brominated vegetable oil ban](https://www.fda.gov/media/179832/download) used the easiest level.

## Testing the model on Canada

Canada requires a symbol on packaged foods high in saturated fat, sugars or sodium. The rule was [published in July 2022](https://gazette.gc.ca/rp-pr/p2/2022/2022-07-20/html/sor-dors168-eng.html) and took effect on January 1, 2026. It is a useful test because Health Canada published its own estimate and researchers have tracked what companies did.

**No one has published what it cost.** So the test covers what companies did, not what they paid. The other cost figures here are forecasts, like the model's.

**How the case is built.** The model applies Canada's thresholds to USDA's file of US products, then scales to Canada's 80,000 products and to a population 12.2% the size of the US. The threshold depends on Health Canada's [reference amount](https://www.canada.ca/en/health-canada/services/technical-documents-labelling-requirements/table-reference-amounts-food/nutrition-labelling.html) for each food. Foods are matched to those amounts by name, and some matches are rough. Many of the amounts were read from an automated summary of that page, because the page could not be downloaded.

### Products that need the symbol

| | Share |
|---|---|
| Model | 57% |
| [Health Canada](https://gazette.gc.ca/rp-pr/p2/2022/2022-07-20/html/sor-dors168-eng.html) | 57.5% |
| [Toronto study](https://doi.org/10.1371/journal.pone.0330720) of 17,008 products (via PubMed) | 54% |
| [Québec's food observatory](https://doi.org/10.60918/37582), 15 kinds of food | 60% |

This is less of a test than it looks. The rule uses the serving on the package if it is larger than the reference amount. A US serving is not a Canadian one, so the model uses the reference amount alone. That choice was made after comparing with Québec's figures. With US servings where they are larger, the share is 62%.

By kind of food, the model is within 10 points of Québec on average. It is far too low for crackers (8% against 35%) and too high for bread (60% against 37%).

### How many recipes changed

| | Products reformulated |
|---|---|
| Health Canada's assumption | 20% |
| Model | 1.3%, holding 19% of sales |

What happened before the deadline looks more like the model:

- The observatory compared about 5,100 products with about 5,800 roughly five years later. The share on sale that needed the symbol went from 58.9% to 60.3%. If 20% had been changed to avoid it, the share would have dropped by about 12 points.
- Weighted by sales, the share fell from 59.2% to 53.8%. The largest drop, 40 points, was in sliced bread, measured in 2021, before the rule was final. Milk and plant drinks (12 points) and snacks (9 points) also fell. The model's 19% of labeled sales would be a drop of about 11 points, twice what was seen. Before recipe changes were priced by what comes out, the model had 10% of sales, or about 6 points. So the new pricing is better founded, but it fits this one result less well. Only changes made before the deadline were measured.
- A [Toronto study](https://doi.org/10.1017/S136898002400226X) of 5,774 products from 2017 to 2020, also before the final rule, found changes were "minimal and bidirectional".

**This does not settle it.** The surveys ended in 2025, and Health Canada expected companies to wait until the last year. In Chile most of the change came once the law was in force. No study of products after January 2026 was found.

### What the label did to sales

[NielsenIQ](https://nielseniq.com/global/en/wp-content/uploads/sites/4/2026/05/How-Health-Regulation-and-Longevity-are-Reshaping-Canadian-FMCG-Demand.pdf) tracked products that need the symbol up to April 18, 2026. The number sold fell 5.6% over the year, and 4.8% in the last 12 weeks. All food and drink fell 0.1% over the year. So these products were already declining, and the decline did not speed up after the deadline.

The model uses 0 to 8%, most likely 4%:

- *Zero:* there was no visible new drop.
- *8%:* the whole gap between labeled and other products over the year. NielsenIQ says labeled products are over a third of sales. At one third, other products grew about 2.7%, so the gap is about 8 points.
- *4%:* halfway. This is a judgment.

Labels appeared gradually during 2025, so some of the earlier decline could be the label's doing. NielsenIQ itself says "the jury is still out".

### Cost

In millions of 2025 US dollars:

| | Labels | Recipes | One-time total |
|---|---|---|---|
| Health Canada | $990 | $920 | $1,910 |
| Model | $181 | $21 | $212 ($119 to $357) |
| Model, if every company leaves labels to the last year | $326 | $22 | $370 ($227 to $577) |
| Model, if none do | $109 | $20 | $136 ($75 to $227) |
| Model, if labeled products sell up to 26% less, as in Chile | $175 | $111 | $300 ($155 to $571) |

The model is about a ninth of Health Canada's figure. Cost per recipe is not the reason: Health Canada used about $100,000, close to the model's.

**Recipes.** Health Canada multiplied its cost by 9,205 products. The model finds that most products sell too little to repay a new recipe. It puts the typical one at about $20,000 a year in Canada. That is a rough figure, scaled from US sales by population.

**Labels.** Average label costs fall in steps:

| Step | Labels, $ millions |
|---|---|
| Health Canada: 46,023 products at $21,600 | 994 |
| The model's cost for a label changed on its own, about $14,000 | 632 |
| Most labels changed during a redesign that was coming anyway | 286 |
| Products due to be retired, or not worth relabeling, left out | 191 |

**Timing is the biggest step.** Health Canada assumed companies would "opt to wait until the final year" to use up old labels. The model has 30% of labels done in a hurry on average, based on [what US companies did](#when-companies-change-their-labels). No data on when Canadian labels changed was found.

Health Canada's unit cost is also the top of its range, which starts at C$13,473. An [earlier draft](https://gazette.gc.ca/rp-pr/p1/2018/2018-02-10/html/reg2-eng.html) explains that it averaged what industry submitted, then gave extra weight to the higher answers.

### What this changes

- **Turnover holds up.** The observatory found 45% of products gone after about 4.8 years, or 12% a year. The model uses 9%. Those that left held 6% of sales, which supports treating them as low sellers. Using 12% moves the estimates by less than 10%, so 9% stays.
- **Routine recipe changes may be too low.** In the Toronto study, sodium changed in 17.8% of products over three years, or about 6% a year. The model uses 4%, from 2% to 8%. Some of those changes could be new lab results or rounding, so 4% stays. At 6%, no estimate tested moves by more than 3%.
- **The ultra-processed label may be too high.** It assumes labeled products sell up to 26% less, from Chile. Canada's 0 to 8% would cut it from $2.5B to $2.1B, with yearly costs most likely near zero. The base case still uses Chile, because Canada's data cover less than four months after the deadline.
- **Late label work now counts.** This case raised the question. Counting it lifts the ultra-processed label from $2.0B to $2.5B. If every company waited, it would be $3.6B.

This should be rerun when the observatory's next survey comes out.

## Settings for any ban

Dyes are the only ingredients with full store data on the count and sales of affected products. Any other ban needs general rules. These were tested on eight other ingredients.

**The test.** RTI's [2026 report](https://candyusa.com/wordpress/wp-content/uploads/2026/07/Natural-Colorant-Roadmap_Digital.pdf) for the candy industry also gives store counts and sales for natural colors such as beet, annatto and turmeric. It was paid for by the industry, and its figures come from a store data company. For each one, the model's general rules predicted the count and the sales, and the store figures were set against them:

| | Store figure compared with the model's |
|---|---|
| Number of products | 0.82 times in the middle, from 0.37 to 1.47 |
| Sales per product, old rule | about half |
| Sales per product, new rule | 0.91 times in the middle, from 0.59 to 2.13 |

These ingredients were matched by name in USDA's file, so some of the gap is matching error. The sales figures are before the 15% added below.

**Counts were somewhat high.** Before foods with meat were added, the middle was 0.95. Adding them raised the model's count more than stores support, mostly for paprika. For a ban without its own count, the model now uses 0.82 times the share in USDA's file, from 0.5 to 1.25.

**Sales per product were about twice too high.** The old rule divided all US food spending by FDA's count of products. That spending includes food weighed in the store and other items with no label. The new rule uses packaged food sales from store data. This changes every estimate except the dye bans and the school rule:

| One-time cost, then each year after | Before | After, not yet counting meat |
|---|---|---|
| Sodium targets | $1.7B, $0.3B | $1.3B, $0.1B |
| Ultra-processed label | $2.5B, $1.6B | $2.3B, $0.8B |
| FDA's Nutrition Info box | $1.6B, none | $1.6B, none |
| Canada's symbol | $208M, $18M | $196M, $9M |

Products that sell less are less often worth fixing, so more are dropped. Yearly costs are a share of sales, so they fall by about half.

**Sales by kind of food had an error, now fixed.** Store sales are measured for groups of foods. Each group's average already reflects who makes those foods. The model then adjusted again, for how the makers of each food differ from food makers in general. So sales came out 72% too high for breakfast cereal, 24% for candy and 12% for bakery. They were 18% to 25% too low for drinks, dairy, sauces, meals and meat. Now the sales of all products in a group add up to the store figure, and a test checks it. The fix moved most totals by 1% to 5%, and the sodium limits set 40% lower by 10%. The dye and nitrite bans, the school rules and the allergen laws use their own sales figures, so they did not move. `scripts/rebuild_check.py` works the answer out again, one simulated product at a time, without the model's formulas. With every input at its center and no shared recipe work, both give $1.32B for the sodium targets, and both give $0.43B for the preservative ban.

**How much store data miss is a guess.** [Another data company](https://www.cdaweb.net/Portals/0/MarketPlace/2026/Education/Circana%20State%20of%20the%20Industry%20and%20Consumer%20Behaviors%20-%20Marketplace%202026.pdf) puts food and drink sales about a third higher than the total in RTI's report. Part of that is fresh food sold by weight. The model adds 15%, from 0% to 33%. This moves the sodium estimate by about 6% either way.

**Shared work now applies to every ban and limit.** USDA's file shows how many affected recipes each company has in a food group: 4.7 for dyes, 4.0 for BHA, BHT and TBHQ, and 3.5 for the sodium targets. Before, a ban built in the app assumed no sharing.

**What is still off.** With general settings, the dye ban would cost $1.7B ($0.8B to $3.7B), not $1.2B. The range includes the better figure, but the center is high. So the app says when a ban has not been checked against outside counts.

## Testing the model on preservatives

[H.R. 10913](https://www.congress.gov/119/bills/hr10913/BILLS-119hr10913ih.htm), introduced in October 2026, would ban food with any amount of BHA, BHT or TBHQ two years after it became law. All three slow rancidity in fats. It is the first ban in the model that is not about color.

**Result.** About $0.5B once ($0.2B to $1.0B) and $0.1B a year ($0.02B to $0.2B). About 12,000 products are affected. The model expects 38% of them to be dropped, but those hold 2% of sales. RTI's method gives $3.0B. About a quarter of the products are foods with meat. If the bill does not reach those, it would affect 9,000 products and cost $0.4B once.

**How many products.** 4.1% of products in USDA's file list at least one of the three. A second source is lower. The Environmental Working Group (EWG) counted these preservatives on 172,081 labels added from 2023 to 2025. Its three counts together are 0.83 times the shares in USDA's file. The model uses that, times the 0.82 found for other ingredients, so it lowers the share by 32%.

| | USDA's file | EWG |
|---|---|---|
| BHA | 1.1% | 1.0% |
| BHT | 2.4% | 1.7% |
| TBHQ | 1.7% | 1.6% |

[EWG's pages](https://www.ewg.org/research/ewg-evaluation-food-chemicals-bha) block automated reading, so its counts are taken from search results and should be checked by hand. EWG campaigns against these additives. No store data were found.

**How hard the change is.** This is the first case with a mix. In 37% of affected products, the preservative is listed only inside another ingredient, such as frying oil. The model calls those easy, since a supplier can change the oil. The other 63% are in the middle. The 37% comes from labels, but treating those as easy is a judgment.

| If every change were | One-time cost |
|---|---|
| Easy | $0.2B |
| The mix used here | $0.5B |
| In the middle | $0.6B |
| Hard | $1.0B |

**What it costs each year.** Rosemary extract is a common replacement. At 1,000 mg per kilogram of fat and about $40 a kilogram, it adds about 0.1% of sales in dry foods. Meat needs more. A study described by the [Institute of Food Technologists](https://www.ift.org/food-technology-magazine/reducing-oxidation-of-meat) found that rosemary at 1,500 to 2,500 parts per million did better than BHA and BHT in fresh and raw frozen sausage, and about the same in precooked sausage. The model uses 0.02% to 1.5%, most likely 0.2%. The price comes from [seller listings](https://plantin.alibaba.com/buyingguides/antioxidant-rosemary-Extract), which is weak evidence.

**What this does not test.** These preservatives are not what stops harmful germs, so this case does not test food safety. [Nitrites](#testing-the-model-on-nitrites) do. The case also leaves out:

- *Changes already under way.* FDA says ["packaged food label data indicate BHA use has declined in recent years."](https://www.fda.gov/news-events/press-announcements/fda-launches-assessment-bha-common-food-chemical-preservative) One large cereal maker said it would [remove BHT](https://www.packagingdive.com/news/wk-kellogg-ahead-schedule-cutting-bht-chemical-preservative-cereal-packaging/827256/) by the end of 2026. There is no list of pledges to subtract, so the estimate may be too high.
- *Packaging.* BHT can move into food from a package liner. The bill covers any amount, but labels often do not show this. That makes the estimate too low.
- *Food thrown out* if shelf life gets shorter. Only the top of the yearly range allows for it.

No published cost for this change was found to compare with.

## Testing the model on nitrites

**This case is theoretical.** No bill in Congress or a state was found that would ban nitrites in cured meat, as of December 2026. It is here because nitrite keeps food safe, which no other case tests.

**What nitrite does.** It gives cured meat its color and taste. It also holds back *Listeria* and the germ that causes botulism. According to PubMed, a [2020 study](https://doi.org/10.1016/j.ijfoodmicro.2020.108853) of cooked ham found that 30 mg per kilogram or more stopped the botulism germ, while "total removal of nitrite allowed outgrowth and toxin production during storage." A [2023 study](https://doi.org/10.1038/s41538-023-00228-9) found that *Listeria* grew faster without nitrite for about three weeks. In [smoked bacon](https://doi.org/10.1016/j.ijfoodmicro.2026.112166), cutting nitrite roughly in half was still safe, but less so in a warm refrigerator.

Other ways can work. In [cooked turkey and pork without nitrite](https://doi.org/10.1016/j.jfp.2024.100271), vinegar, cultured dextrose, rosemary and citric acid stopped both germs for 12 weeks. A German company made [20 batches of salami](https://doi.org/10.3390/foods15183301) without nitrite at full scale.

**The rule on celery powder decides the cost.** Celery powder supplies the same nitrite from a vegetable. Meat cured with it is sold as "uncured". So there are two versions:

| | Products | One-time | Each year after |
|---|---|---|---|
| Ban on added nitrite and nitrate. Celery powder allowed | 17,000 | $0.6B ($0.3B to $1.1B) | $0.7B ($0.4B to $1.2B) |
| Ban on every source | 21,000 | $1.5B ($0.8B to $2.9B) | $1.9B ($0.9B to $3.2B) |

In the second, competitors would also win about $1.7B in profit from dropped products. That is not in the total. FDA's method gives $3.5B and $14.7B.

**A ban on every source would clear many products off shelves.** The model expects companies to drop about half of the 21,000, holding 17% of sales. Some have no safe recipe. Most sell too little to be worth fixing.

**Almost all US cured meat uses one or the other.** In USDA's file, by product name:

| | Added nitrite | Celery or another vegetable | Neither listed |
|---|---|---|---|
| Bacon | 87% | 10% | 3% |
| Hot dogs | 77% | 16% | 7% |
| Ham | 67% | 20% | 13% |
| Pepperoni, salami and other dried or fermented meat | 62% | 17% | 21% |
| Jerky and meat sticks | 57% | 22% | 21% |

Some in the last column are misspelled labels, fresh cuts or other foods. Prosciutto is an exception, since much of it is only pork and salt.

**France shows it can be done for some meats.** These are products entered in [Open Food Facts](https://world.openfoodfacts.org), a public database, that list no added nitrite:

| Sold in France | Entered 2012 to 2017 | Entered 2021 to 2026 |
|---|---|---|
| Cooked ham | 6% | 29% |
| Bacon and lardons | 7% | 28% |
| Hot dogs | 4% | 37%, from only 78 products |
| Dry sausage | 9% | 14% |

Volunteers enter the products, so these are not shares of sales. Many use plant extracts, and France's food safety agency has [warned](https://www.pourquoidocteur.fr/Articles/Question-d-actu/45776-Nitrites-mefiez-vous-jambons-premiers-prix) that some of those contain nitrate that turns into nitrite. So a ban on every source could reach part of them too. `scripts/nitrite_france.py` does the count.

### How many products, and their sales

FDA's count could not be used, because it [leaves out meat](#fdas-count-leaves-out-meat). So the model starts from products in USDA's file and scales up. `scripts/nitrite_count.py` does that count.

- *Cured meat.* Stores have 2.2 to 2.8 products with paprika for each one in USDA's file, among bacon, sausage and hot dogs. The model uses 2.5, from 1.8 to 4. All bacon, sausage and hot dogs in stores, whatever they contain, give 7 to 9. Most of those sell very little. Using 7.4 for every packaged group would put the one-time costs at $0.9B and $1.9B, and yearly costs slightly lower. Packs of 4 pounds or more are left out here, since they go to restaurants.
- *Foods with cured meat in them,* such as pizza. The model uses 1.7, between the ratios for prepared foods and for all food.
- *Sales* of bacon, lunch meat, sausage, hot dogs and ham come from [store data](https://micausa.org/sites/default/files/content-files/Meat%20Market%20Insights/October_2025_210Analytics_Circana_HP_Meat_update.pdf), times the share of products that list nitrite. That understates sales with added nitrite, because small brands use celery powder more. It is in 10% of bacon products, but a bacon maker puts "uncured" at [about 2%](https://www.provisioneronline.com/articles/119399-all-eyes-on-thick-cut-bacon) of bacon sales. So the model raises that figure from $16.4B to $18B.

### Restaurants and store delis

An earlier version left these out. They add a lot:

| | Packaged for stores only | With restaurants and delis |
|---|---|---|
| Added nitrite, one-time and yearly | $0.4B, $0.4B | $0.6B, $0.7B |
| Every source, one-time and yearly | $1.0B, $1.1B | $1.5B, $1.9B |

*What restaurants and other kitchens buy.* No source gives sales of cured meat to them. Three routes give a range for meat cured with any source, at factory prices:

| Route | Sales a year |
|---|---|
| **Diets.** Pork was eaten away from home [24% of the time](https://ers.usda.gov/sites/default/files/_laserfiche/outlooks/37377/15778_ldpm13001_1_.pdf?v=13584) for processed pork in 1994 to 1998, and [27%](https://ers.usda.gov/data-products/charts-of-note/100421) for all pork in 2013 to 2016 | $5B to $6B |
| **Factories.** They shipped [$39.7B](https://www2.census.gov/programs-surveys/economic-census/data/2022/sector00/) of processed pork and sausage in 2022, plus some cured poultry. This is what is left after taking out uncured meat, stores, exports and meat in other foods | about $10B |
| **Pounds.** Kitchens used ["20 percent, or 1.2 billion pounds"](https://www.provisioneronline.com/articles/104782-porks-six-year-growth-is-the-fastest-in-foodservice) of their pork as bacon in 2017, against [900 million pounds](https://www.provisioneronline.com/articles/106759-bacon-report-powerhouse-protein) of bacon in stores. At $4 to $4.50 a pound, an assumed price, that is $5B. Ham, pepperoni and other meat could double it | about $10B |

The model uses $8.5B, from $5B to $11B. At the ends, a ban on every source would cost $1.6B to $2.1B a year.

*How many products they buy.* No public count was found. The model assumes 4,400, from 2,200 to 8,800, for cured meat from any source. That is what the sales come to if each product sells as much as packaged meat does. One recipe is often packed in many slice and case sizes, so these have about 0.35 recipes for each product, against 0.8 in stores. That figure comes from 524 large packs in USDA's file, most of them from two companies. Half as many products would lower a full ban's one-time cost from $1.5B to $1.4B, and twice as many would raise it to $1.6B.

*Store delis.* They sold [$8.4B](https://www.provisioneronline.com/articles/119223-consumers-favoring-pre-sliced-deli-meat) of meat in the year to June 2025. Not all of it is cured. In USDA's file, 57% of ham, turkey, roast beef, salami and similar products list some source of nitrite, and 43% list added nitrite. The number of products, 1,600, is worked out the same way as for restaurants.

These costs fall on the companies that make the meat. What restaurants would spend on new menus or suppliers is not counted.

### What replacing it costs each year

These are shares of maker sales for bacon, ham and similar meat. Other foods get less. All are rough.

- *Celery powder:* 1% to 6%, most likely 2.5%. A meat scientist said the gap with sodium nitrite is ["pennies versus dollars per pound."](https://www.provisioneronline.com/articles/107595-cleaning-up-the-ingredients-label-of-meat-products) Small-lot prices of [about $35 a pound](https://waltons.com/celery-powder-25-lb/) give 5% to 7%. Large buyers should pay much less. A [market report](https://growthmarketreports.com/blog/celery-powder-vs-sodium-nitrite-curing-guide) puts a full system at $0.22 a kilogram of meat, or about 3%. It says contract prices are not published.
- *No nitrite at all:* 3% to 18%, most likely 8%. That adds up three parts:
  - A replacement ingredient, 4%. The same report puts plant extracts at $0.38 a kilogram, or 5%.
  - More food thrown out, 2% to 3%. UK nitrite-free ham and bacon keeps [around 25 days, compared with 30 to 35](https://foodservicefootprint.com/is-the-future-of-ham-and-bacon-nitrite-free/).
  - High-pressure treatment for a third of products, 2%. It ["adds 15-20 cents per pound"](https://www.foodengineeringmag.com/articles/96804-hpp-gets-an-official-voice), according to an equipment maker in 2017.

Two French sources run higher. The makers' trade group claimed [an extra cost "of 10 to 15%"](https://www.franceinfo.fr/sante/cancer/viande-cancerogene/charcuterie-le-sans-nitrite-ni-nitrate-est-impossible-selon-la-federation-des-industriels_4256307.html) in 2021. A [2024 trial](https://draaf.auvergne-rhone-alpes.agriculture.gouv.fr/IMG/pdf/rapport_technique_complet_sauci-sans-nitr.pdf) of dry sausage found 18%, because it had to dry longer and lost weight. At 12.5% for cured meat, the yearly cost would be $2.5B. At 6%, it would be $1.3B.

Store prices rise more. A French consumer magazine found store-brand ham without nitrite cost [20% to 65% more](https://www.pourquoidocteur.fr/Articles/Question-d-actu/45776-Nitrites-mefiez-vous-jambons-premiers-prix) in 2023. That includes profit and better meat, so it is not a cost.

### Products that could not be made safe

A policy can now give the share of a group's products that no recipe would bring into line. They are dropped. For a ban on every source, the model uses 10% of chilled cured meat (0% to 30%), 5% of jerky and 40% of canned meat. Canned meat is highest because salt, nitrite and heating [work together](https://agris.fao.org/search/ar/records/65dfdfd50f3e94b9e5dd1df9) to keep it safe.

**These shares are judgments.** No study was found that measures them. Lab and pilot work suggests most dried meats could be made safely with a changed process. According to PubMed, [fermented sausages](https://doi.org/10.1016/j.foodres.2022.111685) made without nitrite did not let *Clostridium botulinum* or *Salmonella* grow, but this "requires accurate technological changes to guarantee the final quality." In [dry-cured pork loin](https://doi.org/10.3390/foods11060796), nitrite "did not affect the survival" of the germs tested. For [canned pork](https://doi.org/10.3390/foods14173080), cutting nitrite by a quarter worked best, and leaving it out hurt color, texture and freshness. That fits the model's order, with canned meat hardest, but gives no share. The French figures suggest whole kinds of cured meat would not vanish, except perhaps dry sausage and canned meat. The shares matter:

| Share with no safe recipe, in every group | One-time | Each year after |
|---|---|---|
| None | $1.1B | $2.2B |
| 10% | $1.5B | $2.0B |
| 30% | $2.2B | $1.5B |
| 50% | $2.8B | $1.1B |

Yearly costs fall because dropped products no longer need a replacement. The model also assumes competitors win most of a dropped product's sales. If a whole kind of food went, they would win less, and the cost would be higher. At the top of the model's range for that, the one-time cost is $2.1B.

### What it leaves out

- Lost sales if shoppers dislike gray ham, and losses to hog farmers. These could be larger than anything counted here. See below.
- New equipment, beyond what the price per pound covers. One UK company says its nitrite-free bacon factory took a [£17 million initial investment](https://www.finnebrogue.com/about-us/sites/bacon-factory/) in 2017. At $25,000 a recipe, the model's standard test, the one-time cost rises by 5%. If 400 US plants each spent $3 million, it would rise by $1.2B.
- Changes to USDA's own rules. It already lets products such as hot dogs be made without nitrite if they are [called "Uncured"](https://www.ecfr.gov/current/title-9/section-319.2). Its [bacon rules](https://www.ecfr.gov/current/title-9/section-424.22) set an amount of nitrite.
- Health effects in either direction: less nitrite, and possibly more illness from germs.
- Who makes these products. The mix of company sizes is the model's general one.
- Smoked fish is grouped with meals, but there are only 34 products in the file.

### What older studies found

No study was found that measures the same thing. But the US came close to phasing out nitrite in the late 1970s, and USDA estimated what a ban in bacon would do. Its [1978](https://ageconsearch.umn.edu/record/143237/files/nitriteinbaconsu44unit.pdf) and [1979](https://ageconsearch.umn.edu/record/143241/files/analysisofbanonn48unit.pdf) reports left out what companies would spend to change their products. They looked at prices and demand:

| Study | What it found, for bacon only | In 2025 dollars |
|---|---|---|
| USDA, 1978 | Hog farmers would have taken in "$580 million less" in 1976 | About $3B |
| Purdue, 1978, as USDA reports it | Sales of $110 million to $1.87 billion lost in the first year, if no bacon were sold at all | About $0.6B to $10B |

USDA assumed that 50% or 15% of the pork used for bacon would still be sold as something like it, and said of those figures, "Neither is based on research results." There was no celery powder then, so these compare best with a ban on every source.

They are not estimates of compliance cost, and should not be added to the model's. But they suggest that lost demand could cost more than reformulating. The French figures point the other way, since stores there now sell many of these products. A model of demand is on the [roadmap](roadmap.md).

The EU cut its limits in 2025. No published cost was found.

## Testing the model on allergens

An allergen law differs from the other cases. It bans nothing and sets no limit. But it reaches products that do not contain the ingredient at all, if they are made on the same equipment. FDA says allergens that get in by cross-contact ["are not to be declared"](https://www.fda.gov/media/117410/download) in the ingredients or the "Contains" statement, and that warnings such as "may contain" "cannot be used in lieu of good manufacturing practices and preventive controls." So a company has to keep the allergen out, or put it in and say so.

Two laws are modeled:

- **Sesame.** The [FASTER Act](https://www.govinfo.gov/content/pkg/PLAW-117publ11/html/PLAW-117publ11.htm) made it the ninth major allergen. It was signed in April 2021 and applies to food that enters the market from January 1, 2023. This case looks back, because what companies did can be measured.
- **Gluten grains.** [H.R. 9048](https://www.govinfo.gov/content/pkg/BILLS-119hr9048ih/html/BILLS-119hr9048ih.htm), introduced May 29, 2026, would add "gluten-containing grain": wheat, rye, barley and their hybrids. It would apply 18 months after enactment. Wheat already is a major allergen, so barley, rye and malt are what is new. Oats are not included.

| | New labels | May share equipment | One-time | Each year after |
|---|---|---|---|---|
| Sesame | 5,600 | 27,000 | $55M ($36M to $80M) | $13M ($7M to $25M) |
| H.R. 9048 | 27,000 | 18,000 | $155M ($102M to $225M) | $9M ($4M to $17M) |
| H.R. 9048, if wheat labels must change too | 82,000 | 18,000 | $418M ($266M to $625M) | $9M ($4M to $17M) |

**Which reading of H.R. 9048 is right is a legal question.** Under [current law](https://www.law.cornell.edu/uscode/text/21/343), a label must use the name the statute gives the allergen. The bill's name is "gluten-containing grain", and its definition includes wheat. Read strictly, "Contains: Wheat" might have to change on every product with wheat. The main case assumes not.

### What companies did about sesame

`scripts/allergen_count.py` follows the same barcodes in USDA's file from before the law (last listed before July 2021) to after it (listed since October 2022). "At risk" means the product had no sesame, but its company made one with sesame in the same food group.

| | Products | Changed around the law | Changed in an earlier period with no law |
|---|---|---|---|
| Bakery, at risk | 3,874 | 2.3% had sesame added | 0.1% |
| Bakery, not at risk | 8,426 | 0.1% had it added | none |
| Other foods, at risk | 19,087 | 0.1% had it added | under 0.1% |
| Bakery, with sesame | 479 | 7.3% had it removed | 0.6% |
| Other foods, with sesame | 2,251 | 1.8% had it removed | 0.3% |

So the law did lead bakers to add sesame, almost all of it in breads and buns. But most at-risk products stayed free of it on the label. A [published study](https://www.choicesmagazine.org/choices-magazine/submitted-articles/unintended-consequences-of-allergen-food-labeling) of the same file, by economists, found 240 additions and 182 removals from 2017 to 2024. It says "over 95%" of products with sesame always had it.

In breads and buns, only 12 companies added sesame, so the shares could easily have been different.

### The cost pieces

**Labels.** FDA says a "Contains" statement must list every major allergen in the food, ["even if they are declared in the ingredient list"](https://www.fda.gov/media/117410/download). So most products with sesame needed a new label even if "sesame seeds" was already in the ingredients. The model relabels products that contain the allergen and also have another major one, or that say only "malt" without naming the grain. It then takes off 5% for labels with no "Contains" statement. That share was read from photos of 55 US products with wheat, milk or soy, 53 of which had one. The cost of a label is the model's usual one.

**Checking.** Every recipe has to be looked at, since spices and flavors can hide an allergen. FDA's [estimate for sesame](https://www.govinfo.gov/content/pkg/FR-2024-04-11/html/2024-07663.htm) is one hour for each of 77,500 companies, or about 15 minutes a product. The model uses 15 minutes to 2 hours, most likely 30 minutes. That is a judgment.

**Controls on shared equipment.** Of the at-risk products, the model takes half to run on the same line as the allergen, from 25% to 76%. The top comes from a [2008 review](https://www.charm.com/wp-content/uploads/2018/06/EX-0191.pdf), which reports that 76% of plants that control contact through equipment share it and clean in between. The cost is [FDA's for a plant](https://www.fda.gov/media/94731/download) that has to add allergen controls: $427 to $976 to write procedures, and $1,300 to $7,000 a year, in 2013 dollars. That is spread over 4 to 16 products a plant has to protect, a judgment.

For gluten, products with wheat are left out on both sides, because wheat has to be controlled today.

**Adding the allergen.** The company pays for an easy recipe change, shared across about seven products as in USDA's file, and a new label. It also loses the shoppers who avoid the allergen. For sesame that is about [0.2% to 0.5%](https://pmc.ncbi.nlm.nih.gov/articles/PMC6681546/) of people, more if a whole household stops buying. For gluten, [7% of adults](https://ific.org/wp-content/uploads/2025-IFIC-Food-Health-Survey-Full-Report.pdf) say they ate gluten-free in the past year. That is one reason the model expects almost no one to add barley.

**Each company picks the cheapest:** controls, adding the allergen, or dropping the product. No source says how much control costs vary between lines, so that spread was set to match the sesame shares above. Bakeries need a wider spread than other foods. Dry seeds on bread are hard to clean away. The match is on the middle result, about 230 products with sesame added. The average across all runs is about 490, because in a few runs controls cost a great deal.

### Does it hold up?

**The sesame match is not a test,** because the model was set to it. What can be checked:

| Figure | Source | Model |
|---|---|---|
| New labels for sesame | FDA assumes [775 redesigns a year](https://www.govinfo.gov/content/pkg/FR-2024-04-11/html/2024-07663.htm), at $1.4 million plus 16 hours each | 5,600 in all, at about $5,800 each |
| Cost of a small label change | $2,000 to $4,000 for each product in [Australia](https://www.foodstandards.gov.au/sites/default/files/food-standards-code/proposals/Documents/P1044%20Report%20SD4%20-%20Consideration%20of%20costs%20and%20benefits.pdf) | About $5,800, because 20 months is short for a planned redesign |
| A wider allergen rule | [Canada's 2011 rule](https://gazette.gc.ca/rp-pr/p2/2011/2011-02-16/html/sor-dors28-eng.html): C$101.8 million once and C$12.95 million a year, for all allergens and gluten sources, in a market about a tenth the size | $55 million once and $13 million a year, for one allergen |
| Plants that need controls | FDA counts 16,285 food plants under its preventive controls rule | About 3,400 for sesame |

FDA's sesame figure is a yearly average for paperwork, not a full cost estimate. It counts far fewer labels than the model does. No estimate of what sesame actually cost the industry was found, from Congress's budget office, FDA or bakers.

**What bakers did suggests controls are often cheap.** The average commercial bakery adds about $7.7 million of value a year ([Census, 2022](https://www2.census.gov/programs-surveys/economic-census/data/2022/sector31/)). If it runs 6,000 hours a year, one lost hour a week would cost about $67,000 a year, or $8,000 for each of 8 products. The model puts the cost of adding sesame to one product at about $20,000, once. So after three years, stopping the line would have cost more. Yet about 98% of at-risk bakery products did not have it added. So most bakers must have avoided long stops, for example by making sesame products last before the daily cleaning. Some may also have relied on "may contain" labels, or done nothing.

**What moves the estimate.** For sesame, the one-time cost runs from $40M to $78M with the time to check a product, and from $46M to $76M with the cost of controls. If fewer products share a line, the yearly cost falls from $13M to $7M.

### What it leaves out

- **Recalls.** The economists counted 115 for sesame from 2012 to September 2024, 46% of them in 2023. They could cost more than anything here.
- **Lost production** during longer cleaning, and new production lines. By the [same Census method](#lost-production), one more three-hour cleaning a week would cost a busy bakery line about $18,000 a year in lost margin at a plant with 20 to 99 workers, and $111,000 at one with 100 to 499. FDA's figure is $1,300 to $7,000 for the whole plant. As with the check above, that suggests most bakers avoided extra stops.
- **Farms, grain elevators and mills.** [Millers](https://namamillers.org/wp-content/uploads/2026/06/4-20-26-NAMA-Comments-FDA-Gluten-RFI.pdf) say treating gluten as an allergen would add costs all along the chain, but give no amount. FDA [asked for information](https://www.govinfo.gov/content/pkg/FR-2026-01-22/html/2026-01121.htm) on this in January 2026.
- **Oats.** A law that covered them would cost more, since they are often mixed with barley or wheat in the field.
- **Taking the allergen out.** That happened to 7% of bakery products with sesame, but the model has them change the label instead.
- **Restaurants and store bakeries.**
- **Losses to people with allergies,** who had fewer safe breads. That is a social cost, not a cost to industry.
- **Which companies are affected.** The mix of company sizes is the model's general one.

## Testing the model on school meals

USDA [proposed new school food rules](https://www.govinfo.gov/content/pkg/FR-2026-12-04/html/2026-24643.htm) on December 4, 2026. They are not final. Comments [close February 2, 2027](https://www.govinfo.gov/content/pkg/FR-2026-12-21/html/2026-25892.htm). This case tests two things the model had not tried: several limits on the same foods, and deadlines that differ by food.

| Rule | Deadline |
|---|---|
| Snacks sold in schools: 5 g added sugars or less. No sugar substitutes in meals or snacks | July 2027 |
| Grain foods: under 10 g added sugars a serving | July 2028 |
| All grains 100% whole (half of them by July 2027) | July 2029 |
| No buying fried or partly fried foods, including foods "partially fried (not fully cooked) to set their coating" | July 2029 |

**Result: $233M once ($117M to $447M), then $101M a year ($32M to $195M).** By FDA's method, the one-time cost would be $3.9B.

| Foods | Products affected | One-time | Each year after | School sales dropped |
|---|---|---|---|---|
| Pizza, burritos, sandwiches and other meals with refined flour | 890 | $64M | $17M | 13% |
| Other grain foods with refined flour | 850 | $61M | $56M | 13% |
| Breaded chicken and turkey | 470 | $31M | $3M | 90% |
| Grain foods over the sugar limit, most of which also have refined flour | 420 | $26M | $22M | 17% |
| French fries, tater tots and other fried vegetables | 200 | $15M | $1M | 90% |
| Ice cream and other frozen desserts | 140 | $8M | under $1M | 70% |
| Fried chips | 90 | $7M | under $1M | 81% |
| Corn dogs and egg rolls | 30 | $6M | under $1M | 89% |
| Breaded fish | 110 | $5M | under $1M | 90% |
| Yogurt with sugar substitutes | 20 | $2M | $1M | 2% |
| Breaded beef and pork | 60 | $2M | under $1M | 91% |

Companies would stop selling about 64% of affected products to schools. Those hold 37% of affected sales, most of it fried food.

### Whole grain is the largest part

The whole grain and sugar limits on grain foods and meals make up $152M of the one-time cost and $95M of the yearly cost. Whole grain alone would cost $125M once and $72M a year.

**Nearly every school product would have to change.** School grains must already be at least half whole grain. The proposal asks for the other half. USDA's product file has 282 breads, buns, biscuits, bagels, muffins, pancakes, doughs and pastas sold to schools. All but one still have refined flour, though 249 also have whole grain. Of 355 pizzas, burritos and sandwiches, only 2 are all whole grain. USDA's own check of school catalogs found the same: "few of these items are 100% whole grain." Corn masa counts as whole grain here, as it does for [USDA](https://adecm.ade.arkansas.gov/Attachments/SP-34-2019_Crediting_Coconut_Hominy_Corn_Masa_and_Masa_Harina_112831.pdf). An earlier version counted it as refined. The file covers perhaps half of what companies sell to schools, so some 100% whole grain products exist that it misses.

**It can be done, but few companies do it now.** `scripts/school_replacements.py` counts wheat foods sold in stores that are 100% whole grain:

| Food in stores | Share that is 100% whole grain | Companies |
|---|---|---|
| Muffins | 13% | 22 |
| Sliced bread | 13% | 80 |
| Tortillas and wraps | 11% | 15 |
| Pasta | 7% | 51 |
| Biscuits | 5% | 9 |
| Pancakes and waffles | 4% | 6 |
| Buns and rolls | 3% | 25 |
| Bagels | 3% | 9 |
| Crackers and pretzels | 1% | 19 |
| Dough and crust | 1% | 6 |
| Croissants | none of 102 | 0 |

An earlier version of this table was too low, because it missed foods such as whole wheat bread with a little malted flour. As a test, the search now finds 93% of the 242 foods named "100% whole wheat" or "100% whole grain." Before, it found 49%.

So the model assumes that 5% of grain products (up to 15%) could not be changed. That share is a judgment. At 30%, the total would be $239M: less recipe work, but more lost profit.

### Fried foods are replaced, not reformulated

A baked nugget and a fried one are different products, and schools can already buy grilled chicken. So the model assumes that 90% of fried foods (80% to 95%) are replaced by other foods, not made another way. Three facts support this:

- USDA's [impact analysis](https://downloads.regulations.gov/FNA-2026-0859-0002/content.pdf) assumes it. Its cost table has a line for "Grilled chicken in place of nuggets." It gives no cost for reformulating fried foods
- No product on USDA's [list of school main dishes](https://www.fna.usda.gov/sites/default/files/resource-files/cnl-verificationreport-dec.xlsx) is named as both breaded and baked
- Many makers already sell the unfried food. Companies with 71% of the breaded chicken and turkey labels also have labels for unbreaded chicken or turkey. For beef and pork it is all of them

The cost is then lost profit. It depends on two things.

**How much of the business the same companies keep.** Selling both kinds does not mean winning both orders. New York City publishes [what its schools buy](https://data.cityofnewyork.us/d/usrf-za7k), item by item. The city did not ban breaded chicken, but it added roasted and grilled chicken in 2020 and bought 17.5 million pounds of it by 2025. Only 5% of that came from the companies that made its breaded chicken. The most in any year was 19%. This is one city, and a ban would push those companies harder to compete. So the model sits between the city's record and the label list:

| Food | Share of those sales kept | Why |
|---|---|---|
| Breaded beef and pork | 50% (10% to 90%) | Every maker also sells it unbreaded |
| Corn dogs and egg rolls | 30% (5% to 60%) | No close substitute |
| Breaded chicken and turkey | 35% (5% to 70%) | Makers with 71% of labels sell both. In New York City, 5% |
| Fries and other fried vegetables | 40% (10% to 70%) | Few companies, which also sell other potatoes. Judgment |
| Breaded fish | 20% (0% to 50%) | None of the four makers has a label for unbreaded fish, though plain fish may not need one |

If companies kept 25% of sales of all these foods, the whole rule would cost $245M once. At 80% it would cost $191M.

**How much leaves the industry.** When a store shelf is empty, about a quarter of the sales that a company loses go to no one. Schools are different: they must still serve a meal, so other food makers win most of that money. For foods in school meals, the model assumes that 10% is lost (0% to 30%). That is a judgment. It covers cooking from fresh ingredients and fewer students buying lunch. With the general figure instead, the total would be $332M. The 2024 school rule case uses the same 10%, which lowers its estimate from $14M to $12M.

Companies that lose school business would lose about $600M in profit to competitors. That is a real cost to them, but not to the industry as a whole, so it is shown apart from the total.

**Would plants convert instead?** If a version that is not fried were possible, the model's cost would fall to $217M once and rise to $140M a year, before any new equipment. The breaded foods on USDA's list come from 54 plants. Converting would leave their owners better off only if new equipment cost less than about $4.5M a plant ($2M to $10M). That assumes higher prices recover 90% of the added yearly cost. If prices recovered none, there would be almost nothing left to spend on equipment. No public cost for it was found. The app has a checkbox for this case.

### Each product is changed once

Many products break more than one limit. Of the 281 grain foods over the sugar limit in USDA's file, 256 also have refined grain. The model puts each product in one group and charges it for one recipe change. Charging those 256 separately for each limit would raise the total from $233M to $255M.

Each group has its own deadline, counted from the day of the proposal. Companies may wait for a final rule. If they lost six months that way, the one-time cost would be $238M, and the snack limits would be due in a month.

**Half of grains would be due two years sooner.** Schools must make half of their grains 100% whole by July 2027, seven months after the proposal. The model leaves this out, because no recipe could change that fast. USDA expects schools to manage with foods already sold, such as brown rice and oatmeal, which are on 23% of lunch lines. If half of the grain products did have to change by then, the total would be $249M.

### How many school products

An earlier version of this page said that school products are not in any open database. That was wrong. There are two:

- **USDA's product file** marks foods sold to child nutrition programs. The October 2026 release has 2,806 that are still sold, and 913 of them are grain foods
- **USDA's [list of Child Nutrition labels](https://www.fna.usda.gov/sites/default/files/resource-files/cnl-verificationreport-dec.xlsx)** has 2,817 main dishes. By name, 723 are breaded or fried, and 748 others have grain. In a hand check of 50 names in each group, all 50 in the first were right, and 2 of 50 in the second looked breaded

`scripts/school_count.py` does both counts. Neither list is complete. Companies in the product file hold about 47% of the labels on the second list, once parent companies are matched by hand (31% without that). So grain foods are scaled up by 1 to 2.1 times, most likely 1.45. No list covers fries, chips or frozen desserts well, so those counts are judgments.

**USDA's own count agrees on the share.** It checked grain foods in school catalogs. In its Table 14, 28% of items are at or over 10 g. The model's file gives 31%. The table's printed total of 730 items looks like an error: its rows add up to 593, and only 593 fits the 72% that USDA reports as meeting the limit.

### Sales

A [USDA study](https://fna-bwbufwdzbabpezgc.z01.azurefd.us/sites/default/files/SFSPIII_Appendices.pdf) lists what schools spent on each food in 2009-10, about $8.5B in all. No newer national study was found. The model raises those figures by 65% (35% to 85%). That comes from what school districts report spending on food service: [$21.3B in 2009-10](https://nces.ed.gov/programs/digest/d13/tables/dt13_236.20.asp) and [$34.1B in 2023-24](https://eric.ed.gov/?id=ED679904), counting small "enterprise" costs in both years, plus prices to 2025. An earlier version used consumer prices, which rose 47%. That would give $217M. Spending on staff is in those totals too, so this assumes that food kept its share. What schools buy has changed, partly because of the 2012 rules, so this is a weak spot.

Foods that already comply are left out of sales. Another earlier version counted them, such as whole grain cereals. They were about $73M of the $1.16B spent on grain foods in 2009-10. Snack sales are given a wider range, since snack rules began in 2014.

### Yearly costs

- **Whole grain.** 4% of sales, from 0 to 12%. The 4% is a judgment, now set with the help of school bids, below. Meals use a third of that, since flour is a smaller part of their cost
- **Fried foods.** This applies only to the few that are changed. USDA found that schools paid about 6 cents more a serving for grilled chicken than for nuggets in 2014-15, and the same for fries as for other vegetables. The model uses 3% of sales, up to 10%. The high end is a judgment

**What schools paid for whole grain.** Few public bids price the same food both half and 100% whole grain. A search of about 30 public files from about 18 school districts and purchasing groups found four pairs, all sliced bread:

| Bakery | Half whole grain | 100% whole wheat | Gap for the same weight |
|---|---|---|---|
| First, [Ohio, 2024-25](https://www.swepc.org/Downloads/24-25%20BAKERY%20RESULTS4.pdf) | $3.37 for 24 oz | $3.16 for 24 oz | -6% (+3% for each usable slice) |
| Second, same bid | $3.02 for 24 oz | $3.39 for 24 oz | +12% |
| Second, [Ohio, 2023-24](https://filecabinet12.eschoolview.com/A75A79A1-CC71-4C95-8409-1DF4E712833E/ec98f155-3e91-45c5-a629-580e25c52152.xlsx) | $2.82 for 26 oz | $3.09 for 20 oz | +42% |
| Third, [Iowa, 2026-27](https://www.communitynewspapergroup.com/nfv-school-board-accepts-bids/article_b74b2080-a3a2-4202-bed0-44e1ff8771d4.html) | $2.52 for 20 oz | $3.68, weight not given | +46% a loaf |

The Iowa prices come from a search excerpt, since the page would not load. The [board's minutes](https://www.nfvschools.com/may-18-2025-minutes) confirm the award but not the prices.

These gaps probably overstate the cost to bakeries, for two reasons. A price includes more than cost. And few schools buy the 100% loaf: 409 loaves a year in the Ohio group, against 57,833 of the half whole grain one. If every school had to buy it, it would be made in bulk. The first bakery, which shows no clear gap, already sells about 40,000 of its 100% loaves a year to [Jefferson County, Kentucky](https://portal.ksba.org/public/Meeting/Attachments/DisplayAttachment.aspx?AttachmentID=968905), at the same $3.16.

But volume cannot explain everything. In the Ohio bids, schools buy more half whole grain bread and buns than white, and still pay more for them. For 11 pairs, the middle gap is 12% (from -22% to +22%), after allowing for size. Pasta that is half whole grain cost [Montgomery County, Maryland](https://ww2.montgomeryschoolsmd.org/departments/procurement/uploads/9103.12/9103%20Bid%20Pricing%20updated%202025-2026%20Groceries%20Award%20Spreadsheet%20without%20funds.pdf) 22% more than white. `scripts/school_bread_prices.py` has the bread and bun prices.

Other evidence points lower. USDA buys both kinds of flour for schools and [lists its prices](https://www.fna.usda.gov/sites/default/files/resource-files/usdafis-ListofMaterials-sy27-28.xlsx). In December 2026, whole wheat flour was 27 to 31 cents a pound and white flour for bakeries 26 to 28 cents. So flour explains little of the gap in bread. The same list has half whole grain spaghetti at 29% more than white, and brown rice at 24% more. A [small study](https://schoolnutrition.org/journal/fall-2013-healthier-us-schools-challenge-lunches-are-more-nutritious-than-lunches-brought-from-home/) of ten school products found no significant difference in price.

The model's low end, 0, fits the first bakery and the flour prices. Its high end, 12%, is the second bakery's gap for equal loaves, and the middle gap between white and half whole grain. An earlier version used 1.5% (up to 10%), which gave $72M a year. The bids suggest that was too low. At a flat 12%, the cost would be about $223M a year.

### Against USDA's estimate

USDA's [impact analysis](https://downloads.regulations.gov/FNA-2026-0859-0002/content.pdf) includes a cost to manufacturers, so it can be compared.

| | USDA | This model |
|---|---|---|
| USDA's 58.7 grain recipes, with three years to change them | $12M ($3M to $27M) | $17M ($8M to $37M) |
| All grain foods and meals with grain, sugar and whole grain limits | $180M in its high case | $152M ($79M to $282M) |
| Everything else, mostly lost profit on fried foods | Not estimated | about $80M |

The first row is the fairest test, because both use the same count. USDA's cost per recipe, $206,150, comes from an older FDA model in 2002 dollars. The model's figure is about 37% higher, and the ranges overlap. Under FDA's more recent method, those recipes would cost $77M. The close match in the second row is partly luck: this model counts far more products and drops most of them.

USDA counts far fewer products in its central case. It takes only items between 10 and 15 g and assumes that schools replace the rest. It says of its list that it is "almost certainly not a comprehensive picture."

USDA's main figure, about $1.5 billion a year, is mostly food and labor costs to schools. Part of it pays manufacturers for the costs here, so the two should not be added.

**The largest disagreement is the price of whole grain.** USDA assumes that schools would pay about 6 cents an ounce more for 100% whole grain foods, or $535M a year. This model puts the yearly cost to food makers at $72M. The two measure different things. USDA's is the gap in store prices between whole grain and fully refined foods, taken from one to three pairs of foods in each category. School foods are already at least half whole grain, and a store price includes more than the cost to make the food. The [school bids above](#yearly-costs) do not settle it. They are only for bread, from three bakeries that disagree. What would settle it is a bakery's own costs for both, or prices once 100% whole grain bread is bought in bulk.

### What it leaves out

- **Vegetables in place of grains.** The proposal lets schools serve any vegetable instead of a grain. USDA expects that in one or two lunches a week, which would offset about a quarter of the added cost of whole grains. If schools bought that much less grain, the total would be $219M once and $82M a year. Grain companies would also lose those sales to vegetable growers
- **Snacks labeled "healthy."** The proposal exempts snacks that carry FDA's "healthy" claim from every snack limit. Few ice creams or fried chips could, so this is likely small
- **New capacity.** Makers of grilled and roasted foods may need to expand. USDA puts the chicken affected at about 0.9% of what US plants process further, so this looks small for chicken
- **Whole-cut meat.** USDA asks whether partly fried whole cuts should stay allowed. By name, about 17% of the breaded products are not patties, nuggets or other formed pieces. Exempting them would lower the cost by about $8M
- **Foods schools would buy less of,** such as juice and sugar-free drinks, and larger portions of meat. These move sales between companies but call for few new recipes
- **Smaller servings.** A company could meet a limit by selling one pastry instead of two
- **Day care and summer programs,** which follow some of the same rules and buy many foods in stores
- **Doughnuts** are fried as well as sweet. They are counted, but some may have no version that is allowed

## Testing the model on ultra-processed school foods

California passed a [law](https://aglaw.psu.edu/wp-content/uploads/2025/10/05-CA-AB-1264-10.8.25.pdf) in October 2025, AB 1264, on ultra-processed foods in public schools. Schools must begin to phase out "ultraprocessed foods of concern" by July 1, 2029. From July 1, 2032, "a vendor shall not offer" them to a school. The state has until June 1, 2028 to say which foods those are. This case tests something new: a rule that several ingredients can break at once, that can be met in two ways, and that gives no option to add a label.

**Result: $49M once ($22M to $98M), then $37M a year ($10M to $72M), if every food that meets the law's definition must go.** That is the broadest reading. The state may pick fewer. At half of these foods, the cost is $25M once and $18M a year. At a quarter, $12M and $9M. By FDA's method, which assumes every product is changed, it would be $2.2B.

No other estimate of what the law would cost food makers was found. The legislature's [committee analysis](https://aesm.assembly.ca.gov/system/files/2025-04/ab-1264.pdf) gives none.

### Which foods it covers

The law calls a food ultra-processed if it has both of these:

1. An added substance that FDA lists as an emulsifier, stabilizer, thickener, color, flavoring, flavor enhancer, aerating gas or low-calorie sweetener
2. "10 percent or greater of total energy" from saturated fat or from added sugars, at least 1 mg of sodium per calorie, or a low-calorie sweetener

Milk, whole foods and foods that USDA gives to schools are exempt. `scripts/school_upf_count.py` applies this to the 2,806 products in USDA's file that are sold to schools. Of those, 2,485 list everything needed.

| School foods | Products in the file with full data | Ultra-processed under the law |
|---|---|---|
| Breaded meat, fish and cheese | 95 | 100% |
| Pizza, burritos, sandwiches and other meals | 477 | 95% |
| Other meat and eggs | 303 | 90% |
| Cheese | 134 | 88% |
| Grain foods | 658 | 85% |
| Dressings, sauces and condiments | 164 | 77% |
| Chips and similar snacks | 90 | 66% |
| Potatoes and other vegetables | 364 | 59% |
| Fruit | 65 | 29% |
| Juice and other drinks | 86 | 27% |
| **All** | 2,485 | **80%** |

- *Most have an emulsifier, thickener or similar additive* (88% of those covered). 65% have natural flavor, 23% have artificial flavor or a flavor enhancer, and 2% have a certified color.
- *Sodium is the usual second reason.* 77% are over that line. 39% are over the line for saturated fat and 38% for added sugars.
- *Natural flavors are a gray area.* The law lets off "spices and other natural seasonings and flavorings as listed in Section 182.10", which is a list of herbs and spices. Without natural flavors the share is 73%, not 80%.
- *The count could be low.* FDA's list gives many substances more than one use. The word search does not count acids, vinegar or sugar, which the list may also call flavorings.

A quick read of 42 products found no clear mistake. That is a small check, and only the start of each ingredient list was read.

### Two ways out

A company can take out every listed substance, or get under all three nutrient lines. The model takes the easier one for each product. One kind of substance is a functional change, and several are a major one. Cuts in nutrients use [the usual scale](#nutrient-limits). Cutting nutrients is the easier way for fewer than 10% of most foods, and 28% of breaded ones. A little over half of covered products need a major change.

Some products cannot change and still be the same food. Processed cheese, for example, is made with emulsifying salts. No one has tried a rule like this, so the shares are judgments. They start from how many products of each kind comply today: none of the breaded foods, 5% of meals, 15% of grain foods and 40% of vegetables. The center runs from 5% to 35% that cannot change. This matters little for the total. If all could change it would be $50M, and if 60% could not it would be $49M, because lost profit replaces recipe work.

### What companies would do

| | Share of products | Share of their California school sales |
|---|---|---|
| Change the recipe everywhere | 2% | 18% |
| Make a California version | 4% | 37% |
| Stop selling it to California schools | 62% | 45% |
| Due to be retired anyway | 32% | under 1% |

California schools are a small market. They serve about 12% of the country's school lunches, and the average school product sells about $1.5M a year nationally, or $200,000 there. That rarely repays a recipe that costs $110,000 to $260,000. So most products would leave, and the best sellers would change. Schools would have to replace nearly half of what they now buy of these foods, from companies whose food complies or by cooking. In a [Stanford study](https://med.stanford.edu/news/all-news/2026/09/ultra-processed-school-food.html), directors of 20 California districts named budgets, staff, buying food and kitchens as their biggest worries. Those costs fall on schools and are not counted here.

- *Each company decides alone.* When many leave at once, those that stay could win more orders, so more might change than the model says.
- *Profit that moves to other companies* is about $143M. It is not in the total. As in the [other school cases](#fried-foods-are-replaced-not-reformulated), 10% of lost profit is lost to the industry as a whole. With the general 25%, the total would be $70M.
- *If the whole country did this,* it would cost $232M once and $81M a year. 73% of sales would be reformulated, not 55%, because the market would be large enough.

### What the estimate rests on

- *Products and school spending* come from the same sources as the [federal proposal](#how-many-school-products). Spending is from 2009-10, raised by 65%. Foods donated by USDA are left out. Foods made from them, such as nuggets from donated chicken, are counted.
- *How many school products are sold in California* is a judgment: 70% (40% to 100%), with 85% of sales. At 40% the total is $44M, and at 100% it is $52M.
- *Time.* The model counts from June 2028, when the state must name the foods, to July 2032. Counting from the day the law passed changes the total by 2%.
- *Yearly costs* use the model's [general flat shares](#yearly-costs), 1% to 2% of sales and up to 5%, plus the cost of handling a separate California version. Nothing specific to these foods was found.

**Do not add this to the federal proposal.** That one would change many of the same foods by July 2029, and companies could do both jobs at once.

## FDA's count leaves out meat

FDA's count of 322,000 products covers only food that FDA regulates. For processed fish, meat and eggs, [its analysis says](https://www.fda.gov/media/185202/download) that means "vegetable-based meat alternatives, fish except for catfish, and some egg products." USDA regulates most other meat. USDA's food safety agency counted about [98,000 labels](https://www.govinfo.gov/content/pkg/FR-2024-03-18/pdf/2024-05479.pdf) for meat, poultry and egg products in 2022, which includes fresh meat.

The model now adds the missing foods. In USDA's file, 15,535 of 152,605 products are meat or poultry, or list it high among their ingredients: pepperoni pizza, chicken soup, frozen dinners. Meat broth, fat and flavors do not count, and neither do closed sandwiches, which FDA regulates.

**How many are missing.** The model uses 40,000, from 28,000 to 68,000. None of the sources counts exactly this:

| Route | Meat foods, without fresh meat |
|---|---|
| USDA found ["56,905 labels in the retail market"](https://www.govinfo.gov/content/pkg/FR-2017-01-19/pdf/2016-29272.pdf) in 2012 store data, and said 30.64% were fresh | 39,500 |
| Foods with meat for each other food in USDA's file, by category, times FDA's count | 40,100 |
| USDA's later count of [98,374 labels](https://www.govinfo.gov/content/pkg/FR-2024-03-18/pdf/2024-05479.pdf) in 2022, less the same share for fresh meat | 68,000 |

FDA drew its count from the same company's data as the last route, which would favor the high end. But that data keeps products that are no longer sold. The low end is a judgment. The two checks against stores point opposite ways. Stores have about 21,400 bacon, sausage and hot dog products alone, more than the 18,600 used here for all processed meat. But the model then counts 1.3 times as many products with paprika as stores sell.

**Their sales.** The model adds $36B in store sales to processed fish, meat and eggs. That comes from sales of [processed meat](https://www.supermarketperimeter.com/articles/13832-power-of-meat-2026-millennials-gen-z-account-for-67-of-unit-growth), $32.4B in 2025, plus $15B of [frozen processed meat](https://affi.org/wp-content/uploads/2026/02/2026-Power-of-Frozen.pdf) and jerky. The total is cut by a quarter, because the company behind those figures counts about a third more food sales than the source used for the other categories. Other categories keep the same total sales, now spread over more products.

**What changed:**

| One-time cost, then each year after | Without meat foods | With them |
|---|---|---|
| Sodium targets | $1.2B, $0.1B | $1.5B, $0.2B |
| Ultra-processed label | $2.2B, $0.7B | $2.5B, $0.9B |
| Preservative ban | $0.4B, $0.1B | $0.5B, $0.1B |

The first column is the model with `covers_meat` off. The dye bans do not move, because they are matched to store data that include meat. The school rule has its own count. FDA's Nutrition Info box covers only FDA's foods, so it leaves meat out.

**Which laws reach meat.** The model assumes a law does unless its file says `covers_meat: false`. The app has a switch. H.R. 10913 is a hard case. It amends the federal food and drug law, and [meat is exempt from that law](https://www.law.cornell.edu/uscode/text/21/392) to the extent that the meat law applies. This page takes no view on how that comes out.

## Overlapping laws

A product that breaks several rules can be changed once for all of them. The model can combine any number of national bans and nutrient limits. It counts each product once and uses the hardest of its changes.

| One-time cost, general assumptions | Separate estimates, added up | Done together | Saving |
|---|---|---|---|
| Dye ban and sodium targets | $3.61B | $3.52B | 2% |
| Those two and the preservative ban | $4.47B | $4.13B | 8% |

These laws overlap little. Laws aimed at the same foods would overlap more. The figures use general assumptions on product counts and sales, so they are higher than the dye ban's own estimate.

**Different deadlines.** The table treats every law as due at the soonest date. With everything due at the latest date, the three laws would cost $3.80B, not $4.13B. The true figure is in between. Yearly costs are left out, because one figure cannot stand for several kinds of change.

**Lining up label dates.** FDA sets [shared dates](https://public-inspection.federalregister.gov/2026-24517.pdf) for label rules, and the next is January 1, 2030. If every label had to change that day anyway, a second law's own label cost would vanish. That is worth at most $42M of the dye ban's $1.2B, $72M of the sodium targets' $1.5B, $26M of the preservative ban's $0.5B, and $42M of the $0.6B for a ban on added nitrite. It matters far more for a label law. About $1.4B of the ultra-processed label's $2.5B is label work.

## Responses the model leaves out

**Smaller servings.** For most foods this is not a way out of a limit set per serving, because federal rules, not companies, [set serving sizes](https://www.ecfr.gov/current/title-21/section-101.12). It does nothing for a limit per 100 grams or per 100 calories.

**Paying a fee.** No US law in this model offers that. The United Kingdom's charge on sugary drinks shows what it could do. The share of drinks over its sugar threshold "[fell from an expected level of 49% to 15%](https://doi.org/10.1371/journal.pmed.1003025)" (Scarborough and others, 2020). So about seven in ten were changed, and the rest paid. Prices of the most sugary drinks rose by 31% of the charge, and sizes of branded drinks "barely changed". The model was not built for this. Its rule for passing on costs comes from ingredient prices, and would be wrong for a charge that large.

## What companies may use instead

A law can push companies toward something else people would rather avoid. The app shows a note when evidence points to a likely swap. It changes no figure.

- **Sweeteners for sugar.** In Chile, the share of sweet foods and drinks with a low- or no-calorie sweetener [rose from 37.9% to 43.6%](https://doi.org/10.3389/fnut.2021.773450) after its label law. Mexico's law also flags sweeteners, and [their use fell](https://doi.org/10.1371/journal.pmed.1004533) in some foods, by up to 29 points in solid dairy. Both studies were read as abstracts on PubMed.
- **Saturated fat for trans fat.** This was a common worry, and did not happen in most products. A [2010 study](https://www.nejm.org/doi/full/10.1056/NEJMc1001841) found saturated fat was lower, the same or only slightly higher in 65% of supermarket products after trans fat came out. In [Poland](https://doi.org/10.3390/nu17061057), 48 of 84 products with partially hydrogenated oil were still sold four to five years later, and all had been reformulated, about half of them with palm oil.
- **Celery powder for nitrite.** A ban on added nitrite alone would allow it. [That case](#testing-the-model-on-nitrites) measures the difference.

## Cost to society

This is a rough first version, kept apart from everything above. **Do not add it to the cost to industry.** It counts the same work and ingredients again, sorted differently.

The main model asks what a law costs food companies. Social cost asks what everyone gives up. The federal guide to this, [Circular A-4](https://obamawhitehouse.archives.gov/sites/default/files/omb/assets/regulatory_matters_pdf/a-4.pdf), says the cost of banning a product is "lost consumer and producer surplus" on it, "taking into account the mitigating effects of potential substitutes". That means lost value to shoppers and lost profit. So `social.py` does three things:

1. **Keeps the real costs:** recipe, label and checking work, costlier ingredients, and profit that no rival wins.
2. **Sets apart money that changes hands:** profit that moves to rivals. It is listed but not counted. Higher prices also move a cost from companies to buyers, so the table shows who pays. The cost is counted once.
3. **Adds what shoppers lose when a product disappears.** The main model leaves this out.

Millions of dollars a year, over 10 years at 7%:

| | Dye ban | Sodium targets | Preservative ban | Ultra-processed label |
|---|---|---|---|---|
| Recipe, label and checking work | $131 | $151 | $55 | $313 |
| Costlier recipes, paid by buyers through prices | $560 | $75 | $45 | $417 |
| Costlier recipes, paid by companies | $125 | $16 | $10 | $81 |
| Profit on dropped products that no rival wins | $22 | $23 | $5 | under $1 |
| What shoppers lose when products disappear | $187 | $190 | $45 | $5 |
| **Total** (5th to 95th percentile) | **$1,102** ($695 to $1,673) | **$500** ($245 to $1,307) | **$180** ($81 to $387) | **$900** ($230 to $2,546) |
| The same, without the loss to shoppers | $870 | $290 | $124 | $868 |
| *Not counted:* profit that moves to rivals | $56 | $59 | $14 | $284 |
| **Benefits that would cover it, for each US resident** | $3.22 | $1.46 | $0.53 | $2.63 |

The rows are medians, so they do not quite add up. In every draw of the model they do, and a test checks it.

**The loss to shoppers is the weakest number on this page.** When a product goes, a shopper buys the next best thing. How much worse off they are depends on how close that is, which shows in how they react to prices. Across 1,851 estimates, a 1% price rise cuts a product's sales by [2.62%](https://doi.org/10.1509/jmkr.42.2.141.62288) on average. On a straight-line demand curve, that makes the loss 19% of a year's store sales. A newer study of US stores puts the middle brand at [1.93%](https://bfi.uchicago.edu/wp-content/uploads/BFI_WP_2019117.pdf), which gives 52% under a different curve. The loss could also be near zero, if stores fill the shelf with something people like as much. The model uses all three as its center, high and low. Each year's loss is 17% smaller than the last, because the product's sales would have shrunk anyway.

- *It decides the answer for tight limits.* If the sodium limits were 40% lower, many foods would leave. The loss to shoppers would be about $9B of an $11B total each year, and a total of $4B to $22B is possible. Treat that as a sign that such limits could hurt shoppers a lot, not as an estimate.
- *It is not counted for school food,* because schools do the choosing.
- *It leaves out* the smaller loss when prices rise and people buy a little less, and any change in taste.

**What is missing.** Government costs are zero unless you enter them, because no public figure was found for these laws. Suppliers of a banned ingredient lose sales and sellers of its replacement gain. That mostly moves money, and the model already counts the replacement at its full price. Public programs may pay part of the cost through higher prices. USDA put the 2024 school limits on cereal, yogurt and milk at about $107 million a year. Part of that pays companies back for the changes counted here, so the two should not be added.

**Benefits are not estimated.** The last row of the table says how large they must be. A-4 calls this a break-even analysis.

## Nothing is counted twice

Every part of the cost was checked for overlap with every other. These are the places where double counting could creep in, and how the model avoids it:

- **Changed or dropped, never both.** Each product gets one outcome. A dropped product has lost profit, but no recipe, label or yearly cost. Products due to be retired anyway have no cost at all.
- **Yearly costs stay out of the one-time total.** They affect whether a company keeps a product, but are only reported on their own. The figure that spreads costs over years adds each once.
- **Lost profit is split, not added.** Part is lost to the industry and is in the total. The rest goes to competitors and is shown beside it. Sales that a label moves to other products are also left out.
- **Changes already planned or pledged come off.** Part of the cost is saved when a change was coming anyway. Pledged products are left out of the main estimate, and [states you pick](#counting-state-laws-before-a-national-one) are subtracted.
- **One label per product.** A product that gets a new recipe pays for one label change, not two.
- **Laws that overlap.** Adding up two laws counts shared products twice. The model can [combine bans and limits](#overlapping-laws). It cannot combine the three school cases, which cover many of the same foods, so do not add those. Nor can it combine label laws.
- **Government estimates.** What USDA expects schools to pay partly repays companies for the same work. Do not add it to these figures.
- **Cost to society.** It sorts the same costs differently, so it should not be added to the cost to industry.

`tests/test_accounting.py` checks the sums for every built-in policy in every simulation: the parts add up to the total, company sizes add up to the whole, each product has one response, and no law reaches more products or sales than the market has.

One overlap remains. [Shared recipe work](#known-weaknesses) is spread over a company's whole family of products, even if it drops some of them. That makes the cost slightly too low, not too high.

## Two baselines

**Added by the policy** leaves out changes companies have already pledged to make. For dyes, that means companies on the October 16, 2026 version of [FDA's tracker](https://www.fda.gov/food/color-additives-information-consumers/tracking-food-industry-pledges-remove-petroleum-based-food-dyes) whose pledge covers their retail portfolio. For school milk, it means the 37 processors in the 2023 industry commitment. Pledges are treated as fully kept, which understates the policy's cost if some are not.

**All changes** counts them.

Nutrient limits have one baseline, because there is no list of pledges for them.

## Comparison with published figures

| Check | Model | Published | Used to set parameters? |
|---|---|---|---|
| Front-of-package rule, reformulation in nine categories | within 3% in each | $59M to $698M | Yes |
| Products sold with Red 40, 2025 | 28,200 (36,600 before scaling) | 27,253 | Yes |
| Products sold with Yellow 5, 2025 | 25,000 (32,400 before scaling) | 25,201 | Yes |
| Products with any FD&C dye, 2025 | 40,300 (52,400 before scaling) | about 41,900, worked out from the same report | Yes |
| Store sales per dyed product, 2025 | $1.36M | $1.38M, worked out the same way | Yes |
| Infant formula, large firm, functional ingredient | $798,000 | $850,000 | No |
| Infant formula, small firm, functional ingredient | $29,000 | $43,000 | No |
| Brominated vegetable oil, cost per formula, matching FDA's scope | $103,000 | $88,000 | No |
| Candy's share of dyed products, 2025 | 37%, including desserts | 33%, candy only | Yes |
| FDA's sodium targets, FDA method (2017 dollars) | $10.9B | $7.4B (3.3 to 13.6), different targets | No |
| FDA's Nutrition Info box, new labels only (2023 dollars) | $1.0B | $1.3B (0.9 to 1.8) | No |
| Share of products with ultra-processed additives | 71% | 72%, a similar definition | No |
| Canada's front-of-package label rule, one label | $14,000 alone, $2,300 with a redesign | about $21,600 | No |
| The same, share of products that need it | 57% | 54% to 60% | Partly |
| The same, share of products reformulated | 1.3% | 20% assumed, little seen by 2025 | No |
| The same, total | $0.2B ($0.4B if every company waits) | $1.9B | No |

The product counts come from 2025 scanner data in RTI's [report for the National Confectioners Association](https://candyusa.com/wordpress/wp-content/uploads/2026/07/Natural-Colorant-Roadmap_Digital.pdf). The next section shows how the count of dyed products was set.

The first three show the model is set up as intended. The infant formula and vegetable oil figures were not used to set anything, but FDA got them from RTI's model. They test whether this model reproduces RTI's costs, not whether RTI is right. [The core cost](#the-core-cost) compares it with figures from elsewhere. All costs in this table are RTI's, before the expanded method lowers them.

[Canada's label figure](https://gazette.gc.ca/rp-pr/p2/2022/2022-07-20/html/sor-dors168-eng.html) is the top of its range, converted to 2025 US dollars at about 1.25 Canadian dollars to one. [More on Canada](#testing-the-model-on-canada).

The gaps on vegetable oil and small infant formula firms have the same cause. RTI has separate costs for simple and complex foods. This model uses an average.

FDA's vegetable oil total is $106,000. The table leaves out $18,000 of extra tests that FDA added to RTI's defaults.

**A labeling problem in FDA's GRAS analysis.** [Table 24](https://www.fda.gov/media/194138/download) is marked as 2024 dollars, but all nine figures match averages of RTI's costs in 2014 dollars. FDA's text applies the inflation update afterward, to reach $0.53 million. An earlier version of this model mixed the two and understated costs by firm size.

The front-of-package *labeling* total was not reproduced exactly: $1.0B against FDA's $1.3B. It depends on private-label shares by category that FDA did not publish. With private label at 33% of products, the model comes to about $1.2B against FDA's $1.3B.

### How many products have dyes

The candy industry's report says dyes are in ["4% of products, representing 7% of food and beverage dollar sales"](https://candyusa.com/wordpress/wp-content/uploads/2026/07/Natural-Colorant-Roadmap_Digital.pdf). It counts products for each dye, but does not print how many have any dye. A product with three dyes appears three times, so the counts cannot be added up. Here is what public data say about the total:

| Route | Products with any FD&C dye, 2025 |
|---|---|
| Large companies in 2020: 19% of products had a dye and 14% had Red 40. Applied to the 27,253 products with Red 40 | 37,000 |
| USDA's file, reweighted to match the report's count for every dye in each kind of food, changing as little else as possible | 39,500 |
| The report's own percentages: 28.7% of about 48,700 candies had a dye, and candy was 33.4% of dyed products | 41,900 |
| USDA's file again, assuming each dye was dropped separately from the others | 44,400 |

The first figure is from [Dunford and others](https://doi.org/10.1016/j.jand.2025.05.007) (via PubMed), who studied 39,763 products from 25 large companies. The third is the most direct, but may include up to 1,528 products that only say "artificial colors." Each route rests on rounded percentages or an assumption, and all four lean on the same store data. So this is a narrow range, not a measured count.

**What the model uses.** About 40,000 products, within 36,000 to 44,000. `scripts/dye_count.py` does the reweighting. About 1% of dyed products are outside the model's scope, mostly alcohol. In the model's bans the total is about 4% higher, because some products have titanium dioxide and no dye.

**An earlier version had 36,900.** It matched each dye on its own, using FDA's mix of foods, which has too much candy. Candies often have several dyes, so this made the total too low. The change raised the dye ban's costs by about 8%.

**These are 2025 counts.** Companies have been dropping dyes since. FDA certified 10% fewer pounds in fiscal year 2026 than in 2025. The count will need updating.

## Evidence considered and not used

**"$50,000 to $500,000 per product" for replacing dyes.** News coverage credits this range to RTI. RTI's report cites other sources for it. The one that could be checked is a [chemical supplier's blog](https://elchemy.com/blogs/food-nutrition/understanding-the-us-food-dye-ban-what-it-means-for-suppliers-and-manufacturers) that gives no basis for the figure. Most of the model's costs fall inside the range, but that should not be read as support.

## How many products there are

The model starts from FDA's count of 322,326 packaged foods, plus about 40,000 [foods with meat](#fdas-count-leaves-out-meat). FDA warns that its source is "not a complete census of UPCs in the food marketplace" ([page 14](https://www.fda.gov/media/185202/download)). RTI's [2026 report](https://candyusa.com/wordpress/wp-content/uploads/2026/07/Natural-Colorant-Roadmap_Digital.pdf) for the candy industry gives a second count, from 2025 store sales. The app, the command line and the README show results with both.

**Making the two comparable.** The report's total is about 1.03 million. That includes about 209,000 in a group for meat, fish and eggs that covers fresh meat, 97,000 fruits and vegetables, and 80,000 drinks, many of them beer, wine and spirits. FDA's count covers none of those. Dividing the report's counts by its percentages (Tables B3 and B4) gives a total for each kind of food:

| Kind of food | FDA plus meat | Store data |
|---|---|---|
| Bakery, cereal, candy, desserts, sweeteners | 118,000 | 281,000 |
| Snacks, soup, meals | 102,000 | 183,000 |
| Dairy | 34,000 | 61,000 |
| Sauces, dressings, spreads | 33,000 | 59,000 |
| Drinks, packaged produce, processed fish, meat and eggs | 76,000 | not comparable, so the first count is used |
| Total | 362,000 | 660,000 |

So store data point to almost twice as many products. The match is rough, because the two sources group foods differently.

**An older FDA count agrees with the store data.** In [2014](https://www.govinfo.gov/content/pkg/FR-2014-08-12/html/2014-19004.htm) FDA used its earlier labeling cost model to estimate "approximately 690,000 Universal Product Codes (UPCs) of FDA-regulated foods." That leaves out supplements. So FDA's own figures have run from 322,000 to 690,000, depending on the data behind them, and both counts shown here are within that range.

**What it changes.** Total sales stay the same, so each product sells less, and more are dropped:

| One-time cost | Base count | Store data |
|---|---|---|
| Sodium targets | $1.5B ($0.7B to $2.9B) | $2.1B ($1.1B to $3.9B) |
| Sodium limits 20% lower | $4.5B ($2.3B to $9.2B) | $5.6B ($2.9B to $11.0B) |
| Ultra-processed label | $2.5B ($1.5B to $4.5B) | $4.1B ($2.6B to $6.5B) |
| FDA's Nutrition Info box | $1.6B ($0.9B to $2.4B) | $2.7B ($1.6B to $4.2B) |

**The store count may be too high for this purpose.** It assumes the extra products break a rule as often as the others. For synthetic dyes, the one case that can be checked, they do not. USDA's label file and the base count predict about 37,000 products with Red 40. Stores sold 27,253, which is fewer, not twice as many. There are two possible reasons. The extra products may be mostly plain foods, store-made items and slow sellers. Or the report may lack ingredient lists for some of them. If the second is true, the dye ban's own count is too low. The report does not say.

The base estimate keeps FDA's count, with meat added. FDA uses it for its own rules, and for dyes it came closer. The dye bans are already matched to store sales. The school and Canada cases have their own counts.

An earlier version of this page put the store count at 1.05 million and did not take out alcohol and fresh food. That was wrong, and made the difference look much larger.

## What a product is worth, checked again

Two more sources bear on the most important judgment. [Listed US food companies](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/margin.html) had an operating margin of 10.6% and a gross margin of 23.2% as of January 2026. An owner's loss should lie between the two, because some overhead stays when one product goes. Turned into years of sales, as above:

| | Sales stay level | Sales fall 17% a year |
|---|---|---|
| 6.7% operating margin (used here) | 0.5 | 0.26 |
| 10.6% operating margin | 0.75 | 0.41 |
| 23.2% gross margin, a ceiling | 1.6 | 0.89 |

The center of 0.5 sits inside this spread, toward the low end. It was not changed, because none of these figures measures a single product. At 0.25 the dye ban costs $0.7B, and at 1.4 it costs $1.6B.

## Cost by company size

The model reports costs for four sizes of company, by yearly sales. This is meant for questions like those in FDA's small business analyses. FDA's 2025 analysis of its [Nutrition Info box](https://www.fda.gov/media/185202/download) says "we cannot estimate the exact cost per small entity because we do not know how many UPCs on average are owned by small entities." This model does not know that either. It makes an estimate from two public sources.

**Who makes the affected products.** USDA's file names each product's brand owner but not its size. So the model ranks owners by how many products they list, then splits them to match RTI's shares of branded products: 27% from companies under $1M in sales, 22% from $1M to $10M, 31% from $10M to $500M and 20% from the largest. Those shares put 49% of products with companies under $10M. FDA says 48%. Store brands count as $10M to $500M.

USDA's own method disagrees. It assumed that products follow payroll, which [puts 6% of food products](https://downloads.regulations.gov/AMS-TM-17-0050-2833/content.pdf) with companies under $5 million. If that is right, large companies make more of the affected products than the model assumes, and total costs are higher.

**Dyes use a better measure of size.** The number of products is only loosely tied to sales. For about 1,800 brand owners, public loan records give a second estimate of size, and the correlation between the two is 0.36. For dyes the difference matters. In the same mix of foods, this is the share of brand-name products that contain a dye or titanium dioxide:

| Company's yearly sales | Sized by loan records (used for dyes) | Sized by number of products |
|---|---|---|
| Under $1M | 3.6% (2.1% to 5.5%) | 8.9% |
| $1M to $10M | 8.8% (6.4% to 10.7%) | 11.6% |
| $10M to $500M | 12.4% (10.6% to 14.0%) | 13.6% |
| Over $500M | too few loans to use | 14.8% (used) |

The model moves dyed products between sizes of company to match the first column. The number of dyed products stays the same. This raises the dye ban's one-time cost by 6%, from $1.13B, because large companies pay more for each recipe. It raises the yearly cost by 2%. Using the low or high ends of the ranges, or counting only food makers and not wholesalers, still gives about $1.2B. Sodium and ultra-processed foods show little or no gap, so their totals still use the number of products.

Pledges push the same way. They cover 39% of the largest companies' dyed products, against under 2% for companies below $10M.

**A correction to sales.** Store data already give the average sales of a dyed product, whoever makes it. An earlier version raised that average again because large companies make more of them. That put dyed products' sales at $40 billion a year for makers, when store data imply about $38 billion for all of them. Average sales now stay fixed at the store figure. This lowered the dye ban by 8% once and 15% a year.

**What each size pays.** These figures are for a company whose products are all affected. They include profit lost to competitors, since that is a real loss to the company. They come before any price increase.

*Yearly cost as a share of sales, with one-time costs spread over 10 years at 3%:*

| Company's yearly sales | Dye ban | Preservative ban | Sodium targets | Ultra-processed label | Nutrition Info box |
|---|---|---|---|---|---|
| Under $1M | 3.7% | 1.2% | 1.1% | 0.7% | 0.2% |
| $1M to $10M | 3.8% | 1.2% | 1.1% | 0.5% | 0.2% |
| $10M to $500M | 3.5% | 0.9% | 0.8% | 0.4% | 0.1% |
| Over $500M | 3.4% | 0.7% | 0.5% | 0.2% | under 0.1% |

*One-time cost alone, as a share of one year's sales:*

| Company's yearly sales | Dye ban | Preservative ban | Sodium targets | Ultra-processed label | Nutrition Info box |
|---|---|---|---|---|---|
| Under $1M | 9.9% | 7.1% | 7.8% | 5.0% | 2.2% |
| $1M to $10M | 10.2% | 7.2% | 7.8% | 3.3% | 1.4% |
| $10M to $500M | 6.6% | 4.6% | 5.1% | 1.7% | 0.5% |
| Over $500M | 5.1% | 2.8% | 2.7% | 0.8% | 0.1% |

- *Small companies pay more for their size.* The gap is widest for labels, because a label costs the same however little the product sells.
- *For dyes the yearly gap is small,* because most of the cost is the price of natural colors, and the model assumes everyone pays the same price.
- *Most of the bill still goes to larger companies.* Under the dye ban, companies below $10M make 21% of affected products, hold 4% of their sales and pay 6% of the one-time cost.

**Against the usual test.** FDA's analysis says its parent department treats an impact as significant when it is "exceeding 3 percent of annual revenue" for a small business. In the tables above, only the dye ban passes that mark. But those tables describe a company with every product affected and average sales. Real companies differ, so the next section counts them.

### How many small companies would pay more than 3% of sales

This works through the product lists of 906 real companies with under $10 million in sales, one at a time. It gives the share whose yearly cost passes 3% of sales, with one-time costs spread over 10 years at 3%. Ranges are the 5th to 95th percentile.

| | Dye ban | Sodium targets | *Theoretical* ultra-processed label | Nutrition Info box |
|---|---|---|---|---|
| Small companies with an affected product | 6% | 20% | all | 94% |
| **Share of all small companies over 3%** | **2.1%** (0.4% to 3.7%) | **1.8%** (0.1% to 4.1%) | **14%** (8% to 20%) | **8%** (0% to 14%) |
| Number of companies, out of about 14,600 | 310 | 270 | 1,990 | 1,130 |
| Share of *affected* small companies over 3% | 34% (7% to 53%) | 9% (0% to 20%) | 14% (8% to 20%) | 8% (0% to 14%) |
| Chance that at least 5% of affected ones are over | 96% | 77% | 100% | 82% |
| Middle affected company's yearly cost | 1.8% of sales | 0.5% | 0.6% | 0.3% |
| Share of all small companies over 1% | 4% | 6% | 36% | 24% |
| Share of all small companies over 5% | 0.3% | 0.4% | 7% | 2% |

Every company counts as affected by the ultra-processed label, because each must check its products. For the box, a company that sells only foods with meat is not affected.

- *Dyes hit few small companies, but hit them hard.* Most use no synthetic dyes. Of those that do, about 3 in 10 would pass 3%.
- *Labels hit the very smallest.* Under $1 million in sales, 24% would pass 3% for the ultra-processed label and 14% for the box. From $1 million to $10 million, almost none would.
- *The preservative ban* puts under 0.1% of small companies over 3% (0% to 0.7%). About 1.3% have an affected product.
- *West Virginia's ban* puts almost no company over 3% of its national sales.

**Against the federal test.** The health department's [2003 guidance](https://aspe.hhs.gov/sites/default/files/documents/dd6288d1b8db19ee8a1f37b3ce775003/guidance-proper-consideration-hhs-2003-rulemaking.pdf) says a "substantial number" means "5 percent or more of the affected small entities within an identified industry." It treats an average yearly impact of "3 - 5% or more" as significant, and warns that "a low average impact on all small entities should not be used to disguise a significant impact on a subset." By this reading the dye ban and the ultra-processed label very likely pass the mark. Sodium targets and the box probably do. This is a reading of the guidance, not a legal finding.

**How the count works:**

1. *Size.* Brand owners in USDA's file are matched by name to food makers and food wholesalers that took a [federal pandemic payroll loan](https://data.sba.gov/dataset/ppp-foia). A first loan was 2.5 months of payroll. Census figures then turn payroll into sales.
2. *Bad matches.* Four small borrowers shared a name with a large national brand. They were dropped, because their sales came to under $2,000 a product.
3. *Weights.* Companies are weighted to match Census's count of food makers of each size, plus an allowance for [brands that hire someone else to make their food](#how-much-small-companies-sell).
4. *Products.* Each company's own list shows which products are affected. Each listed product stands for 1.5 to 3.3 real ones, with 2.5 as the center ([why](#how-much-small-companies-sell)). Sales are spread unevenly among them, as [store data](https://www.princeton.edu/~reddings/papers/SourcesFirmSuccess.pdf) show.
5. *Costs.* Each affected product takes the cheapest response, at the model's price for a company of that size.

**What moves it.** This table shows the share of all small companies over 3%.

| | Dye ban | Sodium targets | Ultra-processed label | Nutrition Info box |
|---|---|---|---|---|
| As above | 2.1% | 1.8% | 14% | 8% |
| Each listed product stands for one | 1.8% | 1.1% | 6% | 2% |
| Each listed product stands for 1.5, the old setting | 2.0% | 1.4% | 9% | 5% |
| Each listed product stands for 3.3 | 2.3% | 2.2% | 17% | 10% |
| Companies sell half as much | 2.5% | 2.8% | 23% | 14% |
| Companies sell twice as much | 1.8% | 1.1% | 7% | 3% |
| Small companies pay 25% more for ingredients | 2.5% | 1.9% | | |
| Products selling under $250,000 a year exempt | 1.1% | 0% | 0% | 0% |

**An exemption could matter a great deal for the box.** Companies with fewer than 100 employees can already skip Nutrition Facts on a product that sells "fewer than 100,000 units" a year, if they file a notice and the package and advertising "do not provide nutrition information or make a nutrient content or health claim" ([21 CFR 101.9(j)(18)](https://www.law.cornell.edu/cfr/text/21/101.9)). FDA's proposal ["would similarly exempt those foods from bearing a Nutrition Info box"](https://www.govinfo.gov/content/pkg/FR-2025-01-16/html/2025-00778.htm). The main results leave this out, because most products in USDA's file already carry nutrition facts and would have to drop them. If every product that qualified did so, almost no small company would pass 3%. The last row assumes $2.50 a unit.

**Against other work:**

- *The Small Business Administration* found that for the box ["20 percent of small businesses would see a cost impact of at least three percent of receipts if they were subject to the average level of costs."](https://advocacy.sba.gov/wp-content/uploads/2025/07/Comment-Letter-FDA25-Front-of-Package-Labeling_Final.pdf) It does not show its math. Giving every firm the same cost of about $4,000 a year gives 18% to 19%, so this may be how it was done. The model finds 8%, mostly because the smallest companies have few products and so pay less than average.
- *Cost of a label.* The same letter says companies expect "$4,000-$8,000 per label," from experience in Canada. The model's middle figure is about $7,100. At $4,000 the share over 3% is 4%, and at $8,000 it is 9%.
- *USDA's label for bioengineered food.* USDA found the cost ["only exceeded one percent for food manufacturers with less than $100,000 in receipts."](https://downloads.regulations.gov/AMS-TM-17-0050-2833/content.pdf) It also spread costs by payroll, which gives the smallest companies few products.
- *A separate version of the dye ban count,* written one company at a time, gave 2.0%, the same as the model, on average. That was before the settings for the number of products and companies changed.

**Checks:**

| | Model | Published |
|---|---|---|
| Makers' sales of packaged food, 2022 | $401B, sold through stores | $657B, [Census](https://www2.census.gov/programs-surveys/susb/tables/2022/us_6digitnaics_rcptsize_2022.xlsx). Includes sales to restaurants, other food makers and other countries |
| Share of sales by companies under $10M | 5.4% | "just 5 percent," [FDA in 2018](https://www.fda.gov/media/115514/download). 2.7%, Census |
| Share of sales by facilities under $10M | 5.4% | 3.8%, Dun & Bradstreet data in [FDA's 2015 food safety analysis](https://www.fda.gov/media/94731/download) |
| Label cost for a very small company, Nutrition Info box, FDA method | 0.3% of sales a year | 0.2%, from [FDA's](https://www.fda.gov/media/185202/download) $326 a product, 10 products and $1.5M in sales |

**The model's share is reasonable, but it may sit a little high.** See [how much small companies sell](#how-much-small-companies-sell).

**Other limits:**

- *The count of companies rests on a small sample.* Only about 6% of the companies use dyes that would be banned. Matching by name can still pick the wrong company.
- *Companies that hire others to make their food* have small payrolls for their sales. Their sales are probably guessed too low, and their cost too high.
- *Number of products is a rough guide to size.* A company with a few best sellers is treated as small. A large company that lists products under several names is split up.
- *Everyone pays the same for a label and for ingredients.* Whether small buyers pay more is not clear. Census figures from 2022 show materials taking a similar share of sales at small and large food plants. One [study of US factories](https://enghinatalay.github.io/materials_prod.pdf) cites work that finds larger plants pay more, not less, for some inputs.
- *A gain for one company is not subtracted.* Some small companies would pick up sales that others lose.
- *Under a state law,* the shares use national sales, so they look small.
- *The school rule is left out.* It has its own count of products, and nothing shows who makes them.
- *No outside survey was found* of what reformulation costs small US food companies as a share of sales.

### How much small companies sell

FDA says companies under $10 million earn "just 5 percent" of packaged food sales. Census figures give 2.7%. Most of that gap comes from who is counted, not from a real disagreement.

**What Census leaves out.** Its 2.7% covers only companies that make food and have employees. Two groups are missing:

- *Brands that hire someone else to make their food.* Census files many of these under wholesalers. Among small brand owners matched to federal loans, about one in four is a wholesaler. They add 27% to the sales of food makers under $1 million, and 35% from $1 million to $10 million. This may be too much, since some also sell other companies' brands.
- *The self-employed.* In 2022 about [65,000 food businesses had no employees and sold $2.7 billion](https://www2.census.gov/programs-surveys/nonemployer-statistics/datasets/2022/historical-datasets/nonemp22us.zip). Nearly half are bakeries, and many sell nothing in stores.

| Way of counting | Companies under $1M | $1M to $10M | All under $10M |
|---|---|---|---|
| [Census](https://www2.census.gov/programs-surveys/susb/tables/2022/us_6digitnaics_rcptsize_2022.xlsx), food makers with employees | 0.35% | 2.3% | 2.7% |
| Same, plus brands without a plant | 0.45% | 3.1% | 3.6% |
| Same, plus the self-employed, without bakeries | 0.7% | 3.1% | 3.8% |
| Same, with bakeries, if small companies sell only through stores | 1.4% | 5.1% | 6.5% |
| RTI's [count of companies in store data](https://downloads.regulations.gov/FDA-2012-N-1210-0882/content.pdf), times Census's average sales | 1% to 3% | 2% to 3.5% | 3% to 7% |
| FDA, from store data | | | "just 5 percent" |
| **Model** | 1.8% to 2.1% | 3.0% to 3.6% | 5% to 6%, depending on the foods covered |

The store count row uses RTI's 20,773 companies under $1 million and 2,334 from $1 million to $10 million, in 2012. It sets their sales against $217 to $294 billion of packaged food in the stores covered, worked out from [USDA's food spending data](https://www.ers.usda.gov/data-products/food-expenditure-series). That total is an estimate. Self-employed sellers may bring the average down, so the low end assumes $150,000 a company instead of Census's $346,000.

**The result: 3% to 7%, probably 4% to 5%.** FDA's figure fits. The model is inside the range, in the upper half. If the share for all packaged food were 4.4% instead of 5.7%, the dye ban costs 2% more once and 2% less a year, and the box's total does not change. So the sales setting was left alone.

**How many products each small company has.** The count of companies over 3% uses products posted to USDA's file since 2023. In the sample, companies under $1 million have 3 of those on average, and those from $1 million to $10 million have 5. The model used to count 1.5 real products for each one listed, on the belief that the lists had 6. Going back to 2019, the same companies list 8 and 14. Some of those are no longer sold. At the 9% a year the model uses for products leaving the market, about 6 and 10 would remain. FDA's example of a small company has 10. RTI's store counts give 4.3 for companies under $1 million. So the model now counts 2.5 for each one listed, from 1.5 to 3.3. The center is a judgment inside that evidence.

**How many companies there are.** Census has 11,500 food makers with employees and under $10 million in sales. The model now adds brands without a plant, at the rate seen in the loan records: 24 for every 100 makers under $1 million, and 33 for every 100 from $1 million to $10 million. That gives about 14,600. RTI found 23,107 companies under $10 million in store data. That includes larger companies that sell little in those stores.

**A check.** The industry totals give companies under $10 million about 106,000 products, using RTI's shares. Counting company by company now gives about 125,000. With the old settings it gave 59,000. The two routes use different data, so this supports the change.

| Small companies over 3% of sales | Old settings | New settings |
|---|---|---|
| Dye ban | 2.0%, 220 companies | 2.1%, 310 |
| Sodium targets | 1.4%, 160 | 1.8%, 270 |
| *Theoretical* ultra-processed label | 9%, 1,060 | 14%, 1,990 |
| Nutrition Info box | 5%, 560 | 8%, 1,130 |

Industry totals did not change. The self-employed are still left out. They would raise the count for labels further, because a label costs a lot next to very small sales.

**The size tables spread products too evenly.** They give companies under $1 million higher sales per product than real lists show, and companies from $1 million to $10 million lower. For the box, real lists with 2.5 products for each one listed give a one-time cost of 5.9% of a year's sales under $1 million, not 2.2%, and 1.3% from $1 million to $10 million, not 1.4%. Part of this is a matter of definition. RTI sorts companies by what they sell in the stores covered, so some of its "under $1 million" companies are larger.

**What was searched.** Census business, self-employment and Economic Census files, USDA spending data, federal loan records, FDA and USDA rule analyses, a [study of store data](https://www.princeton.edu/~reddings/papers/SourcesFirmSuccess.pdf) and trade press. In 2017 a store data company said the ["smallest manufacturers, nearly 16,000 companies, account for 19% of dollar sales"](https://www.foodnavigator.com/Article/2017/06/15/Big-food-at-a-crossroads-say-Nielsen-Rabobank-Anchin/). It does not say how small, so it cannot be compared. No public source gives sales per product by size of company.

### What a later deadline would save small companies

FDA gave companies under $10 million an extra year for the 2016 Nutrition Facts label. The app can now test this. Both runs use the same random draws, and larger companies keep the original date.

| One more year for companies under $10M | Their one-time cost | Saved | Share over 3% of sales |
|---|---|---|---|
| Dye ban, due in 2 years | $70M | $3M ($1M to $9M) | 2.1% to 1.4% |
| Sodium targets, 3 years | $135M | $10M ($3M to $26M) | 1.8% to 1.4% |
| *Theoretical* ultra-processed label, 3 years | $575M | $97M ($42M to $165M) | 14% to 11% |
| Nutrition Info box, 3 years | $362M | $110M ($50M to $177M) | 8% to 5% |

Time helps most with labels, because more of them can wait for a planned redesign. FDA's own 2018 analysis put the savings for small companies from [18 more months](https://www.fda.gov/media/115514/download) at "about $30 million (2016$)". That covers a different label, and work that was already under way. For recipes the saving is smaller, and it rests on the [cost of a short deadline](#what-a-short-deadline-costs), which is uncertain.

### Whether company size matters for other laws

For dyes, loan records showed that small companies use far fewer dyes than the product count suggests. The same test was run on the other laws. The table shows the share of products affected, for companies sized by product count and then by loans:

| Company's yearly sales | Sodium targets | Ultra-processed label | BHA, BHT and TBHQ |
|---|---|---|---|
| Under $1M | 12%, then 10% | 79%, then 82% | 2.0%, then 0.6% |
| $1M to $10M | 13%, then 13% | 79%, then 78% | 2.6%, then 1.5% |
| $10M to $500M | 16%, then 12% | 83%, then 77% | 6.3%, then 3.4% |

- *Sodium and ultra-processed foods* show no steady pattern by size, so nothing was changed.
- *The preservatives* look like dyes: the smallest companies use them less. Correcting for it would raise the ban from $474M to between $488M and $512M. Only a few of the 290 smallest companies use them (0.1% to 1.3% of products), so this is shown here and not built in.

**What small companies pay for ingredients.** No study of food companies was found. A [study of electricity](https://www.nber.org/papers/w13778) sold to US factories found that purchase size and place explain most of the spread in prices, so a small-buyer penalty is likely. If small companies paid 25% more for replacement ingredients, the dye ban would put 2.5% of them over 3% of sales, not 2.1%. Sellers of natural colors do not publish prices by order size in a form that could be collected.

## Known weaknesses

1. **Bans built in the app are good to within a factor of about two.** They use general settings. With those, the dye ban would cost $1.7B, not $1.2B, because dyed products are fewer than the general count suggests and sell less than the typical product. For other ingredients the error could go either way. [How the general settings were tested](#settings-for-any-ban)
2. **How hard a change is remains a judgment.** It moves the dye ban's cost from $0.5B to $1.8B, if every product were easy or every one hard. [Evidence](#how-hard-a-change-is)
3. **Product counts could be off in either direction.** For dyes, the count could be off by about 10% either way, and costs move with it ([how it was set](#how-many-products-have-dyes)). More broadly, FDA says of its count that "we are potentially overestimating the number of products on the market," because discontinued products stay in the data, but also that "we may also be underestimating" ([source](https://www.fda.gov/media/185202/download)). Store data corrected the count for dyes, and lowered it. Store data also suggest almost twice as many packaged foods in all. The number of foods with meat could be 28,000 to 68,000. [See above](#how-many-products-there-are).
4. **Counts may be out of date.** FoodData Central is voluntary and lags the market. Dye use has been falling as companies act on pledges and state laws.
5. **State laws are left out unless you add them.** You can [pick states](#counting-state-laws-before-a-national-one) that already have the rule, which lowers the cost of a national one. None is picked at the start, because the main ones are in court.
6. **The share of products dropped is uncertain.** It depends on what a product is worth to its owner, which is mostly judgment, and on how uneven sales are. The share of *sales* dropped is steadier.
7. **School cases rest on partial lists and old sales.** For the 2024 rule, the number of milk processors outside the commitment, their products and the share over the limit are mostly judgments, because [USDA's lists of school products](#how-many-school-products) include few yogurts and little milk. For the 2026 proposal, sales by food are from 2009-10, and what companies would keep selling once fried foods are banned is a judgment.
8. **The cost of cutting sugar is uncertain.** Yogurt is treated as a major reformulation and milk as a functional one. The model still says 24% of pledged processors' products over the limit are not worth fixing, though they hold under 1% of sales. Those companies pledged to fix them all. If yogurt and milk were both functional, the estimate would fall from $12M to about $9M.
9. **How companies respond is partly guesswork.** The share of sales kept after dropping a product comes from peanut butter, and schools may differ: a dairy that stops selling flavored milk can sell plain milk. The cost of a separate state version is a judgment. The model does not cover smaller servings. For allergen laws, how many companies add the allergen on purpose was set to match what happened with sesame.
10. **Yearly costs rest on thin evidence.** For dyes, two suppliers agree on the price ratio, but how much synthetic dye costs food makers is less sure. For sugar, the center is one economic estimate for cereal in Chile, used for every food. Census data and managers' statements support it, and two studies of prices point lower. For fat, prices are public, but which replacement companies would use is judgment. No price was found for a commercial firm fat low in saturated fat. The allowance for flavor and shelf life is also judgment.
11. **Restaurants and other food service are not counted,** except for school yogurt and milk, and cured meat in the nitrite cases. The number of cured meat products made for restaurants is a judgment.
12. **Only the first round is modeled.** The model does not cover price changes, shifts in what people buy, or health benefits.
13. **The ultra-processed label rests on two guesses:** how much less a labeled product sells, and how many products could avoid the label. Ingredient lists also do not say why an ingredient was added, which is what the draft definition turns on.
14. **The core cost is built from judgments.** Prices and pay are current, but most of the hours are estimates. Doubling every hour raises the dye ban's one-time cost by 23%. Halving them lowers it by 15%.
15. **The three levels of difficulty are RTI's.** They were written for swapping an ingredient. Using them for nutrient cuts is a stretch.
16. **Some foods cannot meet a limit at any price.** The model now estimates how many, from what similar products achieve and what happened in four other countries. The multiple it uses is a rough fit, and misses by 29 points on a typical food. Best sellers and small brands are treated alike. For tight limits, this drives the total.
17. **Matching by name makes mistakes.** About 1 in 12 products in a hand check was put in the wrong food type.
18. **How many labels are done in a hurry is uncertain.** The top of the range comes from one US rule whose deadline moved. Two small checks of other rules agree that labels change late, and a photo check found that most late labels came with no visible change to the front. Neither shows what they cost. For the ultra-processed label, the one-time cost would be $2.0B if none waited and $3.6B if all did. How many labels have no redesign due in time is also uncertain. If it were 40% of national brands rather than 16%, the cost would be $2.8B.
19. **Rushed recipe work is left out of the base estimate.** Companies finish recipe changes late, but no data show that they rush the work. What a rush costs is also [uncertain](#what-a-short-deadline-costs), and the range now includes that. If 60% of the work were rushed, the sodium scenario would cost $1.8B, not $1.5B.
20. **How much profit competitors win is a stretch.** The baseline share comes from studies of empty shelves, not of products removed by law. The model now raises the industry's share of lost profit as more of a food's sales leave (using a logit formula for fewer remaining rivals), rather than keeping it flat, though that formula is itself a simplification. Excluding profit won by rivals lowers the total, so the companies that drop products lose more than the total shows.
21. **Shared work is slightly overstated.** Costs are shared across a company's whole family of similar products, even if it drops some of them. The error is probably under 10%.
22. **Costs by company size are the least tested results.** They rest on guesses about who makes what. For dyes, loan records give a better guide, but only about 1,800 brand owners could be matched, and almost none of the largest. For companies with every product affected, the burden on the smallest is probably understated. [See above](#cost-by-company-size).
