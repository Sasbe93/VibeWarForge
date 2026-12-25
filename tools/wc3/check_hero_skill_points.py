#!/usr/bin/env python3
"""Hero skill progression check: every granted skill point must be spendable at the hero level that grants it.

Rule WC3-HERO-SKILL-POINT-PROGRESSION. For every hero type with a hero ability list (uhab) in war3map.w3u:
  - reads each kit ability's levels (alev), required hero level (arlv) and level skip (alsk) from war3map.w3a,
    falling back to the stock defaults of the base ability (ultimates 1/6/0, stock hero skills 3/1/2, others 1/1/0);
  - counts abilities the script pre-learns with SelectHeroSkill (literal ability ids; a pre-learned rank is treated as
    already learned, so the next rank needs its own required hero level);
  - reads the hero level cap from MaxHeroLevel (war3mapMisc.txt / war3mapSkin.txt), default 10;
  - assumes the normal one skill point per hero level, starting with one point at level 1.
It then searches every way the player could spend points. A level L is reported when, in EVERY such way, the hero
holds an unspent point at level L but no kit ability can be learned or upgraded at level L (the point is dead at that
level). Reported as WARN (heuristic: script-driven skill point changes, UnitModifySkillPoints / ModifyHeroSkillPoints,
and heroes starting above level 1 are not modelled).
Static limits: abilities learned through other means, per-hero script logic and variable ability ids are not traced.
Exemption: 'SKILL_POINT_OK <heroId> :: <reason>' in war3map.j or a Design_Note*.md next to the map.
Usage: check_hero_skill_points.py MAP.w3x [...]   |   check_hero_skill_points.py --selftest
Exit code is always 0 unless usage is wrong: findings are WARNs for review."""
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from w3common import open_map
from check_ability_balance import objs_lv
from check_hero_kit import defaults, val


def ranks(alev, arlv, alsk):
    return [arlv + i * alsk for i in range(max(1, alev))]


def dead_levels(kit, pre, cap):
    """kit: list of lists of required hero levels per rank. pre: pre-learned rank count per ability.
    Returns the levels that are dead whatever order the player spends points in."""
    n = len(kit)
    start = tuple(min(pre[i], len(kit[i])) for i in range(n))
    alive = set()
    seen = set()

    def end_states(state, pts, L):
        """states reachable by spending any number of points at level L"""
        out = []; stack = [(state, pts)]; done = set()
        while stack:
            st, p = stack.pop()
            if (st, p) in done:
                continue
            done.add((st, p)); out.append((st, p))
            if p > 0:
                for i in range(n):
                    if st[i] < len(kit[i]) and kit[i][st[i]] <= L:
                        ns = list(st); ns[i] += 1
                        stack.append((tuple(ns), p - 1))
        return out

    def walk(L, state, pts):
        if (L, state, pts) in seen:
            return
        seen.add((L, state, pts))
        for st, p in end_states(state, pts, L):
            stuck = p > 0 and not any(st[i] < len(kit[i]) and kit[i][st[i]] <= L for i in range(n))
            if not stuck:
                alive.add(L)
            if L < cap:
                walk(L + 1, st, p + 1)
    walk(1, start, 1)
    return [L for L in range(1, cap + 1) if L not in alive]


def check(f):
    m, names = open_map(f)
    j = m.read('war3map.j').decode('utf8', 'replace') if 'war3map.j' in names else ''
    d = os.path.dirname(os.path.abspath(f))
    notes = j + ''.join(open(p, encoding='utf8', errors='replace').read() for p in glob.glob(os.path.join(d, 'Design_Note*.md')))
    ex = set(re.findall(r'SKILL_POINT_OK\s+(\w{4})', notes))
    misc = ''.join(m.read(x).decode('utf8', 'replace') for x in names if x.lower() in ('war3mapmisc.txt', 'war3mapskin.txt'))
    mm = re.search(r'MaxHeroLevel\s*=\s*(\d+)', misc)
    cap = int(mm.group(1)) if mm else 10
    cap = max(1, min(cap, 25))
    W = []
    if 'war3map.w3u' not in names:
        print('%s RESULT OK (no w3u)' % f); return
    U = objs_lv(m.read('war3map.w3u'), False)
    A = objs_lv(m.read('war3map.w3a')) if 'war3map.w3a' in names else {}
    pre_ids = re.findall(r"SelectHeroSkill\s*\([^,]+,\s*'(\w{4})'\s*\)", j)
    for uid, (base, md) in sorted(U.items()):
        if 'uhab' not in md:
            continue
        kit_ids = [x.strip() for x in str(list(md['uhab'].values())[0]).split(',') if x.strip()]
        if not kit_ids:
            continue
        kit = []; pre = []
        for a in kit_ids:
            ab, amd = A.get(a, (a, {}))
            dl, dr, ds = defaults(ab)
            kit.append(ranks(val(amd, 'alev', dl), val(amd, 'arlv', dr), val(amd, 'alsk', ds)))
            pre.append(pre_ids.count(a))
        dead = dead_levels(kit, pre, cap)
        if dead:
            msg = ('hero_skill_point_dead: hero %s kit [%s]%s: at hero level %s a skill point is available but no ability '
                   'can be learned or upgraded (level requirements block every choice) - adjust required levels, pre-learned '
                   'abilities or granted points' % (uid, ','.join(kit_ids),
                   (' pre-learned [%s]' % ','.join(a for a in kit_ids if a in pre_ids)) if any(pre) else '',
                   ', '.join(map(str, dead))))
            W.append(msg + (' (SKILL_POINT_OK)' if uid in ex else ''))
        else:
            print('  hero %s skill progression OK (cap %d)' % (uid, cap))
    for w in W:
        print('  WARN', w)
    print('%s RESULT OK (%d WARN)' % (f, len(W)))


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
    tmp = tempfile.mkdtemp()
    classic = [(3, 1, 2)] * 3 + [(1, 6, 0)]
    def abil(aid, base, a):
        return (base, aid, {'alev': (0, a[0]), 'arlv': (0, a[1]), 'alsk': (0, a[2])})
    cases = []
    # classic kit, nothing pre-learned: fine
    cases.append(('classic', '', classic, [], True))
    # all three basics pre-learned at level 1: level 2 point dead
    cases.append(('prelearned', "function Init takes nothing returns nothing\ncall SelectHeroSkill(h, 'A001')\ncall SelectHeroSkill(h, 'A002')\ncall SelectHeroSkill(h, 'A003')\nendfunction\n", classic, [], False))
    # custom kit where every ability needs level 2 or more: level 1 dead
    cases.append(('late', '', [(1, 2, 0), (1, 3, 0)], [], False))
    ok = True
    for name, j, kit, _, good in cases:
        ids = ['A%03d' % (i + 1) for i in range(len(kit))]
        bases = ['AHtb', 'AHtb', 'AHtb', 'AHmt']
        w3a = w3([], [abil(i, bases[k], kit[k]) for k, i in enumerate(ids)], True)
        w3u = w3([], [('Hpal', 'H000', {'uhab': (3, ','.join(ids))})], False)
        p = os.path.join(tmp, name + '.w3x')
        mkmap(p, 'function main takes nothing returns nothing\nendfunction\n' + j, w3u, w3a)
        out = subprocess.run([sys.executable, os.path.abspath(__file__), p], capture_output=True, text=True).stdout
        got_good = 'hero_skill_point_dead' not in out
        print(('  ok   ' if got_good == good else '  FAIL ') + name)
        if got_good != good:
            ok = False; print(out)
    print('RESULT check_hero_skill_points selftest: %s' % ('PASS' if ok else 'FAIL'))
    return 0 if ok else 1


if __name__ == '__main__':
    if '--selftest' in sys.argv:
        sys.exit(selftest())
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(2)
    for f in sys.argv[1:]:
        check(f)
    sys.exit(0)
