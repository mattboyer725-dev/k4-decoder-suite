#!/usr/bin/env python3
"""
autonomous_cycle.py -- one cycle of the K4 theorem loop.

Prints exactly ONE of four final lines; the scheduled-task agent reacts to it:

  ADVANCEMENT: <name> <params> <97-char-plaintext>
        A generator reproduced ALL 24 crib pins. Real and rare. Verify, notify.
  NEEDS-IMPL: <name>
        The next queued family has no gen_fn yet; its SPEC is printed above.
  TOOL-NOT-TRUSTED: <detail>
        The synthetic positive control failed; NO result is trusted this cycle.
  QUEUE-EMPTY
        No generator work remains; do the institutional watch.

Discipline: solve for real, never fabricate. A NULL is logged to the ledger
and never surfaced as progress. Only 24/24 is an advancement.
"""
from __future__ import annotations

import datetime as _dt
import hashlib
import importlib.util
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import generator_gate as G  # noqa: E402

QUEUE = os.path.join(HERE, "theorem_queue.json")
STATUS = os.path.join(HERE, "cycle_status.json")
FAMILIES = os.path.join(HERE, "families")
LEDGER_APPEND = os.path.join(HERE, ".claude", "skills", "prereg-ledger", "ledger_append.py")
SCOPE = "STD,KRY,PAL,ABS x vigenere,beaufort,varbeau"


def _now() -> str:
    return _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds")


def _load_queue() -> list[dict]:
    if not os.path.exists(QUEUE):
        return []
    with open(QUEUE) as f:
        return json.load(f)


def _save_queue(q: list[dict]) -> None:
    with open(QUEUE, "w") as f:
        json.dump(q, f, indent=2)


def _write_status(final: str, **extra) -> None:
    rec = {"ts": _now(), "final": final, **extra}
    with open(STATUS, "a") as f:
        f.write(json.dumps(rec) + "\n")


def _spec_sha(item: dict) -> str:
    return hashlib.sha256(json.dumps(item.get("spec", ""), sort_keys=True).encode()).hexdigest()


def _log(name: str, prereg_sha: str, tested: int, best_hits: int, verdict: str) -> None:
    subprocess.run(
        [sys.executable, "-I", LEDGER_APPEND,
         "--ts", _now(), "--name", name, "--prereg-sha", prereg_sha,
         "--scope", SCOPE, "--tested", str(tested),
         "--best-hits", str(best_hits), "--verdict", verdict],
        check=False,
    )


def _load_gen_fn(module: str):
    """Return gen_fn from families/<module>.py (must define gen(ctx)); None if absent."""
    path = os.path.join(FAMILIES, module + ".py")
    if not os.path.exists(path):
        return None
    spec = importlib.util.spec_from_file_location(f"families.{module}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return getattr(mod, "gen", None)


def main() -> int:
    # 1. positive control gates the whole cycle
    ok, detail = G.positive_control()
    if not ok:
        line = f"TOOL-NOT-TRUSTED: {detail}"
        _write_status(line)
        print(line)
        return 0

    # 2. walk the queue. Consume implemented families in this cycle, logging a
    #    NULL for each that does not advance, until we hit: an advancement, an
    #    unimplemented family (NEEDS-IMPL), or an empty queue (QUEUE-EMPTY).
    #    NULLs are logged but never printed as the final line.
    while True:
        queue = _load_queue()
        pending = [it for it in queue if it.get("status", "queued") == "queued"]
        if not pending:
            _write_status("QUEUE-EMPTY")
            print("QUEUE-EMPTY")
            return 0

        item = pending[0]
        name = item["name"]
        module = item.get("module", name)
        gen_fn = _load_gen_fn(module)
        prereg_sha = _spec_sha(item)

        if gen_fn is None:
            print(f"SPEC for {name}:")
            print(json.dumps(item.get("spec", {}), indent=2))
            line = f"NEEDS-IMPL: {name}"
            _write_status(line, module=module)
            print(line)
            return 0

        v = G.gate(name, gen_fn, require_control=False)

        if not v.trusted:
            _log(name, prereg_sha, v.tested, -1, "TOOL-NOT-TRUSTED")
            line = "TOOL-NOT-TRUSTED: gate positive control failed mid-run"
            _write_status(line, name=name)
            print(line)
            return 0

        if v.advancement:
            _log(name, prereg_sha, v.tested, 24, "ADVANCEMENT")
            for it in queue:
                if it.get("name") == name:
                    it["status"] = "advancement"
            _save_queue(queue)
            b = v.best or {}
            line = (f"ADVANCEMENT: {name} "
                    f"{{'alphabet': {b.get('alphabet')!r}, 'combiner': {b.get('combiner')!r}, "
                    f"'key': {b.get('key')!r}}} {b.get('plaintext')}")
            _write_status(line, best_hits=24)
            print(line)
            return 0

        # NULL: logged, marked done, never surfaced; continue consuming.
        _log(name, prereg_sha, v.tested, v.best_hits, "NULL")
        for it in queue:
            if it.get("name") == name:
                it["status"] = "done"
        _save_queue(queue)
        _write_status("NULL", name=name, best_hits=v.best_hits, tested=v.tested)
        # loop back to the next pending item


if __name__ == "__main__":
    sys.exit(main())
