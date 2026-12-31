"""Find regulated substances in free-text ingredient statements.

Certified colors are declared in many shapes: "Red 40", "FD&C Red No. 40",
"Yellow 5 & 6", "Red Lake #40", "Reds 3 and 40". A color word therefore sets a
"current color", and every number that follows attaches to it until some
unrelated word appears.
"""
from __future__ import annotations

import re

CERTIFIED_COLORS = {
    ("red", "40"): "red_40",
    ("red", "3"): "red_3",
    ("yellow", "5"): "yellow_5",
    ("yellow", "6"): "yellow_6",
    ("blue", "1"): "blue_1",
    ("blue", "2"): "blue_2",
    ("green", "3"): "green_3",
}

# Words that can sit between a color and its number without ending the run.
_FILLER = {
    "no", "nos", "n", "number", "lake", "lakes", "dye", "dyes", "color",
    "colors", "aluminum", "and", "or", "fd", "c", "d", "e",
}
_COLOR_WORDS = {
    "red": "red", "reds": "red", "yellow": "yellow", "yellows": "yellow",
    "blue": "blue", "blues": "blue", "green": "green", "greens": "green",
}
_TOKEN = re.compile(r"[a-z]+|\d+")

_NAMED = {
    "red_40": r"\ballura red\b",
    "red_3": r"\berythrosine?\b",
    "yellow_5": r"\btartrazine\b",
    "yellow_6": r"\bsunset yellow\b",
    "blue_1": r"\bbrilliant blue\b",
    "blue_2": r"\bindigotine?\b",
    "green_3": r"\bfast green\b",
    "orange_b": r"\borange b\b",
    "citrus_red_2": r"\bcitrus red\b",
    "titanium_dioxide": r"\btitanium di-?oxide\b",
    "bha": r"\bbha\b|\bbutylated hydroxyanisole\b",
    "bht": r"\bbht\b|\bbutylated hydroxytoluene\b",
    "tbhq": r"\btbhq\b|\btert(?:iary)?[- ]?butyl ?hydroquinone\b",
    "propylparaben": r"\bpropyl ?paraben\b",
    "potassium_bromate": r"\bpotassium bromate\b",
    "azodicarbonamide": r"\bazodicarbonamide\b",
    "brominated_vegetable_oil": r"\bbrominated (?:vegetable|soybean) oil\b",
}
_NAMED = {k: re.compile(v) for k, v in _NAMED.items()}

SUBSTANCES = tuple(_NAMED)


def _certified_colors(text: str) -> set[str]:
    found: set[str] = set()
    color = None
    for token in _TOKEN.findall(text):
        if token in _COLOR_WORDS:
            color = _COLOR_WORDS[token]
        elif token.isdigit():
            if color and (color, token) in CERTIFIED_COLORS:
                found.add(CERTIFIED_COLORS[color, token])
        elif token not in _FILLER:
            color = None
    return found


def find_substances(ingredients: str | None) -> frozenset[str]:
    """Return the tracked substances declared in an ingredient statement."""
    if not ingredients:
        return frozenset()
    text = ingredients.lower()
    found = _certified_colors(text)
    found.update(name for name, pattern in _NAMED.items() if pattern.search(text))
    return frozenset(found)


def company_name(name: str | None) -> str:
    """A company's name without case, punctuation or words like "Inc.", so that spellings match."""
    text = re.sub(r"[^a-z0-9 ]", "", (name or "").lower())
    text = re.sub(r"\b(inc|incorporated|llc|ltd|corp|corporation|co|company|usa|the)\b", "", text)
    return re.sub(r"\s+", " ", text).strip()


def formula_key(ingredients: str | None) -> str:
    """Collapse an ingredient statement so trivial formatting differences match."""
    return re.sub(r"[^a-z0-9]", "", (ingredients or "").lower())
