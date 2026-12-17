"""
generator_gate.py -- the trust boundary of the suite.

A "generator" (gen_fn) proposes key streams to try against the real K4
ciphertext. The gate:

  1. Refuses to trust ANY result until a synthetic POSITIVE CONTROL passes
     (a known plaintext + key is encrypted, then decrypted back, and must
     reproduce 24/24 of its own crib pins through the exact same code path
     that judges real candidates). If the control fails, the tool is not
     trusted and NO result may be reported -- caller emits TOOL-NOT-TRUSTED.
  2. Sweeps the generator across every alphabet {STD,KRY,PAL,ABS} x every
     combiner {vigenere,beaufort,varbeau}, decrypts the real ciphertext,
     and counts crib pins reproduced.
  3. Reports the best crib count. ONLY 24/24 is an advancement. Everything
     else is a NULL -- logged, never surfaced as progress.

This file performs no cryptanalysis of its own and never writes to the
ledger; it only measures and gates. Combiner math is a clean, invertible
model so the positive control can round-trip.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Iterable

import k4_data as K


# --------------------------------------------------------------------------
# combiner math: index arithmetic within a chosen alphabet
# --------------------------------------------------------------------------
def _decrypt(ciphertext: str, key: str, alphabet: str, combiner: str) -> str:
    """P = f(C, K) over indices in `alphabet`. key is cycled if shorter."""
    idx = {c: i for i, c in enumerate(alphabet)}
    n = len(ciphertext)
    if not key:
        return ""
    out = []
    for i, c in enumerate(ciphertext):
        kc = key[i % len(key)]
        if c not in idx or kc not in idx:
            return ""  # non-alphabet input -> unusable, scored as 0 by caller
        cv, kv = idx[c], idx[kc]
        if combiner == "vigenere":      # C = P + K  ->  P = C - K
            pv = (cv - kv) % 26
        elif combiner == "beaufort":    # C = K - P  ->  P = K - C
            pv = (kv - cv) % 26
        elif combiner == "varbeau":     # C = P - K  ->  P = C + K
            pv = (cv + kv) % 26
        else:
            raise ValueError(f"unknown combiner {combiner!r}")
        out.append(alphabet[pv])
    return "".join(out)


def _encrypt(plaintext: str, key: str, alphabet: str, combiner: str) -> str:
    """Inverse of _decrypt, used ONLY by the positive control."""
    idx = {c: i for i, c in enumerate(alphabet)}
    out = []
    for i, p in enumerate(plaintext):
        kv = idx[key[i % len(key)]]
        pv = idx[p]
        if combiner == "vigenere":
            cv = (pv + kv) % 26
        elif combiner == "beaufort":
            cv = (kv - pv) % 26
        elif combiner == "varbeau":
            cv = (pv - kv) % 26
        else:
            raise ValueError(f"unknown combiner {combiner!r}")
        out.append(alphabet[cv])
    return "".join(out)


# --------------------------------------------------------------------------
# positive control
# --------------------------------------------------------------------------
def positive_control() -> tuple[bool, str]:
    """Synthetic known-answer test of the entire judge path.

    Build a plaintext that contains the 24 real crib pins at their real
    positions, pick a key, encrypt it to a synthetic ciphertext, then run the
    normal _decrypt + crib_hits path. The judge MUST score 24/24. Run it for
    every alphabet x combiner so the whole sweep machinery is exercised.
    Returns (ok, detail).
    """
    # plaintext = filler with the real cribs pinned in place
    pt = list("X" * K.K4_LENGTH)
    for pos, ch in K.CRIB_PINS:
        pt[pos] = ch
    plaintext = "".join(pt)
    key = K.keyed("CONTROLKEY")  # arbitrary non-trivial key stream

    failures = []
    checks = 0
    for aname, alphabet in K.ALPHABETS.items():
        for combiner in K.COMBINERS:
            synth_ct = _encrypt(plaintext, key, alphabet, combiner)
            recovered = _decrypt(synth_ct, key, alphabet, combiner)
            checks += 1
            if recovered != plaintext:
                failures.append(f"{aname}/{combiner}: round-trip mismatch")
                continue
            if K.crib_hits(recovered) != 24:
                failures.append(f"{aname}/{combiner}: judge scored {K.crib_hits(recovered)}/24, expected 24")
    if failures:
        return False, f"{len(failures)}/{checks} control checks failed: " + "; ".join(failures[:4])
    return True, f"positive control passed ({checks}/{checks} alphabet x combiner round-trips, judge = 24/24)"


# --------------------------------------------------------------------------
# the gate
# --------------------------------------------------------------------------
@dataclass
class GateVerdict:
    name: str
    tested: int
    best_hits: int
    best: dict | None       # {alphabet, combiner, key, plaintext} at best_hits
    advancement: bool       # True only if best_hits == 24
    trusted: bool           # False => positive control failed, result void


# A gen_fn yields (key_stream, params_dict). It proposes keys only; it never
# judges. ctx gives it the ciphertext and the alphabets to work from.
GenFn = Callable[[dict], Iterable[tuple[str, dict]]]


def gate(name: str, gen_fn: GenFn, *, require_control: bool = True) -> GateVerdict:
    if require_control:
        ok, _detail = positive_control()
        if not ok:
            return GateVerdict(name, 0, -1, None, advancement=False, trusted=False)

    ctx = {
        "ciphertext": K.CIPHERTEXT,
        "alphabets": dict(K.ALPHABETS),
        "combiners": tuple(K.COMBINERS),
        "length": K.K4_LENGTH,
    }
    tested = 0
    best_hits = 0
    best = None
    for key, params in gen_fn(ctx):
        for aname, alphabet in K.ALPHABETS.items():
            for combiner in K.COMBINERS:
                pt = _decrypt(K.CIPHERTEXT, key, alphabet, combiner)
                tested += 1
                if not pt:
                    continue
                hits = K.crib_hits(pt)
                if hits > best_hits:
                    best_hits = hits
                    best = {"alphabet": aname, "combiner": combiner,
                            "key": key, "plaintext": pt, "params": params}
                    if hits == 24:
                        return GateVerdict(name, tested, 24, best, advancement=True, trusted=True)
    return GateVerdict(name, tested, best_hits, best, advancement=False, trusted=True)
