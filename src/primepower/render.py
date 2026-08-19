"""Replaceable textual and Graphviz renderers for the core structure."""

from __future__ import annotations

from .model import Factorization, One, Structure, decode


def render_flat(structure: Structure) -> str:
    """Render exponent values in ascending-prime order after the initial 0.

    Single-digit columns retain the compact original notation. Multi-digit
    exponents are bracketed so ``[10]`` is one column token, not two columns.
    """
    if isinstance(structure, One):
        return "1"
    return "0" + "".join(
        "0" if exponent is None else _flat_token(decode(exponent))
        for exponent in structure.exponents
    )


def _flat_token(exponent: int) -> str:
    return str(exponent) if exponent < 10 else f"[{exponent}]"


def render(structure: Structure) -> str:
    """Render occupied columns as 1, followed by a recursive exponent if needed.

    Thus 2 is ``01``, 4 is ``01(01)``, and 16 is ``01(01(01))``.
    """
    if isinstance(structure, One):
        return "1"
    entries: list[str] = []
    for exponent in structure.exponents:
        if exponent is None:
            entries.append("0")
        else:
            entry = "1"
            if not isinstance(exponent, One):
                entry += f"({render(exponent)})"
            entries.append(entry)
    return "0" + "".join(entries)


def to_dot(structure: Structure) -> str:
    """Return a Graphviz DOT tree. Prime-column edges retain prime identities."""
    lines = ["digraph base_prime {", "  rankdir=TB;", "  node [shape=box];"]
    counter = 0

    def visit(node: Structure) -> int:
        nonlocal counter
        own = counter
        counter += 1
        if isinstance(node, One):
            lines.append(f'  n{own} [label="1", shape=ellipse];')
            return own
        lines.append(f'  n{own} [label="factorization"];')
        primes = _first_primes(len(node.exponents))
        for i, exponent in enumerate(node.exponents):
            if exponent is not None:
                child = visit(exponent)
                lines.append(f'  n{own} -> n{child} [label="p{i + 1}={primes[i]}"];')
        return own

    visit(structure)
    lines.append("}")
    return "\n".join(lines)


def _first_primes(count: int) -> list[int]:
    result: list[int] = []
    candidate = 2
    while len(result) < count:
        if all(candidate % p for p in result if p * p <= candidate):
            result.append(candidate)
        candidate += 1
    return result
