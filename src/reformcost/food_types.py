"""Sort products into finer food types by name.

USDA's product file has one group for all cheese, but FDA's sodium targets have fifteen.
A product's name usually tells them apart. The types follow FDA's packaged food groups.
"""
from __future__ import annotations

import re

_FLAVORED = (r"bbq|barbe|sour cream|cheddar|cheese|ranch|jalap|chil[ei]|chipotle|onion|vinegar|\bhot\b|spicy|garlic|salsa|dill"
             r"|pickle|buffalo|sriracha|habanero|honey|nacho|loaded|taco|parmesan|herb|adobo|flamin|mesquite|bacon|truffle")

# USDA group pattern -> [(food type, name pattern)]. The first matching group is used, then the first
# matching name. An empty name pattern takes everything left. No match means the USDA group stands.
RULES: list[tuple[str, list[tuple[str, str]]]] = [
    (r"^(processed )?cheese", [
        ("Plant-based cheese", r"vegan|plant.?based|non.?dairy|dairy.?free|cashew|almond"),
        ("Cottage cheese", r"cottage|farmer"),
        ("Cream cheese", r"cream cheese|neufchatel|goat cheese|goat.?s milk cheese|chevre|labne"),
        ("Unsalted fresh cheese", r"ricotta|fresh mozz|burrata|mascarpone|bocconcini|ciliegine|paneer"),
        ("Processed cheese", r"american|process|singles|cheese (?:food|product)|velveeta|easy cheese"),
        ("Cheese spread", r"spread|\bdip\b|cheese ball|pub cheese|pimento|beer cheese"),
        ("Feta cheese", r"\bfeta"),
        ("Blue cheese", r"\bblue?\b|gorgonzola|roquefort|stilton"),
        ("Hard Italian cheese", r"parmesan|parmigiano|romano|asiago|pecorino|grana|cotija"),
        ("Soft Hispanic cheese", r"^(?!.*cheddar).*(?:queso (?:fresco|blanco|panela|para fre)|panela|fresco)"),
        ("Brie cheese", r"\bbrie|camembert|triple cr"),
        ("Swiss cheese", r"swiss|emment|jarlsberg"),
        ("Gouda and Edam cheese", r"gouda|\bedam"),
        ("Mozzarella and provolone", r"mozz|provolone|string cheese|scamorza"),
        ("Cheddar and Colby cheese", r"cheddar|colby"),
        ("Semi-soft cheese", r"\bjack\b|muenster|havarti|fontina|oaxaca|quesadilla|butterk"),
    ]),
    (r"^chips, pretzels|^other snacks|^snacks$|^popcorn, peanuts", [
        ("Jerky", r"jerky|(?:meat|beef|turkey|snack|smoked|pepperoni|sausage) sticks?|biltong|meat snack|dried (?:beef|meat)"),
        ("Pork rinds", r"rind|cracklin|chicharr"),
        ("Pretzels", r"^(?!.*(?:chocolate|yogurt|mix)).*pretzel"),
        ("Snack mixes", r"(?:snack|trail|party|bar|chex|nut) mix|\bmix\b"),
        ("Popcorn", r"popcorn|kettle corn|popped corn"),
        ("Puffed snacks", r"puff|rice cake|popcorn cake|cheese (?:curl|ball|twist|crunch)|cheetos|straws|curls"),
        ("Nuts and seeds in shell", r"in.?(?:the.?)?shell"),
        ("Grain chips, flavored", rf"(?=.*(?:tortilla|corn chip|multigrain|bean chip|rolled|dorito|frito)).*(?:{_FLAVORED})"),
        ("Grain chips, plain", r"tortilla|corn chip|multigrain chip|bean chip|tostito|frito"),
        ("Potato and vegetable chips, flavored",
         rf"(?=.*(?:potato|chips?\b|crisps?\b|veg)).*(?:{_FLAVORED})"),
        ("Potato and vegetable chips, plain", r"potato|chips?\b|veg(?:gie|etable) crisp"),
        ("Nuts and seeds", r"nuts?\b|almond|cashew|pistach|peanut|seeds?\b|pecan|walnut|macadamia|kernel|pepitas"),
    ]),
    (r"^breads? ?&? ?(?:buns)?$|^frozen bread|^savoury bakery|^croissants|^sweet bakery", [
        ("Bread crumbs and croutons", r"crumb|panko|crouton"),
        ("Bagels", r"bagel|soft pretzel|pretzel (?:bun|roll|bread)"),
        ("English muffins", r"english muffin"),
        ("Taco shells", r"taco shell|tostada"),
        ("Tortillas", r"tortilla|\bwraps?\b"),
        ("Garlic and cheese bread", r"garlic|texas toast|cheese bread|bread.*cheese"),
        ("Biscuits", r"(?:buttermilk|southern|flaky|homestyle|butter|grands).*biscuit"),
        ("Croissants", r"croissant"),
        ("Doughnuts", r"do(?:ugh)?nut"),
        ("Cornbread", r"corn ?bread|corn muffin"),
        ("Muffins", r"muffin"),
        ("Pancakes and waffles", r"pancake|waffle|french toast|crepe"),
        ("Pastries", r"danish|pastr|cinnamon|sweet roll|honey bun|turnover|strudel|\bpies?\b|eclair|scone|cobbler"),
        ("Cakes", r"\bcakes?\b|cupcake|brownie"),
        ("Rye bread", r"\brye\b|pumpernickel"),
        ("Grain bread", r"^(?!.*pizza)(?=.*(?:bread|bun|roll|loaf|pita|baguette|toast|slice|naan|thin)).*(?:wheat|grain|\boat|seed|sprouted|flax)"),
        ("White bread", r"^(?!.*pizza).*(?:bread|\bbuns?\b|\brolls?\b|loaf|baguette|ciabatta|sourdough|pita|naan|brioche|focaccia|challah|toast)"),
    ]),
    (r"^cookies & biscuits|^biscuits/cookies|^crackers|^flavored snack crackers", [
        ("Cookies", r"animal cracker|graham"),
        ("Crackers", r"cracker|saltine|crostini|matzo|melba|breadstick|water biscuit|crispbread|bagel chip|pita chip"),
        ("Biscuits", r"(?:buttermilk|southern|flaky|grands).*biscuit"),
        ("Cookies", r"cookie|wafer|shortbread|biscotti|macaroon|brownie|gingersnap|sandwich creme"),
    ]),
    (r"^cakes, cupcakes", [
        ("Cheesecake", r"cheese ?cake"), ("Doughnuts", r"do(?:ugh)?nut"), ("Muffins", r"muffin"), ("Cookies", r"cookie"),
        ("Pastries", r"danish|pastr|cinnamon|honey bun|\bpies?\b|eclair|cobbler"), ("Cakes", r""),
    ]),
    (r"^cereal$|^processed cereal", [
        ("Snack bars", r"\bbars?\b"),
        ("Granola", r"granola|muesli"),
        ("Instant hot cereal", r"instant|oatmeal|grits|cream of|farina|porridge|hot cereal|rolled oats|quick oats"),
        ("Ready-to-eat cereal", r"cereal|flakes|corn|puff|bran|crisp|crunch|\bo'?s\b|squares|loops|krisp"),
    ]),
    (r"^pickles", [
        ("Olives with additions", r"olive.*(?:stuff|piment|garlic|jalap|feta|blue|almond|marinated|oil|salad)|(?:stuff|piment|marinated).*olive"),
        ("Olives", r"olive|tapenade"),
        ("Capers", r"\bcaper"),
        ("Sauerkraut", r"kraut"),
        ("Pickles and pickled vegetables", r"^(?!.*(?:salad|lettuce|dolma|grape lea|kit\b))"),
    ]),
    (r"^ketchup|^oriental, mexican|^sauces/spreads|^other cooking sauces|^prepared pasta & pizza|^dips & salsa|^salad dressing", [
        ("Soy sauce", r"soy sauce|tamari|shoyu|aminos"),
        ("Pastes, concentrates and dry mixes", r"\bpaste\b|concentrate|bouillon|\bmix\b"),
        ("Hummus and bean dips", r"hu?o?m+[ou]s|bean dip|layer dip"),
        ("Salad dressing", r"dressing|vinaigrette"),
        ("Hot sauce", r"hot sauce|sriracha|(?:hot|cayenne|chile|chili|red) pepper sauce|wing sauce|buffalo sauce|habanero sauce"),
        ("Marinades", r"marinade"),
        ("Mustard and Worcestershire", r"mustard|worcester"),
        ("Asian-style sauces", r"teriyaki|stir.?fry|hoisin|oyster|curry|fish sauce|thai|szechuan|ponzu|korean|general tso|masala|sweet (?:&|and) sour|orange sauce|asian|duck sauce|peanut sauce"),
        ("Ketchup, barbecue, cocktail and steak sauces", r"ketchup|catsup|bbq|barbe|bar-?b|cocktail|steak sauce"),
        ("Mayonnaise and tartar sauce", r"mayo|vegenaise|tartar|aioli|remoulade"),
        ("Salsa and guacamole", r"salsa(?! con queso)|picante|guac|pico de|bruschetta|baba"),
        ("Pesto", r"pesto"),
        ("Cheese dips and sauces", r"queso|cheese (?:sauce|dip)|nacho"),
        ("Gravy", r"gravy|au jus"),
        ("Mexican-style sauces", r"taco sauce|enchilada|\bmole\b|chil[ie] sauce|chipotle|adobo|salsa verde"),
        ("Cream sauces", r"alfredo|vodka|cream sauce|carbonara|white sauce"),
        ("Tomato sauces", r"marinara|pasta sauce|pizza sauce|spaghetti sauce|tomato|bolognese|arrabbiata|sugo"),
        ("Cream dips", r"\bdip\b|tzatziki"),
    ]),
    (r"soup", [
        ("Bouillon and soup base", r"bouillon|\bbase\b|\bcubes?\b"),
        ("Dry soup and noodle mixes", r"\bmix\b|ramen|instant|noodle (?:bowl|cup)|cup noodle|\bdry\b|dehydrated"),
        ("Broth and stock", r"broth|stock\b"),
        ("Condensed soup", r"condensed"),
    ]),
    (r"^pepperoni|^sausages|^frozen sausages|^bacon|^frozen bacon|^meat/poultry/other animals|^other meats|^other deli|^cooked & prepared", [
        ("Jerky", r"jerky|(?:meat|beef|turkey|snack|smoked|pepperoni|summer) (?:sausage )?sticks?|biltong|dried beef"),
        ("Poultry, breaded", r"(?=.*(?:chicken|turkey|poultry)).*(?:(?<!un)breaded|battered|nugget|tender|crispy|popcorn)"),
        ("Bacon bits", r"^(?!.*(?:sausage|salad)).*bacon (?:bits|pieces|crumble)|real bacon crumble"),
        ("Bacon", r"^(?!.*(?:burger|sausage|wrapped|cheddar|salad|quiche|topping)).*\bbacon\b"),
        ("Dry-cured ham", r"prosciutto|serrano|speck|pancetta|country ham|salt pork"),
        ("Salami and pepperoni", r"salami|salame|pepperoni|sopres|cap+ico|coppa|landjager|soppres"),
        ("Hot dogs and bologna", r"bologna|hot ?dog|franks?\b|frankfurter|wiener"),
        ("Uncooked sausage", r"(?:uncooked|fresh|raw|italian|ground).*sausage|bratwurst|\bbrats?\b|sausage.*(?:uncooked|raw|fresh)"),
        ("Cooked sausage", r"sausage|kielbasa|linguica|andouille|chorizo"),
        ("Whole ham", r"(?:spiral|whole|half|bone.?in|hickory).*\bham\b|\bham\b.*(?:steak|half|whole|spiral)"),
        ("Deli meat", r"\bham\b|turkey breast|chicken breast|roast beef|pastrami|corned beef|deli|lunch ?meat|luncheon|slices|sliced"),
    ]),
    (r"^frozen fish|^fish & seafood|^canned seafood|^canned tuna", [
        ("Cured fish and roe", r"smoked salmon|\blox\b|caviar|\broe\b|salt(?:ed)? cod|bacalao|pate|kippered|nova"),
        ("Anchovies", r"anchov"),
        ("Fish, breaded", r"bread|batter|crispy|crunchy|crust|sticks?\b|popcorn|tempura|crab cake"),
    ]),
    (r"pizza$", [
        ("Pizza with meat", r"pepperoni|sausage|meat|bacon|\bham\b|supreme|chicken|combination|deluxe|hawaiian|beef"),
        ("Pizza without meat", r""),
    ]),
    (r"^frozen dinners|^frozen prepared sides", [
        ("Frozen handheld meals", r"burrito|sandwich|pocket|taquito|tamale|chimichanga|burger|empanada|calzone|corn dog"),
        ("Frozen filled pasta", r"^(?!.*(?:sauce|cream|alfredo|marinara|bowl|with)).*(?:ravioli|tortellini|gnocchi|manicotti|stuffed shells)"),
    ]),
    (r"^frozen breakfast sandwiches", [("Breakfast sandwiches on biscuits", r"biscuit")]),
    (r"^deli salads", [
        ("Meat and seafood salads", r"chicken|tuna|crab|seafood|shrimp|\bham\b|turkey|lobster|salmon"),
        ("Vegetable, grain and egg salads", r""),
    ]),
    (r"^butter", [
        ("Margarine and spreads", r"margarine|spread|plant|vegan|buttery|vegetable oil"),
        ("Butter", r"butter"),
    ]),
    (r"^(?:cake, cookie|bread & muffin mix|baking/cooking mixes)", [
        ("Cookie and brownie mixes", r"cookie|brownie"),
        ("Dry baking mixes", r"mix"),
    ]),
]
_COMPILED = [(re.compile(group), [(kind, re.compile(name)) for kind, name in kinds]) for group, kinds in RULES]
FOOD_TYPES = tuple(dict.fromkeys(kind for _, kinds in RULES for kind, _ in kinds))


def food_type(usda_group: str | None, name: str | None) -> str | None:
    """The finer type of a product, or None if its name does not settle it."""
    group, name = (usda_group or "").lower(), (name or "").lower()
    for pattern, kinds in _COMPILED:
        if pattern.search(group):
            return next((kind for kind, words in kinds if words.search(name)), None)
    return None


# Foods that USDA regulates instead of FDA: those with more than a little meat or poultry in them.
_MEAT = (r"(?:beef|pork|chicken|turkey|ham|bacon|sausages?|pepperoni|salami|veal|lamb|duck|bison|venison|prosciutto|chorizo"
         r"|poultry|steak|meatballs?|hot dogs?|frankfurters?|catfish|pastrami)")
_NOT_THE_MEAT = re.compile(  # broth, fat, flavoring and meat substitutes
    rf"(?:{_MEAT}|meat)s?[ ,]*(?:type |style )?(?:(?:raw|cooked|natural|artificial|white|dark|roasted|grilled|smoked?|rendered"
    r"|dried|concentrated|dehydrated|bone|skin)[ ,]*)*(?:meat )?(?:fat|broth|stock|flavou?r\w*|seasoning|gelatine?|lard|extract"
    r"|powder|base|bouillon|juices?|bone|collagen|casings?|tallow|type|style|analog\w*)"
    rf"|gelatine?[^,.;]{{0,15}}{_MEAT}|(?:vegan|imitation|meatless|vegetarian|plant.based|soy)[^,.;()]{{0,20}}{_MEAT}")
_MEAT_WORD = re.compile(rf"\b{_MEAT}\b")
_MEAT_GROUP = re.compile(r"meat|poultry|sausage|bacon|pepperoni|cooked & prepared|frozen patties", re.I)
_NOT_MEAT_GROUP = re.compile(r"vegetarian|fish", re.I)
_NOT_MEAT_NAME = re.compile(r"plant.?based|vegan|veggie|meat.?(?:less|free)|vegetarian|salmon|tuna|shrimp|\bcod\b|tilapia")
_SUBSTITUTE = re.compile(r"plant.?based|vegan|pea protein|wheat gluten|textured soy")


def is_meat_food(group: str | None, name: str | None, ingredients: str | None) -> bool:
    """Whether USDA, not FDA, probably regulates a product.

    USDA covers food with 3% or more raw meat, or 2% or more cooked. Labels do not give the amount. So a food
    outside the meat groups counts if its name and ingredients both mention meat, or if meat comes early in the list.
    Closed sandwiches are FDA's.
    """
    group, name, ingredients = group or "", (name or "").lower(), (ingredients or "").lower()
    if _NOT_MEAT_GROUP.search(group) or _NOT_MEAT_NAME.search(name):
        return False
    if _MEAT_GROUP.search(group):
        return not _SUBSTITUTE.search(ingredients[:120])
    if "sandwich" in name and not re.search("stuffed|open", name):
        return False
    listed = _NOT_THE_MEAT.sub(" ", ingredients)
    first = _MEAT_WORD.search(listed)
    return bool(first) and (bool(_MEAT_WORD.search(name)) or listed[:first.start()].count(",") <= 3)
