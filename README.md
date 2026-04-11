# chance-cognates
A simulation tool for estimating the probability that apparent cognates between two unrelated languages arise by chance.
Given consonant frequency data for two languages and a defined similarity mapping between their inventories, the pipeline generates a synthetic vocabulary list and searches them for chance phonetic and semantic matches.

This project uses **Finnish** (Uralic) and **Spanish** (Indo-European) as its two source languages, but `generate_wordlists.py` and `find_cognates.py` are language agnostic.

---

## Repository Structure
```
chance-cognates/
│
├── data/
│   ├── finnish_swadesh.txt         # Finnish Swadesh list (Wiktionary)
│   ├── finnish_frequencies.json    # Consonant frequencies derived from Swadesh list
│   ├── spanish_frequencies.json    # Consonant frequencies from Guirao & García (1993)
│   └── similarity_map.json         # Defined similarity pairs between Finnish and Spanish consonants
│
├── results/
│   ├── finnish_wordlist.txt        # Generated Finnish synthetic wordlist
│   └── spanish_wordlist.txt        # Generated Spanish synthetic wordlist
│
├── compute_finnish_frequencies.py  # Derive Finnish consonant frequencies from a word list
├── generate_wordlists.py           # Generate synthetic wordlists from frequency data
├── find_cognates.py                # Search for apparent cognates across the two wordlists
│
├── README.md
└── requirements.txt
```

---

## Data Sources
**Finnish** frequencies are derived by `compute_finnish_frequencies.py` from the Finnish Swadesh list sourced from Wiktionary (`data/finnish_swadesh.txt`).
Character-level counting is done with two orthographic conversions:
- `<ng>` → /ŋ/
- `<v>` → /ʋ/

Geminate consonants (e.g. `<kk>`) are counted as two tokens of the same consonant.

**Spanish** frequencies are taken directly from:
> Guirao, M., & García Jurado, M. A. (2009). Frequency of occurrence of
> phonemes in American Spanish. *Revue québécoise de linguistique*, 19(2),
> 135–149. https://doi.org/10.7202/602680ar

**Similarity mapping** between Finnish (L1) and Spanish (L2) consonants is
defined in `data/similarity_map.json`. Pairs are considered similar if they
share place of articulation or other phonetic features, broadly following the criteria used in mass comparison.

---

## Pipepline

The three scripts are run in order:
### 1. Compute Finnish frequencies

```bash
python compute_finnish_frequencies.py \
    --input  data/finnish_swadesh.txt \
    --output data/finnish_frequencies.json
```

Add `--verbose` to print a frequency table to the terminal.

### 2. Generate synthetic wordlists

```bash
python generate_wordlists.py \
    --l1     data/finnish_frequencies.json \
    --l2     data/spanish_frequencies.json \
    --out-l1 results/finnish_wordlist.txt \
    --out-l2 results/spanish_wordlist.txt
```

Each wordlist contains 10,000 three-segment words (consonants only, e.g. `tʃ-r-n`) sampled according to the
consonant frequency distribution of its language. Position on the list
corresponds to meaning: word `i` in Finnish and word `i` in Spanish share the same meaning, and word `i+1` is considered "one semantic step away". Use `--seed` to set the random seed (default: 42).

### 3. Find apparent cognates

```bash
python find_cognates.py \
    --l1         results/finnish_wordlist.txt \
    --l2         results/spanish_wordlist.txt \
    --similarity data/similarity_map.json \
    --s          5 11 17 23 29
```

For each value of `s`, the script counts word pairs where:
- all three consonant positions are phonetically similar (per `similarity_map.json`), and
- the L2 word is within `s//2` positions of the L1 word on the list
  (the list wraps from word `n` back to word 1).

Output is a table of `s` values and cognate counts.
