"""Unevaluated arithmetic expressions and explicit normalization histories.

These types intentionally do not overload Python arithmetic.  Constructing an
``Add`` or ``Divide`` node never evaluates it, so provenance remains available
beside any later normalized value.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Literal, TypeAlias

from .model import Structure, encode


@dataclass(frozen=True, slots=True)
class IntegerLiteral:
    value: int


@dataclass(frozen=True, slots=True)
class Add:
    left: Expression
    right: Expression


@dataclass(frozen=True, slots=True)
class Multiply:
    left: Expression
    right: Expression


@dataclass(frozen=True, slots=True)
class Divide:
    numerator: Expression
    denominator: Expression


@dataclass(frozen=True, slots=True)
class Power:
    base: Expression
    exponent: Expression


Expression: TypeAlias = IntegerLiteral | Add | Multiply | Divide | Power
ExactValue: TypeAlias = int | Fraction


@dataclass(frozen=True, slots=True)
class Evaluation:
    status: Literal["exact", "undefined", "unresolved"]
    value: ExactValue | None
    expression: Expression
    reason: str | None = None


@dataclass(frozen=True, slots=True)
class RewriteStep:
    rule: str
    before: object
    after: object
    condition: str | None = None


@dataclass(frozen=True, slots=True)
class NumberDossier:
    """A value together with construction, normalized form, and provenance."""

    construction: Expression
    evaluation: Evaluation
    base_prime: Structure | None
    history: tuple[RewriteStep, ...]


def evaluate_exact(expression: Expression) -> Evaluation:
    """Evaluate only exact integer/rational operations, preserving the input."""
    if isinstance(expression, IntegerLiteral):
        return Evaluation("exact", expression.value, expression)
    if isinstance(expression, (Add, Multiply)):
        left = evaluate_exact(expression.left)
        right = evaluate_exact(expression.right)
        if left.status == "undefined" or right.status == "undefined":
            return Evaluation("undefined", None, expression, "an operand is undefined")
        if left.status != "exact" or right.status != "exact":
            return Evaluation("unresolved", None, expression, "an operand is not exact")
        if isinstance(expression, Add):
            return Evaluation("exact", left.value + right.value, expression)
        return Evaluation("exact", left.value * right.value, expression)
    if isinstance(expression, Divide):
        numerator = evaluate_exact(expression.numerator)
        denominator = evaluate_exact(expression.denominator)
        if denominator.status == "exact" and denominator.value == 0:
            return Evaluation("undefined", None, expression, "division by zero retained as an expression")
        if numerator.status != "exact" or denominator.status != "exact":
            return Evaluation("unresolved", None, expression, "an operand is not exact")
        return Evaluation("exact", Fraction(numerator.value, denominator.value), expression)
    if isinstance(expression, Power):
        base = evaluate_exact(expression.base)
        exponent = evaluate_exact(expression.exponent)
        if base.status != "exact" or exponent.status != "exact" or not isinstance(exponent.value, int):
            return Evaluation("unresolved", None, expression, "power is outside exact integer-exponent rules")
        if base.value == 0 and exponent.value < 0:
            return Evaluation("undefined", None, expression, "negative power of zero")
        if exponent.value < 0:
            return Evaluation("exact", Fraction(1, 1) / (base.value ** (-exponent.value)), expression)
        return Evaluation("exact", base.value ** exponent.value, expression)
    raise TypeError(f"unsupported expression: {type(expression)!r}")


def make_dossier(expression: Expression) -> NumberDossier:
    evaluation = evaluate_exact(expression)
    normalized = None
    history: list[RewriteStep] = []
    if evaluation.status == "exact":
        history.append(RewriteStep("evaluate-exact", expression, evaluation.value))
        value = evaluation.value
        if isinstance(value, Fraction) and value.denominator == 1:
            value = value.numerator
        if isinstance(value, int) and value >= 1:
            normalized = encode(value)
            history.append(RewriteStep("factor-and-recursively-encode", value, normalized))
    return NumberDossier(expression, evaluation, normalized, tuple(history))


def successor_dossier(n: int) -> NumberDossier:
    if isinstance(n, bool) or not isinstance(n, int) or n < 1:
        raise ValueError("successor dossiers require a positive integer")
    return make_dossier(Add(IntegerLiteral(n), IntegerLiteral(1)))
