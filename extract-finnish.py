"""
Finnish Word List Extractor
============================

Downloads and processes the Finnish word list from the KOTUS
(Kotimaisten kielten keskus — Institute for the Languages of Finland)
for use in the ABCx3 crossword game.

Source:
  hugovk/everyfinnishword (https://github.com/hugovk/everyfinnishword)
  Pre-processed plain-text version of the official KOTUS XML wordlist.
  License: GNU LGPL / EUPL v1.1 / CC Attribution 3.0 Unported

  Original KOTUS data: https://kotus.fi
  Commercial use: ✅ permitted (CC BY 3.0, attribution required).

Finnish alphabet for this game:
  a b c d e f g h i j k l m n o p r s t u v y ä ö
  (q, w, x, z, å excluded — absent from native Finnish vocabulary)

Filtering pipeline:
  1. Download kaikkisanat.txt from hugovk/everyfinnishword
  2. Remove capitalised entries (proper nouns, acronyms, brand names)
  3. Keep only words consisting entirely of valid Finnish characters
  4. Remove words shorter than MIN_WORD_LENGTH
  5. Lowercase, deduplicate, sort
  6. Write output to words_fi-FI_kotus.txt
  7. Write removed words to removed_fi-FI.txt

Usage:
  python3 extract-finnish.py [output-path]
"""

import re
import sys
import urllib.request
from collections import Counter
from pathlib import Path

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

SOURCE_URL = (
    "https://raw.githubusercontent.com/hugovk/everyfinnishword/master/kaikkisanat.txt"
)

OUTPUT_PATH = (
    Path(sys.argv[1]) if len(sys.argv) > 1
    else Path(__file__).parent / "words_fi-FI_kotus.txt"
)
REMOVED_PATH = Path(__file__).parent / "removed_fi-FI.txt"

MIN_WORD_LENGTH = 2   # Finnish has valid 2-letter words (ei, ja, jo, yö…)

# Finnish lowercase characters used in native vocabulary
# c is included — rare but present (e.g. "cafe", "celsius")
VALID_CHARS = re.compile(r"^[abcdefghijklmnoprstuvyäö]+$")

# ---------------------------------------------------------------------------
# Main extraction
# ---------------------------------------------------------------------------

print("Finnish Word List Extractor")
print("============================")
print(f"Source: {SOURCE_URL}")
print(f"Output: {OUTPUT_PATH}")
print()

# --- Download ---
print("Downloading KOTUS word list…")
with urllib.request.urlopen(SOURCE_URL) as response:
    raw = response.read().decode("utf-8-sig")  # strip BOM if present

lines = [l.strip() for l in raw.splitlines() if l.strip()]
print(f"  Downloaded {len(lines):,} lines")
print()

# --- Filter ---
words: set[str] = set()
removed: list[tuple[str, str]] = []
skip_counts: Counter = Counter()


def check_word(word: str) -> str | None:
    """Return a skip reason string, or None if the word is valid."""
    if word[0].isupper():
        return "proper_noun"
    word_lower = word.lower()
    if not VALID_CHARS.match(word_lower):
        return "invalid_chars"
    if len(word_lower) < MIN_WORD_LENGTH:
        return "too_short"
    return None


for line in lines:
    reason = check_word(line)
    if reason:
        skip_counts[reason] += 1
        removed.append((line, reason))
    else:
        words.add(line.lower())

# --- Sort (simple Unicode sort — close enough for Finnish a–ö ordering) ---
sorted_words = sorted(words)

# --- Write output ---
OUTPUT_PATH.write_text("\n".join(sorted_words) + "\n", encoding="utf-8")

# --- Write removed log ---
removed_by_reason: dict[str, list[str]] = {}
for word, reason in removed:
    removed_by_reason.setdefault(reason, []).append(word)

removed_output = "# Removed words from KOTUS Finnish word list\n"
removed_output += f"# Total removed: {len(removed):,}\n\n"
for reason, rwords in sorted(removed_by_reason.items()):
    removed_output += f"## {reason} ({len(rwords):,})\n"
    removed_output += "\n".join(rwords[:100])
    if len(rwords) > 100:
        removed_output += f"\n… ({len(rwords) - 100:,} more)"
    removed_output += "\n\n"
REMOVED_PATH.write_text(removed_output, encoding="utf-8")

# ---------------------------------------------------------------------------
# Summary
# ---------------------------------------------------------------------------

print("Results:")
print(f"  Source lines:        {len(lines):,}")
for reason, count in sorted(skip_counts.items()):
    print(f"  Skipped ({reason}): {count:,}")
print(f"  Unique valid words:  {len(words):,}")
if words:
    longest = max(words, key=len)
    print(f"  Longest word:        {longest!r} ({len(longest)} chars)")
print()
print(f"  Output:              {OUTPUT_PATH}")
print(f"  Removed list:        {REMOVED_PATH}")
