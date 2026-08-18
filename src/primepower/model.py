"""The mathematical model, deliberately independent of notation.

``Factorization.exponents[i]`` is the recursively encoded, positive exponent
of the i-th prime, or ``None`` when that exponent is zero.  The tuple ends at
the greatest non-zero prime column; display-only leading zeroes do not live in
the model.  One is an explicit terminal.  Exponent one is also represented by
that terminal, stopping the recursion.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from math import isqrt
from typing import TypeAlias


@dataclass(frozen=True, slots=True)
class One:
    pass


ONE = One()


@dataclass(frozen=True, slots=True)
class Factorization:
    exponents: tuple[Structure | None, ...]

    def __post_init__(self) -> None:
        if not self.exponents or self.exponents[-1] is None:
            raise ValueError("factorization must end at a non-zero column")


Structure: TypeAlias = One | Factorization


@lru_cache(maxsize=None)
def _primes_through(limit: int) -> tuple[int, ...]:
    primes: list[int] = []
    for candidate in range(2, limit + 1):
        if all(candidate % p for p in primes if p <= isqrt(candidate)):
            primes.append(candidate)
    return tuple(primes)


@lru_cache(maxsize=None)
def encode(n: int) -> Structure:
    """Encode a positive integer as an immutable recursive structure."""
    if isinstance(n, bool) or not isinstance(n, int) or n < 1:
        raise ValueError("base-prime notation is defined for positive integers")
    if n == 1:
        return ONE

    remainder = n
    values: list[int] = []
    candidate = 2
    while remainder > 1:
        exponent = 0
        while remainder % candidate == 0:
            remainder //= candidate
            exponent += 1
        values.append(exponent)
        candidate += 1
        while candidate > 2 and any(candidate % d == 0 for d in range(2, isqrt(candidate) + 1)):
            candidate += 1
    return Factorization(tuple(None if e == 0 else encode(e) for e in values))


@lru_cache(maxsize=None)
def decode(structure: Structure) -> int:
    """Decode a structure; malformed objects are rejected by their constructors."""
    if isinstance(structure, One):
        return 1
    primes = _primes_through(_nth_prime_upper_bound(len(structure.exponents)))
    return _product(
        primes[i] ** decode(exponent)
        for i, exponent in enumerate(structure.exponents)
        if exponent is not None
    )


def _product(values) -> int:
    result = 1
    for value in values:
        result *= value
    return result


def _nth_prime_upper_bound(n: int) -> int:
    # Small, uncomplicated bound; encoding the explored ranges needs few primes.
    if n < 6:
        return 13
    from math import log
    return int(n * (log(n) + log(log(n)))) + 3
