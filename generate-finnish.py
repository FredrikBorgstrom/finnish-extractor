#!/usr/bin/env python3
"""
Finnish word list generator using KOTUS 2024 + OMorFi HFST models.

Sources:
  - KOTUS 2024 word list: https://kaino.kotus.fi/lataa/nykysuomensanalista2024.txt
    License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
  - OMorFi HFST models: https://github.com/flammie/omorfi
    License: GPL v3 (generation only — outputs are not copyrightable)

Output: words_fi-FI_kotus2024.txt (one word per line, lowercase, deduped)
"""

import os, sys, time, urllib.request, pyhfst

KOTUS_URL = "https://kaino.kotus.fi/lataa/nykysuomensanalista2024.txt"
KOTUS_LOCAL = os.path.join(os.path.dirname(__file__), "nykysuomensanalista2024.txt")
MODELS_DIR = os.path.join(os.path.dirname(__file__), "..", "omorfi-models")
OUTPUT_FILE = os.path.join(os.path.dirname(__file__), "words_fi-FI_kotus2024.txt")

VALID_CHARS = set("abcdefghijklmnoprstuvyäö")
MIN_LENGTH = 2

# ---------------------------------------------------------------------------
# Morphological tag combinations per UPOS
# ---------------------------------------------------------------------------

NOUN_TAGS = []
for num in ["SG", "PL"]:
    for case in ["NOM","GEN","PAR","ACC","INE","ELA","ILL","ADE","ABL","ALL","ESS","TRA","INS","COM","ABE"]:
        NOUN_TAGS.append(f"[UPOS=NOUN][NUM={num}][CASE={case}]")

VERB_TAGS = [
    # Active indicative present
    "[VOICE=ACT][MOOD=INDV][TENSE=PRESENT][PERS=SG1]",
    "[VOICE=ACT][MOOD=INDV][TENSE=PRESENT][PERS=SG2]",
    "[VOICE=ACT][MOOD=INDV][TENSE=PRESENT][PERS=SG3]",
    "[VOICE=ACT][MOOD=INDV][TENSE=PRESENT][PERS=PL1]",
    "[VOICE=ACT][MOOD=INDV][TENSE=PRESENT][PERS=PL2]",
    "[VOICE=ACT][MOOD=INDV][TENSE=PRESENT][PERS=PL3]",
    "[VOICE=ACT][MOOD=INDV][TENSE=PRESENT][PERS=SG0]",
    "[VOICE=ACT][MOOD=INDV][TENSE=PRESENT][NEG=CON]",
    # Active indicative past
    "[VOICE=ACT][MOOD=INDV][TENSE=PAST][PERS=SG1]",
    "[VOICE=ACT][MOOD=INDV][TENSE=PAST][PERS=SG2]",
    "[VOICE=ACT][MOOD=INDV][TENSE=PAST][PERS=SG3]",
    "[VOICE=ACT][MOOD=INDV][TENSE=PAST][PERS=PL1]",
    "[VOICE=ACT][MOOD=INDV][TENSE=PAST][PERS=PL2]",
    "[VOICE=ACT][MOOD=INDV][TENSE=PAST][PERS=PL3]",
    "[VOICE=ACT][MOOD=INDV][TENSE=PAST][NUM=SG][NEG=CON]",
    # Active conditional
    "[VOICE=ACT][MOOD=COND][PERS=SG1]",
    "[VOICE=ACT][MOOD=COND][PERS=SG2]",
    "[VOICE=ACT][MOOD=COND][PERS=SG3]",
    "[VOICE=ACT][MOOD=COND][PERS=PL1]",
    "[VOICE=ACT][MOOD=COND][PERS=PL2]",
    "[VOICE=ACT][MOOD=COND][PERS=PL3]",
    "[VOICE=ACT][MOOD=COND][PERS=SG0]",
    "[VOICE=ACT][MOOD=COND][NEG=CON]",
    # Active imperative
    "[VOICE=ACT][MOOD=IMPV][PERS=SG2]",
    "[VOICE=ACT][MOOD=IMPV][PERS=PL2]",
    # Active infinitives
    "[VOICE=ACT][INF=A][NUM=SG][CASE=LAT]",
    "[VOICE=ACT][INF=A][NUM=PL][CASE=LAT]",
    "[VOICE=ACT][INF=MA][NUM=SG][CASE=INE]",
    "[VOICE=ACT][INF=MA][NUM=SG][CASE=ELA]",
    "[VOICE=ACT][INF=MA][NUM=SG][CASE=ILL]",
    "[VOICE=ACT][INF=MA][NUM=SG][CASE=ADE]",
    # Active participles
    "[VOICE=ACT][PCP=NUT][CMP=POS][NUM=SG][CASE=NOM]",
    "[VOICE=ACT][PCP=NUT][CMP=POS][NUM=SG][CASE=GEN]",
    # Passive forms
    "[VOICE=PSS][MOOD=INDV][TENSE=PRESENT][PERS=PE4]",
    "[VOICE=PSS][MOOD=INDV][TENSE=PAST][PERS=PE4][NEG=CON]",
    "[VOICE=PSS][MOOD=IMPV][PERS=PE4]",
    "[VOICE=PSS][MOOD=POTN][PERS=PE4]",
    "[VOICE=PSS][PCP=NUT][CMP=POS][NUM=SG][CASE=NOM]",
    "[VOICE=PSS][PCP=NUT][CMP=POS][NUM=SG][CASE=GEN]",
    "[VOICE=PSS][PCP=NUT][CMP=POS][NUM=SG][CASE=PAR]",
]

ADJ_TAGS = []
for drv, cmp in [("", "POS"), ("[DRV=MPI]", "CMP"), ("[DRV=IN\u00b2]", "SUP")]:
    for num in ["SG", "PL"]:
        for case in ["NOM","GEN","PAR","INE","ELA","ILL","ADE","ABL","ALL","ESS","TRA","ABE"]:
            ADJ_TAGS.append(f"[UPOS=ADJ]{drv}[CMP={cmp}][NUM={num}][CASE={case}]")

# ---------------------------------------------------------------------------
# KOTUS POS → UPOS mapping
# ---------------------------------------------------------------------------
POS_MAP = {
    "substantiivi": "NOUN",
    "verbi": "VERB",
    "adjektiivi": "ADJ",
    "adverbi": "ADV",
    "pronomini": "PRON",
    "numeraali": "NUM",
    "partikkeli": None,   # skip
    "interjektio": "INTJ",
    "konjunktio": None,   # skip
    "adpositio": "ADP",
    "prepositio": "ADP",
    "postpositio": "ADP",
}


def is_valid(word: str) -> bool:
    if len(word) < MIN_LENGTH:
        return False
    return all(c in VALID_CHARS for c in word)


def generate_forms(gen, word_id: str, upos: str) -> set:
    forms = set()

    if upos == "NOUN" or upos == "PROPN":
        tags = NOUN_TAGS
    elif upos == "VERB" or upos == "AUX":
        tags = VERB_TAGS
    elif upos == "ADJ":
        tags = ADJ_TAGS
    else:
        # ADV and others: just include the headword itself
        if is_valid(word_id):
            forms.add(word_id)
        return forms

    for tag in tags:
        results = gen.lookup(f"[WORD_ID={word_id}]{tag}")
        for surface, _ in results:
            w = surface.lower()
            if is_valid(w):
                forms.add(w)

    return forms


def main():
    # -----------------------------------------------------------------------
    # 1. Download KOTUS 2024 TSV
    # -----------------------------------------------------------------------
    if not os.path.exists(KOTUS_LOCAL):
        print(f"Downloading KOTUS 2024 from {KOTUS_URL}...")
        urllib.request.urlretrieve(KOTUS_URL, KOTUS_LOCAL)
        print(f"Saved to {KOTUS_LOCAL}")
    else:
        print(f"KOTUS 2024 already downloaded: {KOTUS_LOCAL}")

    # -----------------------------------------------------------------------
    # 2. Parse KOTUS TSV — format: hakusana\thomonymia\tsanaluokka\ttaivutus
    # -----------------------------------------------------------------------
    entries = []
    skipped_pos = {}
    with open(KOTUS_LOCAL, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split("\t")
            if len(parts) < 3:
                continue
            headword = parts[0].strip()
            pos_fi = parts[2].strip().lower() if len(parts) > 2 else ""
            upos = POS_MAP.get(pos_fi)
            if upos is None:
                skipped_pos[pos_fi] = skipped_pos.get(pos_fi, 0) + 1
                continue
            # Skip capitalized (proper nouns / proper names)
            if headword and headword[0].isupper():
                continue
            # Skip words with non-Finnish chars
            if not all(c in VALID_CHARS or c == "-" for c in headword.lower()):
                continue
            entries.append((headword, upos))

    print(f"\nParsed {len(entries)} entries from KOTUS 2024")
    print(f"Skipped POS: {skipped_pos}")

    # -----------------------------------------------------------------------
    # 3. Load OMorFi generator
    # -----------------------------------------------------------------------
    gen_path = os.path.join(MODELS_DIR, "omorfi.generate.hfst")
    print(f"\nLoading OMorFi generator from {gen_path}...")
    gen = pyhfst.HfstInputStream(gen_path).read()
    print("Generator loaded.")

    # -----------------------------------------------------------------------
    # 4. Generate all forms
    # -----------------------------------------------------------------------
    all_words = set()
    start = time.time()
    upos_counts = {}

    for i, (headword, upos) in enumerate(entries):
        forms = generate_forms(gen, headword, upos)
        all_words.update(forms)
        upos_counts[upos] = upos_counts.get(upos, 0) + 1

        if (i + 1) % 1000 == 0:
            elapsed = time.time() - start
            rate = (i + 1) / elapsed
            remaining = (len(entries) - i - 1) / rate
            print(f"  {i+1}/{len(entries)} entries | {len(all_words):,} words | "
                  f"{rate:.0f} entries/s | ~{remaining/60:.1f} min remaining")

    elapsed = time.time() - start
    print(f"\nGeneration complete in {elapsed:.1f}s")
    print(f"UPOS breakdown: {upos_counts}")
    print(f"Total unique words before filter: {len(all_words):,}")

    # -----------------------------------------------------------------------
    # 5. Sort and write output
    # -----------------------------------------------------------------------
    valid_words = sorted(w for w in all_words if is_valid(w))
    print(f"Valid words after filter: {len(valid_words):,}")

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(valid_words) + "\n")

    print(f"\nWritten to: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
