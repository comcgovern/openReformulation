"""Sort products by the federal draft research definition of ultra-processed food (December 2026).

The draft says a processed food is ultra-processed if it contains
(a) a certified color (21 CFR part 74) or a nonnutritive sweetener (21 CFR 170.3(o)(19)), or
(b) a chemical preservative (21 CFR 101.22(a)(5)) or an added ingredient with an effect listed in
    21 CFR 170.3(o) "that imparts sweetness, flavor, or texture".
Foods caught only by (b) are let off if they are infant or medical formula, meet FDA's definition of
"healthy", are whole foods or combinations of them, or have a single ingredient.

`find_triggers` reports each reason separately, because the draft can be read more than one way.
"""
from __future__ import annotations

import re

from .ingredients import _certified_colors

# Reasons a product can be ultra-processed, in the order they are stored.
TRIGGERS = {
    "color": "certified color",
    "sweetener": "low- or no-calorie sweetener",
    "preservative": "chemical preservative",
    "flavor": "artificial flavor or flavor enhancer",
    "natural_flavor": "natural flavor",
    "texture": "emulsifier, thickener or other texture additive",
    "sugar": "sugar, syrup or sugar alcohol",
    "seasoning": "spice, herb or other seasoning",
    "starch": "plain starch",
}
NO_EXCEPTIONS = frozenset({"color", "sweetener"})  # test (a)

_ADDITIVES = frozenset({"color", "sweetener", "preservative", "flavor", "natural_flavor", "texture"})
READINGS = {
    # Sugar is a "nutritive sweetener" in 170.3(o)(21) and spices are "flavoring agents" in (o)(12).
    # The agencies ask whether to exempt spices and low-sugar yogurt, which implies the draft catches both.
    "as_written": frozenset(TRIGGERS),
    # The same with an exemption the agencies ask about: "natural herbs, spices, and flavorings".
    "spices_exempt": frozenset(TRIGGERS) - {"natural_flavor", "seasoning"},
    # Only industrial additives, close to definitions used in earlier research.
    "additives": _ADDITIVES,
}

_PATTERNS = {
    "sweetener": r"sucralose|aspartame|acesulfame|saccharin|neotame|advantame|cyclamate|stevi|rebaudioside|\breb ?[adm]\b"
                 r"|monk ?fruit|luo han|lo han|mogroside|thaumatin",
    "preservative": r"sorbate|sorbic acid|benzoate|benzoic acid|propionate|propionic|nitrite|(?:sodium|potassium) nitrate"
                    r"|sulfite|sul(?:f|ph)ur dioxide|\bbh[at]\b|\btbhq\b|butylated|butylhydroquinone|\bedta\b|erythorb|natamycin"
                    r"|nisin|propyl ?gallate|propyl ?paraben|methyl ?paraben|diacetate|(?:sodium|potassium) lactate"
                    r"|dimethyl dicarbonate|preservative(?!s? free)|mold inhibitor|antioxidant|\bpreserves? (?:the )?(?:freshness|color|flavor)"
                    r"|(?:to|for|help|helps) (?:preserve|protect|maintain|retain|prevent (?:oxidation|spoilage|browning|discoloration))"
                    r"|for freshness|retard(?:s|ant)? spoilage|mixed tocopherols|tocopherols? \(?(?:to|added)",
    "flavor": r"artificial(?:ly)?(?: and natural| & natural| or natural)? flavor|and artificial flavor|& artificial flavor"
              r"|artificial \w+ flavor|vanillin|ethyl maltol|\bmaltol|glutamate|yeast extract|autolyzed|inosinate|guanylate"
              r"|hydrolyzed (?:\w+ ){0,2}(?:protein|gluten)|flavor enhancer|smoke flavor",
    "natural_flavor": r"(?<!artificial )flavou?r(?:s|ing|ings)?\b(?! enhancer)",
    "texture": r"lecithin|glycerides?\b|polysorbate|sorbitan|\bdatem\b|diacetyl tartaric|stearoyl|stearate|polyglycer|\bpgpr\b"
               r"|\b(?:xanthan|guar|locust bean|carob bean|gellan|tara|acacia|karaya|tragacanth|cellulose|konjac|ghatti|cassia) gum|gum (?:arabic|acacia|base)"
               r"|carrage+nan|irish moss|cellulose|pectin|gelatine?\b|\bagar|alginate|alginic|konjac|modified (?:\w+ ){0,3}starch|starch[- ]+modified"
               r"|maltodextrin|dextrin|polydextrose|\b(?:sodium|potassium|disodium|dipotassium|trisodium|tripotassium|tetrasodium|monosodium|monopotassium)"
               r" (?:acid )?(?:aluminum )?(?:tripoly|hexameta|pyro|poly)?phosphates?|hexametaphosphate|pyrophosphate|emulsifi|stabilizers?\b|thicken|texturiz"
               r"|dough conditioner|cysteine|azodicarbonamide|glycerine?\b|propylene glycol|silicon dioxide|silica\b|anti-?caking|calcium chloride"
               r"|firming agent|carnauba|shellac|confectioners?'?s? glaze|caseinate|transglutaminase|humectant|triacetin|interesterified|invertase",
    "sugar": r"\bsugars?\b(?! (?:snap|beet|pumpkin|pea|free|cane fiber|kelp))|syrup|honey(?!dew|crisp|nut squash)|dextrose|fructose|sucrose|glucose(?! oxidase)"
             r"|maltose|trehalose|molasses|treacle|agave|juice concentrate|concentrated (?:\w+ ){0,3}juice|cane juice|caramel(?! colou?r)|jaggery|panela|piloncillo"
             r"|sorbitol|maltitol|erythritol|xylitol|mannitol|isomalt|lactitol|allulose|tagatose|hydrogenated starch hydrolysate|barley malt extract|dulce de leche",
    "seasoning": r"\bspices?\b|\bherbs?\b|seasoning|(?:garlic|onion|chil[il]i?e?|chile|mustard|ginger|celery|curry) (?:powder|flour|seed)|granulated (?:garlic|onion)"
                 r"|dehydrated (?:garlic|onion)|dried (?:garlic|onion)|\bcinnamon|nutmeg|turmeric|paprika|cumin|oregano|\bbasil|parsley|thyme|\bsage\b"
                 r"|coriander|cardamom|cloves?\b(?! garlic)|black pepper|white pepper|cayenne|red pepper flakes|\bdill\b|vanilla (?:extract|bean)|natural vanilla"
                 r"|rosemary(?! extract)|bay leaf|bay leaves|fennel seed|allspice|\banise\b|tarragon|marjoram|saffron|oleoresin|extractives of",
    "starch": r"(?<!modified )(?<!enzyme )\b(?:corn|potato|tapioca|rice|wheat|pea|cassava|arrowroot|food|native) ?starch\b(?![- ]+modified)",
}
_PATTERNS = {k: re.compile(v) for k, v in _PATTERNS.items()}
# Statements that follow the list, or claims about what is absent, are not ingredients.
_NOT_LISTED = re.compile(
    r"may (?:also )?contain(?!s? (?:one|any|some|either))[^)\]}]*|from concentrate:? ?[(\[{][^)\]}]*|(?:allerg|manufactured (?:in|on)|made in a facility|produced in a facility|processed in a facility"
    r"|distributed by|shared equipment)\b.*$|\b(?:no|non|without|un) ?-?(?:added |artificial )?(?:sugar|sweeten|preservative|flavor|color)\w*"
    r"|(?:sugar|preservative)s?[- ]free|not? (?:a )?preservative|unsweetened|unflavou?red", re.S)
# The draft lets foods be leavened, so the salts in baking powder do not count.
_LEAVENING = re.compile(r"(?:leaven\w*|baking powder)(?: agents?)?:? ?[(\[{][^)\]}]*")
# Vitamins and minerals are nutrient supplements, which the draft does not count.
_VITAMINS = re.compile(
    r"\b(?:thiamin\w*|riboflavin|niacin\w*|folic acid|folate|(?:reduced |electrolytic )?iron|ferrous \w+|ferric \w+|zinc \w+|pyridoxine\w*"
    r"|cyanocobalamin|biotin|vitamins? ?[a-e]?\d*|palmitate|mono-?nitrate|hydrochloride|cholecalciferol|calcium pantothenate|and minerals)\b")
_WORDS = re.compile(r"[a-z]{3,}")


def find_triggers(ingredients: str | None) -> frozenset[str]:
    """The reasons, if any, an ingredient list would make a processed food ultra-processed."""
    if not ingredients:
        return frozenset()
    text = _LEAVENING.sub(" ", _NOT_LISTED.sub(" ", " ".join(ingredients.lower().split())))
    found = {name for name, pattern in _PATTERNS.items() if pattern.search(text)}
    if _certified_colors(text):
        found.add("color")
    return frozenset(found)


def single_ingredient(ingredients: str | None) -> bool:
    """True if the list names one food. Vitamins and salt do not count against it."""
    text = _VITAMINS.sub(" ", _NOT_LISTED.sub(" ", (ingredients or "").lower()))
    parts = [p for p in re.split(r"[,;()\[\]{}.:]", text) if _WORDS.search(p)]
    parts = [p for p in parts if p.strip() not in ("salt", "sea salt", "water", "ingredients", "ingredient", "enriched with")]
    return len(parts) == 1 and " and " not in parts[0] and len(_WORDS.findall(parts[0])) <= 8


# FDA's limits for a "healthy" claim: added sugars (g), sodium (mg) and saturated fat (g), 21 CFR 101.65(d).
# Percentages of daily values are turned into amounts. The third entry of a rule is per reference amount.
_HEALTHY = {
    "Packaged fruit/vegetable": (1, 230, 1),
    "Bakery": (5, 230, 1), "Breakfast Cereal": (5, 230, 1),
    "Dairy": (2.5, 230, 2), "Processed fish/meat/egg": (1, 230, 2),
    "Snacks and Soup": (5, 230, 1), "Main Dishes and Meals": (7.5, 460, 3),
}
_WHOLE_GRAIN = re.compile(r"whole (?:grain|wheat|oat|rye|corn|spelt|white wheat)|^\W*(?:organic )?(?:rolled |steel cut )?(?:oats|oatmeal|brown rice|quinoa|popcorn)")
_FOUNDATION = re.compile(r"whole (?:grain|wheat)|\b(?:oats|brown rice|quinoa|popcorn|beans?|lentils?|chickpeas?|peas?|\w*nuts?|almonds?|cashews?"
                         r"|pistachios?|pecans?|\w*seeds?|edamame|vegetables?|tomato(?:es)?|potato(?:es)?|carrots?|spinach|broccoli|cauliflower|corn"
                         r"|squash|peppers?|mushrooms?|fruits?|apples?|\w*berries|mango(?:es)?|bananas?|chicken|turkey|beef|fish|salmon|tuna|eggs?)\b")
_NOT_FOUNDATION = re.compile(r"\b(?:oil|starch|syrup|flavou?r|sugar|protein|flour)\b")


def _main_ingredient(ingredients: str | None) -> str:
    parts = (p.strip() for p in re.split(r"[,;()\[\]{}.:]", (ingredients or "").lower()))
    return next((p for p in parts if _WORDS.search(p) and p not in ("water", "filtered water", "ingredients")), "")




def could_be_healthy(category: str, food: str, ingredients: str | None, serving: float | None, kcal: float | None,
                     added_sugars: float, sodium: float, saturated_fat: float) -> bool:
    """Whether a product is within FDA's nutrient limits for "healthy" and starts with a food that counts.

    Labels do not say how much of each food group a product holds, so this lets off somewhat too many.
    Nutrients are per 100 g. Reference amounts of 50 g or less are judged per 50 g.
    """
    if serving is None:
        return False
    if category == "Beverages":
        if kcal is not None and kcal * serving / 100 < 5 and added_sugars == 0:  # water, tea and coffee; diet drinks fail test (a) anyway
            return True
        return "juice" in (ingredients or "").lower()[:40] and added_sugars == 0 and sodium * serving / 100 <= 230
    if category not in _HEALTHY:
        return False
    main = _main_ingredient(ingredients)
    if category in ("Bakery", "Breakfast Cereal"):
        counts = bool(_WHOLE_GRAIN.search(main))
    elif category in ("Dairy", "Processed fish/meat/egg"):
        counts = True
    else:
        counts = bool(_WHOLE_GRAIN.search(main) or (_FOUNDATION.search(main) and not _NOT_FOUNDATION.search(main)))
    if not counts:
        return False
    if category == "Dairy" and serving < 100 and "cheese" not in food.lower():
        return False  # creamers and the like: a serving falls short of two thirds of a cup of dairy
    portion = max(serving, 50) / 100
    sugars, salt, fat = (5, 345, 2) if "soup" in food.lower() else _HEALTHY[category]
    return added_sugars * portion <= sugars and sodium * portion <= salt and saturated_fat * portion <= fat


def change_needed(triggers: frozenset[str], reading: str = "as_written") -> str:
    """How hard a recipe change must be to avoid the label. Every reason has to go, not just one.

    Replacing one color, preservative, flavor or additive is a functional change. Removing what
    makes a food sweet, or several things at once, is a major one.
    """
    counted = triggers & READINGS[reading]
    return "major" if len(counted) > 1 or counted & {"sweetener", "sugar"} else "minor_functional"


def is_upf(triggers: frozenset[str], let_off: bool, reading: str = "as_written") -> bool:
    """Whether a product is ultra-processed. `let_off`: "healthy" or a single ingredient."""
    counted = triggers & READINGS[reading]
    return bool(counted & NO_EXCEPTIONS) or (bool(counted) and not let_off)
