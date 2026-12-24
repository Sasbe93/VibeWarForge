#!/usr/bin/env python3
"""check_mp_quest_log: multiplayer custom maps explain themselves in the quest log (issue #24).

Players of multiplayer custom maps (MOBA, coop, competitive, survival and other fun-map variants) look up the
rules in the quest log (F9). For maps whose Design Note declares such a game form, the quest log must contain:
  mp_quest_victory    a quest / quest requirement whose title, description or requirement text states the victory
                      condition (mentions victory / win / goal / survive ...). None found -> WARN (keyword match is
                      heuristic; a victory condition worded without these words would be a false alarm).
  mp_quest_feature    one info quest entry per declared special feature. Features are declared in the Design Note as
                      'SPECIAL_FEATURES: <name>; <name>' (or one 'SPECIAL_FEATURE: <name>' line each). A feature counts
                      as explained when all words of its name appear in one quest entry. Missing -> WARN (the match is
                      heuristic). No SPECIAL_FEATURES declared -> WARN mp_quest_features_undeclared, because the check
                      cannot tell which features exist.
  mp_quest_credits    when credits are declared (a 'CREDITS:' line or a '## Credits' section in the Design Note, or a
                      credits mention in war3map.j), a quest entry titled or describing credits. Missing -> WARN.
Scope: applies only when GAME_FORM (Design Note) names a multiplayer custom / fun-map form (coop, competitive, pvp, ffa,
versus, survival, hybrid, arena, defense, rpg, moba, fun map, multiplayer, minigame, party). Campaign, singleplayer,
melee, ranked and skirmish maps are skipped (campaign missions keep story objectives). Test maps (ChapterTest /
TriggerTest / *Test*) are skipped. Without a GAME_FORM declaration the check is skipped (check_game_form reports that).
Quest entries are read from war3map.j: CreateQuest + QuestSetTitle / QuestSetDescription / CreateQuestItemBJ /
QuestItemSetDescription, and CreateQuestBJ(type, title, description, icon). TRIGSTR_ refs are resolved via war3map.wts.
Usage: check_mp_quest_log.py MAP.w3x|war3map.j [--doc NOTE.md] [...]   |   check_mp_quest_log.py --selftest
Exit code is always 0 unless usage is wrong: findings are WARNs for review, they never block delivery."""
import glob
import os
import re
import sys

H = os.path.dirname(os.path.abspath(__file__))
R = os.path.abspath(os.path.join(H, '..', '..'))
sys.path[:0] = [H, os.path.join(R, 'tools', 'lib', 'wc3')]

MP_FORMS = ('coop', 'co-op', 'cooperative', 'competitive', 'pvp', 'ffa', 'versus', 'survival', 'hybrid', 'arena',
            'defense', 'defence', 'rpg', 'moba', 'aos', 'fun map', 'fun-map', 'funmap', 'multiplayer', 'multi-player',
            'minigame', 'mini-game', 'party')
NON_MP_FORMS = ('campaign', 'singleplayer', 'single-player', 'single player')
VICTORY_RE = re.compile(r'\b(?:victory|victories|victor\w*|win|wins|winning|winner\w*|goal|survive\w*|last\s+(?:team|player|one)\s+standing)\b', re.I)
CREDITS_RE = re.compile(r'\bcredits?\b', re.I)
STOP = set('the a an and or of to in on for with'.split())


def _field(note, key):
    return [m.group(1).strip() for m in re.finditer(r'(?im)^\s*' + re.escape(key) + r'\s*[:=]\s*(.+?)\s*$', note)]


def find_note(path, explicit=None):
    if explicit and os.path.isfile(explicit):
        return explicit
    d = os.path.dirname(os.path.abspath(path))
    b = os.path.splitext(os.path.basename(path))[0]
    for c in (f'Design_Note_{b}.md', 'Design_Note.md'):
        if os.path.exists(os.path.join(d, c)):
            return os.path.join(d, c)
    cands = sorted(glob.glob(os.path.join(d, 'Design_Note*.md')))
    return cands[0] if cands else None


def scope(note, basename=''):
    """Return (applies, reason)."""
    if re.search(r'(ChapterTest|TriggerTest|Test)\b', os.path.splitext(basename)[0]):
        return False, 'test map'
    gf = _field(note, 'GAME_FORM')
    if not gf:
        return False, 'no GAME_FORM declaration'
    form = gf[0].split('::')[0].lower()
    if any(k in form for k in NON_MP_FORMS):
        return False, 'campaign/singleplayer game form'
    if re.search(r'\b(?:melee|ranked|skirmish)\b', form) and not any(k in form for k in ('fun', 'custom')):
        return False, 'melee/ranked game form'
    if any(k in form for k in MP_FORMS):
        return True, 'multiplayer custom map'
    return False, 'game form not recognised as multiplayer custom map'


def _wts(wts):
    try:
        from mapstrings import parse_wts
        return parse_wts(wts) if wts else {}
    except Exception:
        return {}


def _resolve(s, tab):
    m = re.fullmatch(r'TRIGSTR_0*(\d+)', s.strip())
    if m:
        return tab.get(int(m.group(1)), '') or ''
    return s


def _unesc(s):
    return s.replace('\\n', ' ').replace('|n', ' ')


STR = r'"((?:[^"\\]|\\.)*)"'


def quest_entries(J, wts=b''):
    """List of quest-log entries, each a string (title + description + requirement lines)."""
    tab = _wts(wts)
    entries = {}
    order = []
    item_owner = {}

    def add(q, text):
        if q not in entries:
            entries[q] = []
            order.append(q)
        if text:
            entries[q].append(_unesc(_resolve(text, tab)))

    for line in J.splitlines():
        m = re.search(r'set\s+(\w+)\s*=\s*CreateQuest(?:BJ)?\(\s*(bj_QUESTTYPE_\w+)?\s*,?\s*' + STR + r'?\s*,?\s*' + STR + '?', line)
        if m:
            q = m.group(1)
            add(q, '')
            if 'BJ' in line.split('=')[1].split('(')[0]:
                add(q, m.group(3) or '')
                add(q, m.group(4) or '')
            continue
        m = re.search(r'\b(?:QuestSetTitle|QuestSetDescription)\(\s*(\w+)\s*,\s*' + STR, line)
        if m:
            add(m.group(1), m.group(2))
            continue
        m = re.search(r'set\s+(\w+)\s*=\s*CreateQuestItemBJ\(\s*(\w+)\s*,\s*' + STR, line)
        if m:
            item_owner[m.group(1)] = m.group(2)
            add(m.group(2), m.group(3))
            continue
        m = re.search(r'\bCreateQuestItemBJ\(\s*(\w+)\s*,\s*' + STR, line)
        if m:
            add(m.group(1), m.group(2))
            continue
        m = re.search(r'\bQuestItemSetDescription\(\s*(\w+)\s*,\s*' + STR, line)
        if m:
            add(item_owner.get(m.group(1), m.group(1)), m.group(2))
    return [' | '.join(entries[q]) for q in order]


def declared_features(note):
    feats = []
    for v in _field(note, 'SPECIAL_FEATURES'):
        if v.startswith('<'):
            continue
        feats += [f.strip() for f in re.split(r';|,', v) if f.strip()]
    for v in _field(note, 'SPECIAL_FEATURE'):
        if not v.startswith('<'):
            feats.append(v.split('::')[0].strip())
    return feats


def credits_declared(note, J):
    for v in _field(note, 'CREDITS'):
        if not v.startswith('<'):
            return True
    if re.search(r'(?im)^#+\s*credits\b', note):
        return True
    return bool(re.search(r'(?im)^\s*//.*\bcredits\b', J))


def _words(s):
    return [w for w in re.findall(r'[a-z0-9]+', s.lower()) if w not in STOP]


def check_texts(J, note, wts=b'', basename=''):
    applies, why = scope(note, basename)
    if not applies:
        return [], [], ['SKIP ' + why]
    F, W, I = [], [], []
    entries = quest_entries(J, wts)
    I.append('%d quest log entry(ies)' % len(entries))
    if not any(VICTORY_RE.search(e) for e in entries):
        W.append('mp_quest_victory: no quest log entry states the victory condition (multiplayer custom maps explain how to win in the quest log)')
    feats = declared_features(note)
    if not feats:
        W.append('mp_quest_features_undeclared: Design Note declares no SPECIAL_FEATURES; list every special feature so the quest log can be checked for an explanation of each')
    for f in feats:
        fw = _words(f)
        if not fw or not any(all(w in _words(e) for w in fw) for e in entries):
            W.append('mp_quest_feature: declared special feature %r has no quest log entry explaining it' % f)
    if credits_declared(note, J):
        if not any(CREDITS_RE.search(e) for e in entries):
            W.append('mp_quest_credits: credits are declared but no quest log entry lists them')
    return F, W, I


def check_path(path, doc=None):
    if path.lower().endswith('.j'):
        J, wts = open(path, encoding='utf8', errors='replace').read(), b''
    else:
        from mpqread import MPQ
        m = MPQ(open(path, 'rb').read())
        J = (m.read('war3map.j') or m.read('scripts\\war3map.j') or b'').decode('utf8', 'replace')
        wts = m.read('war3map.wts') or b''
    nf = find_note(path, doc)
    note = open(nf, encoding='utf8', errors='replace').read() if nf else ''
    return check_texts(J, note, wts, os.path.basename(path))


GOOD_J = '''function InitQuests takes nothing returns nothing
    set q1 = CreateQuest()
    call QuestSetTitle(q1, "How to win")
    call QuestSetDescription(q1, "Victory: destroy the enemy core.")
    set q2 = CreateQuest()
    call QuestSetTitle(q2, "Hero draft")
    call QuestSetDescription(q2, "Each player picks one hero at the start.")
    set q3 = CreateQuest()
    call QuestSetTitle(q3, "Income")
    call QuestSetDescription(q3, "You gain gold over time.")
    set q4 = CreateQuest()
    call QuestSetTitle(q4, "Credits")
    call QuestSetDescription(q4, "Map design and scripting.")
endfunction
'''


def selftest():
    note = 'GAME_FORM: competitive :: 2 teams of 3\nSPECIAL_FEATURES: hero draft; income\n## Credits\nSomeone\n'
    F, W, I = check_texts(GOOD_J, note)
    assert not F and not W, (F, W)
    bad = GOOD_J.replace('Victory: destroy the enemy core.', 'Destroy the enemy core.').replace('How to win', 'Rules')
    F, W, I = check_texts(bad, note)
    assert not F and any('mp_quest_victory' in w for w in W), (F, W)
    F, W, I = check_texts(GOOD_J.replace('"Hero draft"', '"Choosing"').replace('picks one hero', 'picks one unit'), note)
    assert not F and any('hero draft' in w for w in W), (F, W)
    F, W, I = check_texts(GOOD_J.replace('"Credits"', '"Thanks"'), note)
    assert not F and any('mp_quest_credits' in w for w in W), (F, W)
    F, W, I = check_texts(GOOD_J, 'GAME_FORM: coop :: 4 players\n')
    assert not F and any('features_undeclared' in w for w in W), (F, W)
    for gf in ('campaign :: chapter 2', 'singleplayer :: 1 player', 'melee :: 1v1', 'ranked :: 1v1'):
        F, W, I = check_texts('', 'GAME_FORM: ' + gf + '\n')
        assert not F and not W and I[0].startswith('SKIP'), (gf, F, W, I)
    F, W, I = check_texts(bad, note, basename='Arena_TriggerTest.w3x')
    assert not F and I[0].startswith('SKIP'), (F, I)
    F, W, I = check_texts('', '')
    assert not F and not W and I[0].startswith('SKIP'), I
    # BJ form and requirement line
    bj = 'set q1 = CreateQuestBJ(bj_QUESTTYPE_OPT_DISCOVERED, "Rules", "Nothing here", "i")\ncall CreateQuestItemBJ(q1, "Win by surviving 20 waves")\n'
    F, W, I = check_texts(bj, 'GAME_FORM: survival :: 4 players\nSPECIAL_FEATURES: gold share\n')
    assert not F and any("'gold share'" in w for w in W), (F, W)
    print('RESULT check_mp_quest_log selftest: PASS (9 cases)')
    return 0


def main(argv):
    if '--selftest' in argv:
        return selftest()
    doc = None
    if '--doc' in argv:
        i = argv.index('--doc')
        doc = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    if not argv:
        print(__doc__)
        return 2
    for p in argv:
        F, W, I = check_path(p, doc)
        for w in W:
            print('WARN', w)
        for f in F:
            print('FAIL', f)
        print(os.path.basename(p), 'RESULT %s (%d FAIL, %d WARN) %s' % ('FAIL' if F else ('WARN' if W else 'OK'), len(F), len(W), '; '.join(I)))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
