"""
find_cognates.py
==============================
Searches for apparent cognates between two wordlists (L1 and L2), as generated
by generate_wordlists.py.

A pair of words is an apparent cognate if:
    - Phonetic similarity: each of the three consonant positions in the L1 word maps to a similar
    consonant in the L2 word, as defined in similarity_map.json.
    - Semantic similarity: the L2 word sits within s//2 positions of the L1 word's position on
    the list (the list is circular, wrapping from word n back to word 1).

Two totals are reported for each s:
    - pairs: every matching pair of words, so one L1 word can count more than once.
    - words: L1 words with at least one match, so each L1 word counts at most once.

Usage
-----
    python find_cognates.py \\
        --l1 results/finnish_wordlist.txt \\
        --l2 results/spanish_wordlist.txt \\
        --similarity data/similarity_map.json \\
        --s 5 11 17 23 29

Arguments
---------
--l1            Path to L1 wordlist
--l2            Path to L2 wordlist
--similarity    Path to similarity map JSON
--s             One or more values of s to test (default: 5 11 17 23 29)
"""

import argparse
import json
from pathlib import Path


def load_wordlist(path):
    """
    Read a wordlist file and return a list of words, each as an array of three consonant strings.
    Each line expected to be hyphen-delimited, e.g. "tʃ-n-r".
    Blank lines are skipped.
    """
    words = []
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            stripped = line.strip()
            if stripped:
                words.append(stripped.split("-"))
    return words


def load_similarity_map(path):
    """
    Load the similarity map JSON and return it as a dict mapping each L1 segment to a set of
    similar L2 segments.
    """
    with path.open(encoding="utf-8") as fh:
        data = json.load(fh)
    return {l1: set(l2_list) for l1, l2_list in data["similar_pairs"].items()}


def is_phonetically_similar(l1_word, l2_word, similarity_map):
    """
    Return True if every position of l1_word has a similar segment in l2_word according to
    similarity_map.
    """
    return all(
        l2_word[i] in similarity_map.get(l1_word[i], set())
        for i in range(3)
    )


def semantic_window(index, s, n):
    """
    Return the set of list indices within s//2 steps of index on a circular list of length n.

    The window spans [index - s//2, index + s//2] inclusive.
    """
    half = s // 2
    return {(index + offset) % n for offset in range(-half, half + 1)}


def count_cognates(l1_words, l2_words, similarity_map, s):
    """
    Count apparent cognate pairs for a given value of s.

    For each L1 word, at position i, check every L2 word whose position falls within the
    semantic window of s//2 around i. Count the pair if phonetic similarity is met.
    Returns int of total number of apparent cognates found.
    """
    n = len(l1_words)
    count = 0
    for i, l1_word in enumerate(l1_words):
        window = semantic_window(i, s, n)
        for j in window:
            if is_phonetically_similar(l1_word, l2_words[j], similarity_map):
                count += 1
    return count


def count_matched_words(l1_words, l2_words, similarity_map, s):
    """
    Count the L1 words that have at least one apparent cognate for a given value of s.

    Stops at the first match, so a word with several matches is counted once.
    """
    n = len(l1_words)
    count = 0
    for i, l1_word in enumerate(l1_words):
        window = semantic_window(i, s, n)
        if any(is_phonetically_similar(l1_word, l2_words[j], similarity_map) for j in window):
            count += 1
    return count


def parse_args():
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Find apparent cognates between two wordlists."
    )
    parser.add_argument(
        "--l1", type=Path, required=True, metavar="FILE",
        help="Path to L1 wordlist."
    )
    parser.add_argument(
        "--l2", type=Path, required=True, metavar="FILE",
        help="Path to L2 wordlist."
    )
    parser.add_argument(
        "--similarity", type=Path, required=True, metavar="FILE",
        help="Path to similarity map JSON."
    )
    parser.add_argument(
        "--s", type=int, nargs="+", default=[5, 11, 17, 23, 29],
        metavar="S",
        help="Values of s to test (default: 5 11 17 23 29)."
    )
    return parser.parse_args()


def main():
    """Load data, run search for each s, report results."""
    args = parse_args()

    l1_words = load_wordlist(args.l1)
    l2_words = load_wordlist(args.l2)
    similarity_map = load_similarity_map(args.similarity)

    n = len(l1_words)
    if len(l2_words) != n:
        raise ValueError(
            f"Wordlists must be the same length (L1: {n}, L2: {len(l2_words)})."
        )

    print(f"\nWordlist length : {n}")
    print(f"{'s':>6}  {'pairs':>10} {'words':>10}")
    print("-" * 30)
    for s in sorted(args.s):
        pairs = count_cognates(l1_words, l2_words, similarity_map, s)
        words = count_matched_words(l1_words, l2_words, similarity_map, s)
        print(f"{s:>6}  {pairs:>10} {words:>10}")

    print()


if __name__ == "__main__":
    main()
