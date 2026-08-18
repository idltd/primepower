"""Successor transformations interpreted as simultaneous prime-base carries."""

from __future__ import annotations

from dataclasses import dataclass

from .analysis import RangeAnalysis


@dataclass(frozen=True, slots=True)
class PrimeBaseCarry:
    base: int
    length: int


@dataclass(frozen=True, slots=True)
class SuccessorCarrySpectrum:
    source: int
    target: int
    carries: tuple[PrimeBaseCarry, ...]

    @property
    def simultaneous_carry_count(self) -> int:
        return len(self.carries)

    @property
    def maximum_carry_length(self) -> int:
        return max((carry.length for carry in self.carries), default=0)


def carry_spectrum(source: int, analysis: RangeAnalysis) -> SuccessorCarrySpectrum:
    """Return carries for source -> source+1.

    In ordinary base p, adding one carries through exactly v_p(source+1)
    trailing digits.  Hence the target's prime exponents are the carry lengths.
    """
    target = source + 1
    factors = analysis.factor(target)
    return SuccessorCarrySpectrum(
        source, target,
        tuple(PrimeBaseCarry(p, e) for p, e in zip(factors.primes, factors.exponents)),
    )
