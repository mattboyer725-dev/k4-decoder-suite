---
name: theorem-runner
description: Agent discipline for running one cycle of the K4 theorem loop. Use each scheduled run of autonomous_cycle.py.
---

# theorem-runner

The loop's whole value is that it is honest. Keep it that way.

## Each run

1. `cd` into the suite and run `python3 autonomous_cycle.py`.
2. Act ONLY on its final line:

   - **`ADVANCEMENT: <name> <params> <plaintext>`** -- a generator reproduced all
     24 crib pins. Real and rare. Re-run the named family to verify it
     reproduces, then notify Matt with the generator name, its params, and the
     97-char plaintext. This is the ONLY routine case that pings him.
   - **`NEEDS-IMPL: <name>`** -- implement the printed SPEC as a `gen_fn` in
     `families/`, following the generator-gate skill. The synthetic positive
     control must pass before any result is trusted. Log the verdict with the
     prereg-ledger skill (all 7 fields). Notify Matt ONLY on a 24/24 survivor;
     otherwise stay silent.
   - **`TOOL-NOT-TRUSTED: <detail>`** -- the positive control failed. Do NOT
     report any result. It is already recorded in `cycle_status.json`. Stay silent.
   - **`QUEUE-EMPTY`** -- no generator work remains. Do the institutional watch:
     at most 3 web searches for a MATERIAL change since last run -- (a) the
     Paradigm K4 verifier beginning to accept full 97-char plaintext (not just
     hashes), (b) release of the sealed Smithsonian K4 plaintext, (c) Sanborn /
     Kobek / Byrne disclosing METHOD details that pin a geometry or alphabet.
     Append a one-line dated note to `cycle_status.json`. Notify Matt ONLY if a
     trigger genuinely fired; otherwise end completely silently.

## Absolute rules

- Solve for real; never fabricate a solve.
- A NULL, a near-miss (23/24), or an above-null fluke is **not** progress. Logged, never surfaced.
- Never add gold-coin source-text fishing to the queue.
- Never self-attest CONFIRMED; that needs the off-machine human attestation.
- A quiet run that finds nothing is the correct and expected outcome. Keep any notification to a few lines.

## Context (do not re-derive)

K4's key is additive, non-repeating (period > 52, proven) and non-vocabulary;
pure transposition is proven impossible; the cryptanalytic frontier from public
data is effectively closed, and the live path is institutional (the sealed,
confirmed answer). The standing job is to test any remaining or newly-queued
plausible generator honestly and to watch for the institutional triggers --
not to manufacture activity.
