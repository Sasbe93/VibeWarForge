#!/usr/bin/env python3
"""check_poll_latency: periodic proximity/dialogue/quest polls must not exceed 2.0 s.

The mission trigger test harness waits TT_FAILFAST = 2.5 s per proximity target. A periodic
timer that polls hero proximity, dialogue triggers, or quest progression slower than 2.0 s
produces false WATCH/FAIL timeouts in automated tests and feels sluggish in game.

Rules:
  - FAIL poll_latency_high: periodic timer period > 2.0 s driving proximity, dialogue, or quest updates.
  - WATCH poll_latency_dynamic: periodic timer period is a non-literal expression (cannot verify statically).
  - WATCH 0 periodic timers inspected: check inspected zero periodic timers (never silent PASS).

Exemption: 'POLL_LATENCY_OK <function> :: <reason>' in war3map.j or Design_Note*.md.
Usage: check_poll_latency.py MAP.w3x|war3map.j [...]
"""
from __future__ import annotations

import glob
import os
import re
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.abspath(os.path.join(_HERE, "..", ".."))
for _p in (_HERE, os.path.join(_ROOT, "tools", "lib", "wc3")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

MAX_POLL_SECONDS = 2.0
FUNC_RE = re.compile(r"^\s*(?:constant\s+)?function\s+([A-Za-z_]\w*)\s+takes[^\n]*\n(.*?)^\s*endfunction", re.M | re.S)
SKIP_PREFIXES = ("TT_", "RT_", "Story_Light")
POLL_SIGNAL_RE = re.compile(
    r"\b(?:StorySay|StorySayType|StoryLine|TransmissionFromUnit\w*WithNameBJ|"
    r"SquareRoot|IsUnitInRange\w*|RectContainsUnit|RectContainsCoords|"
    r"GetUnitX|GetUnitY|QuestSetDiscovered|QuestItemSetCompleted|QuestSetCompleted|QuestMessageBJ|DialogDisplay)\s*\("
)


def _strip_comments(text: str) -> str:
    return re.sub(r"//[^\n]*", "", text)


def _is_poll_callback(fn: str, funcs: dict[str, str], seen: set[str] | None = None) -> bool:
    seen = seen if seen is not None else set()
    if fn in seen or fn not in funcs:
        return False
    seen.add(fn)
    body = funcs[fn]
    if POLL_SIGNAL_RE.search(body):
        return True
    for c in re.findall(r"\bcall\s+([A-Za-z_]\w*)\s*\(", body):
        if _is_poll_callback(c, funcs, seen):
            return True
    return False


def check_jass(j: str, doc: str = "", max_period: float = MAX_POLL_SECONDS) -> tuple[list[str], list[str], int]:
    """Return (fails, warns, inspected_periodic_timers)."""
    ok_fns = set(re.findall(r"POLL_LATENCY_OK\s+(\w+)\s*::\s*\S", j + "\n" + doc))
    jc = _strip_comments(j)
    funcs = {m.group(1): m.group(2) for m in FUNC_RE.finditer(jc)}

    timers: list[tuple[str, str]] = []  # (period_expr, callback_fn)
    for m in re.finditer(r"TimerStart\([^\n,]+,\s*([^\n,]+),\s*true\s*,\s*function\s+([A-Za-z_]\w*)", jc):
        timers.append((m.group(1).strip(), m.group(2)))
    for m in re.finditer(r"TriggerRegisterTimerEvent(?:Periodic)?\(\s*([A-Za-z_]\w*(?:\[[^\]]+\])?)\s*,\s*([^\n,)]+)(?:,\s*true)?\)", jc):
        if "Periodic" not in m.group(0) and not m.group(0).rstrip(")").endswith("true"):
            continue
        tv = m.group(1)
        per = m.group(2).strip()
        tail = jc[m.end():]
        stop = re.search(rf"\bset\s+{re.escape(tv)}\s*=\s*CreateTrigger\s*\(", tail)
        if stop:
            tail = tail[:stop.start()]
        for fn in re.findall(rf"TriggerAdd(?:Action|Condition)\(\s*{re.escape(tv)}\s*,\s*(?:Condition\()?\s*function\s+([A-Za-z_]\w*)", tail):
            timers.append((per, fn))

    fails: list[str] = []
    warns: list[str] = []
    inspected = 0

    for per_expr, fn in timers:
        if fn.startswith(SKIP_PREFIXES) or fn not in funcs:
            continue
        inspected += 1
        if not _is_poll_callback(fn, funcs):
            continue
        try:
            period = float(per_expr)
        except ValueError:
            warns.append(f"poll_latency_dynamic: periodic poll {fn} uses non-literal period '{per_expr}' (verify <= {max_period:.1f} s)")
            continue
        if period > max_period:
            if fn in ok_fns:
                warns.append(f"poll_latency_ok: {fn} polls every {period:.2f} s (> {max_period:.1f} s) - exempted via POLL_LATENCY_OK")
                continue
            fails.append(
                f"poll_latency_high: {fn} polls proximity/dialogue/quest state every {period:.2f} s "
                f"(exceeds {max_period:.1f} s; trigger-test fail-fast window is 2.5 s)"
            )

    if inspected == 0:
        warns.append("0 periodic timers inspected")
    return fails, warns, inspected


def load_target(path: str) -> tuple[str, str]:
    doc = ""
    if path.endswith(".j"):
        j = open(path, encoding="utf-8", errors="replace").read()
    else:
        from mpqread import MPQ
        m = MPQ(open(path, "rb").read())
        raw = m.read("war3map.j") or m.read("scripts\\war3map.j") or b""
        j = raw.decode("utf-8", errors="replace")
    d = os.path.dirname(os.path.abspath(path))
    for f in glob.glob(os.path.join(d, "Design_Note*.md")):
        doc += open(f, encoding="utf-8", errors="replace").read() + "\n"
    return j, doc


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    if not args:
        print(__doc__)
        return 2
    rc = 0
    for path in args:
        j, doc = load_target(path)
        fails, warns, n = check_jass(j, doc)
        for w in warns:
            print("WATCH", w)
        for f in fails:
            print("FAIL", f)
        print(f"RESULT check_poll_latency: {'FAIL' if fails else 'PASS'} ({n} periodic timers inspected, {len(fails)} FAIL, {len(warns)} WATCH)")
        rc |= bool(fails)
    return 1 if rc else 0


if __name__ == "__main__":
    raise SystemExit(main())
