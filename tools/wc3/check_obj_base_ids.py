#!/usr/bin/env python3
"""Validate every custom/modified object's orig/base id against stock WC3 data.

Rule WC3-OBJ-BASE-ID-EXISTS (issue #56).
Checks every object modification file present in a .w3x/.w3n archive (or folder):
  - war3map.w3a (abilities, level mods)        vs units/abilitydata.slk (+ *abilityfunc.txt)
  - war3map.w3u (units/buildings/heroes)       vs units/unitdata.slk (+ *unitfunc.txt)
  - war3map.w3t (items)                        vs units/itemdata.slk
  - war3map.w3b (destructables)                vs units/destructabledata.slk
  - war3map.w3d (doodads, level mods)          vs doodads/doodads.slk
  - war3map.w3h (buffs/effects)                vs units/abilitybuffdata.slk
  - war3map.w3q (upgrades, level mods)         vs units/upgradedata.slk

A nonexistent orig/base id silently leaves custom abilities at level 0 in game (or breaks
unit/item inheritance) and must FAIL before delivery.
Handles binary object-data versions 1, 2 and 3 (Reforged sets).
If stock data is not installed (WC3_STOCK_DATA / external/wc3data/warpack-stock-data-0.0.1/data),
emits WATCH instead of a silent pass.

Exemption: 'OBJ_BASE_OK <id> :: <reason>' in war3map.j or a Design_Note*.md next to the map
(only for verified patch/campaign ids missing from an older SLK snapshot).
Usage: check_obj_base_ids.py MAP.w3x [...]   |   check_obj_base_ids.py --selftest
Exit code: 1 on FAIL, 0 otherwise."""
import glob
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [HERE, os.path.join(HERE, '..', 'lib', 'wc3')]

import slk  # noqa: E402
from w3common import open_map  # noqa: E402

# (filename, has_levels, slk_relpath, id_column, func_glob_or_none)
SPECS = [
    ('war3map.w3a', True,  'units/abilitydata.slk',      'alias',          'units/*abilityfunc.txt'),
    ('war3map.w3u', False, 'units/unitdata.slk',         'unitID',         'units/*unitfunc.txt'),
    ('war3map.w3t', False, 'units/itemdata.slk',         'itemID',         None),
    ('war3map.w3b', False, 'units/destructabledata.slk', 'DestructableID', None),
    ('war3map.w3d', True,  'doodads/doodads.slk',        'doodID',         None),
    ('war3map.w3h', False, 'units/abilitybuffdata.slk',  'alias',          None),
    ('war3map.w3q', True,  'units/upgradedata.slk',      'upgradeid',      None),
]


def stock_root():
    env = os.environ.get('WC3_STOCK_DATA')
    if env and os.path.isdir(env):
        return env
    cand = os.path.join(ROOT, 'external', 'wc3data', 'warpack-stock-data-0.0.1', 'data')
    return cand if os.path.isdir(cand) else ''


def load_stock_ids(base):
    """Return {filename: set_of_4char_ids} for every spec whose SLK exists."""
    out = {}
    if not base:
        return out
    for fname, _lv, rel, col, fglob in SPECS:
        ids = set()
        sp = os.path.join(base, rel)
        if os.path.isfile(sp):
            for r in slk.read_slk(sp):
                v = (r.get(col) or '').strip()
                if len(v) == 4:
                    ids.add(v)
        if fglob:
            for fp in glob.glob(os.path.join(base, fglob)):
                for line in open(fp, encoding='utf-8', errors='replace'):
                    m = re.match(r'^\[([A-Za-z0-9_]{4})\]\s*$', line.strip())
                    if m:
                        ids.add(m.group(1))
        if ids:
            out[fname] = ids
    return out


def parse_entries(data, has_levels):
    """Return list of (table_idx, orig_id, new_id) from a WC3 binary object file (v1/v2/v3)."""
    if not data or len(data) < 8:
        return []
    ver = struct.unpack_from('<i', data, 0)[0]
    p = 4
    out = []
    for tab in range(2):
        if p + 4 > len(data):
            break
        n = struct.unpack_from('<i', data, p)[0]
        p += 4
        for _ in range(n):
            if p + 8 > len(data):
                return out
            orig = data[p:p + 4].decode('latin1')
            new = data[p + 4:p + 8].decode('latin1')
            p += 8
            nsets = 1
            if ver >= 3:
                nsets = struct.unpack_from('<i', data, p)[0]
                p += 4
            for _s in range(max(0, nsets)):
                if ver >= 3:
                    p += 4  # set flag / variation
                k = struct.unpack_from('<i', data, p)[0]
                p += 4
                for _m in range(k):
                    t = struct.unpack_from('<i', data, p + 4)[0]
                    p += 16 if has_levels else 8
                    if t == 3:
                        e = data.index(b'\0', p)
                        p = e + 1
                    else:
                        p += 4
                    p += 4  # end id
            out.append((tab, orig, '' if new == '\0\0\0\0' else new))
    return out


def check_entries(files_dict, stock_map, note_text=''):
    """Return (fails, warns, checked_count)."""
    exempt = set()
    for m in re.finditer(r'OBJ_BASE_OK\s+([A-Za-z0-9_]{4})\s*::\s*\S', note_text or ''):
        exempt.add(m.group(1))
    fails, warns = [], []
    checked = 0
    for fname, has_lv, _rel, _col, _fg in SPECS:
        raw = files_dict.get(fname)
        if not raw:
            continue
        if fname not in stock_map:
            warns.append('WATCH stock table missing for %s (cannot validate base ids)' % fname)
            continue
        valid = stock_map[fname]
        entries = parse_entries(raw, has_lv)
        for tab, orig, new in entries:
            checked += 1
            if orig in valid:
                continue
            label = '%s %s' % (fname, ('%s (base %s)' % (new, orig)) if new else orig)
            if orig in exempt or (new and new in exempt):
                warns.append('WARN obj_base_exempt: %s exempted via OBJ_BASE_OK' % label)
            else:
                fails.append('FAIL obj_unknown_base_id: %s bases on unknown stock id %r' % (label, orig))
    return fails, warns, checked


def _read_note_text(path, m):
    parts = []
    if m is not None:
        j = m.read('war3map.j')
        if j:
            parts.append(j.decode('utf-8', 'replace'))
    d = os.path.dirname(os.path.abspath(path))
    for p in sorted(glob.glob(os.path.join(d, 'Design_Note*.md'))):
        try:
            parts.append(open(p, encoding='utf-8', errors='replace').read())
        except OSError:
            pass
    return '\n'.join(parts)


def check_path(path, stock_map=None):
    if stock_map is None:
        stock_map = load_stock_ids(stock_root())
    if not stock_map:
        return [], ['WATCH stock WC3 data not found (set WC3_STOCK_DATA) - base ids not validated'], 0
    files = {}
    m = None
    if os.path.isdir(path):
        for fname, *_ in SPECS:
            fp = os.path.join(path, fname)
            if os.path.isfile(fp):
                files[fname] = open(fp, 'rb').read()
    else:
        m, names = open_map(path)
        for fname, *_ in SPECS:
            if fname in names:
                raw = m.read(fname)
                if raw:
                    files[fname] = raw
    note = _read_note_text(path, m)
    return check_entries(files, stock_map, note)


def _pack_obj(ver, orig_entries, custom_entries, has_levels=False):
    b = bytearray(struct.pack('<i', ver))
    for tab_entries in (orig_entries, custom_entries):
        b += struct.pack('<i', len(tab_entries))
        for orig, new, mods in tab_entries:
            b += orig.encode('latin1') + (new.encode('latin1') if new else b'\0\0\0\0')
            if ver >= 3:
                b += struct.pack('<ii', 1, 0)  # 1 set, flag 0
            b += struct.pack('<i', len(mods))
            for fid, ty, lv, val in mods:
                b += fid.encode('latin1') + struct.pack('<i', ty)
                if has_levels:
                    b += struct.pack('<ii', lv, 0)
                if ty == 3:
                    b += val.encode('utf-8') + b'\0'
                elif ty == 0:
                    b += struct.pack('<i', int(val))
                else:
                    b += struct.pack('<f', float(val))
                b += b'\0\0\0\0'
    return bytes(b)


def selftest():
    stock = {
        'war3map.w3a': {'AHbz', 'ACsl'},
        'war3map.w3u': {'hfoo', 'Hamg'},
    }
    # 1. Valid custom ability & unit (v2)
    w3a_ok = _pack_obj(2, [], [('ACsl', 'A001', [('anam', 3, 0, 'Test Slow')])], has_levels=True)
    w3u_ok = _pack_obj(2, [('hfoo', '', [('uhpm', 0, 0, 500)])], [('Hamg', 'H001', [('unam', 3, 0, 'Arch')])], has_levels=False)
    f, w, n = check_entries({'war3map.w3a': w3a_ok, 'war3map.w3u': w3u_ok}, stock)
    assert not f and not w and n == 3, (f, w, n)

    # 2. Nonexistent ability base id -> FAIL (v2)
    w3a_bad = _pack_obj(2, [], [('AZZZ', 'A002', [('anam', 3, 0, 'Broken')])], has_levels=True)
    f, w, n = check_entries({'war3map.w3a': w3a_bad}, stock)
    assert len(f) == 1 and 'obj_unknown_base_id' in f[0] and 'AZZZ' in f[0], (f, w, n)

    # 3. Reforged v3 format nonexistent unit base id -> FAIL
    w3u_v3 = _pack_obj(3, [], [('hZZZ', 'u001', [('unam', 3, 0, 'BadUnit')])], has_levels=False)
    f, w, n = check_entries({'war3map.w3u': w3u_v3}, stock)
    assert len(f) == 1 and 'hZZZ' in f[0], (f, w, n)

    # 4. Exemption via OBJ_BASE_OK downgrades to WARN
    f, w, n = check_entries({'war3map.w3a': w3a_bad}, stock, 'OBJ_BASE_OK AZZZ :: verified patch id')
    assert not f and len(w) == 1 and 'obj_base_exempt' in w[0], (f, w, n)

    # 5. Live stock SLK check if installed
    sr = stock_root()
    if sr:
        sm = load_stock_ids(sr)
        assert 'AHbz' in sm.get('war3map.w3a', set()), 'stock abilitydata.slk missing AHbz'
        assert 'Hamg' in sm.get('war3map.w3u', set()), 'stock unitdata.slk missing Hamg'
        assert 'ZZZZ' not in sm.get('war3map.w3a', set())
    print('check_obj_base_ids selftest OK (stock=%s)' % ('yes' if sr else 'absent'))
    return 0


def main():
    args = sys.argv[1:]
    if '--selftest' in args:
        sys.exit(selftest())
    if not args:
        print(__doc__)
        sys.exit(2)
    sr = stock_root()
    sm = load_stock_ids(sr)
    rc = 0
    for path in args:
        fails, warns, checked = check_path(path, sm)
        for x in warns:
            print(x)
        for x in fails:
            print(x)
        if not sm:
            print('check_obj_base_ids %s: WATCH (stock data missing)' % path)
        else:
            status = 'FAIL' if fails else ('WARN' if warns else 'OK')
            print('check_obj_base_ids %s: %s (%d entries checked, %d FAIL, %d WARN)' % (path, status, checked, len(fails), len(warns)))
        if fails:
            rc = 1
    sys.exit(rc)


if __name__ == '__main__':
    main()
