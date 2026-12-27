"""
Unit tests for the chance-cognates scripts.

Run from the top folder of the project with:
    python3 -m unittest
"""

import json
import random
import unittest
from pathlib import Path

from compute_finnish_frequencies import count_consonants, read_word_list
from find_cognates import (
    count_cognates,
    count_matched_words,
    is_phonetically_similar,
    load_similarity_map,
    semantic_window,
)
from generate_wordlists import generate_wordlist, load_frequencies

DATA = Path(__file__).resolve().parent.parent / "data"
FINNISH = DATA / "finnish_frequencies.json"
SPANISH = DATA / "spanish_frequencies.json"
SIMILARITY = DATA / "similarity_map.json"


class SimilarityTests(unittest.TestCase):
    def setUp(self):
        self.similarity_map = load_similarity_map(SIMILARITY)

    def test_matching_pair(self):
        self.assertTrue(is_phonetically_similar(
            ["t", "k", "n"], ["d", "g", "m"], self.similarity_map))

    def test_one_dissimilar_position_is_enough_to_fail(self):
        self.assertFalse(is_phonetically_similar(
            ["t", "k", "n"], ["d", "g", "s"], self.similarity_map))

    def test_direction_matters(self):
        """Finnish s matches Spanish tʃ, but tʃ is not a Finnish consonant."""
        self.assertTrue(is_phonetically_similar(
            ["s", "s", "s"], ["tʃ", "tʃ", "tʃ"], self.similarity_map))
        self.assertFalse(is_phonetically_similar(
            ["tʃ", "tʃ", "tʃ"], ["s", "s", "s"], self.similarity_map))


class WindowTests(unittest.TestCase):
    def test_holds_s_positions_including_its_own(self):
        for s in (1, 5, 11, 17, 23, 29):
            window = semantic_window(50, s, 100)
            self.assertEqual(len(window), s)
            self.assertIn(50, window)

    def test_wraps_at_both_ends(self):
        self.assertEqual(semantic_window(0, 5, 10), {8, 9, 0, 1, 2})
        self.assertEqual(semantic_window(9, 5, 10), {7, 8, 9, 0, 1})


class CounterTests(unittest.TestCase):
    """
    Five-word lists counted by hand, with a map in which only p matches p.

    L1 has ppp at positions 0 and 3. L2 has ppp at positions 0, 1 and 4.
    With s = 3, position 0 sees 4, 0, 1 (three matches) and position 3 sees 2, 3, 4 (one match).
    """

    def setUp(self):
        p, t = ["p", "p", "p"], ["t", "t", "t"]
        self.l1 = [p, t, t, p, t]
        self.l2 = [p, p, t, t, p]
        self.similarity_map = {"p": {"p"}}

    def test_pairs(self):
        self.assertEqual(count_cognates(self.l1, self.l2, self.similarity_map, 3), 4)

    def test_matched_words(self):
        self.assertEqual(count_matched_words(self.l1, self.l2, self.similarity_map, 3), 2)

    def test_counts_are_equal_when_s_is_1(self):
        self.assertEqual(count_cognates(self.l1, self.l2, self.similarity_map, 1), 1)
        self.assertEqual(count_matched_words(self.l1, self.l2, self.similarity_map, 1), 1)


class DataTests(unittest.TestCase):
    def test_counts_and_proportions_add_up(self):
        for path in (FINNISH, SPANISH):
            data = json.loads(path.read_text(encoding="utf-8"))
            consonants = data["consonants"].values()
            self.assertEqual(
                sum(c["count"] for c in consonants), data["total_consonant_tokens"])
            self.assertAlmostEqual(sum(c["proportion"] for c in consonants), 1, places=4)

    def test_similarity_map_covers_both_inventories(self):
        similarity_map = load_similarity_map(SIMILARITY)
        finnish, _ = load_frequencies(FINNISH)
        spanish, _ = load_frequencies(SPANISH)
        self.assertEqual(set(similarity_map), set(finnish))
        self.assertLessEqual(set().union(*similarity_map.values()), set(spanish))


class FinnishCountTests(unittest.TestCase):
    def test_known_words(self):
        self.assertEqual(count_consonants(["hengittää"])["ŋ"], 1)
        self.assertEqual(count_consonants(["kukka"]), {"k": 3})
        self.assertEqual(count_consonants(["vesi"])["ʋ"], 1)

    def test_saved_frequencies_match_the_word_list(self):
        counts = count_consonants(read_word_list(DATA / "finnish_swadesh.txt"))
        saved = json.loads(FINNISH.read_text(encoding="utf-8"))["consonants"]
        self.assertEqual(counts, {seg: c["count"] for seg, c in saved.items()})


class SeedTests(unittest.TestCase):
    @staticmethod
    def lists_for(seed):
        """Draw the Finnish list and then the Spanish list from one generator."""
        rng = random.Random(seed)
        finnish = generate_wordlist(*load_frequencies(FINNISH), 10000, rng)
        spanish = generate_wordlist(*load_frequencies(SPANISH), 10000, rng)
        return [w.split("-") for w in finnish], [w.split("-") for w in spanish]

    def test_same_seed_gives_same_lists(self):
        self.assertEqual(self.lists_for(5), self.lists_for(5))

    def test_seed_5_counts(self):
        l1, l2 = self.lists_for(5)
        similarity_map = load_similarity_map(SIMILARITY)
        windows = (5, 11, 17, 23, 29)
        pairs = [count_cognates(l1, l2, similarity_map, s) for s in windows]
        words = [count_matched_words(l1, l2, similarity_map, s) for s in windows]
        self.assertEqual(pairs, [164, 352, 550, 731, 939])
        self.assertEqual(words, [163, 341, 523, 690, 876])


if __name__ == "__main__":
    unittest.main()

