#!/usr/bin/env python3
"""
ledger_append.py -- append ONE pre-registered verdict to the K4 loop ledger.

Pre-registration discipline: a hypothesis family is registered with its spec
hash BEFORE it is run, and its verdict is appended here afterwards. Nothing is
ever edited or deleted -- the ledger is append-only, so a NULL can never be
quietly turned into progress later.

All 7 fields are REQUIRED. The call fails (non-zero) if any is missing, so a
verdict can never be logged half-specified.

  1. --ts          ISO-8601 UTC timestamp
  2. --name        generator / theorem family name (unique)
  3. --prereg-sha  sha256 of the registered spec (proves it was declared first)
  4. --scope       what was swept, e.g. "STD,KRY,PAL,ABS x vig,beau,varbeau"
  5. --tested      number of hypotheses tested (int, >= 0)
  6. --best-hits   best crib-pin reproduction, 0..24  (-1 = tool not trusted)
  7. --verdict     one of: NULL | ADVANCEMENT | TOOL-NOT-TRUSTED

Writes a JSON line to <ledger>.jsonl and a human row to <ledger>.md.
Ledger path: $K4_PREREG_LEDGER, else k4_k5_loop_prereg (next to the suite).
"""
from __future__ import annotations

import argparse
import json
import os
import sys

VALID_VERDICTS = {"NULL", "ADVANCEMENT", "TOOL-NOT-TRUSTED"}
FIELDS = ("ts", "name", "prereg_sha", "scope", "tested", "best_hits", "verdict")


def ledger_base() -> str:
    env = os.environ.get("K4_PREREG_LEDGER")
    if env:
        return env
    # default: repo-root k4_k5_loop_prereg (this file is .../.claude/skills/prereg-ledger/)
    here = os.path.dirname(os.path.abspath(__file__))
    root = os.path.abspath(os.path.join(here, "..", "..", ".."))
    return os.path.join(root, "k4_k5_loop_prereg")


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--ts", required=True)
    p.add_argument("--name", required=True)
    p.add_argument("--prereg-sha", required=True, dest="prereg_sha")
    p.add_argument("--scope", required=True)
    p.add_argument("--tested", required=True, type=int)
    p.add_argument("--best-hits", required=True, type=int, dest="best_hits")
    p.add_argument("--verdict", required=True)
    a = p.parse_args()

    if a.verdict not in VALID_VERDICTS:
        print(f"ERROR: --verdict must be one of {sorted(VALID_VERDICTS)}", file=sys.stderr)
        return 2
    if not (-1 <= a.best_hits <= 24):
        print("ERROR: --best-hits must be -1..24", file=sys.stderr)
        return 2
    if a.tested < 0:
        print("ERROR: --tested must be >= 0", file=sys.stderr)
        return 2

    row = {f: getattr(a, f) for f in FIELDS}
    base = ledger_base()
    jsonl = base + ".jsonl"
    md = base + ".md"

    with open(jsonl, "a") as f:
        f.write(json.dumps(row) + "\n")

    if not os.path.exists(md):
        with open(md, "w") as f:
            f.write("# K4/K5 loop pre-registration ledger\n\n"
                    "Append-only. One row per registered hypothesis family. "
                    "NULL and TOOL-NOT-TRUSTED are logged, never surfaced as progress.\n\n"
                    "| ts | name | prereg_sha | scope | tested | best_hits | verdict |\n"
                    "|---|---|---|---|---|---|---|\n")
    with open(md, "a") as f:
        f.write(f"| {row['ts']} | {row['name']} | {row['prereg_sha'][:12]} | "
                f"{row['scope']} | {row['tested']} | {row['best_hits']} | {row['verdict']} |\n")

    print(f"logged {a.verdict} for {a.name} -> {jsonl}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
