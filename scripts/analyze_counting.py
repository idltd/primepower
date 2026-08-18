"""Treat n -> n+1 as the counting dynamics of base-prime structures."""

from __future__ import annotations

import argparse
import csv
import gzip
import heapq
import json
import math
import time
from collections import Counter, defaultdict
from pathlib import Path

from primepower.analysis import RangeAnalysis


def push_largest(heap: list, item: tuple, count: int = 30) -> None:
    if len(heap) < count:
        heapq.heappush(heap, item)
    elif item > heap[0]:
        heapq.heapreplace(heap, item)


def shape_expression(catalog: tuple[tuple[int, ...], ...], shape_id: int) -> str:
    if shape_id == 0:
        return "1"
    return "[" + ",".join(shape_expression(catalog, child) for child in catalog[shape_id]) + "]"


def finish_run(target: list, start: int, end: int, value: int) -> None:
    push_largest(target, (end - start + 1, end, start, value), 30)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=1_000_000)
    parser.add_argument("--output", type=Path, default=Path("results/counting"))
    args = parser.parse_args()
    if args.limit < 2:
        raise SystemExit("limit must be at least 2")
    args.output.mkdir(parents=True, exist_ok=True)

    started = time.perf_counter()
    analysis = RangeAnalysis(args.limit)
    catalog = analysis.tree_shape_catalog
    shape_counts = Counter(int(analysis.tree_shape_id[n]) for n in range(1, args.limit + 1))
    first_example = {}
    for n in range(1, args.limit + 1):
        first_example.setdefault(int(analysis.tree_shape_id[n]), n)

    transitions = Counter()
    transition_example = {}
    successors_by_source = defaultdict(Counter)
    height_transitions = Counter()
    motifs3 = Counter()
    motifs4 = Counter()
    same_shape = 0
    prime_changes = Counter()
    perfect_power_changes = Counter()
    node_delta = Counter()
    support_delta = Counter()
    height_delta = Counter()
    extremes: list[tuple] = []
    shape_runs: list[tuple] = []
    height_runs: list[tuple] = []
    last_seen = {}
    return_gap_stats = defaultdict(lambda: [0, 0, 0, None])  # count, sum, max, min

    shape_run_start = height_run_start = 1
    shape_run_value = int(analysis.tree_shape_id[1])
    height_run_value = int(analysis.height[1])

    dataset = args.output / "successor_transitions.csv.gz"
    with gzip.open(dataset, "wt", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(("n", "next", "source_shape_id", "target_shape_id", "same_shape",
                         "height_delta", "node_delta", "support_delta"))
        sequence: list[int] = []
        for n in range(1, args.limit + 1):
            shape = int(analysis.tree_shape_id[n])
            sequence.append(shape)
            if shape in last_seen:
                gap = n - last_seen[shape]
                stats = return_gap_stats[shape]
                stats[0] += 1
                stats[1] += gap
                stats[2] = max(stats[2], gap)
                stats[3] = gap if stats[3] is None else min(stats[3], gap)
            last_seen[shape] = n

            if shape != shape_run_value:
                finish_run(shape_runs, shape_run_start, n - 1, shape_run_value)
                shape_run_start, shape_run_value = n, shape
            height = int(analysis.height[n])
            if height != height_run_value:
                finish_run(height_runs, height_run_start, n - 1, height_run_value)
                height_run_start, height_run_value = n, height

            if n == args.limit:
                continue
            target = int(analysis.tree_shape_id[n + 1])
            transition = (shape, target)
            transitions[transition] += 1
            transition_example.setdefault(transition, n)
            successors_by_source[shape][target] += 1
            same_shape += shape == target
            height_transitions[(height, int(analysis.height[n + 1]))] += 1
            dh = int(analysis.height[n + 1]) - height
            dn = int(analysis.nodes[n + 1]) - int(analysis.nodes[n])
            ds = int(analysis.prime_support[n + 1]) - int(analysis.prime_support[n])
            height_delta[dh] += 1
            node_delta[dn] += 1
            support_delta[ds] += 1
            prime_changes[(analysis.is_prime(n), analysis.is_prime(n + 1))] += 1
            perfect_power_changes[(analysis.is_perfect_power(n), analysis.is_perfect_power(n + 1))] += 1
            push_largest(extremes, (abs(dn), abs(dh), n, n + 1, dn, dh, ds), 40)
            writer.writerow((n, n + 1, shape, target, int(shape == target), dh, dn, ds))

        finish_run(shape_runs, shape_run_start, args.limit, shape_run_value)
        finish_run(height_runs, height_run_start, args.limit, height_run_value)

    for i in range(len(sequence) - 2):
        motifs3[tuple(sequence[i:i + 3])] += 1
    for i in range(len(sequence) - 3):
        motifs4[tuple(sequence[i:i + 4])] += 1

    conditional = []
    correct_if_modal = 0
    for source, targets in successors_by_source.items():
        total = sum(targets.values())
        entropy = -sum((count / total) * math.log2(count / total) for count in targets.values())
        modal_target, modal_count = targets.most_common(1)[0]
        correct_if_modal += modal_count
        conditional.append({
            "source_shape_id": source, "source_expression": shape_expression(catalog, source),
            "source_count": total, "out_degree": len(targets), "entropy_bits": entropy,
            "modal_target_shape_id": modal_target, "modal_probability": modal_count / total,
        })

    def transition_rows(counter: Counter, amount: int = 50):
        rows = []
        for (source, target), count in counter.most_common(amount):
            n = transition_example[(source, target)]
            rows.append({"source_shape_id": source, "target_shape_id": target, "count": count,
                         "example": [n, n + 1]})
        return rows

    def run_rows(heap: list):
        return [{"length": length, "start": start, "end": end, "value": value}
                for length, end, start, value in sorted(heap, reverse=True)]

    motif_row = lambda motif, count: {"shape_ids": list(motif), "count": count,
                                      "first_start": next(i + 1 for i in range(len(sequence) - len(motif) + 1)
                                                          if tuple(sequence[i:i + len(motif)]) == motif)}
    summary = {
        "range": [1, args.limit], "steps": args.limit - 1,
        "runtime_seconds": time.perf_counter() - started,
        "definitions": {
            "shape": "unordered recursive tree shape with all prime identities ignored",
            "run": "maximal consecutive interval having the same shape or height",
            "motif": "overlapping word in the sequence of shape IDs",
            "entropy": "Shannon entropy of next-shape distribution conditioned only on current shape",
        },
        "shape_catalog": [
            {"shape_id": i, "children": list(children), "expression": shape_expression(catalog, i),
             "count": shape_counts[i], "first_example": first_example[i]}
            for i, children in enumerate(catalog)
        ],
        "same_shape_steps": same_shape,
        "same_shape_fraction": same_shape / (args.limit - 1),
        "transition_type_count": len(transitions),
        "common_transitions": transition_rows(transitions),
        "height_transitions": {f"{a}->{b}": count for (a, b), count in sorted(height_transitions.items())},
        "height_delta": dict(sorted(height_delta.items())),
        "node_delta": dict(sorted(node_delta.items())),
        "support_delta": dict(sorted(support_delta.items())),
        "prime_status_transitions": {f"{a}->{b}": count for (a, b), count in prime_changes.items()},
        "perfect_power_status_transitions": {f"{a}->{b}": count for (a, b), count in perfect_power_changes.items()},
        "longest_same_shape_runs": run_rows(shape_runs),
        "longest_same_height_runs": run_rows(height_runs),
        "common_length_3_motifs": [motif_row(m, c) for m, c in motifs3.most_common(30)],
        "common_length_4_motifs": [motif_row(m, c) for m, c in motifs4.most_common(30)],
        "extreme_complexity_steps": [
            {"n": n, "next": nxt, "node_delta": dn, "height_delta": dh, "support_delta": ds}
            for _, _, n, nxt, dn, dh, ds in sorted(extremes, reverse=True)
        ],
        "next_shape_predictability": {
            "modal_prediction_accuracy": correct_if_modal / (args.limit - 1),
            "by_source": sorted(conditional, key=lambda row: (-row["source_count"], row["source_shape_id"])),
        },
        "shape_return_gaps": [
            {"shape_id": shape, "returns": stats[0], "mean_gap": stats[1] / stats[0],
             "min_gap": stats[3], "max_gap": stats[2]}
            for shape, stats in sorted(return_gap_stats.items()) if stats[0]
        ],
        "exact_observation": "gcd(n,n+1)=1, so consecutive outer prime supports are always disjoint",
    }
    summary["runtime_seconds"] = time.perf_counter() - started
    (args.output / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    graph_lines = ["digraph counting_shapes {", "  rankdir=LR;", "  node [shape=box];"]
    used_shapes = set()
    graph_edges = transitions.most_common(200)
    for (source, target), _ in graph_edges:
        used_shapes.update((source, target))
    for shape_id in sorted(used_shapes):
        label = f"{shape_id}: {shape_expression(catalog, shape_id)}\\ncount={shape_counts[shape_id]}"
        graph_lines.append(f'  s{shape_id} [label="{label}"];')
    for (source, target), count in graph_edges:
        width = 1 + math.log10(count)
        graph_lines.append(f'  s{source} -> s{target} [label="{count}", penwidth={width:.2f}];')
    graph_lines.append("}")
    (args.output / "transition_graph.dot").write_text("\n".join(graph_lines), encoding="utf-8")
    print(json.dumps({"runtime_seconds": summary["runtime_seconds"], "shapes": len(catalog),
                      "transition_types": len(transitions), "same_shape_fraction": summary["same_shape_fraction"],
                      "dataset_bytes": dataset.stat().st_size}, indent=2))


if __name__ == "__main__":
    main()
