#!/usr/bin/env python3
"""check_phase_groups: heuristic WATCH when phase/choice resolution shares global raid groups or spawn caps.

A mission choice or phase transition should track and resolve its own spawned units in a dedicated group/counter.
Sharing a global raid group or global spawn cap across choices lets unrelated raiders block resolution or lets the
spawn cap silently trim a choice-triggered wave.

Reports counted WATCH findings (never silent PASS when 0 choice/phase functions are inspected).
Exemption: 'PHASE_GROUP_OK <function> :: <reason>' in war3map.j or Design_Note*.md.
Usage: check_phase_groups.py MAP.w3x|war3map.j [...]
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

FUNC_RE = re.compile(r"^\s*(?:constant\s+)?function\s+([A-Za-z_]\w*)\s+takes[^\n]*\n(.*?)^\s*endfunction", re.M | re.S)
SKIP_PREFIXES = ("TT_", "RT_", "Story", "Cine", "DS_")
CHOICE_PHASE_RE = re.compile(r"(?:choice|branch|phase|stage|resolve|decision|option)", re.I)
SHARED_GROUP_RE = re.compile(r"\b((?:udg_)?g\w*(?:Raid|Wave|Attack|Enemy|Ambient|Spawn)\w*)\b", re.I)
SPAWN_CAP_RE = re.compile(r"\b((?:udg_)?g\w*(?:Cap|MaxAlive|SpawnCap|WaveCap|RaidCap)\w*)\b", re.I)
GROUP_COUNT_RE = re.compile(r"(?:CountUnitsInGroup|BlzGroupGetSize|IsUnitGroupEmptyBJ|FirstOfGroup)\s*\(\s*(\w+)\s*\)")


def _strip_comments(text: str) -> str:
    return re.sub(r"//[^\n]*", "", text)


def check_jass(j: str, doc: str = "") -> tuple[list[str], list[str], int]:
    """Return (fails, warns, inspected_choice_phase_functions)."""
    jc = _strip_comments(j)
    ok_fns = set(re.findall(r"PHASE_GROUP_OK\s+(\w+)\s*::\s*\S", j + "\n" + doc))
    funcs = {m.group(1): m.group(2) for m in FUNC_RE.finditer(jc)}

    # Collect groups/caps referenced outside choice/phase functions (i.e. shared globally with raids/waves).
    other_groups: set[str] = set()
    for fn, body in funcs.items():
        if fn.startswith(SKIP_PREFIXES) or CHOICE_PHASE_RE.search(fn):
            continue
        other_groups.update(m.group(1) for m in SHARED_GROUP_RE.finditer(body))

    fails: list[str] = []
    warns: list[str] = []
    inspected = 0

    for fn, body in funcs.items():
        if fn.startswith(SKIP_PREFIXES) or not CHOICE_PHASE_RE.search(fn):
            continue
        inspected += 1
        if fn in ok_fns:
            warns.append(f"phase_group_ok: {fn} exempted via PHASE_GROUP_OK")
            continue
        checked_groups = {g for g in GROUP_COUNT_RE.findall(body)}
        shared_checked = sorted(g for g in checked_groups if SHARED_GROUP_RE.search(g) and g in other_groups)
        if shared_checked:
            warns.append(
                f"phase_shared_raid_group: {fn} resolves using shared group(s) {', '.join(shared_checked)} "
                f"that are also referenced by non-phase functions (use a dedicated group per choice/phase)"
            )
        caps = sorted({m.group(1) for m in SPAWN_CAP_RE.finditer(body)})
        if caps and re.search(r"\bCreateUnit", body):
            warns.append(
                f"phase_shared_spawn_cap: {fn} spawns units gated by shared cap variable(s) {', '.join(caps)} "
                f"(a global raid cap can trim a choice/phase wave)"
            )

    if inspected == 0:
        warns.append("0 choice/phase functions inspected")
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
        print(f"RESULT check_phase_groups: {'FAIL' if fails else 'PASS'} ({n} phase/choice functions inspected, {len(fails)} FAIL, {len(warns)} WATCH)")
        rc |= bool(fails)
    return 1 if rc else 0


if __name__ == "__main__":
    raise SystemExit(main())
