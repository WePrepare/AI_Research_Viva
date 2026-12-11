"""Verify-then-score: check the arithmetic before any rubric (spec §7.4, FR-9.6).

    derive    extract the final expression; sympy.simplify(claim - target) == 0
    estimate  parse number and unit, convert units, compare within the tolerance band

A model is good at sounding right and bad at arithmetic, so the number is checked
by code and the model only judges what code cannot.

Student input reaches sympy's parser, which evaluates what it is given. So the
expression is vetted FIRST: a short whitelist of characters, no attribute access,
and only names the target allows. Anything else is "could not read it", never run.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

import sympy
from sympy.parsing.sympy_parser import (
    convert_xor,
    implicit_multiplication_application,
    parse_expr,
    standard_transformations,
)

# ── Estimates ────────────────────────────────────────────────────────────────

#: unit -> (family, factor to the family's base unit). Binary and decimal both kept.
_UNITS: dict[str, tuple[str, float]] = {
    "b": ("bytes", 1),
    "byte": ("bytes", 1),
    "bytes": ("bytes", 1),
    "kb": ("bytes", 1e3),
    "mb": ("bytes", 1e6),
    "gb": ("bytes", 1e9),
    "tb": ("bytes", 1e12),
    "pb": ("bytes", 1e15),
    "kib": ("bytes", 2**10),
    "mib": ("bytes", 2**20),
    "gib": ("bytes", 2**30),
    "tib": ("bytes", 2**40),
    "flop": ("flops", 1),
    "flops": ("flops", 1),
    "kflops": ("flops", 1e3),
    "mflops": ("flops", 1e6),
    "gflops": ("flops", 1e9),
    "tflops": ("flops", 1e12),
    "pflops": ("flops", 1e15),
    "eflops": ("flops", 1e18),
    "token": ("tokens", 1),
    "tokens": ("tokens", 1),
    "ktokens": ("tokens", 1e3),
    "mtokens": ("tokens", 1e6),
    "btokens": ("tokens", 1e9),
    "ttokens": ("tokens", 1e12),
    "param": ("params", 1),
    "params": ("params", 1),
    "parameters": ("params", 1),
    "ms": ("seconds", 1e-3),
    "s": ("seconds", 1),
    "sec": ("seconds", 1),
    "seconds": ("seconds", 1),
    "min": ("seconds", 60),
    "h": ("seconds", 3600),
    "hours": ("seconds", 3600),
    "%": ("percent", 1),
    "percent": ("percent", 1),
    "": ("none", 1),
}
#: A scale word before the unit: "2 trillion tokens", "7B params", "1.5 k tokens".
_SCALE = {"k": 1e3, "thousand": 1e3, "m": 1e6, "million": 1e6, "b": 1e9, "billion": 1e9, "t": 1e12, "trillion": 1e12}
_QUANTITY = re.compile(
    r"^\s*(?:~|≈|about|roughly|approximately)?\s*"
    r"(?P<num>\d[\d,]*(?:\.\d+)?(?:\s?[eE][+-]?\d+)?|\d+(?:\.\d+)?\s?[x×]\s?10\^?\s?-?\d+)"
    r"\s*(?P<scale>thousand|million|billion|trillion|[kKmMbBtT](?![A-Za-z]))?"
    r"\s*(?P<unit>[A-Za-z%]*)\s*\.?\s*$"
)


@dataclass
class Parsed:
    value: float  # in the family's base unit
    family: str


def parse_quantity(text: str, default_family: str | None = None) -> Parsed | None:
    """ "128 KiB", "2^20 bytes" is not supported; "2e9 FLOPs", "7B params", "1.2 GB" are."""
    match = _QUANTITY.match(text.replace(" ", " "))
    if not match:
        return None
    raw = match["num"].replace(",", "")
    raw = re.sub(r"\s?[x×]\s?10\^?\s?", "e", raw)
    try:
        value = float(raw.replace(" ", ""))
    except ValueError:
        return None
    scale = (match["scale"] or "").lower()
    unit = (match["unit"] or "").lower()
    # "7B params": B is a scale. "7 B" alone is bytes: only treat a lone B as a scale
    # when a unit follows it.
    if scale and scale not in _SCALE:
        return None
    if scale == "b" and not unit:
        unit, scale = "b", ""
    if scale == "m" and not unit and default_family == "seconds":
        unit, scale = "min", ""
    value *= _SCALE.get(scale, 1.0)
    # "Gb", "TFLOPs" and friends are written without the scale split; look the unit up whole.
    family, factor = _UNITS.get(unit, (None, None))  # type: ignore[assignment]
    if family is None:
        return None
    if family == "none" and default_family:
        family = default_family
    return Parsed(value * factor, family)


@dataclass
class Verdict:
    ok: bool | None  # None: could not read the answer, which is not the same as wrong
    reason: str
    expected: str | None = None
    got: str | None = None
    formula: str | None = None


def _within(tolerance: str, got: float, target: float) -> bool:
    if target == 0:
        return got == 0
    if tolerance == "exact":
        return abs(got - target) <= 1e-6 * abs(target)
    if tolerance == "10pct":
        return abs(got - target) <= 0.10 * abs(target)
    if tolerance == "2x":
        return target / 2 <= got <= target * 2
    if tolerance == "order":  # within a factor of 3
        return target / 3 <= got <= target * 3
    raise ValueError(f"unknown tolerance {tolerance!r}")


def verify_estimate(answer: str, *, value: float, unit: str, tolerance: str, formula: str) -> Verdict:
    """Parse the student's number and unit, convert, compare within the band."""
    target = parse_quantity(f"{value:g} {unit}")
    if target is None:
        raise ValueError(f"the item's own unit is unreadable: {unit!r}")
    got = parse_quantity(answer, default_family=target.family)
    if got is None:
        return Verdict(None, "Could not read a number and unit in that answer.", formula=formula)
    if got.family != target.family:
        return Verdict(
            False,
            f"That is a {got.family} figure; the question asks for {target.family}.",
            expected=f"{value:g} {unit}",
            formula=formula,
        )
    ok = _within(tolerance, got.value, target.value)
    return Verdict(ok, "Within the accepted range." if ok else "Outside the accepted range.", expected=f"{value:g} {unit}", got=answer.strip(), formula=formula)


# ── Derivations ──────────────────────────────────────────────────────────────

_SAFE_CHARS = re.compile(r"^[0-9A-Za-z_+\-*/^().,\s=]*$")
_FUNCS = {"sin", "cos", "tan", "exp", "log", "ln", "sqrt", "abs", "tanh", "sigmoid"}
_CONSTS = {"pi", "e"}
_TRANSFORMS = standard_transformations + (convert_xor, implicit_multiplication_application)
MAX_LEN = 200


def _vet(expr: str, allowed: set[str]) -> str | None:
    """Why this expression is refused, or None when it is safe to parse."""
    if len(expr) > MAX_LEN:
        return "That expression is too long."
    if not _SAFE_CHARS.match(expr):
        return "That expression has characters I will not evaluate."
    if re.search(r"(?<!\d)\.|\.(?!\d)", expr) or "__" in expr:
        return "That expression has something I will not evaluate."
    for name in re.findall(r"[A-Za-z_][A-Za-z_0-9]*", expr):
        if name not in allowed and name not in _FUNCS and name not in _CONSTS:
            return f"I do not know the symbol '{name}' here."
    return None


def _to_sympy(expr: str, symbols: dict[str, sympy.Symbol]):
    expr = expr.replace("ln(", "log(")
    local = {**symbols, "sigmoid": lambda x: 1 / (1 + sympy.exp(-x)), "pi": sympy.pi, "e": sympy.E, "abs": sympy.Abs}
    return parse_expr(expr, local_dict=local, transformations=_TRANSFORMS, evaluate=True)


def verify_derivation(claim: str, *, target: str, symbols: list[str]) -> Verdict:
    """Is the student's final expression equal to the target? `y = 2x + 1` uses its right side."""
    allowed = set(symbols)
    final = claim.split("=")[-1].strip() if "=" in claim else claim.strip()
    for text in (final, target):
        problem = _vet(text, allowed)
        if problem:
            return Verdict(None, problem)
    syms = {name: sympy.Symbol(name) for name in symbols}
    try:
        difference = sympy.simplify(_to_sympy(final, syms) - _to_sympy(target, syms))
    except Exception:  # noqa: BLE001 - any parse failure is "could not read", not "wrong"
        return Verdict(None, "Could not read that expression.")
    ok = difference == 0
    return Verdict(ok, "Equal to the target." if ok else "Not equal to the target.", expected=target, got=final)
