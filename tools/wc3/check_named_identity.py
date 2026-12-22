#!/usr/bin/env python3
"""Named/renamed target identity check: renamed stock units or quest targets must have distinct stats, abilities, or look.

Rules (non-hero custom units/buildings in war3map.w3u; Aloc helpers skipped):
  quest_target_stock_clone  FAIL: a custom unit/building referenced in quest/victory/defeat logic changes only
                            its name/tooltip with unchanged stats, abilities, model, tint and scale.
  renamed_unit_stock_clone  WARN: an ordinary renamed custom unit/building changes only its name/tooltip.
Exemption: 'IDENTITY_OK <unitId> :: <reason>' (4+ words) downgrades FAIL to WARN.
Usage: check_named_identity.py MAP.w3x [...]   Exit 1 on FAIL."""
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [HERE, os.path.join(ROOT, 'tools', 'lib', 'wc3')]

from w3common import open_map
from check_ability_balance import objs_lv
import stockunits as SU

OK_WORD = re.compile(r"[A-Za-z][\w'-]+")
IDENTITY_FIELDS = {
    'uhpm', 'ua1b', 'ua1d', 'ua1s', 'ua1r', 'ua1t', 'ua1w', 'ua2b', 'ua2d', 'udef', 'udty',
    'umpm', 'umvs', 'usca', 'ucol', 'ugol', 'ubld', 'uabi', 'umdl', 'uclr', 'uclg', 'uclb',
    'upoi', 'uarm', 'umvt', 'uhpr', 'umpr', 'ua1c', 'ua1m',
}
QUEST_CTX_RE = re.compile(r'(Quest|Victory|Defeat|Boss|Finale|Captain|Target|Objective)', re.I)


def _first(md, fid, default=None):
    d = md.get(fid)
    if not d:
        return default
    return d[0] if 0 in d else d[min(d)]


def _strip_codes(s):
    return re.sub(r'\|c[0-9a-fA-F]{8}|\|r', '', str(s or '')).strip()


def _parse_wts(raw):
    if not raw:
        return {}
    txt = raw.decode('utf8', 'replace')
    return {int(k): v.strip() for k, v in re.findall(r'STRING\s+(\d+)\s*\{([^}]*)\}', txt)}


def _wts_resolve(val, wts):
    s = str(val or '')
    m = re.fullmatch(r'TRIGSTR_(\d+)', s.strip())
    if m and int(m.group(1)) in wts:
        return wts[int(m.group(1))]
    return s


def _stock_names():
    out = {}
    en_dir = os.path.join(SU.D, 'units_en')
    if os.path.isdir(en_dir):
        for fn in os.listdir(en_dir):
            if not fn.endswith('unitstrings.txt'):
                continue
            cur = None
            with open(os.path.join(en_dir, fn), encoding='latin1', errors='replace') as fh:
                for line in fh:
                    s = line.strip()
                    m = re.match(r'^\[(\w{4})\]$', s)
                    if m:
                        cur = m.group(1)
                        continue
                    if cur and s.startswith('Name='):
                        out.setdefault(cur, _strip_codes(s.split('=', 1)[1]).strip('"'))
    return out


def _exemptions(notes_text):
    out = {}
    for m in re.finditer(r'\bIDENTITY_OK:?\s+(\w{4})\s*::\s*([^\n"]+)', notes_text or ''):
        reason = m.group(2).strip()
        if len(OK_WORD.findall(reason)) >= 4 and '<' not in reason:
            out[m.group(1)] = reason
    return out


def check_data(w3u_objs, jass_text='', notes_text='', wts=None, stock_names=None, stock_abil=None):
    """Pure check over parsed w3u objects. Returns (fails, warns, info, checked)."""
    wts = wts or {}
    snames = _stock_names() if stock_names is None else stock_names
    uab = SU.load()['abil'] if stock_abil is None else stock_abil
    ok = _exemptions(notes_text)

    # Identify quest/finale target IDs mentioned in quest/victory/defeat contexts
    quest_ids = set()
    for m in re.finditer(r'^function\s+(\w+)\b.*?^endfunction\b', jass_text or '', re.S | re.M):
        fn, body = m.group(1), m.group(0)
        if QUEST_CTX_RE.search(fn) or re.search(r'\b(CreateQuest|QuestSetCompleted|QuestItemSetCompleted|CustomVictoryBJ)\b', body):
            for uid in re.findall(r"'(\w{4})'", body):
                quest_ids.add(uid)
    for line in (notes_text or '').splitlines():
        if re.match(r'\s*(REQUIRED_WHY|OBJECTIVE_PATHS|-\s*Required)', line):
            for uid in re.findall(r'\b([a-z0-9]{4})\b', line):
                quest_ids.add(uid)

    fails, warns, info = [], [], []
    checked = 0
    for uid, (base, md) in sorted(w3u_objs.items()):
        if uid[:1].isupper():
            continue  # heroes covered by check_hero_archetype.py
        raw_abi = str(_first(md, 'uabi', uab.get(base, {}).get('abilList', '')) or '')
        if 'Aloc' in [a.strip() for a in raw_abi.split(',')]:
            continue
        raw_name = _first(md, 'unam', None)
        if raw_name is None:
            continue
        disp = _strip_codes(_wts_resolve(raw_name, wts)).strip('"')
        base_name = snames.get(base, '')
        if not disp or (base_name and disp.lower() == base_name.lower()):
            continue

        checked += 1
        diff_fields = sorted(set(md.keys()) & IDENTITY_FIELDS)
        if diff_fields:
            continue

        is_quest = uid in quest_ids or bool(re.search(r'\b' + re.escape(disp) + r'\b', re.sub(r'^.*## Objectives', '', notes_text or '', flags=re.S) if '## Objectives' in (notes_text or '') else ''))
        # Only count objective mention if disp appears specifically on a REQUIRED_WHY / Objective line
        if not is_quest and notes_text:
            for ln in notes_text.splitlines():
                if re.search(r'REQUIRED_WHY|OBJECTIVE_PATHS|^-\s*Required|finale|boss target', ln, re.I) and disp.lower() in ln.lower():
                    is_quest = True
                    break

        if is_quest:
            msg = f'quest/finale target {uid} ("{disp}", base {base}) has unchanged stock stats, abilities, model and scale'
            if uid in ok:
                warns.append(f'WARN quest_target_stock_clone (IDENTITY_OK): {msg} - {ok[uid]}')
            else:
                fails.append(f'FAIL quest_target_stock_clone: {msg} (give it distinct stats/abilities/model or IDENTITY_OK {uid} :: <reason>)')
        else:
            msg = f'renamed unit/building {uid} ("{disp}", base {base}) has only a name/tooltip change with stock stats and look'
            if uid in ok:
                info.append(f'OK renamed_unit_stock_clone (justified): {msg} - {ok[uid]}')
            else:
                warns.append(f'WARN renamed_unit_stock_clone: {msg} (differentiate it or IDENTITY_OK {uid} :: <reason>)')

    return fails, warns, info, checked


def check_map(path):
    m, names = open_map(path)
    wts = _parse_wts(m.read('war3map.wts')) if 'war3map.wts' in names else {}
    j = m.read('war3map.j').decode('utf8', 'replace') if 'war3map.j' in names else ''
    notes = j
    for p in glob.glob(os.path.join(os.path.dirname(os.path.abspath(path)), 'Design_Note*.md')):
        notes += '\n' + open(p, encoding='utf8', errors='replace').read()
    w3u = objs_lv(m.read('war3map.w3u'), False) if 'war3map.w3u' in names else {}
    return check_data(w3u, j, notes, wts=wts)


def main():
    rc = 0
    for path in sys.argv[1:]:
        fails, warns, info, n = check_map(path)
        for line in fails + warns + info:
            print('  ' + line)
        status = 'FAIL' if fails else ('WARN' if warns else 'OK')
        print(f'RESULT named_identity ({os.path.basename(path)}): {status} ({len(fails)} FAIL, {len(warns)} WARN, {n} renamed unit(s) checked)')
        if fails:
            rc = 1
    return rc


if __name__ == '__main__':
    sys.exit(main())
