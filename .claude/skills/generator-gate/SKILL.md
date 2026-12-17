---
name: generator-gate
description: How to add a K4 generator (gen_fn) and run it through the trust gate. Use when implementing a NEEDS-IMPL spec in decoder_suite/families/.
---

# generator-gate

Every result the suite trusts passes through `generator_gate.gate()`. The gate
exists so a broken tool can never be mistaken for a discovery.

## The contract

A generator is one module in `families/<name>.py` defining:

```python
def gen(ctx):
    # ctx = {"ciphertext", "alphabets", "combiners", "length"}
    # yield (key_stream, params) pairs. Propose KEYS ONLY.
    yield "SOMEKEY", {"note": "why this key"}
```

The gate decrypts `ctx["ciphertext"]` with each yielded key across **every**
alphabet {STD, KRY, PAL, ABS} x **every** combiner {vigenere, beaufort,
varbeau}, and counts how many of the 24 crib pins each candidate reproduces.

## The rules (non-negotiable)

1. **Positive control first.** `gate()` runs `positive_control()` before it
   trusts anything: a synthetic known plaintext+key is encrypted then decrypted
   back through the exact judging path, and must score 24/24 on every
   alphabet x combiner. If it fails, the run is `trusted=False` and the cycle
   emits `TOOL-NOT-TRUSTED` -- **no result is reported**.
2. **Generators propose, they never judge.** A gen_fn must not score cribs,
   write the ledger, or claim CONFIRMED. Only the gate scores; only a human
   attestation (kept off this machine) can ever reach CONFIRMED.
3. **Only 24/24 is an advancement.** 23/24 is a NULL. A "pretty" plaintext is a
   NULL. Log it; never surface it as progress.
4. **Bounded and honest.** A gen_fn must enumerate a bounded, declared space
   and terminate. Do not fish gold-coin source text into the queue.

## Checklist before committing a gen_fn

- [ ] `python3 -c "import generator_gate as g; print(g.positive_control())"` prints `(True, ...)`
- [ ] `gen(ctx)` terminates and yields only `(str, dict)` pairs
- [ ] running it prints a correct final token and logs via the prereg-ledger skill
