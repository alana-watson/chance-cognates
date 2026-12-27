"""
run_experiment.py
=================
Runs the whole experiment over many random seeds and compares the averages with the values
expected from probability theory. Prints both README tables and writes results/summary.csv.

Expected values, for lists of n words and a window of s positions:
    q(x)    chance that a random L2 consonant is similar to the L1 consonant x
    phi     chance that a random L1 and a random L2 consonant are similar
    alpha   chance that a random L1 and random L2 word match: phi ** 3
    pairs   n * s * alpha
    words   quick formula: n * (1 - (1 - alpha) ** s), which treats all words as equally matchable
    words   exact: the same idea applied to each possible L1 word, weighted by how likely it is

Usage
-----
    python3 run_experiment.py
    python3 run_experiment.py --seeds 10        (a quick trial)
"""

import argparse
import csv
import random
from itertools import product
from pathlib import Path
from statistics import mean, stdev

from find_cognates import count_cognates, count_matched_words, load_similarity_map
from generate_wordlists import generate_wordlist, load_frequencies

ROOT = Path(__file__).resolve().parent
WINDOWS = [5, 11, 17, 23, 29]


def similar_chances(l2_segments, l2_weights, similarity_map):
    """Return q: for each L1 consonant, the chance that a random L2 consonant is similar."""
    total = sum(l2_weights)
    weight_of = dict(zip(l2_segments, l2_weights))
    return {
        l1: sum(weight_of[l2] for l2 in similar) / total
        for l1, similar in similarity_map.items()
    }


def expected_values(l1_segments, l1_weights, q, n, s):
    """Return the expected (pairs, words by the quick formula, words exactly)."""
    total = sum(l1_weights)
    f = {segment: weight / total for segment, weight in zip(l1_segments, l1_weights)}
    alpha = sum(f[x] * q[x] for x in f) ** 3

    pairs = n * s * alpha
    words_quick = n * (1 - (1 - alpha) ** s)
    words_exact = n * sum(
        f[a] * f[b] * f[c] * (1 - (1 - q[a] * q[b] * q[c]) ** s)
        for a, b, c in product(f, repeat=3)
    )
    return pairs, words_quick, words_exact


def simulate(l1, l2, similarity_map, n, seeds):
    """
    Count pairs and matched words for every seed and window.

    l1 and l2 are (segments, weights). As in generate_wordlists.py, each seed makes one
    generator, which draws the L1 list and then the L2 list.
    Returns two dicts, pairs and words, each mapping s to a list with one count per seed.
    """
    pairs = {s: [] for s in WINDOWS}
    words = {s: [] for s in WINDOWS}
    for seed in range(seeds):
        rng = random.Random(seed)
        l1_words = [word.split("-") for word in generate_wordlist(*l1, n, rng)]
        l2_words = [word.split("-") for word in generate_wordlist(*l2, n, rng)]
        for s in WINDOWS:
            pairs[s].append(count_cognates(l1_words, l2_words, similarity_map, s))
            words[s].append(count_matched_words(l1_words, l2_words, similarity_map, s))
        if (seed + 1) % 20 == 0:
            print(f"  {seed + 1} of {seeds} seeds done", flush=True)
    return pairs, words


def print_tables(rows, n):
    """Print the two README tables in Markdown."""
    print(f"\n| Semantic window *s* | Words with a chance match, per {n:,} | Share |")
    print("| ---: | ---: | ---: |")
    for row in rows:
        print(f"| {row['s']} | {row['words_mean']:.0f} | {row['words_mean'] / n:.1%} |")

    print("\n| *s* | Pairs, expected | Pairs, simulated "
          "| Words, quick formula | Words, exact | Words, simulated |")
    print("| ---: | ---: | ---: | ---: | ---: | ---: |")
    for row in rows:
        print(f"| {row['s']} | {row['pairs_expected']:.1f} "
              f"| {row['pairs_mean']:.1f} ± {row['pairs_sd']:.1f} "
              f"| {row['words_quick']:.1f} | {row['words_exact']:.1f} "
              f"| {row['words_mean']:.1f} ± {row['words_sd']:.1f} |")


def parse_args():
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Run the chance-cognates experiment over many random seeds."
    )
    parser.add_argument(
        "--seeds", type=int, default=200, metavar="N",
        help="Number of seeds to run, counting from 0 (default: 200, minimum: 2)."
    )
    parser.add_argument(
        "--n", type=int, default=10000, metavar="N",
        help="Number of words per language (default: 10000)."
    )
    parser.add_argument(
        "--output", type=Path, default=ROOT / "results" / "summary.csv", metavar="FILE",
        help="Where to write the summary (default: results/summary.csv)."
    )
    args = parser.parse_args()
    if args.seeds < 2:
        parser.error("--seeds must be at least 2, to measure the spread between runs")
    return args


def main():
    """Compute expected values, run the simulation, print and save the comparison."""
    args = parse_args()
    l1 = load_frequencies(ROOT / "data" / "finnish_frequencies.json")
    l2 = load_frequencies(ROOT / "data" / "spanish_frequencies.json")
    similarity_map = load_similarity_map(ROOT / "data" / "similarity_map.json")

    q = similar_chances(*l2, similarity_map)
    phi = sum(weight * q[x] for x, weight in zip(*l1)) / sum(l1[1])
    print(f"phi   = {phi:.6f}")
    print(f"alpha = {phi ** 3:.8f}")

    pairs, words = simulate(l1, l2, similarity_map, args.n, args.seeds)

    rows = []
    for s in WINDOWS:
        pairs_expected, words_quick, words_exact = expected_values(*l1, q, args.n, s)
        rows.append({
            "s": s,
            "pairs_expected": round(pairs_expected, 4),
            "pairs_mean": round(mean(pairs[s]), 4),
            "pairs_sd": round(stdev(pairs[s]), 4),
            "words_quick": round(words_quick, 4),
            "words_exact": round(words_exact, 4),
            "words_mean": round(mean(words[s]), 4),
            "words_sd": round(stdev(words[s]), 4),
        })

    print_tables(rows, args.n)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"\nSummary written to: {args.output}")


if __name__ == "__main__":
    main()
