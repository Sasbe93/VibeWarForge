#!/usr/bin/env python3
"""Channel (ANcl) base order string check: catches unknown/slot-name orders and verified target-type mismatches.

WC3 Channel abilities (base ANcl) take their order string from Ncl6 (DataF, default 'channel') and their
target mode from Ncl2 (DataB: 0 instant/no target, 1 unit target, 2 point target, 3 unit or point target).
An unknown order string (typo such as 'rejuvenation' instead of 'rejuvination', invented name such as
'stormbolt' / 'warstomp' / 'pocketfactory', or ability slot name such as 'q' / 'w' / 'e' / 'r') yields
OrderId == 0 in WC3, so IssueOrder returns false and scripts/AI/tests cannot cast the ability.

Rules (custom abilities in war3map.w3a based on ANcl):
  channel_order_empty           FAIL: Ncl6 explicitly set to empty string.
  channel_order_unknown         FAIL: Ncl6 (case-insensitive) is not a stock WC3 order string from *abilityfunc.txt.
  channel_order_target_mismatch WARN: Ncl6 is in the curated engine-mode table and its target mode conflicts with Ncl2.
                                      Orders not in that table are NOT guessed from abilitydata.slk.
Exemption: 'CHANNEL_ORDER_OK <AbilId> :: <reason>' (4+ words) in war3map.j or Design_Note*.md downgrades FAIL to WARN.
Usage: check_channel_orders.py MAP.w3x [...]   Exit 1 on FAIL."""
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [HERE, os.path.join(ROOT, 'tools', 'lib', 'wc3')]

from w3common import open_map
from check_ability_balance import objs_lv

OK_WORD = re.compile(r"[A-Za-z][\w'-]+")

# Verified WC3 engine target mode for common stock order strings (subset of *abilityfunc.txt).
# 'channel' works with every Ncl2 value (0, 1, 2, 3). Orders absent here are not guessed.
ORDER_TARGET_MODE = {
    'avatar': 'imm', 'battleroar': 'imm', 'berserk': 'imm', 'creepthunderclap': 'imm',
    'divineshield': 'imm', 'fanofknives': 'imm', 'howlofterror': 'imm', 'mirrorimage': 'imm',
    'roar': 'imm', 'spiritwolf': 'imm', 'starfall': 'imm', 'stomp': 'imm',
    'summongrizzly': 'imm', 'summonphoenix': 'imm', 'summonquillbeast': 'imm',
    'summonwareagle': 'imm', 'taunt': 'imm', 'thunderclap': 'imm', 'tranquility': 'imm',
    'undivineshield': 'imm', 'voodoo': 'imm', 'waterelemental': 'imm', 'whirlwind': 'imm',
    'windwalk': 'imm',
    'acidbomb': 'unit', 'banish': 'unit', 'bloodlust': 'unit', 'chainlightning': 'unit',
    'charm': 'unit', 'creepsleep': 'unit', 'creepthunderbolt': 'unit', 'cripple': 'unit',
    'curse': 'unit', 'cyclone': 'unit', 'deathcoil': 'unit', 'deathpact': 'unit',
    'doom': 'unit', 'entanglingroots': 'unit', 'faeriefire': 'unit', 'frostarmor': 'unit',
    'frostnova': 'unit', 'heal': 'unit', 'healingwave': 'unit', 'hex': 'unit',
    'holybolt': 'unit', 'innerfire': 'unit', 'invisibility': 'unit', 'lightningshield': 'unit',
    'manaburn': 'unit', 'parasite': 'unit', 'polymorph': 'unit', 'possession': 'unit',
    'purge': 'unit', 'rejuvination': 'unit', 'renew': 'unit', 'shadowstrike': 'unit',
    'sleep': 'unit', 'slow': 'unit', 'soulburn': 'unit', 'spellsteal': 'unit',
    'spiritlink': 'unit', 'thunderbolt': 'unit', 'transmute': 'unit', 'unholyfrenzy': 'unit',
    'blink': 'point', 'blizzard': 'point', 'carrionswarm': 'point', 'cloudoffog': 'point',
    'clusterrockets': 'point', 'darksummoning': 'point', 'deathanddecay': 'point',
    'earthquake': 'point', 'evileye': 'point', 'farsight': 'point', 'flamestrike': 'point',
    'flare': 'point', 'forceofnature': 'point', 'healingspray': 'point', 'healingward': 'point',
    'inferno': 'point', 'monsoon': 'point', 'rainoffire': 'point', 'shockwave': 'point',
    'silence': 'point', 'stampede': 'point', 'stasistrap': 'point', 'summonfactory': 'point',
    'tornado': 'point', 'volcano': 'point', 'ward': 'point',
    'breathoffire': 'unit_or_point', 'drunkenhaze': 'unit_or_point',
    'forkedlightning': 'unit_or_point', 'impale': 'unit_or_point',
}

NCL2_LABEL = {0: 'instant (0)', 1: 'unit (1)', 2: 'point (2)', 3: 'unit/point (3)'}


def load_stock_orders():
    """Return lowercase set of stock WC3 order strings from *abilityfunc.txt."""
    orders = set()
    stock = os.environ.get('WC3_STOCK_DATA') or os.path.join(ROOT, 'external', 'wc3data', 'warpack-stock-data-0.0.1', 'data')
    patterns = [
        os.path.join(stock, 'units', '*abilityfunc.txt'),
        os.path.join(ROOT, 'external', 'wc3data', '*', 'data', 'units', '*abilityfunc.txt'),
    ]
    for pat in patterns:
        for fn in sorted(glob.glob(pat)):
            try:
                txt = open(fn, encoding='utf8', errors='replace').read()
            except OSError:
                continue
            for ln in txt.splitlines():
                s = ln.strip()
                if '=' not in s:
                    continue
                k, v = s.split('=', 1)
                if k.strip().lower() in ('order', 'orderon', 'orderoff', 'orderauto', 'orderautooff', 'unorder'):
                    for tok in v.split(','):
                        t = tok.strip().lower()
                        if t and t != '_':
                            orders.add(t)
    return orders


def _vals(md, fid):
    d = md.get(fid)
    if not d:
        return []
    return [d[k] for k in sorted(d)]


def _val(md, fid, default=None):
    vs = _vals(md, fid)
    return vs[0] if vs else default


def _exemptions(notes_text):
    out = {}
    for m in re.finditer(r'\bCHANNEL_ORDER_OK:?\s+(\w{4})\s*::\s*([^\n"]+)', notes_text or ''):
        reason = m.group(2).strip()
        if len(OK_WORD.findall(reason)) >= 4 and '<' not in reason:
            out[m.group(1)] = reason
    return out


def _mode_compatible(order_mode, ncl2):
    if order_mode == 'imm':
        return ncl2 == 0
    if order_mode == 'unit':
        return ncl2 in (1, 3)
    if order_mode == 'point':
        return ncl2 in (2, 3)
    if order_mode == 'unit_or_point':
        return ncl2 in (1, 2, 3)
    return True


def check_data(w3a_objs, notes_text='', known_orders=None):
    """Check custom ANcl abilities in parsed w3a dict. Returns (fails, warns, info, checked)."""
    if known_orders is None:
        known_orders = load_stock_orders()
    if not known_orders:
        return [], ['WARN channel_order: stock *abilityfunc.txt not found (install external/wc3data); order validation skipped'], [], 0
    ok = _exemptions(notes_text)
    fails, warns, info = [], [], []
    checked = 0

    for aid, (base, md) in sorted(w3a_objs.items()):
        if base != 'ANcl':
            continue
        checked += 1
        name = str(_val(md, 'anam', aid))
        raw_orders = _vals(md, 'Ncl6')
        orders = [str(v).strip() for v in raw_orders] if raw_orders else ['channel']
        try:
            ncl2 = int(float(_val(md, 'Ncl2', 0) or 0))
        except (TypeError, ValueError):
            ncl2 = 0

        for ord_str in dict.fromkeys(orders):
            if not ord_str:
                msg = f'{aid} ({name}): Ncl6 base order string is empty'
                if aid in ok:
                    warns.append(f'WARN channel_order_empty (CHANNEL_ORDER_OK): {msg} - {ok[aid]}')
                else:
                    fails.append(f'FAIL channel_order_empty: {msg} (set Ncl6 to a real engine order string or CHANNEL_ORDER_OK {aid} :: <reason>)')
                continue
            lo = ord_str.lower()
            if lo not in known_orders:
                msg = f'{aid} ({name}): Ncl6 order {ord_str!r} is not a stock WC3 order string (OrderId 0 in engine; never use slot names like q/w/e/r)'
                if aid in ok:
                    warns.append(f'WARN channel_order_unknown (CHANNEL_ORDER_OK): {msg} - {ok[aid]}')
                else:
                    fails.append(f'FAIL channel_order_unknown: {msg} (use a real engine order from *abilityfunc.txt or CHANNEL_ORDER_OK {aid} :: <reason>)')
                continue
            om = ORDER_TARGET_MODE.get(lo)
            if om and not _mode_compatible(om, ncl2):
                warns.append(
                    f'WARN channel_order_target_mismatch: {aid} ({name}): Ncl6 order {ord_str!r} is normally {om}, '
                    f'but Ncl2 target type is {NCL2_LABEL.get(ncl2, ncl2)} (pick a matching order per target type, not per slot)'
                )

    return fails, warns, info, checked


def check_map(path):
    m, names = open_map(path)
    j = m.read('war3map.j').decode('utf8', 'replace') if 'war3map.j' in names else ''
    notes = j
    for p in glob.glob(os.path.join(os.path.dirname(os.path.abspath(path)), 'Design_Note*.md')):
        notes += '\n' + open(p, encoding='utf8', errors='replace').read()
    w3a = objs_lv(m.read('war3map.w3a'), True) if 'war3map.w3a' in names else {}
    return check_data(w3a, notes)


def main():
    rc = 0
    for path in sys.argv[1:]:
        fails, warns, info, n = check_map(path)
        for line in fails + warns + info:
            print('  ' + line)
        status = 'FAIL' if fails else ('WARN' if warns else 'OK')
        print(f'RESULT channel_orders ({os.path.basename(path)}): {status} ({len(fails)} FAIL, {len(warns)} WARN, {n} ANcl ability(ies) checked)')
        if fails:
            rc = 1
    return rc


if __name__ == '__main__':
    sys.exit(main())
