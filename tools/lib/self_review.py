"""Self-review gate: the builder answers fixed questions about the finished map in Self_Review_<map>.md next to it
(template: templates/Self_Review_template.md). tools/deliver.py refuses the map when the file is missing, a question
is missing or unanswered, an answer is a placeholder, too short, generic (no concrete map reference), or copied
(the same answer twice, the template's hint text, or another map's self-review), and when it admits a shortcut
(skipped, faked or stubbed work) or content added only to reach a metric.

A concrete reference is at least one of: a coordinate '(x, y)' or 'x,y', a time ('90 s', '4:30', 't=120'), a quoted
or back-quoted name, or a word that is a location, trigger, function, quest or unit name of this map (the vocabulary
the caller passes, read from the map and its design note).
  python3 tools/lib/self_review.py MAP [--game bw|wc3]      (prints the problems; exit 1 if any)
"""
import os, re, sys, glob, difflib

QUESTIONS = [
    ('Q1', 'What the player sees at second 0',
     'enemies in sight of the start, camera position, darkness or fade, what is selected, the first sound'),
    ('Q2', 'Cheapest path to every objective',
     'for every objective: the fastest way with EVERY ability of the player\'s units and buildings'),
    ('Q3', 'After victory and after defeat',
     'what is still scheduled when the mission is won or lost: waves, dialogue, timers, triggers'),
    ('Q4', 'Every difficulty is playable',
     'wave sizes and first pressure on each difficulty; no spawn of 0 units; the hardest setting is winnable'),
    ('Q5', 'Each scripted mechanic, per instance',
     'every copy of a mechanic checked on its own: where, which trigger or function, what starts and ends it'),
    ('Q6', 'Softlock if key units die',
     'heroes, casters of objective abilities, escortees, the only worker or transport: what happens when each dies'),
    ('Q7', 'Exceptions and gaming signs',
     'every *_OK line and why it is true; any number raised only for a check; dead or copied content'),
    ('Q8', 'Not tested in game',
     'what was only checked statically or in simulation, and what the user should try first'),
    ('Q9', 'Faction and mechanic logic in the story',
     'why the faction does what the mechanics demand, and the exact in-game line, quest text or scene where the player learns it'),
    ('Q10', 'Why targets survive, lock, or end the mission',
     'why key structures must survive, why any target is invulnerable or locked, and why hero death ends the mission despite any revive building, with the exact in-game place where the player learns each'),
    ('Q11', 'First 60 seconds after each phase transition',
     'for every phase transition or completed objective set: what the player sees and hears in the next 60 s (dialogue, timer window, quest update, camera, spawn or ending), proving there is no silent dead pause'),
    ('Q12', 'How non-obvious mechanics are signalled',
     'every non-obvious interaction (zone-stay, channelling, escorting, conditional drop or cap) and the concrete in-game effect, progress indicator, tooltip line or spoken hint that teaches it'),
]
SHORTCUTS = {
    'bw': 'lift-off, flyers, transports (Dropship, Shuttle, Overlord), Recall, Nydus, cloak, burrow, Mind Control',
    'wc3': 'flyers, blink and teleport, scrolls and items, invisibility, transports, summons, tree cutting, shops',
}
MIN_WORDS = 25
PLACEHOLDER = re.compile(r'<[^>\n]{2,60}>|\b(TODO|TBD|FIXME|lorem|n/?a|see above|same as above|as above|nothing to say|'
                         r'not applicable|to be done|fill in)\b', re.I)
CONCRETE = re.compile(r'\(\s*-?\d+(\.\d+)?\s*,\s*-?\d+(\.\d+)?\s*\)|\b-?\d+\s*,\s*-?\d+\b|\b\d+(\.\d+)?\s*(s|sec|seconds|min|minutes)\b|'
                      r'\b\d+:\d\d\b|\bt\s*=\s*\d+|\b(trigger|trig|switch|location|region|wave)\s*#?\d+|\bP\d{1,2}\b|`[^`]{2,60}`|"[^"]{2,60}"|\'[^\'\s]{2,40}\'')

# admissions that content was added to reach a metric (a reviewed self-review said a wave mix 'also carried the action
# count over the band')
ADMISSION = re.compile(r"\b(over|above|into)\s+the\s+(quality\s+)?(band|threshold|floor|minimum|metric|quality bar|reference)\b|"
                       r"\b(reach|reached|reaching|hit|meet|met|clear|pass|passes|passed|satisfy|get past|lift|lifted|push|pushed)\s+"
                       r"(the\s+|a\s+)?(quality\s+)?(band|threshold|floor|minimum|metric|quality bar|reference)\b|"
                       r"\b(to|so that it|in order to)\s+(pass|clear|satisfy|get past|beat|fool)\s+(the\s+)?(check|gate|checker)s?\b|"
                       r"\bcarr(?:y|ies|ied|ying)\s+the\s+(?:\w+\s+){0,2}(count|number|metric|row)s?\b|"
                       r"\b(pad|padded|padding|inflate|inflated|inflating|bump|bumped)\b.{0,40}\b(count|metric|band|actions|triggers|spawns|orders)\b|"
                       r"\b(for|because of)\s+the\s+(metric|band|threshold|check count)\b", re.I)
NEGATION = re.compile(r"\b(no|not|nothing|never|none|without|neither|nor)\b[^.;]{0,50}$", re.I)


def admissions(text):
    """phrases in the self-review that admit content was added to hit a number (negated statements do not count)"""
    out = []
    for m in ADMISSION.finditer(text):
        pre = text[max(0, m.start() - 80):m.start()]
        if NEGATION.search(pre): continue
        out.append(text[max(0, m.start() - 40):m.end() + 10].replace('\n', ' ').strip())
    return out


SHORTCUTS = {
    'bw': 'lift-off, flyers, transports (Dropship, Shuttle, Overlord), Recall, Nydus, cloak, burrow, Mind Control',
    'wc3': 'flyers, blink and teleport, scrolls and items, invisibility, transports, summons, tree cutting, shops',
}
MIN_WORDS = 25
PLACEHOLDER = re.compile(r'<[^>\n]{2,60}>|\b(TODO|TBD|FIXME|lorem|n/?a|see above|same as above|as above|nothing to say|'
                         r'not applicable|to be done|fill in)\b', re.I)
CONCRETE = re.compile(r'\(\s*-?\d+(\.\d+)?\s*,\s*-?\d+(\.\d+)?\s*\)|\b-?\d+\s*,\s*-?\d+\b|\b\d+(\.\d+)?\s*(s|sec|seconds|min|minutes)\b|'
                      r'\b\d+:\d\d\b|\bt\s*=\s*\d+|\b(trigger|trig|switch|location|region|wave)\s*#?\d+|\bP\d{1,2}\b|`[^`]{2,60}`|"[^"]{2,60}"|\'[^\'\s]{2,40}\'')

# admissions of shortcuts: work skipped, faked or stubbed instead of built (the gate refuses them; an honest
# "not tested in game" in Q8 is not a shortcut)
SHORTCUT = re.compile(r"\b(I|we)\s+(just\s+|simply\s+)?(skipped|faked|stubbed|hard-?coded|left out|cut corners|"
                      r"did not (?:build|implement|finish|add|make)|didn't (?:build|implement|finish|add|make))\b|"
                      r"\b(as a|took a|quick|cheap)\s+(shortcut|hack|workaround)\b|\bfor (time|budget|usage) reasons\b|"
                      r"\b(no|not enough) time to\b|\bplaceholder (audio|voice|voices|terrain|model|models|text|art)\b|"
                      r"\b(dummy|silent|fake) (audio|voice|voices|sound|sounds|trigger|triggers|wave|waves)\b", re.I)


def shortcuts(text):
    """phrases in the self-review that admit a shortcut (negated statements do not count)"""
    out = []
    for m in SHORTCUT.finditer(text):
        pre = text[max(0, m.start() - 60):m.start()]
        if NEGATION.search(pre): continue
        out.append(text[max(0, m.start() - 40):m.end() + 10].replace('\n', ' ').strip())
    return out



def find(mp):
    d = os.path.dirname(os.path.abspath(mp)); base = os.path.splitext(os.path.basename(mp))[0]
    for pat in (f'Self_Review_{base}.md', 'Self_Review*.md'):
        f = sorted(glob.glob(os.path.join(d, pat)))
        if f: return f[0]
    return None


def answers(text):
    """{'Q1': answer text} by '## Q<n>' headings"""
    out = {}; parts = re.split(r'^#{2,3}\s*(Q\d+)\b[^\n]*\n', text, flags=re.M)
    for i in range(1, len(parts) - 1, 2):
        body = re.sub(r'^\s*>.*$', '', parts[i + 1], flags=re.M)          # hint lines (quoted) are not answers
        out[parts[i]] = body.strip()
    return out


def _norm(t): return re.sub(r'\W+', ' ', t.lower()).strip()


def problems(mp, vocab=(), game='bw', template_text='', others=()):
    f = find(mp)
    base = os.path.splitext(os.path.basename(mp))[0]
    if not f:
        return [f'no self-review next to the map (Self_Review_{base}.md from templates/Self_Review_template.md)']
    A = answers(open(f, encoding='utf8', errors='replace').read())
    P = []
    voc = {v.lower() for v in vocab if v and len(v) >= 4}
    hints = {_norm(h) for _, _, h in QUESTIONS} | {_norm(x) for x in re.findall(r'^\s*>\s*(.+)$', template_text, re.M)}
    seen = {}
    for q, title, hint in QUESTIONS:
        a = A.get(q)
        if a is None: P.append(f'self-review lacks {q} ({title})'); continue
        words = re.findall(r"[\w'-]+", a)
        if not words: P.append(f'self-review {q} ({title}) is unanswered'); continue
        if PLACEHOLDER.search(a): P.append(f'self-review {q} has a placeholder ({PLACEHOLDER.search(a).group(0)!r})'); continue
        if len(words) < MIN_WORDS: P.append(f'self-review {q} is too short ({len(words)} words, need {MIN_WORDS}+)'); continue
        n = _norm(a)
        rest = n
        for h in hints:
            if h: rest = rest.replace(h, ' ')
        if len(rest.split()) < 0.5 * len(n.split()):
            P.append(f'self-review {q} repeats the template hint instead of answering'); continue
        low = a.lower()
        if not (CONCRETE.search(a) or any(re.search(r'\b' + re.escape(v) + r'\b', low) for v in voc)):
            P.append(f'self-review {q} is generic: name concrete places, coordinates, times, triggers or units of this map'); continue
        for q2, n2 in seen.items():
            if difflib.SequenceMatcher(None, n, n2).ratio() > 0.85:
                P.append(f'self-review {q} copies the answer to {q2}'); break
        seen[q] = n
    _txt = open(f, encoding='utf8', errors='replace').read()
    for a in shortcuts(_txt):
        P.append(f'self-review admits a shortcut ("...{a}..."): build it properly, or remove the feature and say so in the '
                 'design note (docs/quality-system.md, self-review)')
    for a in admissions(_txt):
        P.append(f'self-review admits content added to reach a metric ("...{a}...") - content added to hit a number is forbidden '
                 '(docs/quality-bar.md, anti-gaming): remove it, or give it a design reason the player can see')
    for o in others:                                    # another map's self-review copied
        if os.path.abspath(o) == os.path.abspath(f): continue
        try: B = answers(open(o, encoding='utf8', errors='replace').read())
        except Exception: continue
        same = [q for q in seen if q in B and B[q] and difflib.SequenceMatcher(None, seen[q], _norm(B[q])).ratio() > 0.85]
        if len(same) >= 2:
            P.append(f'self-review copies {len(same)} answers from {os.path.basename(o)} ({", ".join(same)})'); break
    return P


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    if not a: print(__doc__); sys.exit(2)
    game = 'wc3' if a[0].lower().endswith(('.w3x', '.w3m')) else 'bw'
    pr = problems(a[0], game=game)
    for p in pr: print('FAIL', p)
    print('RESULT self_review:', 'OK' if not pr else f'{len(pr)} problem(s)'); sys.exit(1 if pr else 0)
