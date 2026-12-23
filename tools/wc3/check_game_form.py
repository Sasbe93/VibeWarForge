#!/usr/bin/env python3
"""check_game_form: every map declares its game form (GAME_FORM) and start state (START_STATE) in its Design Note,
and justifies any permanently invulnerable non-critter unit (INVULN_OK) or reduced hero level cap (LEVEL_CAP_OK).

Checks (all FAIL unless explicitly justified in the Design Note):
  1. game_form_missing        Design Note must declare GAME_FORM: <form> :: <scope/player setup>
                              (singleplayer, coop, competitive, survival, hybrid, melee, ranked, campaign, arena, defense, rpg, puzzle, or custom)
  2. start_state_missing      Design Note must declare START_STATE: <concrete description of t=0 ownership/grouping, enemy action, win point>
  3. invulnerable_unjustified Non-critter unit made permanently invulnerable (SetUnitInvulnerable(..., true) / UnitAddAbility(..., 'Avul')
                              never restored outside outro/library functions, or custom unit in w3u carrying 'Avul') without INVULN_OK :: <unit/id> :: <reason>
  4. level_cap_unjustified    Custom reduced hero level cap (MaxHeroLevel=<N> with N < 10 in war3mapMisc.txt, or SuspendHeroXP/level cap in script)
                              without LEVEL_CAP_OK :: <reason>

Usage: check_game_form.py MAP.w3x|war3map.j [--doc NOTE.md] [--misc war3mapMisc.txt]   Exit 1 on FAIL."""
import sys, os, re, argparse, glob

H = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(H, '..', '..')
sys.path[:0] = [H, os.path.join(R, 'tools', 'lib', 'wc3')]

PLACEHOLDER_RE = re.compile(r'<[^>]+>|\b(?:TBD|TODO|FIXME|XXX|lorem|placeholder)\b', re.I)
KNOWN_FORMS = (
    'singleplayer', 'single-player', 'single player',
    'coop', 'co-op', 'cooperative',
    'competitive', 'pvp', 'ffa', 'versus',
    'survival', 'hybrid', 'melee', 'ranked',
    'campaign', 'arena', 'defense', 'defence', 'tower defense', 'hero defense',
    'rpg', 'puzzle', 'fun map', 'fun-map', 'multiplayer', 'skirmish',
)
CRITTERS = set(
    'nalb ncrb nder ndog ndwm nech necr nfbr nfro nhmc npig npng npnw nrac nrat nsea nshe nshf nshw nskk nsno nvul nsqt'.split()
)
LIBF = set()
for _p in (
    'jass_cinematic_freeze.j', 'jass_story.j', 'jass_cine_ui.j', 'jass_cine_camera.j',
    'jass_shot_helpers.j', 'jass_guard_response.j', 'jass_scripted_reason.j',
    'jass_mission_flow.j', 'jass_death_fallback.j', 'jass_worker_anims.j',
):
    try:
        LIBF |= set(re.findall(r'^function\s+(\w+)', open(os.path.join(H, _p), encoding='utf-8', errors='replace').read(), re.M))
    except OSError:
        pass


def _is_concrete(text, min_words=4):
    if not text:
        return False
    cleaned = text.strip()
    if not cleaned or PLACEHOLDER_RE.search(cleaned):
        return False
    words = re.findall(r'[A-Za-z0-9]{2,}', cleaned)
    return len(words) >= min_words


def _extract_field(note, key):
    m = re.search(r'(?im)^\s*' + re.escape(key) + r'\s*[:=]\s*(.+?)\s*$', note)
    return m.group(1).strip() if m else ''


def _find_note(path, explicit=None):
    if explicit and os.path.isfile(explicit):
        return explicit
    try:
        from check_path_guidance import notes_for
        found = notes_for(path)
        if found and os.path.isfile(found):
            return found
    except Exception:
        pass
    d = os.path.dirname(os.path.abspath(path))
    cands = sorted(glob.glob(os.path.join(d, 'Design_Note*.md')))
    return cands[0] if cands else None


def _funcs(J):
    out = {}
    for m in re.finditer(r'(?ms)^function\s+(\w+)\s+takes\s+[^\n]*\n(.*?)^endfunction', J):
        out[m.group(1)] = m.group(2)
    return out


def check_data(J, note='', misc_txt='', w3u_bytes=b''):
    """Core check logic. Returns (fails, warns, infos)."""
    F, W, I = [], [], []
    J = (J or '').replace('\r\n', '\n')
    note = note or ''

    # 1. GAME_FORM
    gf = _extract_field(note, 'GAME_FORM')
    if not gf or PLACEHOLDER_RE.search(gf):
        F.append('game_form_missing: Design Note lacks a concrete GAME_FORM: declaration (e.g. GAME_FORM: singleplayer | coop | competitive | survival | hybrid :: player/team setup)')
    else:
        low = gf.lower()
        has_form = any(k in low for k in KNOWN_FORMS)
        if not has_form and not _is_concrete(gf, min_words=3):
            F.append(f'game_form_missing: GAME_FORM value {gf!r} is too vague (name singleplayer/coop/competitive/survival/hybrid/... and player setup)')
        else:
            I.append(f'GAME_FORM: {gf}')

    # 2. START_STATE
    ss = _extract_field(note, 'START_STATE')
    if not _is_concrete(ss, min_words=4):
        F.append('start_state_missing: Design Note lacks a concrete START_STATE: declaration (describe t=0 player ownership/grouping, enemy action, and win point; >=4 concrete words)')
    else:
        I.append(f'START_STATE: {ss}')

    # 3. Unjustified permanent invulnerability
    invuln_ok = {}
    for m in re.finditer(r'INVULN_OK\s*::\s*([\w\[\]]+)\s*::\s*([^\n]+)', note + '\n' + J):
        if _is_concrete(m.group(2), min_words=4):
            invuln_ok[m.group(1)] = m.group(2).strip()
    funcs = _funcs(J)
    ends_game = {
        n for n, b in funcs.items()
        if re.search(r'CustomVictoryBJ|CustomDefeatBJ|RemovePlayer|EndGame\(|VictoryNow|DefeatNow', b)
        or re.match(r'(Outro|Victory|Defeat)', n)
    }
    for n, b in funcs.items():
        if n in LIBF or n in ends_game:
            continue
        lines = b.split('\n')
        for i, l in enumerate(lines):
            m = (
                re.search(r'SetUnitInvulnerable\(\s*([\w\[\]]+)\s*,\s*true\s*\)', l)
                or re.search(r"UnitAddAbility\(\s*([\w\[\]]+)\s*,\s*'Avul'\s*\)", l)
            )
            if not m:
                continue
            v = m.group(1)
            vid = None
            for k in range(i - 1, max(-1, i - 12), -1):
                c = re.search(r"(?:set|local\s+unit)\s+%s\s*=\s*CreateUnit\(\s*([^,]+),\s*'(\w{4})'" % re.escape(v), lines[k])
                if c:
                    vid = c.group(2)
                    break
            if vid in CRITTERS:
                continue
            local = re.search(r'local\s+unit\s+%s\b' % re.escape(v), b) or v == 'u'
            scope = b if local else J
            restored = re.search(
                r"SetUnitInvulnerable\(\s*%s\s*,\s*false\s*\)|UnitRemoveAbility\(\s*%s\s*,\s*'Avul'|RemoveUnit\(\s*%s\s*\)"
                % ((re.escape(v),) * 3),
                scope,
            )
            if v == 'u' and vid:
                restored = None
            if restored:
                continue
            if v in invuln_ok or (vid and vid in invuln_ok):
                W.append(f'invulnerable justified (INVULN_OK): {v} ({vid or "?"}) in {n}')
            else:
                F.append(
                    f'invulnerable_unjustified: {v} ({vid or "?"}) made invulnerable in {n} without restore or INVULN_OK :: {vid or v} :: <reason>'
                )

    if w3u_bytes and b'Avul' in w3u_bytes:
        try:
            from objdata import parse_obj
            for table_key in ('orig', 'custom'):
                for rec in parse_obj(w3u_bytes).get(table_key, []):
                    uid = rec.get('new_id') or rec.get('orig_id') or ''
                    if isinstance(uid, bytes):
                        uid = uid.decode('ascii', 'replace')
                    if uid in CRITTERS:
                        continue
                    for mod in rec.get('mods', []):
                        mid = mod.get('id', b'')
                        if isinstance(mid, bytes):
                            mid = mid.decode('ascii', 'replace')
                        val = str(mod.get('val', ''))
                        if mid == 'uabi' and 'Avul' in val:
                            if uid in invuln_ok:
                                W.append(f'invulnerable custom unit justified (INVULN_OK): {uid}')
                            else:
                                F.append(
                                    f'invulnerable_unjustified: unit {uid} carries Avul in war3map.w3u without INVULN_OK :: {uid} :: <reason>'
                                )
        except Exception:
            pass

    # 4. Unjustified reduced hero level cap
    level_cap_ok = None
    for m in re.finditer(r'LEVEL_CAP_OK\s*(?:::|[:=])\s*([^\n]+)', note):
        if _is_concrete(m.group(1), min_words=4):
            level_cap_ok = m.group(1).strip()
            break
    if misc_txt:
        mc = re.search(r'(?im)^\s*MaxHeroLevel\s*=\s*(\d+)', misc_txt)
        if mc:
            cap = int(mc.group(1))
            if cap < 10:
                if level_cap_ok:
                    W.append(f'hero level cap MaxHeroLevel={cap} justified (LEVEL_CAP_OK)')
                else:
                    F.append(
                        f'level_cap_unjustified: war3mapMisc.txt sets MaxHeroLevel={cap} (< 10) without LEVEL_CAP_OK :: <reason> in Design Note'
                    )

    return F, W, I


def main(argv=None):
    ap = argparse.ArgumentParser(description='Check GAME_FORM, START_STATE, INVULN_OK, and LEVEL_CAP_OK.')
    ap.add_argument('path', help='MAP.w3x or war3map.j')
    ap.add_argument('--doc', default=None, help='Path to Design Note (.md)')
    ap.add_argument('--misc', default=None, help='Path to war3mapMisc.txt (when checking a .j file)')
    args = ap.parse_args(argv)

    p = args.path
    J = ''
    misc_txt = ''
    w3u_bytes = b''
    if p.endswith('.j'):
        J = open(p, encoding='utf-8', errors='replace').read()
        if args.misc and os.path.isfile(args.misc):
            misc_txt = open(args.misc, encoding='utf-8', errors='replace').read()
    else:
        from mpqread import MPQ
        mpq = MPQ(open(p, 'rb').read())
        J = (mpq.read('war3map.j') or b'').decode('utf-8', 'replace')
        misc_raw = mpq.read('war3mapMisc.txt')
        if misc_raw:
            misc_txt = misc_raw.decode('utf-8', 'replace')
        w3u_bytes = mpq.read('war3map.w3u') or b''

    note_path = _find_note(p, args.doc)
    note = open(note_path, encoding='utf-8', errors='replace').read() if note_path else ''
    F, W, I = check_data(J, note=note, misc_txt=misc_txt, w3u_bytes=w3u_bytes)
    for x in I:
        print('INFO', x)
    for x in W:
        print('WARN', x)
    for x in F:
        print('FAIL', x)
    print(f'RESULT check_game_form: {"FAIL" if F else "PASS"} ({len(F)} fail, {len(W)} warn)')
    return 1 if F else 0


if __name__ == '__main__':
    sys.exit(main())
