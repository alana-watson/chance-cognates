# Chance Cognates

A simulation of how often unrelated languages produce look-alike words by chance.

**Status:** finished · **Built with:** Python 3, standard library only · **Context:** LIN362 Historical Linguistics, University of Toronto · **Date:** April 2026, revised December 2026

| Semantic window *s* | Words with a chance match, per 10, 000 | Share |
| ---: | ---: | ---: |
| 5 | 163 | 1.6% |
| 11 | 352 | 3.5% |
| 17 | 537 | 5.4% |
| 23 | 717 | 7.2% |
| 29 | 890 | 8.9% |

*Finnish against Spanish, random three-consonant words, mean of 200 runs.*

The comparative method shows languages are related with regular sound correspondences that run through many words. Mass comparison, a method developed by Joseph Greenberg and later used to argue for very large families and even a single ancestor of all languages, relies instead on words that look alike in sound and meaning across many languages. Most historical linguists reject it, and the main objection is that loose resemblances turn up by chance.

This project measures how often they do. It builds random vocabularies for two unrelated languages, Finnish and Spanish, applies a fixed matching rule, and counts the "cognates" that appear anyway.

## What it found

**About one word in eleven finds a look-alike by accident.** At the widest window, 8.9% of words have at least one match in the other language.

**Every one of these matches is an accident.** Both vocabularies are synthetic and random, so nothing in them is inherited. Under the matching rule, resemblances are what is produced by chance alone, so finding them is not evidence that the two languages are related.

**Looser rules would find more.** Here all three consonants must match, in order, and only two languages are compared. Mass comparison frequently allows looser comparison rules, with consonants swapping place or deleting entirely, and it compares many languages at once. Each of these raises the number of chance matches.

The full results, for lists of 10,000 words. "Pairs" counts every matching pair of words. "Words" counts Finnish words with at least one match. The ± figure is the standard deviation across 200 runs.

| *s* | Pairs, expected | Pairs, simulated | Words, quick formula | Words, exact | Words, simulated |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 5 | 164.9 | 164.8 ± 12.2 | 163.9 | 163.3 | 163.3 ± 12.0 |
| 11 | 362.9 | 360.4 ± 18.9 | 357.0 | 353.8 | 351.7 ± 18.0 |
| 17 | 560.8 | 558.9 ± 24.0 | 546.3 | 538.7 | 536.6 ± 22.5 |
| 23 | 758.8 | 757.7 ± 29.0 | 731.9 | 718.1 | 716.9 ± 26.5 |
| 29 | 956.7 | 953.9 ± 32.6 | 913.8 | 892.2 | 889.6 ± 29.1 |

## How it works

1. `compute_finnish_frequencies.py` counts the consonants in a Finnish Swadesh list of 235 word forms. The Spanish counts come from a published corpus study.
2. `data/similarity_map.json` lists, for each Finnish consonant, the Spanish consonants that are considered "similar". Similarity is judged based on place of articulation, and phonetic similarity.
3. `generate_wordlists.py` draws 10,000 three-consonant words for each language, following those frequencies. Position in the list stands for meaning: word 40 in one language means the same as word 40 in the other, and neighbouring words are close in meaning. The list is circular, so the last word is next to the first.
4. `find_cognates.py` takes each Finnish word and checks the *s* Spanish words centred on the same position. A match needs all three consonants to be similar, in order.
5. `run_experiment.py` repeats this for 200 random seeds and sets the averages beside the expected values.

## Reproduce the numbers

```bash
python3 run_experiment.py        # prints both tables and writes results/summary.csv; takes a few minutes
python3 -m unittest              # runs the tests
```

To look at a single run, generate one pair of word lists and count the matches:

```bash
python3 generate_wordlists.py --l1 data/finnish_frequencies.json --l2 data/spanish_frequencies.json --out-l1 results/finnish_wordlist.txt --out-l2 results/spanish_wordlist.txt --seed 5
python3 find_cognates.py --l1 results/finnish_wordlist.txt --l2 results/spanish_wordlist.txt --similarity data/similarity_map.json
```

To rebuild the Finnish frequencies from the word list:

```bash
python3 compute_finnish_frequencies.py --input data/finnish_swadesh.txt --output data/finnish_frequencies.json
```

## Limits

- **The two sets of frequencies are not like for like.** The Finnish figures come from a list of 235 dictionary forms, giving 588 consonants. Five words appear twice because they cover two meanings, and are counted twice.
- **Finnish spelling is read almost letter by letter.** `ng` is counted as one /ŋ/ although it is long, and the nasal in `nk` is counted as /n/ although it is velar. The list has three such words.
- **Words are three independent consonants.** Real languages restrict which sounds can sit where, and unrelated languages often share those restrictions. That probably makes chance resemblance more common, so these figures are more likely too low than too high.
- **Only two languages are compared.** Mass comparison looks across many at once, and every extra language adds more chances for a match.
- **The similarity rule is my own judgement.** 

## Context and credits

- Written for LIN362 Historical Linguistics at the University of Toronto, winter 2026. The design of the experiment belongs to Dr Nathan Sanders.
- Finnish word list: Wiktionary, [Appendix: Finnish Swadesh list](https://en.wiktionary.org/wiki/Appendix:Finnish_Swadesh_list), retrieved 2026.
- Spanish frequencies: Guirao, M., & García Jurado, M. A. (1990). Frequency of occurrence of phonemes in American Spanish. *Revue québécoise de linguistique*, 19(2), 135–149. https://doi.org/10.7202/602680ar

## Licence

The code is released under the MIT licence. `data/finnish_swadesh.txt` and the frequencies computed from it are derived from Wiktionary and are available under CC BY-SA 4.0.
