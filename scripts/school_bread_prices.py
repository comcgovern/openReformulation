"""What schools paid for white, half whole grain and 100% whole wheat bread from the same bakery.

Prices are from an Ohio purchasing group's bakery bids for 2023-24 and 2024-25 (`breadbids` and `breadbids2025` in
parameters.yaml) and an Iowa school board's bread bid (`nfvbread`). They set the yearly cost of whole grain in
school_meals_2026.yaml. Run: python scripts/school_bread_prices.py
"""
from statistics import median

# Bakery, food, year, then price and amount for each version. Amounts are ounces of bread for loaves. For the first bakery's
# buns and rolls they are pieces of the same named size. For the second's they are ounces of grain credit, since its half whole
# grain buns are larger than its white ones. Its half whole grain loaf is 24 oz in one year's bid and 26 oz in the other's.
HALF_TO_WHOLE = [
    ("First", "24 oz loaf", "2024-25", (3.37, 24), (3.16, 24)),
    ("Second", "24 oz loaf", "2024-25", (3.02, 24), (3.39, 24)),
    ("Second", "26 oz and 20 oz loaves", "2023-24", (2.82, 26), (3.09, 20)),
    ("Third", "loaf, weights not all given", "2026-27", (2.52, 1), (3.68, 1)),
]
WHITE_TO_HALF = [
    ("First", "24 oz loaf", "2024-25", (2.77, 24), (3.37, 24)),
    ("First", "4 inch bun", "2024-25", (2.74, 12), (3.07, 12)),
    ("First", "hot dog bun", "2024-25", (2.64, 12), (3.99, 16)),
    ("First", "5 inch hoagie", "2024-25", (2.80, 8), (3.20, 8)),
    ("First", "dinner roll", "2024-25", (4.47, 24), (4.67, 24)),
    ("Second", "24 oz loaf", "2024-25", (2.49, 24), (3.02, 24)),
    ("Second", "4 inch bun", "2024-25", (2.41, 12 * 1.75), (3.27, 12 * 2)),
    ("Second", "hot dog bun", "2024-25", (2.28, 12 * 1.25), (2.02, 8 * 1.5)),
    ("Second", "6 inch hoagie", "2024-25", (4.17, 12 * 2.25), (4.29, 12 * 2.25)),
    ("Second", "3.5 inch bun", "2023-24", (1.43, 8 * 1.25), (1.89, 8 * 1.75)),
    ("Second", "dinner roll", "2023-24", (3.00, 16 * 0.75), (3.11, 16 * 1)),
]


def gaps(pairs):
    return [(new[0] / new[1]) / (old[0] / old[1]) - 1 for *_, old, new in pairs]


if __name__ == "__main__":
    for title, pairs in (("Half to 100% whole grain", HALF_TO_WHOLE), ("White to half whole grain", WHITE_TO_HALF)):
        print(title)
        for (bakery, food, year, *_), gap in zip(pairs, gaps(pairs)):
            print(f"  {bakery:7}{food:30}{year:9}{gap:+.0%}")
        print(f"  Middle: {median(gaps(pairs)):+.0%}")
