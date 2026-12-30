# Sources and licensing

This is a plain account of what was used, not legal advice.

## What the model is built from

| Source | Used for | Terms |
|---|---|---|
| [FDA front-of-package analysis](https://www.fda.gov/media/185202/download) | Product counts, cost by category, label timing | Federal work, public domain in the US |
| [FDA GRAS analysis](https://www.fda.gov/media/194138/download) | Average cost per reformulation | Same |
| [FDA infant formula analysis](https://www.fda.gov/media/196128/download) | Label cost, check on cost by firm size | Same |
| [FDA brominated vegetable oil analysis](https://www.fda.gov/media/179832/download) | Label cost, check on cost per formula | Same |
| [FDA trans fat analysis](https://www.fda.gov/media/170845/download) | Check on the core cost, change in yearly costs over time | Same |
| [USDA school meals final rule, 2024](https://www.govinfo.gov/content/pkg/FR-2024-04-25/html/2024-08098.htm) | School yogurt and milk | Same |
| [H.R. 5027](https://www.govinfo.gov/content/pkg/BILLS-119hr5027ih/html/BILLS-119hr5027ih.htm) | Dye ban scenario | Same |
| [FDA dye pledge tracker](https://www.fda.gov/food/color-additives-information-consumers/tracking-food-industry-pledges-remove-petroleum-based-food-dyes) | Voluntary baseline, content as of October 16, 2026 | Same |
| [BEA consumer spending, table 2.4.5U](https://apps.bea.gov/national/Release/XLS/Underlying/Section2All_xls.xlsx) | Sales per product | Same |
| [Census Quarterly Financial Report, via FRED](https://fred.stlouisfed.org/series/QFR104311USNO) | Operating margin | Same |
| [USDA FoodData Central](https://fdc.nal.usda.gov/) | Share of products with each ingredient or over a nutrient limit, how often recipes change | CC0 1.0 |
| [UK Food and Drink Federation label guidance](https://www.fdf.org.uk/fdf/business-guidance-hubs/food-safety-labelling/food-labelling/changing-food-and-drink-labels/) and [alcohol label survey for Food Standards Australia New Zealand](https://www.foodstandards.gov.au/sites/default/files/2023-12/Longer-Report-Survey-Alcoholic-Beverages.pdf) | How often labels change anyway | Copyrighted. A few facts cited |
| [Open Food Facts](https://world.openfoodfacts.org) | Dated package photos, to check how fast the bioengineered food label spread and whether package designs changed with labels. No photos are copied. `scripts/label_photos.csv` lists 231 barcodes, photo numbers and dates | [ODbL](https://opendatacommons.org/licenses/odbl/1-0/) |
| [RTI report for the National Confectioners Association, 2026](https://candyusa.com/wordpress/wp-content/uploads/2026/07/Natural-Colorant-Roadmap_Digital.pdf) | Count and sales of dyed products in 2025 | Copyrighted. A few facts cited, no tables or text copied |
| [RTI Reformulation Cost Model report, 2015](https://downloads.regulations.gov/FDA-2012-N-1210-0882/content.pdf) | Cost by ingredient role and firm size (FDA method only), deadline multipliers, mix of firm sizes | Public docket. Prepared under FDA contract, no copyright notice found. Ratios and averages worked out for this project, plus single facts |
| [Argente, Lee and Moreira, 2024](https://economics.yale.edu/sites/default/files/paper_accessible.pdf) and [Hottman, Redding and Weinstein, 2016](https://www.princeton.edu/~reddings/papers/SourcesFirmSuccess.pdf) | Spread of sales, product turnover | Copyrighted. Statistics cited |
| [Argon & Co for the UK Food and Drink Federation, 2026](https://www.fdf.org.uk/fdf/resources/publications/reports/operational-realities-of-healthier-product-innovation/) | Extra rounds of work, scaling by firm size, checks | Copyrighted. A few facts cited |
| [Canada's front-of-package label rule, 2022](https://gazette.gc.ca/rp-pr/p2/2022/2022-07-20/html/sor-dors168-eng.html) | Checks on the core cost and cost per label | Government of Canada. Single facts cited |
| [Food Standards Australia New Zealand, Health Star Rating impact statement, 2026](https://oia.pmc.gov.au/sites/default/files/posts/2026/10/Publish%20Version%20-%20P1067%20SD3%20Consultation%20Regulation%20Impact%20Statement.pdf) | Check on the core cost, scaling by firm size | Government publication. Single facts cited |
| [BLS wages for food manufacturing, May 2025](https://www.bls.gov/oes/) | Pay by job, number of food scientists. Read from the BLS public data service | Federal work, public domain in the US |
| [FDA](https://www.govinfo.gov/content/pkg/FR-2019-04-19/html/2019-07929.htm) and [USDA](https://www.govinfo.gov/content/pkg/FR-2025-10-02/html/2025-19221.htm) paperwork notices | Hours to update records | Same |
| [Oregon State University](https://foodsci.oregonstate.edu/foodsci/food-industry-services) and [University of Minnesota](https://fscn.cfans.umn.edu/research/pilot-plant) price lists | Development, testing and plant trial costs | Copyrighted. Prices cited |
| [JOI Labs](https://labs.addjoi.com/guide/beverage-formulation-cost/) and [Mesh Food Labs](https://meshfoodlabs.com/insights/formulation-vs-reformulation) guides | Testing and trial prices, bench hours. Both sell these services | Copyrighted. Prices cited |
| [Centre for International Economics for Food Standards Australia New Zealand](https://www.foodstandards.gov.au/sites/default/files/food-standards-code/proposals/Documents/P293%20Health%20Claims%20FAR%20Attach%2011%20FINAL.pdf) | Management time per project | Government publication. Single facts cited |
| [RTI reformulation cost report, 2002](https://www.foodrisk.org/files/reformulating_cost_FR.pdf) | Check on the core cost | Prepared under FDA contract. Single facts and shares worked out for this project |
| [Food Standards Australia New Zealand, young child formula, 2026](https://www.foodstandards.gov.au/sites/default/files/2026-05/P1066_Supporting%20Document%205%20-%20Preliminary%20consideration%20of%20costs%20and%20benefits.pdf) | Check on the core cost | Government publication. One figure cited |
| [Collins et al., 2014, author manuscript](https://researchonline.gcu.ac.uk/ws/files/3796757/UK_Salt_Paper_resubmission_2_with_tables_H._Mason_.pdf) | Check on the core cost | Copyrighted. One figure cited |
| [National Science Foundation business R&D survey, 2022](https://ncses.nsf.gov/pubs/nsf24335/assets/data-tables/tables/nsf24335-tab017.pdf) | Check on the core cost | Federal work, public domain in the US |
| [Sensient earnings call, July 2025](https://s202.q4cdn.com/397383768/files/doc_events/2025/Jul/25/SXT-Q2-2025-Call-Transcript.pdf) | Yearly cost of natural colors | Copyrighted. A few facts cited |
| [Sensient earnings call, October 2026](https://www.fool.com/earnings/call-transcripts/2026/10/30/sensient-sxt-q3-2026-earnings-call-transcript/) | Same | Copyrighted. A few facts cited |
| [Food Manufacture, February 2010](https://www.foodmanufacture.co.uk/Article/2010/02/05/Showdown-of-the-six/) | Rival supplier on the cost of natural colors | Copyrighted. Two short quotes |
| [Food Ingredients First, August 2026](https://www.foodingredientsfirst.com/news/us-brands-weigh-higher-costs-with-consumer-expectations-in-the-fdc-dye-shift.html) | Second supplier on the cost of natural colors | Copyrighted. One figure cited |
| FDA color certification reports, fiscal years [2025](https://www.fda.gov/industry/color-certification-reports/report-certification-color-additives-4th-quarter-fiscal-year-2025-july-1-september-30) and [2026](https://www.fda.gov/industry/color-certification-reports/report-certification-color-additives-4th-quarter-fiscal-year-2026-july-1-september-30) | Check on the yearly cost of dyes | Federal work, public domain in the US |
| [Binmei](https://www.binmei-color.com/insight/why-replacing-synthetic-food-dyes-is-so-challenging-is-cost-in-use-the-real-barrier/), a color supplier | Bulk dye prices, for the same check | Copyrighted. One price range cited |
| [US Geological Survey, salt, 2026](https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-salt.pdf), [FDA salt substitutes analysis](https://www.fda.gov/media/195699/download) and [BLS food price index, via FRED](https://fred.stlouisfed.org/series/CUUR0000SAF11) | Yearly cost of cutting sodium | Federal work, public domain in the US |
| [USDA sugar prices](https://www.ers.usda.gov/data-products/sugar-and-sweeteners-yearbook-tables), [oil prices](https://www.usda.gov/oce/commodity/wasde/wasde1226.pdf), [meat prices](https://mpr.datamart.ams.usda.gov/) and [milk component prices](https://www.ams.usda.gov/mnreports/dymclassprices.pdf) | Yearly cost of cutting sugar and fat | Federal work, public domain in the US |
| [UN Comtrade](https://comtradeplus.un.org/), [US Soybean Export Council guide](https://ussec.org/wp-content/uploads/2025/08/HOSO-Sourcing-Guide-2025.pdf) and [Dickson and others, 2021](https://docs.iza.org/dp14528.pdf) | Same | Not public domain. A few averages and facts cited |
| [2022 Economic Census, manufacturing](https://www2.census.gov/programs-surveys/economic-census/data/2022/sector31/) | Check on the cost of cutting sugar | Federal work, public domain in the US |
| [Hadorn et al., 2008](https://digicomst.ie/wp-content/uploads/2020/05/2008_03_27.pdf) and [Pang et al., 2022](https://doi.org/10.3390/gels9010013), the second via PubMed | Cost of cutting fat in sausage, and wax in place of firm fat | Copyrighted, and Creative Commons for the second. Findings cited |
| [USDA food-at-home prices, 2012 to 2018](https://www.ers.usda.gov/data-products/food-at-home-monthly-area-prices) | Food price per kilogram, by category | Federal work based on Circana store data. Ten averages worked out for this project |
| [Barahona, Otero and Otero, 2023](https://www.cristobalotero.com/files/ECTA_labels.pdf) and its [appendix](https://www.cristobalotero.com/files/ECTA_labels_app.pdf), [Paraje et al., 2023](https://doi.org/10.1136/bmjgh-2022-011312), [Ziraldo et al., 2024](https://www.cambridge.org/core/journals/public-health-nutrition/article/investigating-reformulation-in-the-canadian-food-supply-between-2017-and-2020-and-its-impact-on-food-prices/AC7F77359B3D66851625E62AB4922C04) and [Sangani, 2026](https://www.nber.org/digest/202608/when-input-prices-rise-cheaper-varieties-see-higher-inflation) | Yearly ingredient costs and who pays them | Copyrighted. Findings cited |
| [FDA draft sodium targets, 2024](https://www.fda.gov/media/180794/download) | Limits in the sodium scenario | Federal work, public domain in the US |
| [Jaenke et al., 2017](https://doi.org/10.1080/10408398.2015.1118009), via PubMed | How much salt can come out before taste suffers | Copyrighted. Findings cited |
| [Rebolledo et al., 2025](https://doi.org/10.1186/s12916-025-03878-6), [Peters et al., 2017](https://doi.org/10.3390/nu9040404) and [van der Westhuizen et al., 2023](https://doi.org/10.1017/S1368980023000757), via PubMed | Which foods met limits in Chile and South Africa | Open access. Shares worked out from published tables |
| [Salgado et al., 2025](https://doi.org/10.1371/journal.pmed.1004533), [Scarborough et al., 2020](https://doi.org/10.1371/journal.pmed.1003025) and [Allemandi et al., 2015](https://doi.org/10.3978/j.issn.2223-3652.2015.04.01), via PubMed | The same for Mexico, the UK drinks tax and Argentina | Shares worked out from published tables, in `scripts/peer_multiple.csv` |
| [Helm and Hegenbart, 2011](https://epub.uni-regensburg.de/21309/1/Diskussionsbeitrag_Stock-out__management.pdf) | What shoppers do when a product is out of stock, from earlier studies | Copyrighted. Six percentages cited. The earlier studies were not read |
| [Sloot, Fok and Verhoef, 2006](https://repub.eur.nl/pub/11409/) | What happened to sales when a store cut its range | Copyrighted. One finding quoted from the abstract |
| [Kawakami et al., 2025](https://doi.org/10.1016/j.foodres.2024.115524), [Taormina, 2010](https://doi.org/10.1080/10408391003626207) and [Luzzi et al., 2021](https://doi.org/10.1186/s13568-021-01188-7), via PubMed | Sugar in cookies, and salt and food safety | Findings cited from abstracts |
| [UK sugar reduction report, 2022](https://assets.publishing.service.gov.uk/media/6388cd71d3bf7f328c0ded27/Sugar-reduction-and-reformulation-progress-report-2015-to-2020.pdf) | How much sugar came out, by food | UK government publication. Figures cited |
| [Lee, Tuchman and Wang, 2025, slides](https://www.ftc.gov/system/files/ftc_gov/pdf/lee-product-reformulation-a-suitable-substitute.pdf) | How often popular products change, sales after a change | Copyrighted. Findings cited |
| [Product removals working paper](https://nmummalaneni.people.wm.edu/Product_removal.pdf) | Sales a brand keeps after dropping a product | Copyrighted. Findings cited |
| [Barahona et al., food labeling policies](https://business.columbia.edu/sites/default/files-efs/citation_file_upload/foodlabels_policy.pdf) | Sales lost to a warning, who reformulated in Chile | Copyrighted. Findings cited |
| [Policy Navigation Group, 2026](https://americansforingredienttransparency.com/wp-content/uploads/2026/02/COSTS-OF-RECENT-STATE-NUTRITION-LAWS.pdf), industry funded | High end for the cost of a separate state version | Copyrighted. One figure cited |
| [West Virginia HB 2354](https://www.wvlegislature.gov/bill_status/bills_text.cfm?billdoc=hb2354%20sub%20enr.htm&yr=2025&sesstype=RS&billtype=B&houseorig=H&i=2354) and [its court case](https://nationalaglawcenter.org/preliminary-injunction-halts-enforcement-of-west-virginias-food-dye-ban/) | State dye ban scenario | State law, and one article cited |
| [Census state population estimates, 2025](https://www2.census.gov/programs-surveys/popest/datasets/2020-2025/state/totals/NST-EST2025-ALLDATA.csv) | Share of US sales in a state | Federal work, public domain in the US |
| [Collins et al., 2019](https://www.milbank.org/wp-content/uploads/mq/Volume-97/Issue-03/COLLINS_et_al-2019-The_Milbank_Quarterly.pdf) | Check on the sodium scenario | Copyrighted. One result cited |
| [Federal Reserve exchange rates](https://www.federalreserve.gov/releases/g5a/current/) | Converting foreign costs | Federal work, public domain in the US |
| [Park Hill School District milk prices, 2025-2026](https://boe.parkhill.k12.mo.us/attachments/bf23e34e-3247-47c3-83a1-d23104a9ee23.pdf) | School milk price | Public record. Prices cited |
| [World Bank GDP deflator](https://data.worldbank.org/indicator/NY.GDP.DEFL.ZS?locations=US) | Inflation | CC BY 4.0, attribution required |

| [HHS and USDA draft definition of ultra-processed food, 2026](https://www.foodsafetynews.com/2026/12/link-available-to-file-comments-on-proposed-definition-of-ultra-processed-foods/), as printed by Food Safety News | Which products a theoretical label covers | Federal text, public domain in the US |
| [21 CFR 101.65(d)](https://www.ecfr.gov/current/title-21/chapter-I/subchapter-B/part-101/subpart-D/section-101.65) and [21 CFR 170.3(o)](https://www.ecfr.gov/current/title-21/chapter-I/subchapter-B/part-170/subpart-A/section-170.3) | The "healthy" exception and the list of functional effects | Same |
| [Covington summary](https://www.cov.com/en/news-and-insights/insights/2026/12/hhs-and-usda-propose-federal-research-definition-of-ultra-processed-food) | What the agencies say the definition is for | Copyrighted. Findings cited |
| [Philipson, Fisher and Zhang, 2026](https://bpb-us-w2.wpmucdn.com/voices.uchicago.edu/dist/d/3128/files/2026/10/Economic-Costs-of-UPF-Labels-Oct-18th.pdf) | Cost of checking a product, comparison for the ultra-processed label | Copyrighted. Single figures cited |
| Trials in the [US](https://doi.org/10.1016/j.amepre.2026.108643) and [Brazil](https://doi.org/10.1186/s12966-024-01664-w), and [Rebolledo et al., 2025](https://doi.org/10.1186/s12916-025-03878-6) (all via PubMed) | Effect of an ultra-processed warning, products changed in Chile | Copyrighted. Findings cited |
| [Health Canada's reference amounts](https://www.canada.ca/en/health-canada/services/technical-documents-labelling-requirements/table-reference-amounts-food/nutrition-labelling.html), October 2024, and [2018 draft rule](https://gazette.gc.ca/rp-pr/p1/2018/2018-02-10/html/reg2-eng.html) | Which products need Canada's symbol, and where its label cost came from | Government of Canada. Single facts cited |
| [Québec food observatory, 2026](https://doi.org/10.60918/37582), and studies of [17,008](https://doi.org/10.1371/journal.pone.0330720) and [5,774](https://doi.org/10.1017/S136898002400226X) Canadian products (both via PubMed) | What companies did before Canada's deadline | Copyrighted. Findings cited |
| [NielsenIQ, May 2026](https://nielseniq.com/global/en/wp-content/uploads/sites/4/2026/05/How-Health-Regulation-and-Longevity-are-Reshaping-Canadian-FMCG-Demand.pdf) | Sales of labeled products in Canada | Copyrighted. Single figures cited |
| [Scarborough et al., 2020](https://doi.org/10.1371/journal.pmed.1003025) (via PubMed) | When UK drinks changed recipes before the sugar levy | CC BY 4.0 |
| [Kanter et al., 2019](https://doi.org/10.1111/obr.12870) and [Reyes et al., 2020](https://doi.org/10.1371/journal.pmed.1003220) (via PubMed) | Recipe changes before and after Chile's warning labels | Findings cited |
| [FDA, 2018](https://www.govinfo.gov/content/pkg/FR-2018-05-21/html/2018-10714.htm) | Time needed to replace partially hydrogenated oils | Public domain |
| [Food Industry Executive, 2026](https://foodindustryexecutive.com/2026/08/wk-kellogg-pulled-artificial-colors-a-year-early-heres-what-that-costs-a-line/) | How long a color change takes | Copyrighted. Quoted briefly |
| [Hatton et al., 2026](https://doi.org/10.1001/jamahealthforum.2026.1253) (via PubMed) and its supplement | When brands switched to FDA's 2016 label | CC BY-NC-ND. Single figures cited, chart not reproduced |
| [USDA ERS, 2025](https://ers.usda.gov/sites/default/files/_laserfiche/publications/112646/ERR-345.pdf) | Share of products switched by early 2018 | Public domain in the US |
| [Chattha, 2020](https://ora.ox.ac.uk/objects/uuid:532cac0c-46c2-4020-9265-4c1b267d0b99/files/sx920fx32h), [Gersick, 1988](https://web.mit.edu/curhan/www/docs/Articles/15341_Readings/Group_Dynamics/Gersick_1988_Time_and_transition.pdf), a [Columbia study](https://business.columbia.edu/sites/default/files-efs/imce-uploads/CEASA/Events%20Page/Effects_asc_606_revenue_recognition.pdf) of accounting rules, and [Andarge and Lichtenberg, 2020](https://ideas.repec.org/a/kap/regeco/v57y2020i3d10.1007_s11149-020-09405-0.html) | How organizations treat deadlines. Not used to set any number | Copyrighted. Findings cited |
| [PLMA, 2025](https://plma.com/article/us-private-label-industry-reached-2828-billion-sales-2025) | Store brands' share of sales, as a check | Copyrighted. Single figure cited |
| Census Bureau, 2022: [retail margins](https://www2.census.gov/programs-surveys/arts/tables/2022/gmper.xlsx) and [wholesale margins](https://www2.census.gov/programs-surveys/awts/tables/2022/2022_awts_purchmarg_nomsbo_table4.xlsx) | Share of the store price that reaches the maker | Public domain |
| [Damodaran, January 2026](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/margin.html) | Margins of listed food companies, as a check on what a product is worth | Copyrighted. Single figures cited |
| [Statistics Canada](https://www150.statcan.gc.ca/n1/daily-quotidien/250924/dq250924a-eng.htm) | Canada's population | Open license |

US federal works are not protected by US copyright ([17 U.S.C. 105](https://www.law.cornell.edu/uscode/text/17/105)). Copyright can still apply abroad, and federal documents can contain third-party material.

## What was left out, and why

RTI International developed the original models under contract to FDA. Contractors can hold copyright in work they write for the government, and FDA posting a report does not make it public domain. So this repository contains no RTI table, text, code or dataset. It uses ratios and averages calculated from the 2015 report, and cites single facts from it. The step-by-step hours are this project's own, not RTI's. Facts and methods are not protected by copyright ([17 U.S.C. 102(b)](https://www.law.cornell.edu/uscode/text/17/102)).

RTI's counts of products by firm size came from licensed Nielsen data. Only overall shares are used here.

FDA's published figures come from RTI's models, so RTI deserves credit for the underlying research:

- White et al., *Cost of Reformulating Foods and Cosmetics*, RTI International for FDA, 2002.
- Muth et al., *2014 FDA Labeling Cost Model*, RTI International for FDA, August 2015.
- Muth et al., [*Reformulation Cost Model*](https://downloads.regulations.gov/FDA-2012-N-1210-0882/content.pdf), RTI International for FDA, August 2015.

The project uses only material open to any member of the public.

## Rebuilding the product data

`src/reformcost/data/fdc_prevalence.csv` is a summary of about 436,000 products. It holds counts only, with no product or brand names. `fdc_nutrients.csv.gz` has one row for each of 152,605 products posted since 2023, with food type, serving size, calories, sodium, added and total sugars, saturated fat, private label, dye pledge and any of the 17 tracked additives, along with the kinds of ingredient that could make it ultra-processed, also without names. To rebuild them from the full USDA download, see `scripts/build_fdc_extract.py`.
