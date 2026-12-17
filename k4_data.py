"""
k4_data.py -- ground truth for Kryptos K4, sourced from the user's own
~/Projects/k4_gate (not invented). All public (Sanborn's clues).

Nothing here decides anything; it is just the data every generator and the
gate are measured against.
"""
from __future__ import annotations

# Canonical K4 ciphertext (97 letters), as used by k4_gate.
CIPHERTEXT = (
    "OBKRUOXOGHULBSOLIFBBWFLRVQQPRNGKSSOTWTQSJQSSEKZZWATJKLUDIAWINFBNYPVTTMZFPKWGDKZXTJCDIGKUHUAUEKCAR"
)
K4_LENGTH = 97
assert len(CIPHERTEXT) == K4_LENGTH, f"ciphertext is {len(CIPHERTEXT)} letters, expected 97"

# Sanborn's published plaintext clues, 1-indexed start -> plaintext.
# (matches k4_gate.K4_CLUES exactly)
CLUES_1INDEXED = (
    (22, "EASTNORTHEAST"),  # positions 22-34  (2010 + 2020 clues)
    (64, "BERLIN"),         # positions 64-69  (2010 clue)
    (70, "CLOCK"),          # positions 70-74  (2014 clue)
)

# Flattened to 0-indexed (position, expected_letter). There are exactly 24 of
# these -- the "24 crib pins". Reproducing ALL 24 at once is the only thing
# that counts as ADVANCEMENT.
CRIB_PINS: list[tuple[int, str]] = []
for _start, _pt in CLUES_1INDEXED:
    for _k, _ch in enumerate(_pt):
        CRIB_PINS.append((_start - 1 + _k, _ch))
assert len(CRIB_PINS) == 24, f"expected 24 crib pins, built {len(CRIB_PINS)}"

A = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def keyed(word: str) -> str:
    """Keyword-mixed alphabet: keyword letters first (de-duplicated), then the
    rest of A-Z in order. Identical to k4_gate/chao.keyed()."""
    seen: set[str] = set()
    out: list[str] = []
    for ch in (word.upper() + A):
        if ch in A and ch not in seen:
            seen.add(ch)
            out.append(ch)
    return "".join(out)


# The four alphabets the gate sweeps: standard + the three Kryptos keywords.
ALPHABETS: dict[str, str] = {
    "STD": A,
    "KRY": keyed("KRYPTOS"),
    "PAL": keyed("PALIMPSEST"),
    "ABS": keyed("ABSCISSA"),
}

# The three classic polyalphabetic combiners, as decrypt rules P = f(C, K)
# over indices within a chosen alphabet. Each has a matching encrypt rule so
# the positive control can round-trip.
COMBINERS = ("vigenere", "beaufort", "varbeau")


def crib_hits(plaintext: str) -> int:
    """How many of the 24 crib pins this candidate plaintext reproduces."""
    if len(plaintext) != K4_LENGTH:
        return -1
    return sum(1 for pos, ch in CRIB_PINS if plaintext[pos] == ch)


def crib_report(plaintext: str) -> str:
    hits = crib_hits(plaintext)
    return f"{hits}/24 crib pins"
