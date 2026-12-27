"""
compute_finnish_frequencies.py
==============================
Reads a plain-text Finnish word list of the Wiktionary Swadesh List, (one word per line) and
computes the relative frequency of each consonant, writing the results to a JSON file.

Finnish orthography is nearly phonemic, so character-level counts are used with two exceptions:
    1. "ng" represents the single segment /ŋ/ and must be converted before counting
    2. Geminate consonants are written as double letters, and counted as two instances of each
    letter token.
"""

import json
import argparse
import sys
from pathlib import Path


# ---------------------------------------------------------------------------------------------
# Consonant inventory
# ---------------------------------------------------------------------------------------------
FINNISH_CONSONANTS = {
    'p', 't', 'd', 'k', # stops
    'm', 'n', 'ŋ',      # nasals
    's', 'h',           # fricatives
    'l', 'r',           # liquids
    'j', 'ʋ'            # approximants
}


def normalise_word(word):
    """
    Prepare a single word for counting.
    Strips whitespace, converts to lower case, and replaces <ng> with ŋ before counting.
    :param word: a single Finnish word in standard orthography
    :return: the normalised string ready for counting
    """
    word = word.strip().lower()
    word = word.replace("ng", "ŋ")
    word = word.replace("v", "ʋ")
    return word


def read_word_list(path):
    """
    Read a plain-text word list, returning one entry per non-blank, non-comment line.

    Raises FileNotFoundError if the path does not exist.
    """
    if not path.exists():
        raise FileNotFoundError(f"Input file not found: {path}")

    words = []
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            stripped = line.strip()
            if stripped and not stripped.startswith("#"):
                words.append(stripped)
    return words


def count_consonants(words):
    """
    Count consonant tokens across all words.
    Vowels and unrecognised characters are silently skipped. Geminates count as two tokens of
    the same consonant.

    Returns a dict mapping segment str to int count.
    """
    counts = {}
    for raw_word in words:
        for char in normalise_word(raw_word):
            if char in FINNISH_CONSONANTS:
                counts[char] = counts.get(char, 0) + 1
    return counts


def compute_proportions(counts):
    """
    Convert raw counts into a sorted dict of {segment: {count, proportion}}.

    Raises ValueError if the token total count is zero.
    """
    total = sum(counts.values())
    if total == 0:
        raise ValueError(
            "No consonant tokens found."
        )

    sorted_segments = sorted(FINNISH_CONSONANTS, key=lambda p: -counts.get(p, 0))

    return {
        segment: {
            "count": counts.get(segment, 0),
            "proportion": round(counts.get(segment, 0) / total, 6),
        }
        for segment in sorted_segments
    }


def build_output(words, consonant_data, source_path):
    """Assemble the JSON-serialisable output dict"""
    total_tokens = sum(v["count"] for v in consonant_data.values())
    return {
        "language": "Finnish",
        "source_file": str(source_path),
        "word_count": len(words),
        "total_consonant_tokens": total_tokens,
        "consonants": consonant_data,
    }


def print_summary(output):
    """Print a readable frequency table to stdout."""
    print(f"\nLanguage : {output['language']}")
    print(f"Source   : {output['source_file']}")
    print(f"Words    : {output['word_count']}")
    print(f"Tokens   : {output['total_consonant_tokens']}\n")
    print(f"{'Segment':<10} {'Count':>8} {'Proportion':>12}")
    print("-" * 33)
    for segment, data in output["consonants"].items():
        if data["count"] > 0:
            print(f"  {segment:<8} {data['count']:>8}   {data['proportion']:>10.4%}")
    print()


def parse_args():
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description=(
            "Compute Finnish consonant frequencies from a plain-text word list and "
            "write the results to a JSON file."
        )
    )
    parser.add_argument(
        "--input", "-i",
        type=Path,
        required=True,
        metavar="FILE",
        help="Path to the input word list (one word per line).",
    )
    parser.add_argument(
        "--output", "-o",
        type=Path,
        default=None,
        metavar="FILE",
        help=(
            "Path for the JSON output file. If omitted, the result is printed "
            "to stdout and no file is written."
        ),
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Print a human-readable summary to stdout in addition to the JSON."
    )
    return parser.parse_args()


def main():
    args = parse_args()

    words = read_word_list(args.input)
    if not words:
        print(
            f"ERROR: No words found in '{args.input}'.",
            file=sys.stderr,
        )
        sys.exit(1)

    counts = count_consonants(words)
    consonant_data = compute_proportions(counts)
    output = build_output(words, consonant_data, args.input)

    if args.verbose or args.output is None:
        print_summary(output)

    json_str = json.dumps(output, ensure_ascii=False, indent=2)

    if args.output is not None:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json_str, encoding="utf-8")
        print(f"Frequencies written to: {args.output}")
    else:
        print(json_str)


if __name__ == "__main__":
    main()
