#!/usr/bin/env python3
"""check_singleton_guards: singleton UI/state handles must be once-guarded when created outside init.

Checks CreateQuest/CreateQuestBJ, DialogCreate, CreateTimerDialog/CreateTimerDialogBJ,
CreateLeaderboard/CreateLeaderboardBJ, CreateMultiboard/CreateMultiboardBJ, and
CreateFogModifierRect/CreateFogModifierRadius.

If a creation call sits inside a periodic timer callback, a repeated gameplay trigger handler
(EVENT_PLAYER_UNIT_*, EVENT_UNIT_*, enter-rect, unit-in-range, periodic timer event), or a
function reachable from one, and lacks a once-guard (e.g. 'if gVar == null', 'if gDone then return',
'if not gCreated', or DestroyTimer(GetExpiredTimer())), this check FAILs.

Exemption: 'SINGLETON_OK <function> :: <reason>' in war3map.j or Design_Note*.md.
Usage: check_singleton_guards.py MAP.w3x|war3map.j [...]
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

SINGLETON_CALL_RE = re.compile(
    r"\b(CreateQuest|CreateQuestBJ|DialogCreate|CreateTimerDialog|CreateTimerDialogBJ|"
    r"CreateLeaderboard|CreateLeaderboardBJ|CreateMultiboard|CreateMultiboardBJ|"
    r"CreateFogModifierRect|CreateFogModifierRadius)\s*\("
)
FUNC_RE = re.compile(r"^\s*(?:constant\s+)?function\s+([A-Za-z_]\w*)\s+takes[^\n]*\n(.*?)^\s*endfunction", re.M | re.S)
SKIP_PREFIXES = ("TT_", "RT_", "Story", "Cine", "Shot", "InitTrig_", "CreateAll")
INIT_FUNCS = {"main", "config", "InitGlobals", "InitCustomTriggers", "RunInitializationTriggers", "InitSounds", "CreateRegions"}
ONCE_GUARD_RE = re.compile(
    r"(?:"
    r"if\s+(?:udg_)?\w+\s*==\s*null\s+then"
    r"|if\s+(?:udg_)?\w+\s*!=\s*null\s+then\s*(?:return|call\s+Destroy)"
    r"|if\s+not\s+(?:udg_)?\w+(?:\[[^\]]+\])?\s+then"
    r"|if\s+(?:udg_)?\w+(?:\[[^\]]+\])?\s+then\s*return\b"
    r"|call\s+DestroyTimer\s*\(\s*GetExpiredTimer\s*\("
    r"|call\s+DisableTrigger\s*\(\s*GetTriggeringTrigger\s*\("
    r"|call\s+DestroyTrigger\s*\(\s*GetTriggeringTrigger\s*\("
    r"|call\s+FogModifierStop\s*\("
    r"|call\s+DestroyFogModifier\s*\("
    r")",
    re.S,
)


def _strip_comments(text: str) -> str:
    return re.sub(r"//[^\n]*", "", text)


def _paired_trigger_actions(j: str, match_end: int, tv: str) -> list[str]:
    """Return TriggerAddAction/Condition callbacks bound to tv before tv is reassigned to a new CreateTrigger()."""
    tail = j[match_end:]
    stop = re.search(rf"\bset\s+{re.escape(tv)}\s*=\s*CreateTrigger\s*\(", tail)
    if stop:
        tail = tail[:stop.start()]
    return re.findall(
        rf"TriggerAdd(?:Action|Condition)\(\s*{re.escape(tv)}\s*,\s*(?:Condition\()?\s*function\s+([A-Za-z_]\w*)",
        tail,
    )


def _find_repeated_roots(j: str, funcs: dict[str, str]) -> set[str]:
    roots: set[str] = set()
    # Periodic timers via TimerStart(..., true, function X)
    for m in re.finditer(r"TimerStart\([^\n,]+,[^\n,]+,\s*true\s*,\s*function\s+([A-Za-z_]\w*)", j):
        roots.add(m.group(1))
    # Periodic timer events on triggers
    for m in re.finditer(r"TriggerRegisterTimerEvent(?:Periodic)?\(\s*([A-Za-z_]\w*(?:\[[^\]]+\])?)\s*,[^\n)]*(?:,\s*true)?\)", j):
        if "Periodic" in m.group(0) or m.group(0).rstrip(")").endswith("true"):
            for fn in _paired_trigger_actions(j, m.end(), m.group(1)):
                roots.add(fn)
    # Repeated gameplay events (scoped before the trigger variable is reassigned)
    ev_pat = re.compile(
        r"TriggerRegister(?:PlayerUnitEvent\w*|UnitEvent|EnterRectSimple|UnitInRange\w*|AnyUnitEventBJ)\s*\(\s*([A-Za-z_]\w*(?:\[[^\]]+\])?)"
    )
    for m in ev_pat.finditer(j):
        for fn in _paired_trigger_actions(j, m.end(), m.group(1)):
            roots.add(fn)
    return {r for r in roots if r in funcs}


def check_jass(j: str, doc: str = "") -> tuple[list[str], list[str], int]:
    """Return (fails, warns, inspected_count)."""
    ok_fns = set(re.findall(r"SINGLETON_OK\s+(\w+)\s*::\s*\S", j + "\n" + doc))
    jc = _strip_comments(j)
    funcs = {m.group(1): m.group(2) for m in FUNC_RE.finditer(jc)}
    calls = {
        fn: set(re.findall(r"\bcall\s+([A-Za-z_]\w*)\s*\(", body))
        | set(re.findall(r'ExecuteFunc\s*\(\s*"([A-Za-z_]\w*)"', body))
        for fn, body in funcs.items()
    }
    roots = _find_repeated_roots(jc, funcs)

    # Walk from repeated roots to collect every function reachable from a repeated context
    reachable: dict[str, str] = {}
    stack = [(r, r) for r in sorted(roots)]
    while stack:
        fn, root = stack.pop()
        if fn in reachable:
            continue
        reachable[fn] = root
        for c in calls.get(fn, ()):
            if c in funcs and c not in reachable:
                stack.append((c, root))

    fails: list[str] = []
    warns: list[str] = []
    inspected = 0

    for fn, body in funcs.items():
        if fn in INIT_FUNCS or fn.startswith(SKIP_PREFIXES):
            continue
        hits = list(SINGLETON_CALL_RE.finditer(body))
        if not hits:
            continue
        for m in hits:
            inspected += 1
            api = m.group(1)
            # Only flag unguarded creation inside repeated/callable-from-repeated contexts
            if fn not in reachable:
                continue
            if ONCE_GUARD_RE.search(body):
                continue
            # Also check if a timed FogModifier is immediately stopped/destroyed or stored in a local destroyed in same fn
            if api.startswith("CreateFogModifier") and ("DestroyFogModifier" in body or "Story_RevealEnd" in body):
                continue
            if fn in ok_fns:
                warns.append(f"singleton_ok: {fn} creates {api} in repeated context ({reachable[fn]}) - exempted via SINGLETON_OK")
                continue
            fails.append(
                f"singleton_no_once_guard: {fn} calls {api}() (reachable from repeated root {reachable[fn]}) "
                f"without a once-guard (e.g. if gVar == null / if gDone then return / DestroyTimer)"
            )

    if inspected == 0:
        warns.append("0 singleton handle creations inspected (no CreateQuest/Dialog/TimerDialog/Board/FogModifier calls found)")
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
        print(f"RESULT check_singleton_guards: {'FAIL' if fails else 'PASS'} ({n} handles inspected, {len(fails)} FAIL, {len(warns)} WATCH)")
        rc |= bool(fails)
    return 1 if rc else 0


if __name__ == "__main__":
    raise SystemExit(main())
