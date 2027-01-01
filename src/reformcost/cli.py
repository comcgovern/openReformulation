"""Command line: reformcost hr5027_food_dyes --baseline incremental"""
from __future__ import annotations

import argparse

from . import companies, products, social, states, steps
from .engine import BASELINES, METHODS, estimate, load_policy, overlap, sensitivity


def main() -> None:
    parser = argparse.ArgumentParser(prog="reformcost", description="Estimate what a food policy costs industry.")
    parser.add_argument("policy", help="built-in policy name or path to a YAML file")
    parser.add_argument("--baseline", choices=BASELINES, default="incremental")
    parser.add_argument("--dollars", type=int, default=2025, help="dollar year")
    parser.add_argument("--method", choices=METHODS, default="expanded")
    parser.add_argument("--sensitivity", action="store_true")
    parser.add_argument("--steps", action="store_true", help="show the hours and costs behind one recipe change")
    parser.add_argument("--with", dest="other", metavar="POLICY", nargs="+", help="other laws, to see what they all cost together")
    parser.add_argument("--social", action="store_true", help="show a rough cost to society, and the benefits that would cover it")
    parser.add_argument("--states", metavar="NAMES", help="states that already have the same rule, separated by commas, to see what a national law adds")
    parser.add_argument("--companies", action="store_true", help="count small companies whose cost passes 1%%, 3%% and 5%% of sales")
    parser.add_argument("--extra-months", type=int, default=0, metavar="MONTHS",
                        help="show what this much more time would save companies with under $10 million in sales")
    parser.add_argument("--exempt-below", type=float, default=0.0, metavar="DOLLARS",
                        help="with --companies, let off products that sell less than this a year")
    parser.add_argument("--discount-rates", type=float, nargs="+", default=[0.02, 0.03, 0.07], metavar="RATE",
                        help="annualized discount rates (e.g. 0.02 0.03 0.07 or 2 3 7 for 2023 and current Circular A-4)")
    args = parser.parse_args()
    rates = tuple(sorted({r / 100 if r >= 1 else r for r in args.discount_rates}))
    if any(r < 0 for r in rates):
        parser.error("--discount-rates cannot be negative")
    company_rate = 0.03 if rates == (0.02, 0.03, 0.07) else rates[0]
    social_rate = rates[-1]

    policy = load_policy(args.policy)
    result = estimate(policy, args.baseline, args.dollars, method=args.method)
    print(f"{policy.name}\nBaseline: {args.baseline}. Method: {args.method}. Millions of {args.dollars} dollars.")
    print("Total is one-time. Ongoing is per year once the rule is in force.\n")
    if policy.allergen and args.method == "expanded":
        n = result.counts
        print(f"Need a new label: {n['labels']:,.0f}   Share equipment with the allergen: {n['at_risk']:,.0f}   Have it added: {n['added']:,.0f}")
    print(f"Products (UPCs): {result.counts['upcs']:,.0f}   Formulas: {result.counts['formulas']:,.0f}   "
          f"Dropped: {result.counts['dropped']:,.0f}\n")
    summary = result.summary()
    print((summary[summary["p95"] > 0] / 1e6).round(1).to_string(), "\n")
    if summary.loc["won_by_rivals", "p95"] > 0:
        print("won_by_rivals is profit on dropped products that competitors win. It is not in the total.\n")
    if summary.loc["label_shift", "p95"] > 0:
        print("label_shift is profit labeled products lose over their lives, mostly to unlabeled rivals. It is not in the total.\n")
    if not policy.has_own_counts:
        print("By count of products on the market, one-time cost:")
        for label, counts in ((f"FDA's count{' plus meat foods' if policy.covers_meat else ''} (used above)", "fda"), ("Store data, 2025", "store")):
            found = estimate(policy, args.baseline, args.dollars, method=args.method, product_counts=counts)
            cost = found.summary().loc["total"] / 1e6
            print(f"  {label:43}{found.counts['upcs']:>9,.0f} affected   {cost['median']:>8,.0f}   ({cost['p5']:,.0f} to {cost['p95']:,.0f})")
        print()
    table = result.by_group.copy()
    table[[c for c in table if c == "controls"] + ["reformulation", "labeling", "checking", "lost_products", "won_by_rivals", "total", "ongoing", "sales_per_product", "breakeven_sales"]] /= 1e6
    print(table.round(2).to_string(index=False), "\n")
    if len(result.by_response):
        print(result.by_response.round(3).to_string(index=False), "\n")
    if not policy.product_groups:
        table = result.by_size(rate=company_rate)
        table[["total", "lost_to_rivals", "ongoing"]] /= 1e6
        table[["sales_per_product", "cost_per_product"]] /= 1e3
        table[[c for c in table if "share" in c]] *= 100
        print(f"By company size (one-time costs spread over 10 years at {company_rate * 100:g}%). Shares are percentages. Totals are in millions, amounts per product in thousands.")
        print("Shares of sales are for a company whose products are all affected, before any price increase.")
        print(table.round(1).to_string(index=False), "\n")
        if args.extra_months and args.method == "expanded":
            later = {k: v / 1e6 for k, v in companies.extra_time(result, args.extra_months, method=args.method).items()}
            print(f"With {args.extra_months} more months, companies under $10M would save {later['saved']:,.1f} once "
                  f"({later['p5']:,.1f} to {later['p95']:,.1f}), of {later['before']:,.1f}.\n")
    if args.companies and companies.can_estimate(result):
        table = companies.count_over(result, exempt_below=args.exempt_below, rate=company_rate)
        table[[c for c in table if "share" in c or c in ("level", "p5", "p95", "affected_p5", "affected_p95", "chance_substantial", "typical_cost")]] *= 100
        print(f"Small companies whose yearly cost passes a level, as a percentage of sales. One-time costs are spread over 10 years at {company_rate * 100:g}%.")
        print("share: of all small food companies. share_of_affected: of those with an affected product. p5 and p95 give the range.")
        print("typical_cost: yearly cost of the middle company with an affected product.")
        print("chance_substantial: how often at least 5% of affected companies pass the level.")
        print(table.round(1).assign(number=table["number"].round(-1)).to_string(index=False), "\n")
    elif args.companies:
        print("Companies cannot be counted for this policy. It needs the expanded method and a ban, limit or label for the national market.\n")
    for rate in rates:
        print(f"One-time and ongoing, per year over 10 years at {rate * 100:g}%: {result.annualized(rate)['median'] / 1e6:,.1f}")
    if any(g.get("cannot_change") for g in policy.product_groups) and args.method == "expanded":
        cannot = result.counts["cannot"]
        print(f"\nProducts assumed to have no recipe that would comply: {cannot:,.0f} ({cannot / result.counts['upcs']:.0%})")
    if policy.limits:
        cannot, foods = result.counts["cannot"], products.hardest_foods(policy.active_limits)
        print(f"\nOver-limit products that no recipe change could fix: {cannot:,.0f} ({cannot / result.counts['upcs']:.0%})"
              + (f", mostly {', '.join(foods[:5])}" if cannot >= 1 and foods else ""))
    if args.other:
        others = [load_policy(name) for name in args.other]
        for deadline in ("sooner", "later"):
            both = overlap(policy, others[0], args.baseline, args.dollars, args.method, tuple(others[1:]), deadline).set_index("case")
            both[["p5", "median", "p95"]] /= 1e6
            print(f"\nOne-time cost of these laws, all due at the {deadline} deadline. General assumptions on counts and sales.")
            print(both.round(0).to_string())
    if args.social and social.can_estimate(result):
        seen = social.table(result, rate=social_rate)
        seen[["p5", "median", "p95"]] /= 1e6
        print(f"\nRough cost to society, per year over 10 years at {social_rate * 100:g}%. Do not add this to the cost to industry.")
        print(seen.round(1).to_string(index=False))
        for rate in rates:
            needed = social.break_even(result, rate=rate)
            print(f"At {rate * 100:g}%: benefits of {needed['yearly'] / 1e6:,.0f} a year, or ${needed['per_person']:.2f} for each US resident, would cover it.")
    elif args.social:
        print("\nSocial cost needs the expanded method and a US policy.")
    if args.states:
        found = states.after_state_laws(policy, [name.strip() for name in args.states.split(",")],
                                        baseline=args.baseline, dollar_year=args.dollars, method=args.method)
        print(f"\nIf {args.states} already had the same rule ({found['share']:.1%} of US residents), a national law would add "
              f"{found['left'] / 1e6:,.0f} once ({found['p5'] / 1e6:,.0f} to {found['p95'] / 1e6:,.0f}), not {found['national'] / 1e6:,.0f},")
        print(f"and {found['yearly_left'] / 1e6:,.0f} a year, not {found['yearly_national'] / 1e6:,.0f}.")
    if args.steps:
        for role in result.by_role["role"]:
            print(f"\nOne recipe, firm with $10M to $500M in sales, {role.replace('_', ' ')} change, central values:")
            print(steps.table(role, "medium", args.dollars).round(0).to_string(index=False))
    if args.sensitivity:
        table = sensitivity(policy, args.baseline, args.dollars, method=args.method).set_index("case") / 1e6
        print("\n" + table.round(1).to_string())


if __name__ == "__main__":
    main()
