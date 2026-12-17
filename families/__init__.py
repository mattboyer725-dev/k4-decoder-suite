# families/ -- one module per generator (gen_fn).
#
# Each module defines:
#     def gen(ctx) -> Iterable[tuple[str, dict]]:
#         '''Yield (key_stream, params) pairs to try against ctx["ciphertext"].
#         Propose keys ONLY. Never judge, never touch the ledger, never decide
#         CONFIRMED. The gate decrypts and scores; only 24/24 crib pins is an
#         advancement.'''
#
# ctx = {"ciphertext", "alphabets", "combiners", "length"}.
#
# Generators are added one at a time via the NEEDS-IMPL path: the loop prints
# a SPEC, you implement it here following the generator-gate skill (a synthetic
# positive control must pass before any result is trusted), then the next
# cycle runs it. Empty on a fresh re-seed -- that is correct; the loop reports
# QUEUE-EMPTY and does the institutional watch until families are added.
