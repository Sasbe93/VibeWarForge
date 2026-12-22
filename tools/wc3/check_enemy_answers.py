#!/usr/bin/env python3
"""Enemy classes vs player answers check: air, invisible, heavy-armor and caster enemies need reachable answers.

Static limits: checks type-level reachability within the mission (starting units, trainable units at Player 0
buildings/tech level, shops and hero skills), not the exact minute the player first meets each camp.

Rules:
  no_anti_air     FAIL: flying enemies exist on the map but Player 0 has no reachable anti-air unit, building or spell.
  no_detection    FAIL: invisible/burrowing enemies exist but Player 0 has no reachable detection (Dust/Gem/True Sight).
  no_heavy_answer WARN: heavily armored/fortified enemies exist without magic, siege, chaos, or hero attack answers.
  no_anti_caster  WARN: enemy casters exist without dispel, silence, mana burn, or anti-caster units/abilities.
Exemption: 'ENEMY_ANSWER_OK <air|invisible|heavy|caster> :: <reason>' (4+ words) downgrades FAIL to WARN.
Usage: check_enemy_answers.py MAP.w3x [...]   Exit 1 on FAIL."""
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
import w3parse

OK_WORD = re.compile(r"[A-Za-z][\w'-]+")
INVIS_UNITS = {
    'Obla', 'ushd', 'ucry', 'ugar', 'earc', 'esen', 'edry', 'Ewar', 'Edem', 'Nbrn',
    'hsor', 'nwgs', 'nnwr', 'nnws', 'Udre', 'hspt', 'nfrs', 'Oshd', 'nspr', 'nspd',
    'nsgt', 'npn1', 'nska', 'ngh1', 'ngh2', 'osw1', 'oswy', 'nbdr', 'nbdw', 'nwzr', 'nwzg',
}
INVIS_ABILS = {'AOwk', 'ANwk', 'Ashm', 'Sshm', 'Abur', 'Abu2', 'Abu3', 'Apiv', 'Aivs', 'AIvs', 'Agho', 'Aeth', 'Apsh', 'Aiv2'}
DETECT_ITEMS = {'dust', 'gemt', 'swar', 'fgdg'}
DETECT_ABILS = {'Adta', 'Adet', 'Adts', 'Agyv', 'Aflr', 'Afla', 'Afra', 'Atru', 'ANtr', 'AOfs', 'Aeye', 'Ahsa'}
DETECT_UNITS = {'hgyr', 'uske', 'ushd', 'hsor', 'owad', 'ohun', 'otbk', 'Ewar'}
AA_ABILS = {'Aens', 'Aweb', 'AHtb', 'AUdc', 'AUfn', 'AOfs', 'AOcl', 'AEer', 'ANbf', 'Acri', 'Afbk', 'Aslo', 'Aply', 'Acyc'}
ANTI_CASTER_ABILS = {'Adis', 'Adcn', 'Aadm', 'Afbk', 'Aemb', 'ANsi', 'Ambt', 'Advm', 'Asps', 'Apsh', 'Adev', 'Aamk'}
CRITTERS = {'nalb', 'ncrb', 'nder', 'ndog', 'ndwm', 'nech', 'necr', 'nfbr', 'nfro', 'nhmc', 'npig', 'npng', 'npnw', 'nrac', 'nrat', 'nsea', 'nshe', 'nshf', 'nshw', 'nskk', 'nsno', 'nvul', 'nsqt'}

TRAIN_MAP = {
    'hbar': ['hfoo', 'hrif', 'hkni'],
    'hars': ['hpri', 'hsor', 'hspt'],
    'harm': ['hgyr', 'hmtm', 'hmtt'],
    'hgra': ['hgry', 'hdhw'],
    'hlum': [], 'hwtw': [], 'hgtw': ['hgtw'], 'hctw': ['hctw'], 'hatw': ['hatw'],
    'obar': ['ogru', 'ohun', 'ocat', 'otbk'],
    'obea': ['orai', 'okod', 'owyv', 'otbr'],
    'osld': ['oshm', 'odoc', 'ospw'],
    'otto': ['otau'],
    'owtw': ['owtw'],
    'usep': ['ugho', 'ucry', 'ugar'],
    'uslh': ['uabo', 'umtw'],
    'utod': ['unec', 'uban'],
    'ubon': ['ufro'],
    'uzg1': ['uzg1'], 'uzg2': ['uzg2'],
    'eaom': ['earc', 'esen', 'ebal'],
    'eaow': ['edry', 'edoc', 'emtg', 'efdr'],
    'eaoe': ['edot', 'echm'],
    'edob': ['ehip', 'ehpr'],
}
TIER2_UNITS = {'hpri', 'hsor', 'hspt', 'hgyr', 'hmtm', 'hkni', 'ohun', 'oshm', 'odoc', 'orai', 'owyv', 'otbr', 'okod', 'ucry', 'ugar', 'unec', 'uban', 'uabo', 'edry', 'edoc', 'edot'}
TIER3_UNITS = {'hgry', 'hdhw', 'hmtt', 'otau', 'ufro', 'ubsp', 'echm', 'emtg'}


def _first(md, fid, default=None):
    d = md.get(fid)
    if not d:
        return default
    return d[0] if 0 in d else d[min(d)]


def _exemptions(notes_text):
    out = {}
    for m in re.finditer(r'\bENEMY_ANSWER_OK:?\s+(air|invisible|heavy|caster)\s*::\s*([^\n"]+)', notes_text or '', re.I):
        reason = m.group(2).strip()
        if len(OK_WORD.findall(reason)) >= 4 and '<' not in reason:
            out[m.group(1).lower()] = reason
    return out


def _tech_tier(notes_text):
    m = re.search(r'^\s*TECH_LEVEL:\s*(early|mid|late|full)\b', notes_text or '', re.M | re.I)
    return m.group(1).lower() if m else 'full'


def _allied_to_p0(jass_text):
    allied = {0}
    for m in re.finditer(r'SetPlayerAllianceStateBJ\(\s*Player\((\d+)\)\s*,\s*Player\(0\)\s*,\s*bj_ALLIANCE_ALLIED', jass_text):
        allied.add(int(m.group(1)))
    for m in re.finditer(r'SetPlayerAllianceStateBJ\(\s*Player\(0\)\s*,\s*Player\((\d+)\)\s*,\s*bj_ALLIANCE_ALLIED', jass_text):
        allied.add(int(m.group(1)))
    return allied


def check_data(placed_units, jass_text='', w3u_objs=None, notes_text='', stock_bal=None, stock_weap=None, stock_data=None, stock_abil=None):
    """Pure check. placed_units: list of (uid, owner). Returns (fails, warns, info, counts)."""
    w3u_objs = w3u_objs or {}
    bal = SU.load()['bal'] if stock_bal is None else stock_bal
    weap = SU.load()['weap'] if stock_weap is None else stock_weap
    udat = SU.load()['data'] if stock_data is None else stock_data
    uab = SU.load()['abil'] if stock_abil is None else stock_abil
    ok = _exemptions(notes_text)
    tier = _tech_tier(notes_text)
    allied = _allied_to_p0(jass_text)

    # Combine placed + script-created units
    all_units = list(placed_units)
    for m in re.finditer(r"CreateUnit\w*\(\s*Player\((\d+)\)\s*,\s*'(\w{4})'", jass_text):
        all_units.append((m.group(2), int(m.group(1))))
    for m in re.finditer(r"CreateUnit\w*\(\s*Player\(PLAYER_NEUTRAL_AGGRESSIVE\)\s*,\s*'(\w{4})'", jass_text):
        all_units.append((m.group(1), 24))

    def base_of(u):
        return w3u_objs[u][0] if u in w3u_objs else u

    def eff_abi(u):
        b = base_of(u)
        md = w3u_objs.get(u, (b, {}))[1]
        raw = str(_first(md, 'uabi', uab.get(b, {}).get('abilList', '')) or '')
        hraw = str(_first(md, 'uhab', uab.get(b, {}).get('heroAbilList', '')) or '')
        return {x.strip() for x in (raw + ',' + hraw).split(',') if x.strip()}

    def can_hit_air(u):
        b = base_of(u)
        md = w3u_objs.get(u, (b, {}))[1]
        t1 = str(_first(md, 'ua1g', weap.get(b, {}).get('targs1', '')) or '').lower()
        t2 = str(_first(md, 'ua2g', weap.get(b, {}).get('targs2', '')) or '').lower()
        if 'air' in t1 or 'air' in t2:
            return True
        return bool(eff_abi(u) & AA_ABILS)

    def is_air(u):
        b = base_of(u)
        md = w3u_objs.get(u, (b, {}))[1]
        mt = str(_first(md, 'umvt', udat.get(b, {}).get('movetp', '')) or '').lower()
        return mt == 'fly'

    def is_invis(u):
        b = base_of(u)
        return b in INVIS_UNITS or bool(eff_abi(u) & INVIS_ABILS)

    def is_heavy(u):
        b = base_of(u)
        md = w3u_objs.get(u, (b, {}))[1]
        dt = str(_first(md, 'udty', bal.get(b, {}).get('defType', '')) or '').lower()
        ar_raw = _first(md, 'udef', bal.get(b, {}).get('def', 0))
        try:
            ar = float(ar_raw)
        except (TypeError, ValueError):
            ar = 0
        return dt in ('large', 'fort') and ar >= 4 or ar >= 6

    def is_caster(u):
        b = base_of(u)
        md = w3u_objs.get(u, (b, {}))[1]
        mp_raw = _first(md, 'umpm', bal.get(b, {}).get('manaN', 0))
        try:
            mp = float(mp_raw) if str(mp_raw).strip() not in ('', '-', '_') else 0
        except (TypeError, ValueError):
            mp = 0
        return mp > 0 and bool(eff_abi(u) - {'AInv', 'Avul', 'Aloc'})

    enemy_air, enemy_invis, enemy_heavy, enemy_caster = set(), set(), set(), set()
    player_pool = set()

    for u, own in all_units:
        b = base_of(u)
        if u in ('sloc', 'ngol') or b in CRITTERS:
            continue
        if own in allied:
            player_pool.add(u)
            # Expand trainable units from player's buildings (filtered by TECH_LEVEL)
            for tu in TRAIN_MAP.get(b, []):
                if tier == 'early' and (tu in TIER2_UNITS or tu in TIER3_UNITS):
                    continue
                if tier == 'mid' and tu in TIER3_UNITS:
                    continue
                player_pool.add(tu)
            md = w3u_objs.get(u, (b, {}))[1]
            for tr in str(_first(md, 'utra', '') or '').split(','):
                if tr.strip():
                    player_pool.add(tr.strip())
            # Player's race basic building expansion (worker can build barracks etc.)
            if b == 'hpea':
                player_pool.update(['hfoo', 'hrif', 'hgtw'])
                if tier != 'early':
                    player_pool.update(['hpri', 'hsor', 'hgyr'])
            elif b == 'opeo':
                player_pool.update(['ogru', 'ohun', 'owtw'])
                if tier != 'early':
                    player_pool.update(['oshm', 'odoc', 'owyv', 'orai'])
            elif b == 'uaco':
                player_pool.update(['ugho', 'ucry', 'uzg1'])
                if tier != 'early':
                    player_pool.update(['ugar', 'unec', 'uban'])
            elif b == 'ewsp':
                player_pool.update(['earc', 'edry'])
                if tier != 'early':
                    player_pool.update(['ehip', 'edot'])
        elif own not in (15, 25):  # neutral passive = 15/25
            if is_air(u):
                enemy_air.add(u)
            if is_invis(u):
                enemy_invis.add(u)
            if is_heavy(u):
                enemy_heavy.add(u)
            if is_caster(u):
                enemy_caster.add(u)

    # Check player answers
    sold_items = set(re.findall(r"AddItemTo(?:All)?Stock\w*\([^,]*'(\w{4})'", jass_text))
    sold_items |= set(re.findall(r"CreateItem\s*\(\s*'(\w{4})'", jass_text))
    for u in player_pool:
        md = w3u_objs.get(u, (base_of(u), {}))[1]
        for fid in ('umki', 'usei'):
            sold_items |= {x.strip() for x in str(_first(md, fid, '') or '').split(',') if x.strip()}

    has_aa = any(can_hit_air(u) for u in player_pool)
    has_det = bool(sold_items & DETECT_ITEMS) or any((base_of(u) in DETECT_UNITS) or bool(eff_abi(u) & DETECT_ABILS) for u in player_pool)
    has_heavy_ans = False
    for u in player_pool:
        b = base_of(u)
        md = w3u_objs.get(u, (b, {}))[1]
        at = str(_first(md, 'ua1t', weap.get(b, {}).get('atkType1', '')) or '').lower()
        if at in ('magic', 'siege', 'hero', 'chaos'):
            has_heavy_ans = True
            break
    has_anti_caster = any(bool(eff_abi(u) & ANTI_CASTER_ABILS) for u in player_pool)

    fails, warns, info = [], [], []
    if enemy_air and not has_aa:
        msg = f'air enemies ({",".join(sorted(enemy_air)[:6])}) present but player has no reachable anti-air answer'
        if 'air' in ok:
            warns.append(f'WARN no_anti_air (ENEMY_ANSWER_OK): {msg} - {ok["air"]}')
        else:
            fails.append(f'FAIL no_anti_air: {msg}')
    if enemy_invis and not has_det:
        msg = f'invisible/burrowing enemies ({",".join(sorted(enemy_invis)[:6])}) present but player has no reachable detection'
        if 'invisible' in ok:
            warns.append(f'WARN no_detection (ENEMY_ANSWER_OK): {msg} - {ok["invisible"]}')
        else:
            fails.append(f'FAIL no_detection: {msg}')
    if enemy_heavy and not has_heavy_ans:
        msg = f'heavily armored enemies ({",".join(sorted(enemy_heavy)[:6])}) present without magic/siege/hero/chaos answer'
        warns.append(f'WARN no_heavy_answer: {msg}' + (f' - {ok["heavy"]}' if 'heavy' in ok else ''))
    if enemy_caster and not has_anti_caster:
        msg = f'caster enemies ({",".join(sorted(enemy_caster)[:6])}) present without dispel/silence/mana-burn answer'
        warns.append(f'WARN no_anti_caster: {msg}' + (f' - {ok["caster"]}' if 'caster' in ok else ''))

    counts = dict(air=len(enemy_air), invis=len(enemy_invis), heavy=len(enemy_heavy), caster=len(enemy_caster), pool=len(player_pool))
    return fails, warns, info, counts


def check_map(path):
    m, names = open_map(path)
    j = m.read('war3map.j').decode('utf8', 'replace') if 'war3map.j' in names else ''
    notes = j
    for p in glob.glob(os.path.join(os.path.dirname(os.path.abspath(path)), 'Design_Note*.md')):
        notes += '\n' + open(p, encoding='utf8', errors='replace').read()
    w3u = objs_lv(m.read('war3map.w3u'), False) if 'war3map.w3u' in names else {}
    placed = []
    if 'war3mapUnits.doo' in names:
        for u in w3parse.units(m.read('war3mapUnits.doo')):
            placed.append((u['id'], u['o']))
    return check_data(placed, j, w3u, notes)


def main():
    rc = 0
    for path in sys.argv[1:]:
        fails, warns, info, c = check_map(path)
        for line in fails + warns + info:
            print('  ' + line)
        status = 'FAIL' if fails else ('WARN' if warns else 'OK')
        print(f'RESULT enemy_answers ({os.path.basename(path)}): {status} ({len(fails)} FAIL, {len(warns)} WARN, '
              f'air={c["air"]} invis={c["invis"]} heavy={c["heavy"]} caster={c["caster"]} pool={c["pool"]})')
        if fails:
            rc = 1
    return rc


if __name__ == '__main__':
    sys.exit(main())
