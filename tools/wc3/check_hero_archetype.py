#!/usr/bin/env python3
"""Hero archetype coherence check: hero display name must be distinct and unusual caster/melee mismatches warn.

Rules (custom heroes in war3map.w3u; helpers with Aloc are skipped; stock unchanged heroes are allowed):
  hero_name_stock      FAIL: a custom hero's displayed unit name (unam, or inherited base Name) equals a stock
                       unit name (e.g. 'Banshee' or 'Knight') without a distinct name/title.
                       Exemption: 'HERO_NAME_OK <heroId> :: <reason>' (4+ words) downgrades FAIL to WARN.
  hero_archetype_melee WARN: a custom hero with INT primary attribute, caster abilities, or a caster model
                       has a melee attack (range <= 200 and non-missile weapon). NEVER a FAIL: melee casters
                       are allowed when intentional, just unusual and worth documenting in the Design Note.
                       Exemption: 'HERO_ARCHETYPE_OK <heroId> :: <reason>' (4+ words) silences the WARN as OK.
Usage: check_hero_archetype.py MAP.w3x [...]   Exit 1 on FAIL (WARN exits 0)."""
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

CASTER_WORDS = re.compile(
    r'\b(caster|mage|archmage|wizard|sorcer\w*|witch|warlock|necro\w*|lich|banshee|'
    r'priest(?:ess)?|shaman|oracle|seer|druid|prophet|keeper|blood\s*mage|invoker|'
    r'hydromancer|pyromancer|cryomancer|chronomancer|geomancer|cleric|mystic|acolyte|'
    r'spirit\s*walker|shadow\s*hunter|weaver|tidecaller|arcanist)\b',
    re.I,
)
CASTER_STOCK_ABILS = {
    'AHbz', 'AHwe', 'AHab', 'AHmt', 'AUdc', 'AUfn', 'AUfu', 'AUdr', 'AUls', 'AUin',
    'AUan', 'AUdd', 'AOfs', 'AOcl', 'AOeq', 'AEfn', 'AEtr', 'AEsh', 'AEbl', 'AEsv',
    'ANbf', 'ANdb', 'ANrf', 'ANch', 'ANht', 'ANdr', 'ANsi', 'ANlm', 'Acri', 'Aslo',
    'Ahea', 'Ainf', 'Aply', 'Aivs', 'Afa2', 'Afae', 'Aban', 'Aams', 'Arai', 'Auhf',
}
OK_WORD = re.compile(r"[A-Za-z][\w'-]+")


def _first(md, fid, default=None):
    d = md.get(fid)
    if not d:
        return default
    if 0 in d:
        return d[0]
    return d[min(d)]


def _strip_codes(s):
    return re.sub(r'\|c[0-9a-fA-F]{8}|\|r', '', str(s or '')).strip()


def _wts_resolve(val, wts):
    s = str(val or '')
    m = re.fullmatch(r'TRIGSTR_(\d+)', s.strip())
    if m and int(m.group(1)) in wts:
        return wts[int(m.group(1))]
    return s


def _parse_wts(raw):
    if not raw:
        return {}
    txt = raw.decode('utf8', 'replace')
    return {int(k): v.strip() for k, v in re.findall(r'STRING\s+(\d+)\s*\{([^}]*)\}', txt)}


def stock_unit_names():
    """Return (id_to_name, lower_name_set) from stock unitstrings/unitskin files."""
    id_name = {}
    names = set()
    d = SU.D
    en_dir = os.path.join(d, 'units_en')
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
                        nm = _strip_codes(s.split('=', 1)[1]).strip('"')
                        if nm:
                            id_name.setdefault(cur, nm)
                            names.add(nm.lower())
    for k, v in SU.load().get('skin', {}).items():
        nm = _strip_codes(v.get('Name', '')).strip('"')
        if nm:
            id_name.setdefault(k, nm)
            names.add(nm.lower())
    return id_name, names


def _exemptions(notes_text, tag):
    out = {}
    pat = re.compile(r'\b' + re.escape(tag) + r':?\s+(\w{4})\s*::\s*([^\n"]+)')
    for m in pat.finditer(notes_text or ''):
        reason = m.group(2).strip()
        if len(OK_WORD.findall(reason)) >= 4 and '<' not in reason:
            out[m.group(1)] = reason
    return out


def check_data(w3u_objs, notes_text='', wts=None, stock_names=None, stock_bal=None, stock_weap=None, stock_skin=None, stock_abil=None):
    """Pure check over parsed w3u objects. Returns (fails, warns, info, checked_count)."""
    wts = wts or {}
    if stock_names is None:
        id_name, name_set = stock_unit_names()
    else:
        id_name, name_set = stock_names
    bal = SU.load()['bal'] if stock_bal is None else stock_bal
    weap = SU.load()['weap'] if stock_weap is None else stock_weap
    skin = SU.load()['skin'] if stock_skin is None else stock_skin
    uab_slk = SU.load()['abil'] if stock_abil is None else stock_abil

    name_ok = _exemptions(notes_text, 'HERO_NAME_OK')
    arch_ok = _exemptions(notes_text, 'HERO_ARCHETYPE_OK')

    fails, warns, info = [], [], []
    checked = 0
    for uid, (base, md) in sorted(w3u_objs.items()):
        if not uid[:1].isupper():
            continue
        raw_abi = str(_first(md, 'uabi', uab_slk.get(base, {}).get('abilList', '')) or '')
        if 'Aloc' in [a.strip() for a in raw_abi.split(',')]:
            continue
        checked += 1

        # 1a) Displayed hero name vs stock unit names
        raw_name = _first(md, 'unam', None)
        if raw_name is None:
            disp_name = id_name.get(base, '')
            inherited = True
        else:
            disp_name = _strip_codes(_wts_resolve(raw_name, wts)).strip('"')
            inherited = False

        if disp_name and (inherited or disp_name.lower() in name_set):
            why = (f'inherited stock name "{disp_name}"' if inherited
                   else f'matches stock unit name "{disp_name}"')
            if uid in name_ok:
                warns.append(f'WARN hero_name_stock (HERO_NAME_OK): {uid} ({base}) {why} - {name_ok[uid]}')
            else:
                fails.append(
                    f'FAIL hero_name_stock: hero {uid} (base {base}) {why} - give the hero a distinct '
                    f'in-game name or title (unam), or justify with HERO_NAME_OK {uid} :: <reason>'
                )

        # 1b) INT / caster archetype with melee attack (WARN ONLY, never FAIL)
        b_row = bal.get(base, {})
        w_row = weap.get(base, {})
        s_row = skin.get(base, {})

        primary = str(_first(md, 'upra', b_row.get('Primary', '')) or '').upper()
        is_int = (primary == 'INT')

        model = _strip_codes(_wts_resolve(_first(md, 'umdl', s_row.get('file', '')), wts))
        model_caster = bool(CASTER_WORDS.search(model)) or bool(CASTER_WORDS.search(disp_name))

        uhab = str(_first(md, 'uhab', uab_slk.get(base, {}).get('heroAbilList', '')) or '')
        hero_skills = [x.strip() for x in uhab.split(',') if x.strip()]
        caster_skills = [s for s in hero_skills if s in CASTER_STOCK_ABILS]
        abil_caster = len(caster_skills) >= 2

        reasons = []
        if is_int:
            reasons.append('INT primary')
        if model_caster:
            reasons.append(f'caster model/name ({os.path.basename(model) or disp_name})')
        if abil_caster:
            reasons.append(f'caster abilities ({",".join(caster_skills[:3])})')

        if reasons:
            rng_raw = _first(md, 'ua1r', w_row.get('rangeN1', None))
            try:
                rng = float(rng_raw) if rng_raw not in (None, '', '_', '-') else None
            except ValueError:
                rng = None
            wtype = str(_first(md, 'ua1w', w_row.get('weapTp1', '')) or '').lower()
            is_melee = (rng is not None and rng <= 200) or (wtype in ('normal', 'melee') and (rng is None or rng <= 200))
            if is_melee:
                desc = ', '.join(reasons)
                if uid in arch_ok:
                    info.append(f'OK hero_archetype_melee (justified): {uid} ({disp_name or base}) {desc} with melee attack (range={rng}, weap={wtype}) - {arch_ok[uid]}')
                else:
                    warns.append(
                        f'WARN hero_archetype_melee: hero {uid} ({disp_name or base}) has {desc} but melee attack '
                        f'(range={rng}, weap={wtype}) - this is unusual, not forbidden; adjust range/weapon or '
                        f'justify with HERO_ARCHETYPE_OK {uid} :: <reason> in the Design Note'
                    )
    return fails, warns, info, checked


def check_map(path):
    m, names = open_map(path)
    wts = _parse_wts(m.read('war3map.wts')) if 'war3map.wts' in names else {}
    j = m.read('war3map.j').decode('utf8', 'replace') if 'war3map.j' in names else ''
    notes = j
    for p in glob.glob(os.path.join(os.path.dirname(os.path.abspath(path)), 'Design_Note*.md')):
        notes += '\n' + open(p, encoding='utf8', errors='replace').read()
    w3u = objs_lv(m.read('war3map.w3u'), False) if 'war3map.w3u' in names else {}
    return check_data(w3u, notes, wts=wts)


def main():
    rc = 0
    for path in sys.argv[1:]:
        fails, warns, info, n = check_map(path)
        for line in fails + warns + info:
            print('  ' + line)
        status = 'FAIL' if fails else ('WARN' if warns else 'OK')
        print(f'RESULT hero_archetype ({os.path.basename(path)}): {status} ({len(fails)} FAIL, {len(warns)} WARN, {n} custom hero(es) checked)')
        if fails:
            rc = 1
    return rc


if __name__ == '__main__':
    sys.exit(main())
