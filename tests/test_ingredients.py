import pytest

from reformcost.ingredients import find_substances


@pytest.mark.parametrize("text, expected", [
    ("SUGAR, RED 40, YELLOW 5", {"red_40", "yellow_5"}),
    ("fd&c red no. 40", {"red_40"}),
    ("Yellow 5 & 6", {"yellow_5", "yellow_6"}),
    ("red 3 & 40", {"red_3", "red_40"}),
    ("reds 40 and 3", {"red_3", "red_40"}),
    ("RED#40 LAKE", {"red_40"}),
    ("Red Lake #40, Blue 1 Lake", {"red_40", "blue_1"}),
    ("ARTIFICIAL COLORS (FD&C YELLOW NO. 5, FD&C BLUE NO. 2)", {"yellow_5", "blue_2"}),
    ("tartrazine, allura red", {"yellow_5", "red_40"}),
    ("titanium dioxide (color)", {"titanium_dioxide"}),
    ("BHA AND BHT TO PRESERVE FRESHNESS", {"bha", "bht"}),
])
def test_finds(text, expected):
    assert find_substances(text) == expected


@pytest.mark.parametrize("text", [
    None, "", "red peppers, 40% juice", "blue cheese, vitamin b6", "yellow corn, 6 grain blend",
    "red wine, vitamin b 3", "green tea 3%", "organic red beans", "habanero",
])
def test_ignores(text):
    assert find_substances(text) == frozenset()
