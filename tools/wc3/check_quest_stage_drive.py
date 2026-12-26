#!/usr/bin/env python3
"""check_quest_stage_drive: multi-step/capture/hold quests need a .ttdrive.j stage drive or honest WATCH.

Checks every quest created with CreateQuestBJ / QuestSetTitle + QuestSetDescription:
  - FAIL quest_missing_stage_drive: a REQUIRED quest that is a wave chain (timed wave defense), phase chain, or
    level/stage task chain (e.g. "Level 1", "all levels", "task chain", "stage chain") has no sibling
    <map>.ttdrive.j stage drive (optional quests and other multi-step quests stay WATCH; bare "level" as in hero level 5 does not trigger FAIL).
  - WATCH quest_missing_stage_drive: a multi-step, capture, hold, defend, or escort quest has no sibling
    <map>.ttdrive.j defining TestStageDrive and TestStageRead (so the automated trigger test cannot drive the chain).
  - WATCH quest_desc_missing_conditions: a multi-step/capture/hold quest description does not name clear completion
    conditions (heuristic check for numeric target, action verb, or explicit condition wording).
  - WATCH 0 quests inspected: never emit a silent PASS when no quests were found.

Exemption: 'STAGE_DRIVE_OK <quest title or var> :: <reason>' in war3map.j or Design_Note*.md.
Usage: check_quest_stage_drive.py MAP.w3x|war3map.j [...]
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

MULTISTEP_RE = re.compile(
    r"\b(?:capture|claim|hold|defend|secure|escort|ritual|activate|ignite|light|seal|destroy\s+all|"
    r"clear\s+all|both|all\s+\d+|\d+\s+\w+|two|three|four|five|wells?|beacons?|towers?|altars?|"
    r"outposts?|gates?|shrines?|bases?|camps?|waves?|phases?)\b",
    re.I,
)
CONDITION_WORD_RE = re.compile(
    r"\b(?:\d+|all|each|every|both|two|three|four|five|must|before|until|survive|destroy|kill|defeat|"
    r"capture|claim|hold|keep|protect|defend|escort|bring|reach|clear|secure|activate|complete|free|rescue|"
    r"collect|gather|build|train|research|stand|stay|within|seconds?|minutes?)\b",
    re.I,
)
QUEST_CREATE_RE = re.compile(
    r'CreateQuestBJ\s*\(\s*([^,]+?)\s*,\s*"((?:[^"\\]|\\.)*)"\s*,\s*"((?:[^"\\]|\\.)*)"'
)
QUEST_TITLE_RE = re.compile(r'QuestSetTitle\s*\(\s*(\w+(?:\[[^\]]+\])?)\s*,\s*"((?:[^"\\]|\\.)*)"\s*\)')
QUEST_DESC_RE = re.compile(r'QuestSetDescription\s*\(\s*(\w+(?:\[[^\]]+\])?)\s*,\s*"((?:[^"\\]|\\.)*)"\s*\)')
QUEST_ITEM_RE = re.compile(r'(?:CreateQuestItem|QuestCreateItemBJ)\s*\(\s*(\w+(?:\[[^\]]+\])?)\s*,')
CHAIN_RE = re.compile(r"\b(?:waves?|phases?|stages?|(?<!hero\s)(?<!unit\s)(?<!skill\s)(?<!ability\s)levels?\s+\d+|all\s+levels?|(?:level|task|stage)\s+chain)\b", re.I)
SKIP_TT_RE = re.compile(r"^function TT_\w+ takes.*?^endfunction", re.M | re.S)


def _unescape_jass(s: str) -> str:
    return s.replace("\\n", " ").replace("|n", " ").replace('\\"', '"').replace("\\\\", "\\").strip()


def _has_valid_drive(drive_text: str) -> bool:
    if not drive_text:
        return False
    return "function TestStageDrive" in drive_text and "function TestStageRead" in drive_text


def check_jass(j: str, doc: str = "", drive_text: str = "") -> tuple[list[str], list[str], int]:
    """Return (fails, warns, inspected_quests). Reports counted WATCHes rather than failing blindly."""
    jc = SKIP_TT_RE.sub("", j)
    jc = re.sub(r"//[^\n]*", "", jc)

    ok_tokens = [x.strip().lower() for x in re.findall(r"STAGE_DRIVE_OK\s+([^:\n]+?)\s*::\s*\S", j + "\n" + doc)]

    quests: list[dict[str, object]] = []
    seen_titles: set[str] = set()

    for m in QUEST_CREATE_RE.finditer(jc):
        title = _unescape_jass(m.group(2))
        desc = _unescape_jass(m.group(3))
        seen_titles.add(title)
        quests.append({"var": title, "title": title, "desc": desc, "items": 0,
                       "required": "OPT" not in m.group(1).upper()})

    titles = {m.group(1): _unescape_jass(m.group(2)) for m in QUEST_TITLE_RE.finditer(jc)}
    descs = {m.group(1): _unescape_jass(m.group(2)) for m in QUEST_DESC_RE.finditer(jc)}
    items: dict[str, int] = {}
    for m in QUEST_ITEM_RE.finditer(jc):
        items[m.group(1)] = items.get(m.group(1), 0) + 1

    for var in sorted(set(titles) | set(descs) | set(items)):
        t = titles.get(var, var)
        if t in seen_titles and not var:
            continue
        quests.append({"var": var, "title": t, "desc": descs.get(var, ""), "items": items.get(var, 0)})

    has_drive = _has_valid_drive(drive_text)
    fails: list[str] = []
    warns: list[str] = []

    for q in quests:
        title = str(q["title"])
        desc = str(q["desc"])
        var = str(q["var"])
        n_items = int(q["items"])
        combined = f"{title} {desc}".strip()
        is_exempt = any(tok and (tok in title.lower() or tok == var.lower()) for tok in ok_tokens)
        is_multistep = n_items >= 2 or bool(MULTISTEP_RE.search(combined))
        if not is_multistep:
            continue
        # wave/phase chains: a required quest whose victory path is a wave or phase chain cannot be reached by the
        # short auto test without a stage drive, so a missing drive is FAIL (delivery gate), not only WATCH.
        chain = bool(CHAIN_RE.search(combined)) and bool(q.get("required", True))
        if not has_drive and not is_exempt and chain:
            fails.append(
                f"quest_missing_stage_drive: required quest {title!r} is a wave/phase/level task chain "
                f"with no .ttdrive.j stage drive (TestStageDrive + TestStageRead); the auto test cannot advance it to victory"
            )
        elif not has_drive and not is_exempt:
            warns.append(
                f"quest_missing_stage_drive: quest {title!r} looks multi-step/capture/hold "
                f"(items={n_items}) with no .ttdrive.j stage drive (TestStageDrive + TestStageRead)"
            )
        if not desc or len(desc) < 18 or not CONDITION_WORD_RE.search(desc):
            warns.append(
                f"quest_desc_missing_conditions: quest {title!r} description does not clearly name "
                f"completion conditions: {desc!r}"
            )

    if len(quests) == 0:
        warns.append("0 quests inspected (no CreateQuestBJ/QuestSetTitle/QuestSetDescription calls found)")
    return fails, warns, len(quests)


def load_target(path: str) -> tuple[str, str, str]:
    doc = ""
    drive_text = ""
    d = os.path.dirname(os.path.abspath(path))
    base = os.path.splitext(os.path.basename(path))[0]
    if path.endswith(".j"):
        j = open(path, encoding="utf-8", errors="replace").read()
    else:
        from mpqread import MPQ
        m = MPQ(open(path, "rb").read())
        raw = m.read("war3map.j") or m.read("scripts\\war3map.j") or b""
        j = raw.decode("utf-8", errors="replace")
    for f in glob.glob(os.path.join(d, "Design_Note*.md")):
        doc += open(f, encoding="utf-8", errors="replace").read() + "\n"
    drive_path = os.path.join(d, base + ".ttdrive.j")
    if os.path.isfile(drive_path):
        drive_text = open(drive_path, encoding="utf-8", errors="replace").read()
    return j, doc, drive_text


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    if not args:
        print(__doc__)
        return 2
    rc = 0
    for path in args:
        j, doc, drive_text = load_target(path)
        fails, warns, n = check_jass(j, doc, drive_text)
        for w in warns:
            print("WATCH", w)
        for f in fails:
            print("FAIL", f)
        print(f"RESULT check_quest_stage_drive: {'FAIL' if fails else 'PASS'} ({n} quests inspected, {len(fails)} FAIL, {len(warns)} WATCH)")
        rc |= bool(fails)
    return 1 if rc else 0


if __name__ == "__main__":
    raise SystemExit(main())
