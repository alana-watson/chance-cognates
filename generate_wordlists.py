"""
generate_wordlists.py
=====================
Generates two wordlists of 10,000 three-consonant "words" each, one for each language, by sampling
consonants according to the relative frequencies in their respective frequency JSON file.

Each word is represented as three consonant segments joined by hyphens, e.g.
    t-s-n
    tʃ-r-m
This keeps multi-character segments (tʃ, rr) unambiguous and makes each word easily split back into
its three segments.

Output files contain one word per line, with position on the list corresponding to the same
"meaning": word 1 in L1 and word 1 in L2 share the same meaning, and so on. Adjacent words
are considered one semantic step apart, with the list wrapping around from word n back to word
1, as required.

Usage
-----
    python generate_wordlists.py \\
        --l1 data/finnish_frequencies.json \\
        --l2 data/spanish_frequencies.json \\
        --out-l1 results/finnish_wordlist.txt \\
        --out-l2 results/spanish_wordlist.txt

Arguments
---------
--l1            Path to L1 frequency JSON
--l2            Path to L2 frequency JSON
--n             Number of words to generate per language (default: 10000)
--seed          Random seed for reproducibility (default: 42)
--out-l1        Output path for L1 wordlist
--out-l2        Output path for L2 wordlist

"""

import argparse
import json
import random
from pathlib import Path


def load_frequencies(path):
    """
    Load a frequency JSON file and return parallel lists of segments and weights.
    Segments with a count of 0 are excluded.
    """
    with path.open(encoding="utf-8") as fh:
        data = json.load(fh)

    segments = []
    weights = []
    for segment, info in data["consonants"].items():
        if info["count"] > 0:
            segments.append(segment)
            weights.append(info["count"])

    if not segments:
        raise ValueError(f"No segments with count > 0 found in {path}")

    return segments, weights


def generate_wordlist(segments, weights, n, rng):
    """Generate a list of n three-consonant words by sampling with replacement."""
    return ["-".join(rng.choices(segments, weights=weights, k=3)) for _ in range(n)]


def write_wordlist(words, path):
    """Write a wordlist to a plain text file, one word per line."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        fh.write("\n".join(words) + "\n")


def parse_args():
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Generate two consonant wordlists from frequency JSON  files, "
                    "one per language."
    )
    parser.add_argument(
        "--l1", type=Path, required=True, metavar="FILE",
        help="Path to L1 frequency JSON."
    )
    parser.add_argument(
        "--l2", type=Path, required=True, metavar="FILE",
        help="Path to L2 frequency JSON."
    )
    parser.add_argument(
        "--n", type=int, default=10000, metavar="N",
        help="Number of words to generate per language (default: 10000)."
    )
    parser.add_argument(
        "--seed", type=int, default=42, metavar="SEED",
        help="Random seed for reproducibility (default: 42)."
    )
    parser.add_argument(
        "--out-l1", type=Path, default=Path("results/l1_wordlist.txt"),
        metavar="FILE", help="Output path for L1 wordlist."
    )
    parser.add_argument(
        "--out-l2", type=Path, default=Path("results/l2h_wordlist.txt"),
        metavar="FILE", help="Output path for L2 wordlist."
    )
    return parser.parse_args()

def main():
    """Load frequencies, generate wordlists, write to disk."""
    args = parse_args()

    l1_segments, l1_weights = load_frequencies(args.l1)
    l2_segments, l2_weights = load_frequencies(args.l2)

    rng = random.Random(args.seed)

    l1_words = generate_wordlist(l1_segments, l1_weights, args.n, rng)
    l2_words = generate_wordlist(l2_segments, l2_weights, args.n, rng)

    write_wordlist(l1_words, args.out_l1)
    write_wordlist(l2_words, args.out_l2)

    print(f"Generated {args.n} L1 words  -> {args.out_l1}")
    print(f"Generated {args.n} L2 words  -> {args.out_l2}")
    print(f"Random seed: {args.seed}")


if __name__ == "__main__":
    main()
