"""Generate the reproducible large-range experiment requested in kickoff.md."""

from __future__ import annotations

import argparse
import csv
import gzip
import heapq
import json
import platform
import time
from collections import Counter
from functools import lru_cache
from pathlib import Path

from primepower.analysis import RangeAnalysis


DEFAULT_ANCHORS = (
    1, 2, 3, 4, 5, 6, 10, 12, 60, 100, 420, 1_000, 2_520,
    99_991, 500_000, 1_000_000,
)


def class_summary(analysis: RangeAnalysis, key_function, limit: int = 20):
    groups: dict[object, dict] = {}
    for n in range(1, analysis.limit // 2 + 1):  # requested range when analysis covers sums to 2N
        key = key_function(n)
        bucket = groups.setdefault(key, {"count": 0, "min": n, "max": n, "examples": []})
        bucket["count"] += 1
        bucket["max"] = n
        if len(bucket["examples"]) < 4:
            bucket["examples"].append(n)
    ranked = sorted(groups.items(), key=lambda item: (-item[1]["count"], repr(item[0])))[:limit]
    return [
        {"key": repr(key), **values}
        for key, values in ranked
    ]


def distribution(values, start: int, stop: int):
    counts = Counter(int(values[n]) for n in range(start, stop + 1))
    return {str(key): counts[key] for key in sorted(counts)}


def global_subtree_frequency(analysis: RangeAnalysis, bound: int):
    """Count exact subtree values, including one unique outer root per integer."""
    outer_exponents = Counter()
    for n in range(2, bound + 1):
        outer_exponents.update(analysis.factor(n).exponents)

    @lru_cache(maxsize=None)
    def descendants(n: int):
        counts = Counter({n: 1})
        if n > 1:
            for exponent in analysis.factor(n).exponents:
                counts.update(descendants(exponent))
        return counts

    totals = Counter()
    for exponent, occurrences in outer_exponents.items():
        for subtree, count in descendants(exponent).items():
            totals[subtree] += occurrences * count
    # Every value is also the outer root of its own representation once.
    for subtree in totals:
        totals[subtree] += 1
    return [{"subtree_value": value, "occurrences": count}
            for value, count in totals.most_common(30)]


def addition_sweep(analysis: RangeAnalysis, bound: int, anchor: int):
    height_delta = Counter()
    node_delta = Counter()
    primes = powers = 0
    shape_transitions = Counter()
    transition_examples = {}
    largest: list[tuple] = []
    smallest: list[tuple] = []
    for other in range(1, bound + 1):
        result = anchor + other
        dh = int(analysis.height[result]) - int(analysis.height[other])
        dn = int(analysis.nodes[result]) - int(analysis.nodes[other])
        height_delta[dh] += 1
        node_delta[dn] += 1
        primes += analysis.is_prime(result)
        powers += analysis.is_perfect_power(result)
        transition = (int(analysis.tree_shape_id[other]), int(analysis.tree_shape_id[result]))
        shape_transitions[transition] += 1
        transition_examples.setdefault(transition, (other, result))
        candidate = (abs(dn), other, result, dn, dh)
        if len(largest) < 10:
            heapq.heappush(largest, candidate)
        elif candidate > largest[0]:
            heapq.heapreplace(largest, candidate)
        reverse_candidate = tuple(-value for value in candidate)
        if len(smallest) < 10:
            heapq.heappush(smallest, reverse_candidate)
        elif reverse_candidate > smallest[0]:
            heapq.heapreplace(smallest, reverse_candidate)
    largest = sorted(largest, reverse=True)
    smallest = sorted((tuple(-value for value in candidate) for candidate in smallest))
    row = lambda value: {"other": value[1], "sum": value[2], "node_delta": value[3], "height_delta": value[4]}
    common_transitions = []
    for (source, target), count in shape_transitions.most_common(15):
        other, result = transition_examples[(source, target)]
        common_transitions.append({"source_shape_id": source, "target_shape_id": target,
                                   "count": count, "example": [other, result]})
    return {
        "anchor": anchor, "pairs": bound, "prime_results": primes,
        "perfect_power_results": powers,
        "height_delta": dict(sorted(height_delta.items())),
        "node_delta": dict(sorted(node_delta.items())),
        "common_tree_shape_transitions": common_transitions,
        "largest_absolute_node_changes": [row(value) for value in largest],
        "smallest_absolute_node_changes": [row(value) for value in smallest],
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=1_000_000)
    parser.add_argument("--output", type=Path, default=Path("results/million"))
    parser.add_argument("--anchors", type=int, nargs="*", default=list(DEFAULT_ANCHORS))
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    anchors = [a for a in args.anchors if 1 <= a <= args.limit]

    started = time.perf_counter()
    analysis = RangeAnalysis(args.limit * 2)
    build_seconds = time.perf_counter() - started

    dataset = args.output / "metrics.csv.gz"
    with gzip.open(dataset, "wt", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(("n",) + analysis.METRIC_NAMES + ("is_prime", "is_perfect_power"))
        for n in range(1, args.limit + 1):
            writer.writerow((n,) + analysis.metric_tuple(n) + (int(analysis.is_prime(n)), int(analysis.is_perfect_power(n))))

    summary = {
        "range": [1, args.limit],
        "definitions": {
            "height": "factorization layers: 1 has height 0, primes 1, 4 has 2, 16 has 3",
            "prime_columns": "index of largest occupied prime column",
            "prime_support": "number of nonzero outer prime columns",
            "nodes": "factorization and terminal-One nodes in the uncompressed tree",
            "dag_nodes": "distinct exact subtree types after sharing repetitions",
            "exponent_complexity": "all nodes below the outer root (invented exploratory measure)",
            "branching_signature": "(height, outer support, leaves, nodes), deliberately coarse",
        },
        "runtime": {"python": platform.python_version(), "build_seconds": build_seconds,
                    "memory_note": "allocation tracing disabled because it dominated runtime; core metrics use compact typed arrays"},
        "distributions": {
            name: distribution(getattr(analysis, name), 1, args.limit)
            for name in analysis.METRIC_NAMES
            if name not in {"prime_columns", "recursive_text_length", "flat_text_length"}
        },
        "global_exact_subtree_frequency_top_30": global_subtree_frequency(analysis, args.limit),
        "maxima": {},
        "equivalence_classes": {
            "tree_shape_ignoring_prime_identities": class_summary(analysis, analysis.tree_shape),
            "same_exponent_structures_ignoring_columns": class_summary(analysis, analysis.exponent_signature),
            "same_shape_with_dag_multiplicity": class_summary(analysis, analysis.dag_shape),
            "same_depth_branching_signature": class_summary(analysis, analysis.branching_signature),
        },
        "addition": {
            "scope": "For every anchor, pair it with every integer 1..N; also anchor=1 is the complete successor map.",
            "omitted": "All N^2 ordered pairs would be 10^12 pairs at N=10^6 and are not materialized.",
            "sweeps": [],
        },
    }
    for name in analysis.METRIC_NAMES:
        values = getattr(analysis, name)
        maximum = max(values[1: args.limit + 1])
        examples = [n for n in range(1, args.limit + 1) if values[n] == maximum][:20]
        summary["maxima"][name] = {"value": int(maximum), "examples": examples}

    for anchor in anchors:
        summary["addition"]["sweeps"].append(addition_sweep(analysis, args.limit, anchor))

    summary["runtime"]["total_seconds"] = time.perf_counter() - started
    summary["runtime"]["dataset_bytes"] = dataset.stat().st_size
    (args.output / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary["runtime"], indent=2))


if __name__ == "__main__":
    main()
