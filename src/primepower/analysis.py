"""Scalable measurements for large ranges of base-prime structures.

This module uses a smallest-prime-factor sieve rather than materialising one
million Python trees.  Its scalar measurements have the same recursive meaning
as :mod:`primepower.model`.
"""

from __future__ import annotations

from array import array
from dataclasses import dataclass
from math import gcd


@dataclass(frozen=True, slots=True)
class Factors:
    primes: tuple[int, ...]
    exponents: tuple[int, ...]


class RangeAnalysis:
    """Factorisations and structural scalar metrics for ``1..limit``."""

    METRIC_NAMES = (
        "prime_columns", "prime_support", "height", "nodes", "leaves",
        "distinct_subtrees", "repeated_subtrees", "dag_nodes",
        "recursive_text_length", "flat_text_length", "exponent_complexity",
    )

    def __init__(self, limit: int):
        if limit < 1:
            raise ValueError("limit must be positive")
        self.limit = limit
        self.spf, self.primes, self.prime_index = _smallest_prime_factors(limit)
        size = limit + 1
        self.prime_columns = array("I", [0]) * size
        self.prime_support = array("B", [0]) * size
        self.height = array("B", [0]) * size
        self.nodes = array("I", [0]) * size
        self.leaves = array("I", [0]) * size
        self.distinct_subtrees = array("B", [0]) * size
        self.repeated_subtrees = array("I", [0]) * size
        self.dag_nodes = array("B", [0]) * size
        self.recursive_text_length = array("I", [0]) * size
        self.flat_text_length = array("I", [0]) * size
        self.exponent_complexity = array("I", [0]) * size
        self.tree_shape_id = array("I", [0]) * size
        self.dag_shape_id = array("I", [0]) * size
        self._build_metrics()

    def factor(self, n: int) -> Factors:
        if not 1 <= n <= self.limit:
            raise ValueError(f"n must be in 1..{self.limit}")
        if n == 1:
            return Factors((), ())
        primes: list[int] = []
        exponents: list[int] = []
        while n > 1:
            prime = self.spf[n]
            exponent = 0
            while n > 1 and self.spf[n] == prime:
                n //= prime
                exponent += 1
            primes.append(prime)
            exponents.append(exponent)
        return Factors(tuple(primes), tuple(exponents))

    def metric_tuple(self, n: int) -> tuple[int, ...]:
        return tuple(int(getattr(self, name)[n]) for name in self.METRIC_NAMES)

    def is_prime(self, n: int) -> bool:
        return n >= 2 and self.spf[n] == n

    def is_perfect_power(self, n: int) -> bool:
        exponents = self.factor(n).exponents
        if not exponents:
            return False
        common = exponents[0]
        for exponent in exponents[1:]:
            common = gcd(common, exponent)
        return common > 1

    def exponent_signature(self, n: int) -> tuple[int, ...]:
        """Exponent structures with their prime-column assignments ignored."""
        return tuple(sorted(self.factor(n).exponents))

    def tree_shape(self, n: int) -> tuple:
        """Unordered rooted-tree shape, ignoring every prime identity."""
        if n == 1:
            return ()
        return tuple(sorted((self.tree_shape(e) for e in self.factor(n).exponents), key=repr))

    def dag_shape(self, n: int) -> tuple:
        """Tree shape plus multiplicities, preserving repeated-subtree sharing."""
        if n == 1:
            return ()
        children = [self.tree_shape(e) for e in self.factor(n).exponents]
        unique = sorted(set(children), key=repr)
        return tuple((child, children.count(child)) for child in unique)

    def branching_signature(self, n: int) -> tuple[int, int, int, int]:
        """A deliberately coarse depth/branching signature."""
        return (self.height[n], self.prime_support[n], self.leaves[n], self.nodes[n])

    def _build_metrics(self) -> None:
        self.nodes[1] = 1
        self.leaves[1] = 1
        self.distinct_subtrees[1] = 1
        self.dag_nodes[1] = 1
        self.recursive_text_length[1] = 1
        self.flat_text_length[1] = 1

        # Exponents below this limit cover every n in the requested range.
        max_exponent = self.limit.bit_length() - 1
        closure_masks = [0] * (max_exponent + 1)
        closure_masks[1] = 1 << 1
        tree_ids: dict[tuple, int] = {(): 0}
        dag_ids: dict[tuple, int] = {(): 0}

        for n in range(2, self.limit + 1):
            factors = self.factor(n)
            exponents = factors.exponents
            columns = self.prime_index[factors.primes[-1]] + 1
            support = len(exponents)
            self.prime_columns[n] = columns
            self.prime_support[n] = support
            self.height[n] = 1 + max(self.height[e] for e in exponents)
            self.nodes[n] = 1 + sum(self.nodes[e] for e in exponents)
            self.leaves[n] = sum(self.leaves[e] for e in exponents)
            self.exponent_complexity[n] = self.nodes[n] - 1
            self.recursive_text_length[n] = (
                1 + columns + sum(2 + self.recursive_text_length[e] for e in exponents if e > 1)
            )
            self.flat_text_length[n] = 1 + columns + sum(
                len(str(e)) + 1 for e in exponents if e >= 10
            )

            mask = 0
            for exponent in exponents:
                if exponent <= max_exponent:
                    mask |= closure_masks[exponent]
            distinct = mask.bit_count() + 1  # root n is larger than its exponents
            self.distinct_subtrees[n] = distinct
            self.dag_nodes[n] = distinct
            self.repeated_subtrees[n] = self.nodes[n] - distinct
            if n <= max_exponent:
                closure_masks[n] = mask | (1 << n)

            child_shapes = tuple(sorted(self.tree_shape_id[e] for e in exponents))
            if child_shapes not in tree_ids:
                tree_ids[child_shapes] = len(tree_ids)
            self.tree_shape_id[n] = tree_ids[child_shapes]
            multiplicities: dict[int, int] = {}
            for child in child_shapes:
                multiplicities[child] = multiplicities.get(child, 0) + 1
            dag_key = tuple(sorted(multiplicities.items()))
            if dag_key not in dag_ids:
                dag_ids[dag_key] = len(dag_ids)
            self.dag_shape_id[n] = dag_ids[dag_key]

        self.tree_shape_catalog = tuple(key for key, _ in sorted(tree_ids.items(), key=lambda item: item[1]))
        self.dag_shape_catalog = tuple(key for key, _ in sorted(dag_ids.items(), key=lambda item: item[1]))


def _smallest_prime_factors(limit: int) -> tuple[array, list[int], dict[int, int]]:
    spf = array("I", [0]) * (limit + 1)
    primes: list[int] = []
    for value in range(2, limit + 1):
        if spf[value] == 0:
            spf[value] = value
            primes.append(value)
        for prime in primes:
            product = prime * value
            if product > limit or prime > spf[value]:
                break
            spf[product] = prime
    return spf, primes, {prime: index for index, prime in enumerate(primes)}
