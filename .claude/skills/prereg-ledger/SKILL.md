---
name: prereg-ledger
description: Append a pre-registered verdict to the K4 loop ledger with all 7 required fields. Use after a generator runs, to record NULL / ADVANCEMENT / TOOL-NOT-TRUSTED.
---

# prereg-ledger

Append-only record of every hypothesis family the loop has run. Pre-registration
means the spec hash is fixed **before** the run, so a NULL can never be quietly
rewritten into progress later. Nothing is edited or deleted.

## Usage

```
python3 -I .claude/skills/prereg-ledger/ledger_append.py \
  --ts <ISO-8601 UTC> \
  --name <family name> \
  --prereg-sha <sha256 of the registered spec> \
  --scope "STD,KRY,PAL,ABS x vigenere,beaufort,varbeau" \
  --tested <int >= 0> \
  --best-hits <0..24, or -1 for tool-not-trusted> \
  --verdict <NULL | ADVANCEMENT | TOOL-NOT-TRUSTED>
```

All **7 fields are required**; the call fails if any is missing, so a verdict can
never be logged half-specified. Writes a JSON line to `k4_k5_loop_prereg.jsonl`
and a human row to `k4_k5_loop_prereg.md`. Override the location with
`$K4_PREREG_LEDGER`.

`autonomous_cycle.py` calls this for you on every run; call it by hand only when
logging a result produced outside the normal cycle.
