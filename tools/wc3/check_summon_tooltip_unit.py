#!/usr/bin/env python3
"""Summon abilities spawn the unit their tooltip names (rule WC3-SUMMON-MATCHES-TOOLTIP).

For every custom ability in war3map.w3a that summons units, collect the unit types it really creates:
  - ability data: unit-id fields of summon abilities (for example Osf1 Spirit Wolf, Hwe1 Water Elemental, Esvu, Uin4 ...)
    set on the custom ability;
  - script: unit types created with CreateUnit* in a war3map.j function that checks GetSpellAbilityId() against the
    ability id (directly or through a variable set to that id).
Then read the ability tooltip (aub1/aut1, TRIGSTR resolved) and compare the creature words in it with the names of the
spawned unit types (custom unam, or the stock name from unitskin.txt when the optional stock data is present).
  summon_tooltip_mismatch  WARN: the tooltip names a creature (for example "wolf") that is not part of any spawned
                           unit's name, while the spawned unit has a known name that does not appear in the tooltip.
Creature words are words that appear in unit names of the map or the stock data and are not generic words.
Static limits: tooltips that describe a summon without naming it, random summons, names only in the unit tooltip and
indirect script chains are not judged. Heuristic, so findings are WARN.
Exemption: 'SUMMON_TOOLTIP_OK <abilId> :: <reason>' in war3map.j or a Design_Note*.md next to the map.
Usage: check_summon_tooltip_unit.py MAP.w3x [...]   |   check_summon_tooltip_unit.py --selftest
Exit code is always 0 unless usage is wrong."""
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [HERE, os.path.join(ROOT, 'tools', 'lib', 'wc3')]
from w3common import open_map
from check_ability_balance import objs_lv

SUMMON_FIELDS = ('Hwe1', 'Osf1', 'Esvu', 'Uin4', 'Efnu', 'Nfyu', 'Nsyu', 'Nsy2', 'Ulsu', 'Ntou', 'ANcl')
GENERIC = set('''summon summons summoned call calls called unit units the and for with your you its his her their that this
from into onto each level hero enemy enemies target targets damage nearby area seconds second lasts lasts duration
attack attacks attacks spell spells magic point points mana cooldown of to a an in on at by is are be can will all
any one two three four five six per max maximum up to it they them he she who which when while after before over
under around own owned player players ally allies friendly control controlled controls controlling'''.split())


def stock_names():
    """stock unit names from the bundled button/name table (data/wc3/tech/stock_buttons.json)"""
    try:
        import json
        d = json.load(open(os.path.join(ROOT, 'data', 'wc3', 'tech', 'stock_buttons.json'), encoding='utf8'))
        return {k: v['name'] for k, v in d.items() if isinstance(v, dict) and v.get('name') and len(k) == 4 and not k[0].isupper()}
    except Exception:
        return {}


def clean(s):
    return re.sub(r'\|c[0-9a-fA-F]{8}|\|r|\|n', ' ', str(s or ''))


def words(s):
    return [w.lower() for w in re.findall(r"[A-Za-z][A-Za-z'-]+", clean(s))]


def singular(w):
    if w.endswith('ves'):
        return w[:-3] + 'f'
    if w.endswith('es') and len(w) > 4:
        return w[:-2]
    if w.endswith('s') and not w.endswith('ss') and len(w) > 3:
        return w[:-1]
    return w


def functions(j):
    return {m.group(1): m.group(0) for m in re.finditer(r'^function\s+(\w+)\b.*?^endfunction\b', j, re.S | re.M)}


def check(f):
    m, names = open_map(f)
    j = m.read('war3map.j').decode('utf8', 'replace') if 'war3map.j' in names else ''
    wts = {}
    if 'war3map.wts' in names:
        wts = {int(k): v.strip() for k, v in re.findall(r'STRING\s+(\d+)\s*\{([^}]*)\}', m.read('war3map.wts').decode('utf8', 'replace'))}
    d = os.path.dirname(os.path.abspath(f))
    notes = j + ''.join(open(p, encoding='utf8', errors='replace').read() for p in glob.glob(os.path.join(d, 'Design_Note*.md')))
    ex = set(re.findall(r'SUMMON_TOOLTIP_OK\s+(\w{4})', notes))
    if 'war3map.w3a' not in names:
        print('%s RESULT OK (no w3a)' % f); return
    A = objs_lv(m.read('war3map.w3a'))
    U = objs_lv(m.read('war3map.w3u'), False) if 'war3map.w3u' in names else {}
    stock = stock_names()

    def uname(u):
        if u in U:
            b, md = U[u]
            if 'unam' in md:
                v = list(md['unam'].values())[0]
                mm = re.fullmatch(r'TRIGSTR_(\d+)', str(v).strip())
                return wts.get(int(mm.group(1)), v) if mm else v
            if b != u:
                return uname(b)
        return stock.get(u)

    vocab = set()
    for u in list(U) + list(stock):
        n = uname(u) if u in U else stock.get(u)
        for w in words(n or ''):
            vocab.add(singular(w))
    vocab -= GENERIC

    funcs = functions(j)
    W = []; checked = 0
    for aid, (base, md) in sorted(A.items()):
        spawned = set()
        for fld in SUMMON_FIELDS:
            if fld == 'ANcl':
                continue
            for v in (md.get(fld) or {}).values():
                for x in str(v).split(','):
                    x = x.strip()
                    if re.fullmatch(r'\w{4}', x):
                        spawned.add(x)
        for fn, body in funcs.items():
            if ("'%s'" % aid) not in body:
                continue
            if 'GetSpellAbilityId' not in body and 'GetSpellAbilityId' not in j:
                continue
            if not re.search(r"GetSpellAbilityId\s*\(\s*\)\s*==\s*'%s'|==\s*'%s'\s*\)|'%s'" % (aid, aid, aid), body):
                continue
            for cm in re.finditer(r"CreateUnit\w*\s*\([^,]+,\s*'(\w{4})'", body):
                spawned.add(cm.group(1))
        if not spawned:
            continue
        tip = ' '.join(str(v) for fld in ('aub1', 'aut1') for v in (md.get(fld) or {}).values())
        mm = re.fullmatch(r'TRIGSTR_(\d+)', tip.strip())
        if mm:
            tip = wts.get(int(mm.group(1)), tip)
        tip = clean(tip)
        if not tip.strip():
            continue
        checked += 1
        snames = {u: uname(u) for u in spawned}
        known = {u: n for u, n in snames.items() if n}
        if not known:
            continue
        spawned_words = set()
        for n in known.values():
            for w in words(n):
                spawned_words.add(singular(w))
        tip_words = set(singular(w) for w in words(tip))
        named_spawned = bool(spawned_words & tip_words) or any(n.lower() in tip.lower() for n in known.values())
        foreign = sorted(w for w in tip_words if w in vocab and w not in spawned_words and len(w) >= 3)
        if foreign and not named_spawned:
            msg = ('summon_tooltip_mismatch: ability %s tooltip names "%s" but it spawns %s - the spawned unit must be the '
                   'one the tooltip names and describes' % (aid, ', '.join(foreign),
                   ', '.join('%s (%s)' % (u, n) for u, n in sorted(known.items()))))
            W.append(msg + (' (SUMMON_TOOLTIP_OK)' if aid in ex else ''))
    for w in W:
        print('  WARN', w)
    print('%s RESULT OK (%d summon abilities checked, %d WARN)' % (f, checked, len(W)))


def _mk_helpers():
    """minimal map writer for the selftest (object data + script only)"""
    import struct
    sys.path.insert(0, os.path.join(HERE, '..', 'lib', 'wc3'))
    from mpq import write_mpq

    def obj(orig, new, mods, levels):
        b = orig.encode() + (new or '\0\0\0\0').encode('latin1'); n = 0; body = b''
        for fid, (t, v) in mods.items():
            per = v if isinstance(v, dict) else {0: v}
            for lv, val_ in per.items():
                body += fid.encode() + struct.pack('<i', t)
                if levels:
                    body += struct.pack('<ii', lv, 0)
                if t == 3:
                    body += str(val_).encode() + b'\0'
                elif t in (1, 2):
                    body += struct.pack('<f', float(val_))
                else:
                    body += struct.pack('<i', int(val_))
                body += b'\0\0\0\0'; n += 1
        return b + struct.pack('<i', n) + body

    def w3(origs, customs, levels):
        return (struct.pack('<i', 2) + struct.pack('<i', len(origs)) + b''.join(obj(o, None, m, levels) for o, m in origs)
                + struct.pack('<i', len(customs)) + b''.join(obj(o, n, m, levels) for o, n, m in customs))

    def mkmap(path, j, w3u=None, w3a=None, wts=None):
        files = {'war3map.j': j.encode()}
        if w3u is not None:
            files['war3map.w3u'] = w3u
        if w3a is not None:
            files['war3map.w3a'] = w3a
        if wts is not None:
            files['war3map.wts'] = wts.encode()
        files['(listfile)'] = '\r\n'.join(files).encode()
        write_mpq(path, files, raw=True)
    return mkmap, w3


def selftest():
    mkmap, w3 = _mk_helpers()
    import tempfile, subprocess
    tmp = tempfile.mkdtemp(); ok = True
    J_BAD = """function Trig_Summon_Actions takes nothing returns nothing
    if GetSpellAbilityId() == 'A001' then
        call CreateUnit(GetOwningPlayer(GetTriggerUnit()), 'n001', 0, 0, 0)
    endif
endfunction
"""
    cases = [
        ('script_mismatch', J_BAD, 'Summons a wolf to fight for the hero.', 'Lane Creep', False),
        ('script_match', J_BAD, 'Summons a wolf to fight for the hero.', 'Spirit Wolf', True),
        ('data_mismatch', '', 'Summons a wolf.', 'Lane Creep', False),
        ('data_match', '', 'Summons 2 spirit wolves.', 'Spirit Wolf', True),
    ]
    for name, j, tip, uname_, good in cases:
        amods = {'anam': (3, 'Summon'), 'aub1': (3, {1: tip})}
        if not j:
            amods['Osf1'] = (3, {1: 'n001'})
        w3a = w3([], [('AOsf' if not j else 'ANcl', 'A001', amods)], True)
        w3u = w3([], [('ugho', 'n001', {'unam': (3, uname_)})], False)
        p = os.path.join(tmp, name + '.w3x')
        mkmap(p, j or 'function main takes nothing returns nothing\nendfunction\n', w3u, w3a)
        out = subprocess.run([sys.executable, os.path.abspath(__file__), p], capture_output=True, text=True)
        got_good = 'summon_tooltip_mismatch' not in out.stdout
        print(('  ok   ' if got_good == good else '  FAIL ') + name)
        if got_good != good:
            ok = False; print(out.stdout, out.stderr)
    print('RESULT check_summon_tooltip_unit selftest: %s' % ('PASS' if ok else 'FAIL'))
    return 0 if ok else 1


if __name__ == '__main__':
    if '--selftest' in sys.argv:
        sys.exit(selftest())
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(2)
    for f in sys.argv[1:]:
        check(f)
    sys.exit(0)
