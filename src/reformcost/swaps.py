"""Side effects to watch for: what companies tend to use instead. A reminder for the reader. It changes no figure."""
from __future__ import annotations

from .engine import Policy

NOTES = {
    "sugar": {"source": "zancheta2021", "text": (
        "Some makers may replace sugar with low- or no-calorie sweeteners. In Chile, the share of sweet foods and drinks with one "
        "rose from 37.9% to 43.6% after its label law. In Mexico, where the label law also flags sweeteners, their use fell in some foods.")},
}


def likely(policy: Policy) -> list[dict[str, str]]:
    """Notes with `text` and `source` (a key in parameters.yaml) for swaps that evidence says are likely under this policy."""
    found = []
    nutrients = {limit["nutrient"] for limit in policy.limits}
    if nutrients & {"added_sugars_g", "total_sugars_g"} or (policy.definition and policy.definition != "every_product"):
        found.append(NOTES["sugar"])
    return found
