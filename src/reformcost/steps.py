"""Cost of reformulating one recipe, built up step by step.

Each step has staff hours and bought-in costs for a firm with $10M to $500M in
sales. Other firm sizes scale those up or down. See `steps` in parameters.yaml.
"""
from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from . import costs
from .params import inflate, load

KINDS = ("hours", "bought")


def _p() -> dict[str, Any]:
    return load()["steps"]


def names() -> tuple[str, ...]:
    return tuple(_p()["work"])


def hourly_cost(step: str, dollar_year: int) -> float:
    """Pay for the mix of people who do this step, with benefits and overhead."""
    p = _p()["pay"]
    mix = _p()["work"][step]["staff"]
    pay = sum(share * p["values"][job] for job, share in mix.items()) / p["paid_hours"]
    return inflate(pay * p["overhead"], p["dollar_year"], dollar_year)


def _check(changes: dict[str, dict[str, float]] | None) -> dict[str, dict[str, float]]:
    changes = changes or {}
    for step, values in changes.items():
        if step not in names() or not set(values) <= set(KINDS):
            raise ValueError(f"Unknown step or field in {step!r}: {sorted(values)}; expected {names()} and {KINDS}")
        if any(not np.isfinite(v) or v < 0 for v in values.values()):
            raise ValueError("Hours and bought-in costs cannot be negative or blank")
    return changes


def scaled(kind: str, factor: float, dollar_year: int | None = None) -> dict[str, dict[str, dict[str, float]]]:
    """Changes that multiply every step's hours, or every bought-in cost, by one factor."""
    scale = factor if kind != "bought" or dollar_year is None else factor * inflate(1.0, _p()["dollar_year"], dollar_year)
    return {role: {step: {kind: spec[kind][role][1] * scale}
                   for step, spec in _p()["work"].items() if spec[kind][role][1]} for role in costs.ROLES}


def table(role: str, size: str = "medium", dollar_year: int = 2025,
          changes: dict[str, dict[str, float]] | None = None, redo: bool = True) -> pd.DataFrame:
    """Central values for one recipe done alone, in an average food category, without a deadline rush.

    The simulated median is higher, because each step's range stretches further up than down.
    `redo` adds the average extra work for projects that have to start again.
    """
    changes, p = _check(changes), _p()
    scale = p["scale"]["values"][size]
    rows = []
    for step, spec in p["work"].items():
        own = changes.get(step, {})
        factor = scale.get(step, scale["other"])[1]
        rounds = 1 + (p["redo"]["value"] if redo and spec["redone"] else 0)
        hours = own.get("hours", spec["hours"][role][1]) * factor * rounds
        bought = own.get("bought", inflate(spec["bought"][role][1], p["dollar_year"], dollar_year)) * factor * rounds
        rate = hourly_cost(step, dollar_year)
        rows.append({"step": step, "hours": hours, "hourly": rate, "staff": hours * rate, "bought": bought,
                     "total": hours * rate + bought})
    return pd.DataFrame(rows)


def _spread(u: np.ndarray, bounds: tuple[float, float, float]) -> np.ndarray:
    """Triangular draw, on a log scale unless the low end is zero."""
    if bounds[0] > 0:
        return np.exp(costs.triangular_ppf(u, tuple(np.log(bounds))))
    return costs.triangular_ppf(u, tuple(bounds))


class Draws:
    """Simulated step costs. Errors are shared by every product, and partly shared between steps:
    if one step was guessed too low, the others probably were too."""

    def __init__(self, rng: np.random.Generator, n: int, dollar_year: int,
                 changes: dict[str, dict[str, dict[str, float]]] | None = None):
        p = _p()
        self.year, self.n = dollar_year, n
        for role in (changes or {}):
            if role not in costs.ROLES:
                raise ValueError(f"Unknown ingredient role {role!r}; expected one of {costs.ROLES}")
            _check(changes[role])
        self.changes = changes or {}
        common, weight = rng.standard_normal(n), p["shared_error"]["value"]

        def quantile() -> np.ndarray:
            return costs.normal_cdf(np.sqrt(weight) * common + np.sqrt(1 - weight) * rng.standard_normal(n))

        self.u = {(step, kind): quantile() for step in names() for kind in KINDS}
        self.redo = costs.triangular_ppf(rng.uniform(size=n), (p["redo"]["low"], p["redo"]["value"], p["redo"]["high"]))
        self.size_u = {size: rng.uniform(size=n) for size in costs.EXPANDED_SIZES}
        self.repeat_u = rng.uniform(size=n)
        self._costs: dict[tuple[str, str], dict[str, np.ndarray]] = {}  # worked out once for each role and size

    def _amount(self, step: str, kind: str, role: str) -> np.ndarray:
        """Hours, or bought-in dollars, at a medium firm. Changed dollar values are in the result's dollar year."""
        bounds = _p()["work"][step][kind][role]
        if kind == "bought":
            bounds = [inflate(b, _p()["dollar_year"], self.year) for b in bounds]
        drawn = _spread(self.u[step, kind], tuple(bounds))
        own = self.changes.get(role, {}).get(step, {}).get(kind)
        if own is None:
            return drawn
        return drawn * own / bounds[1] if bounds[1] else np.full(self.n, float(own))

    def cost(self, role: str, size: str) -> dict[str, np.ndarray]:
        """Cost of each step for the first recipe in a family."""
        if (role, size) in self._costs:
            return self._costs[role, size]
        p, out = _p(), {}
        scale = p["scale"]["values"][size]
        for step, spec in p["work"].items():
            each = (self._amount(step, "hours", role) * hourly_cost(step, self.year)
                    + self._amount(step, "bought", role))
            factor = _spread(self.size_u[size], tuple(scale.get(step, scale["other"])))
            out[step] = each * factor * (1 + self.redo if spec["redone"] else 1)
        self._costs[role, size] = out
        return out

    def repeat_share(self, role: str, size: str) -> np.ndarray:
        """Cost of each further recipe in a product family, relative to the first."""
        cost = self.cost(role, size)
        again = sum(cost[step] * costs.triangular_ppf(self.repeat_u, (r / 2, r, 1.0))
                    for step, r in ((s, w["repeated"]) for s, w in _p()["work"].items()))
        return again / sum(cost.values())
