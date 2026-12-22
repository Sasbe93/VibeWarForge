#!/usr/bin/env python3
"""Situational shop items and item drops: offered or dropped items must be usable and drop tables must avoid duplicates.

Sold items = w3u umki/usei on any unit type + AddItemToStock/AddItemToAllStock in war3map.j.
Dropped/given/placed items = CreateItem, UnitAddItemById, StoryGiveItem, StorySetDrop, StorySetBossDrop,
RandomDistAddItem, StoryPoolAdd, and preplaced item sets / item entities in war3mapUnits.doo.
 - dust (Dust of Appearance), gemt (Gem of True Seeing) -> need ENEMY invisible/burrowing units.
 - stwp (Town Portal) needs a town hall owned by Player 0 (placed or created).
 - swar (Sentry Wards) / tels (Goblin Night Scope): WARN only if the map has no enemy units at all.
 - duplicate_drop: FAIL if the same item id appears 2+ times across drop/loot sources unless justified with
   'DROP_REPEAT_OK <itemId> :: <reason>' (4+ words) in war3map.j or Design_Note*.md.
Usage: check_item_usefulness.py M.w3x [...] -> exit 1 on FAIL"""
import collections
import glob
import os
import re
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from w3common import open_map
from check_summon_food import objs

INVIS_UNITS = {
    'Obla', 'ushd', 'ucry', 'ugar', 'earc', 'esen', 'edry', 'Ewar', 'Edem', 'Nbrn',
    'hsor', 'nwgs', 'nnwr', 'nnws', 'Udre', 'hspt', 'nfrs', 'Oshd', 'nspr', 'nspd',
    'nsgt', 'npn1', 'nska', 'ngh1', 'ngh2', 'osw1', 'oswy', 'nbdr', 'nbdw', 'nwzr', 'nwzg',
}
INVIS_ABIL = {'AOwk', 'ANwk', 'Ashm', 'Sshm', 'Abur', 'Abu2', 'Abu3', 'Apiv', 'Aivs', 'AIvs', 'Agho', 'Aeth', 'Apsh', 'Aiv2'}
REVEAL = {'dust': 'Dust of Appearance', 'gemt': 'Gem of True Seeing'}
HALLS = {'htow', 'hkee', 'hcas', 'ogre', 'ostr', 'ofrt', 'unpl', 'unp1', 'unp2', 'etol', 'etoa', 'etoe'}
OK_WORD = re.compile(r"[A-Za-z][\w'-]+")

DROP_CALL_RE = re.compile(
    r"\b(?:CreateItem|UnitAddItemById|StoryGiveItem|StorySetDrop|StorySetBossDrop|"
    r"RandomDistAddItem|StoryPoolAdd)\w*\s*\([^\n]*?'(\w{4})'"
)


def units_owned_and_drops(b):
    """Parse war3mapUnits.doo for (unit_id, owner) and dropped item ids from item tables."""
    if not b or b[:4] != b'W3do':
        return [], []
    ver, sub, n = struct.unpack_from('<iii', b, 4)
    out = []
    drops = []
    o = 16
    for skin in (True, False):
        out, drops, o = [], [], 16
        try:
            for _ in range(n):
                uid = b[o:o+4].decode('latin1'); o += 4
                o += 4  # var
                o += 28  # xyz, angle, scale
                if skin and ver >= 8 and sub >= 11:
                    o += 4
                o += 1  # flags
                own = struct.unpack_from('<i', b, o)[0]; o += 4
                o += 10  # unk, hp, mp
                if ver >= 8:
                    o += 4  # dt
                ns = struct.unpack_from('<i', b, o)[0]; o += 4
                for _s in range(ns):
                    m = struct.unpack_from('<i', b, o)[0]; o += 4
                    for _i in range(m):
                        iid = b[o:o+4].decode('latin1')
                        if iid.strip('\0 '):
                            drops.append(iid)
                        o += 8
                o += 12  # gold, acq, hero level
                if ver >= 8:
                    o += 12
                ni = struct.unpack_from('<i', b, o)[0]; o += 4
                o += 8 * ni
                na = struct.unpack_from('<i', b, o)[0]; o += 4
                o += 12 * na
                rf = struct.unpack_from('<i', b, o)[0]; o += 4
                if rf == 0:
                    o += 4
                elif rf == 1:
                    o += 8
                elif rf == 2:
                    k = struct.unpack_from('<i', b, o)[0]; o += 4 + 8 * k
                o += 12
                out.append((uid, own))
            return out, drops
        except Exception:
            continue
    return [], []


def units_owned(b):
    """Backward-compatible helper returning [(unit_id, owner), ...]."""
    us, _ = units_owned_and_drops(b)
    return us


def _drop_exemptions(notes_text):
    out = {}
    for m in re.finditer(r'\bDROP_REPEAT_OK:?\s+(\w{4})\s*::\s*([^\n"]+)', notes_text or ''):
        reason = m.group(2).strip()
        if len(OK_WORD.findall(reason)) >= 4 and '<' not in reason:
            out[m.group(1)] = reason
    return out


def check_data(w3u, j, us, doo_drops=None, notes_text='', w3t=None):
    """Pure check over parsed map data. Returns (bad, warn, sold_sorted, inv_sorted)."""
    doo_drops = list(doo_drops or [])
    w3t = w3t or {}
    sold = set()
    for k, (o, mods) in w3u.items():
        for fid in ('umki', 'usei'):
            sold |= {x.strip() for x in str(mods.get(fid, '')).split(',') if x.strip()}
    sold |= set(re.findall(r"AddItemTo(?:All)?Stock\w*\([^,]*'(\w{4})'", j))
    sold |= set(re.findall(r"AddItemTo(?:All)?Stock\w*\(\s*'(\w{4})'", j))

    # Collect dropped/given/placed items (preserving counts for duplicate check)
    drop_list = list(doo_drops)
    for m in DROP_CALL_RE.finditer(j):
        iid = m.group(1)
        drop_list.append(iid)
    # Preplaced standalone item entities in war3mapUnits.doo (commonly non-unit ids registered in w3t or REVEAL)
    for u, p in us:
        if u in REVEAL or u in w3t:
            drop_list.append(u)

    def base_item(it):
        return w3t[it][0] if it in w3t else it

    def base(u):
        return w3u[u][0] if u in w3u else u

    def invis(u):
        if base(u) in INVIS_UNITS:
            return True
        ab = str(w3u.get(u, ('', {}))[1].get('uabi', '')) if u in w3u else ''
        return any(a.strip() in INVIS_ABIL for a in ab.split(','))

    enemy = [u for u, p in us if p not in (0, 15, 25) and p < 25]
    inv = sorted({u for u in enemy if invis(u)})
    bad, warn = [], []

    # Existing shop checks (kept intact)
    for it, nm in REVEAL.items():
        if it in sold and not inv:
            bad.append('%s (%s) sold but no enemy invisible/burrowing units' % (nm, it))
    if 'stwp' in sold and not any(base(u) in HALLS for u, p in us if p == 0):
        bad.append('Town Portal (stwp) sold but Player 0 has no town hall')
    for it in ('swar', 'tels'):
        if it in sold and not enemy:
            warn.append('%s sold but no enemy units' % it)

    # New: useless dropped/given/placed items
    dropped_set = set(drop_list)
    for it in sorted(dropped_set):
        bi = base_item(it)
        if bi in REVEAL and not inv:
            bad.append('useless_drop: %s (%s) dropped/placed but no enemy invisible/burrowing units' % (REVEAL[bi], it))
        if bi == 'stwp' and not any(base(u) in HALLS for u, p in us if p == 0):
            bad.append('useless_drop: Town Portal (%s) dropped/placed but Player 0 has no town hall' % it)

    # New: duplicate drops across drop tables / loot calls
    repeat_ok = _drop_exemptions(notes_text)
    counts = collections.Counter(drop_list)
    for it, cnt in sorted(counts.items()):
        if cnt < 2:
            continue
        if it in repeat_ok or base_item(it) in repeat_ok:
            why = repeat_ok.get(it) or repeat_ok.get(base_item(it))
            warn.append('duplicate_drop (DROP_REPEAT_OK): %s appears %d times in drop/loot sources - %s' % (it, cnt, why))
        else:
            bad.append('duplicate_drop: %s appears %d times in drop/loot sources (diversify drops or justify with DROP_REPEAT_OK %s :: <reason>)' % (it, cnt, it))

    return bad, warn, sorted(sold | dropped_set), inv


def check(f):
    m, names = open_map(f)
    j = m.read('war3map.j').decode('utf8', 'replace') if 'war3map.j' in names else ''
    w3u = objs(m.read('war3map.w3u'), False) if 'war3map.w3u' in names else {}
    w3t = objs(m.read('war3map.w3t'), False) if 'war3map.w3t' in names else {}
    notes = j
    for p in glob.glob(os.path.join(os.path.dirname(os.path.abspath(f)), 'Design_Note*.md')):
        notes += '\n' + open(p, encoding='utf8', errors='replace').read()
    us, doo_drops = units_owned_and_drops(m.read('war3mapUnits.doo')) if 'war3mapUnits.doo' in names else ([], [])
    us += [(u, int(p)) for p, u in re.findall(r"CreateUnit\w*\(\s*Player\((\d+)\)\s*,\s*'(\w{4})'", j)]
    us += [(u, 24) for u in re.findall(r"CreateUnit\w*\(\s*Player\(PLAYER_NEUTRAL_AGGRESSIVE\)\s*,\s*'(\w{4})'", j)]
    return check_data(w3u, j, us, doo_drops, notes, w3t)


if __name__ == '__main__':
    rc = 0
    for f in sys.argv[1:]:
        b, w, s, i = check(f)
        print(('FAIL ' if b else ('WARN ' if w else 'OK   ')) + f, 'items=', ','.join(s), 'enemy_invis=', ','.join(i) or '-')
        [print('   -', x) for x in b + w]
        rc |= bool(b)
    sys.exit(rc)
