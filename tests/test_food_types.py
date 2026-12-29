import pytest

from reformcost.food_types import food_type


@pytest.mark.parametrize("group, name, expected", [
    ("Cheese", "SHREDDED PARMESAN CHEESE", "Hard Italian cheese"),
    ("Cheese", "ALMOND MOZZARELLA STYLE SHREDS", "Plant-based cheese"),
    ("Cheese", "MEXICAN BLEND SHREDDED CHEESE", None),
    ("Chips, Pretzels & Snacks", "SEA SALT POTATO CHIPS", "Potato and vegetable chips, plain"),
    ("Chips, Pretzels & Snacks", "SOUR CREAM & ONION POTATO CHIPS", "Potato and vegetable chips, flavored"),
    ("Chips, Pretzels & Snacks", "MINI TWIST PRETZELS", "Pretzels"),
    ("Breads & Buns", "PLAIN BAGELS", "Bagels"),
    ("Pickles, Olives, Peppers & Relishes", "PIMIENTO STUFFED OLIVES", "Olives with additions"),
    ("Ketchup, Mustard, BBQ & Cheese Sauce", "TOMATO KETCHUP", "Ketchup, barbecue, cocktail and steak sauces"),
    ("Candy", "CHEDDAR", None),
    (None, None, None),
])
def test_food_type(group, name, expected):
    assert food_type(group, name) == expected
