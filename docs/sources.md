# Sources and licensing

This is a plain account of what was used, not legal advice.

## What the model is built from

| Source | Used for | Terms |
|---|---|---|
| [FDA front-of-package analysis](https://www.fda.gov/media/185202/download) | Product counts, cost by category, label timing | Federal work, public domain in the US |
| [FDA GRAS analysis](https://www.fda.gov/media/194138/download) | Average cost per reformulation, cost by firm size | Same |
| [FDA infant formula analysis](https://www.fda.gov/media/196128/download) | Short-deadline factor, label cost | Same |
| [FDA brominated vegetable oil analysis](https://www.fda.gov/media/179832/download) | Label cost, check on cost per formula | Same |
| [FDA trans fat analysis](https://www.fda.gov/media/170845/download) | Independent check | Same |
| [USDA school meals final rule, 2024](https://www.govinfo.gov/content/pkg/FR-2024-04-25/html/2024-08098.htm) | School yogurt and milk | Same |
| [H.R. 5027](https://www.govinfo.gov/content/pkg/BILLS-119hr5027ih/html/BILLS-119hr5027ih.htm) | Dye ban scenario | Same |
| [FDA dye pledge tracker](https://www.fda.gov/food/color-additives-information-consumers/tracking-food-industry-pledges-remove-petroleum-based-food-dyes) | Voluntary baseline, content as of October 16, 2026 | Same |
| [BEA consumer spending, table 2.4.5U](https://apps.bea.gov/national/Release/XLS/Underlying/Section2All_xls.xlsx) | Sales per product | Same |
| [Census Quarterly Financial Report, via FRED](https://fred.stlouisfed.org/series/QFR104311USNO) | Operating margin | Same |
| [USDA FoodData Central](https://fdc.nal.usda.gov/) | Share of products with each ingredient | CC0 1.0 |
| [RTI report for the National Confectioners Association, 2026](https://candyusa.com/wordpress/wp-content/uploads/2026/07/Natural-Colorant-Roadmap_Digital.pdf) | Count and sales of dyed products in 2025 | Copyrighted. A few facts cited, no tables or text copied |
| [Park Hill School District milk prices, 2025-2026](https://boe.parkhill.k12.mo.us/attachments/bf23e34e-3247-47c3-83a1-d23104a9ee23.pdf) | School milk price | Public record. Prices cited |
| [World Bank GDP deflator](https://data.worldbank.org/indicator/NY.GDP.DEFL.ZS?locations=US) | Inflation | CC BY 4.0, attribution required |

US federal works are not protected by US copyright ([17 U.S.C. 105](https://www.law.cornell.edu/uscode/text/17/105)). Copyright can still apply abroad, and federal documents can contain third-party material.

## What was left out, and why

RTI International developed the original models under contract to FDA. Work by federal contractors can be copyrighted by the contractor, so this repository contains no RTI report, table, code or dataset. It cites a handful of facts from a later RTI report, listed above. The model relies on figures FDA itself published in its rule analyses. The general approach, multiplying affected products by unit costs, is a method, and [17 U.S.C. 102(b)](https://www.law.cornell.edu/uscode/text/17/102) excludes methods from copyright.

FDA's published figures come from RTI's models, so RTI deserves credit for the underlying research:

- White et al., *Cost of Reformulating Foods and Cosmetics*, RTI International for FDA, 2002.
- Muth et al., *2014 FDA Labeling Cost Model*, RTI International for FDA, August 2015.
- RTI International, *FDA Reformulation Cost Model*, 2015. This report has not been reviewed for this project. What is said about it here comes from FDA's descriptions.

The project uses only material open to any member of the public.

## Rebuilding the ingredient data

`src/reformcost/data/fdc_prevalence.csv` is a summary of about 436,000 products. It holds counts only, with no product or brand names. To rebuild it from the full USDA download, see `scripts/build_fdc_extract.py`.
