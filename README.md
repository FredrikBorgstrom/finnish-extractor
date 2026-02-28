# Finnish Word List Extractor

Generates the Finnish word list used in [ABCx3](https://abcx3.com) — a
commercial crossword/word-placement game.

## Output

| File | Words | License |
|------|-------|---------|
| `words_fi-FI_kotus.txt` | ~83,500 | **CC BY 3.0** |

## Source

The word list is derived from the official **KOTUS** wordlist
(Kotimaisten kielten keskus — Institute for the Languages of Finland),
accessed via the pre-processed plain-text version maintained by
[hugovk/everyfinnishword](https://github.com/hugovk/everyfinnishword).

The source data is published under a triple licence:
**GNU LGPL / EUPL v1.1 / CC Attribution 3.0 Unported**.

Commercial use ✅ is permitted. Attribution to KOTUS is required.

## Word List Rules

- One word per line, UTF-8 encoded, sorted alphabetically
- Only lowercase Finnish characters: `a b c d e f g h i j k l m n o p r s t u v y ä ö`
- Minimum length: 2 letters
- No proper nouns, acronyms, or foreign loanwords with non-Finnish characters
- Duplicate-free

## Usage

```bash
python3 extract-finnish.py                   # outputs words_fi-FI_kotus.txt
python3 extract-finnish.py /path/to/output  # custom output path
```

Or with bun:

```bash
bun run extract
```

## Finnish Alphabet

24 letters used in native Finnish vocabulary:

> a b c d e f g h i j k l m n o p r s t u v y **ä** **ö**

(q, w, x, z, å are absent from native Finnish words and are excluded.)

## Letter Frequencies (from KOTUS word list)

| Letter | % of all characters |
|--------|-------------------|
| a | 11.6% |
| i | 11.5% |
| t | 8.5% |
| s | 7.3% |
| u | 6.6% |
| k | 6.6% |
| e | 6.6% |
| n | 6.3% |
| l | 5.8% |
| o | 5.4% |
| r | 4.0% |
| ä | 3.3% |
| p | 3.1% |
| m | 2.9% |
| v | 2.5% |
| h | 2.3% |
| y | 2.2% |
| j | 1.3% |
| ö | 0.8% |
| d | 0.7% |
| g | 0.3% |
| f | 0.2% |
| b | 0.2% |
| c | 0.02% |

## License

Source data: KOTUS — Kotimaisten kielten keskus (Institute for the Languages of Finland).
Published under CC Attribution 3.0 Unported / GNU LGPL / EUPL v1.1.

Attribution: *Nykysuomen sanalista*, Kotimaisten kielten keskus, kotus.fi.
