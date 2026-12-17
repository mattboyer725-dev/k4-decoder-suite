# decoder_suite — Kryptos K4 theorem loop (cloud)

Faithful re-seed of the cloud-only K4 theorem loop (the original left no source
when its ephemeral workspace was reclaimed; this is rebuilt from its operating
spec and grounded on the real K4 data in `~/Projects/k4_gate`).

**It solves for real and never fabricates.** A NULL is logged, never surfaced as
progress. Only reproducing all **24 crib pins** at once is an advancement.

## Layout

```
autonomous_cycle.py      one cycle; prints ADVANCEMENT | NEEDS-IMPL | TOOL-NOT-TRUSTED | QUEUE-EMPTY
generator_gate.py        gate() + the synthetic positive control (trust boundary)
k4_data.py               ciphertext, 24 crib pins, STD/KRY/PAL/ABS alphabets, combiners (real data)
theorem_queue.json       generator specs to run (empty on a fresh re-seed)
families/                one module per generator (gen_fn); empty until grown via NEEDS-IMPL
k4_k5_loop_prereg.md     append-only pre-registration ledger (+ .jsonl)
cycle_status.json        per-run status log (TOOL-NOT-TRUSTED / QUEUE-EMPTY / NULL / institutional watch)
.claude/skills/          generator-gate, prereg-ledger, theorem-runner
```

## Run

```
python3 autonomous_cycle.py
```

A fresh re-seed has no generators, so it prints `QUEUE-EMPTY` — correct. Add
generators one at a time via the NEEDS-IMPL path (see the theorem-runner and
generator-gate skills).

## Sanity

```
python3 -c "import generator_gate as g; print(g.positive_control())"   # -> (True, ...)
```

Durable home: this repo. The weekly cloud task fetches it fresh each run, so it
can no longer evaporate with the workspace.
