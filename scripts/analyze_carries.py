"""Analyze counting as simultaneous carries in every prime-number base."""

from __future__ import annotations

import argparse
import csv
import gzip
import heapq
import json
import time
from collections import Counter, defaultdict
from pathlib import Path

from primepower.analysis import RangeAnalysis


def push(heap: list, item: tuple, size: int = 30) -> None:
    if len(heap) < size:
        heapq.heappush(heap, item)
    elif item > heap[0]:
        heapq.heapreplace(heap, item)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=1_000_000)
    parser.add_argument("--output", type=Path, default=Path("results/carries"))
    args = parser.parse_args()
    if args.limit < 2:
        raise SystemExit("limit must be at least 2")
    args.output.mkdir(parents=True, exist_ok=True)

    started = time.perf_counter()
    analysis = RangeAnalysis(args.limit)
    carry_count = Counter()
    carry_load = Counter()
    maximum_length = Counter()
    recursive_height = Counter()
    individual_lengths = Counter()
    exponent_shapes = Counter()
    base_participation = Counter()
    base_length_totals = Counter()
    deepest: list[tuple] = []
    widest: list[tuple] = []

    dataset = args.output / "carry_spectra.csv.gz"
    with gzip.open(dataset, "wt", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(("source", "target", "carry_count", "carry_load", "maximum_carry_length",
                         "recursive_carry_height", "target_shape_id", "spectrum"))
        for target in range(2, args.limit + 1):
            factors = analysis.factor(target)
            count = len(factors.exponents)
            load = sum(factors.exponents)
            longest = max(factors.exponents)
            carry_count[count] += 1
            carry_load[load] += 1
            maximum_length[longest] += 1
            recursive_height[int(analysis.height[target])] += 1
            individual_lengths.update(factors.exponents)
            for base, length in zip(factors.primes, factors.exponents):
                base_participation[base] += 1
                base_length_totals[base] += length
                exponent_shapes[int(analysis.tree_shape_id[length])] += 1
            spectrum = " ".join(f"{p}:{e}" for p, e in zip(factors.primes, factors.exponents))
            writer.writerow((target - 1, target, count, load, longest, analysis.height[target],
                             analysis.tree_shape_id[target], spectrum))
            push(deepest, (longest, load, count, target), 40)
            push(widest, (count, load, longest, target), 40)

    def dist(counter):
        return {str(key): counter[key] for key in sorted(counter)}

    summary = {
        "range": [1, args.limit], "steps": args.limit - 1,
        "exact_interpretation": {
            "per_base": "carry length in base p for n->n+1 equals v_p(n+1)",
            "spectrum": "prime factorization exponent vector of n+1",
            "carry_count": "omega(n+1), number of distinct prime factors",
            "carry_load": "Omega(n+1), number of prime factors with multiplicity",
            "recursive_height": "recursive structure of the carry-length values",
        },
        "distributions": {
            "simultaneous_carry_count": dist(carry_count),
            "total_carry_load": dist(carry_load),
            "maximum_carry_length": dist(maximum_length),
            "recursive_carry_height": dist(recursive_height),
            "individual_carry_lengths": dist(individual_lengths),
            "recursive_exponent_shape_ids": dist(exponent_shapes),
        },
        "deepest_events": [
            {"target": target, "source": target - 1, "maximum_length": length,
             "carry_load": load, "carry_count": count}
            for length, load, count, target in sorted(deepest, reverse=True)
        ],
        "widest_events": [
            {"target": target, "source": target - 1, "carry_count": count,
             "carry_load": load, "maximum_length": length}
            for count, load, length, target in sorted(widest, reverse=True)
        ],
        "most_active_prime_bases": [
            {"base": base, "events": events, "total_carry_length": base_length_totals[base],
             "mean_length_when_active": base_length_totals[base] / events}
            for base, events in base_participation.most_common(40)
        ],
        "runtime_seconds": time.perf_counter() - started,
    }
    (args.output / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps({"runtime_seconds": summary["runtime_seconds"],
                      "dataset_bytes": dataset.stat().st_size,
                      "maximum_length": max(maximum_length),
                      "maximum_simultaneous": max(carry_count)}, indent=2))


if __name__ == "__main__":
    main()
