#!/usr/bin/env python3
"""Campaign shop check.
Shops: neutral shops (Goblin Merchant ngme, Marketplace nmrk, Goblin Laboratory ngad, Mercenary camps are not item shops)
and race shops (Arcane Vault hvlt, Voodoo Lounge ovln, Tomb of Relics utom, Ancient of Wonders eden).
A shop is ACTIVE if placed (war3mapUnits.doo / CreateUnit in war3map.j) or, for race shops, buildable (its race's town hall
belongs to the user player Player(0) and the script does not SetPlayerTechMaxAllowed(...,'shop',0)).
An active shop passes only if its sell list is customised:
  a) war3map.w3u sets 'usei' (Items Sold) or 'umki' (Items Made) on that shop type (or the custom type derived from it), or
  b) war3map.j calls RemoveItemFromStock/RemoveItemFromAllStock (or SetItemTypeSlots/SetUnitTypeSlots + AddItemToStock)
     on the shop, so the default melee list is replaced.
Once-only items: every item stocked with max 1 (AddItemToStock(u,'id',1,1) or w3t 'isto'=1) must not restock:
w3t 'istr' (stock replenish interval) >= 3600 s, or the script removes it on sale (EVENT_PLAYER_UNIT_SELL_ITEM / PAWN or
RemoveItemFromStock in a sell trigger). Otherwise FAIL.
Usage: check_shops.py M.w3x [...] -> exit 1 on FAIL"""
import sys,os,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from w3common import open_map
from check_summon_food import objs
from cam_sightline import parse_units
# default melee sell lists (reference, for the report)
DEFAULT={'ngme':'Goblin Merchant: bspd cnob dsum prvt rat6 rat9 stel shea pinv sreg',
 'nmrk':'Marketplace: random melee items by level',
 'ngad':'Goblin Laboratory: zeppelin/sapper/shredder + reveal',
 'hvlt':'Arcane Vault: stwp phea pman tsct plcl shea ssan mcri sreg',
 'ovln':'Voodoo Lounge: stwp phea pman tsct shea hslv ssan oli2 sreg',
 'utom':'Tomb of Relics: stwp rnec skul dust phea pman tsct shea ssan sreg',
 'eden':'Ancient of Wonders: stwp phea pman tsct moon shea ssan pomn sreg'}
NEUTRAL=('ngme','nmrk','ngad')
# Race shops stock through 'umki' (Items Made); 'usei' (Items Sold) on them is ADDED on top, it does not replace umki.
#
DEFAULT_UMKI={'hvlt':'hslv,plcl,stwp,phea,pman,tsct,shea,ssan,mcri,sreg','ovln':'hslv,plcl,shas,stwp,phea,pman,tsct,shea,ssan,oli2,sreg',
 'utom':'rnec,skul,dust,stwp,phea,pman,tsct,shea,ssan,sreg','eden':'moon,stwp,phea,pman,tsct,shea,ssan,pomn,sreg'}
def ids(v): return [x.strip() for x in str(v or '').split(',') if x.strip()]
RACE_HALL={'hvlt':('htow','hkee','hcas'),'ovln':('ogre','ostr','ofrt'),'utom':('unpl','unp1','unp2'),'eden':('etol','etoa','etoe')}

STOCK_SHOP_ABIL = {
 'ngme': ('Aneu', 'Avul', 'Apit'),
 'nmrk': ('Aneu', 'Asid', 'Avul', 'Asud', 'Apit'),
 'ngad': ('Ane2', 'Andt', 'Avul'),
 'hvlt': ('Abds', 'Aall', 'Apit'),
 'ovln': ('Abds', 'Aall', 'Aspi', 'Apit'),
 'utom': ('Aall', 'Abgs', 'Apit'),
 'eden': ('Abds', 'Aall', 'Aeat', 'Aro1', 'Apit'),
}
def missing_shop_abilities(base, abil, ability_base):
    have = set(abil)
    for a in abil:
        bse = ability_base.get(a)
        if bse: have.add(bse)
    return [a for a in STOCK_SHOP_ABIL.get(base, ()) if a not in have]
def norm_tip(s):
    s = re.sub(r'\|c[0-9a-fA-F]{8}', '', str(s or ''))
    s = s.replace('|r', '').replace('|n', ' ')
    return re.sub(r'\s+', ' ', s).strip().lower()
def check(f):
    m,names=open_map(f); j=m.read('war3map.j').decode('utf8','replace')
    w3u=objs(m.read('war3map.w3u'),False) if 'war3map.w3u' in names else {}
    w3t=objs(m.read('war3map.w3t'),False) if 'war3map.w3t' in names else {}
    placed=[u[0] for u in parse_units(m.read('war3mapUnits.doo'))] if 'war3mapUnits.doo' in names else []
    placed+=re.findall(r"CreateUnit\w*\([^,]*,\s*'(\w{4})'",j)
    base={k:(o if o in DEFAULT else k) for k,(o,md) in w3u.items()}
    E=[];active=[];shop_items={}
    for s in set(placed):
        b=base.get(s,s)
        if b in DEFAULT: active.append((s,b,'placed'))
    for s,halls in RACE_HALL.items():
        if any(a[1]==s for a in active): continue
        if re.search(r"SetPlayerTechMaxAllowed\([^,]+,\s*'%s'\s*,\s*0\s*\)"%s,j): continue
        if re.search(r"CreateUnit\w*\(\s*Player\(0\)\s*,\s*'(%s)'"%'|'.join(halls),j) or re.search(r"SetPlayerRacePreference\(\s*Player\(0\)\s*,\s*RACE_PREF_%s"%{'hvlt':'HUMAN','ovln':'ORC','utom':'UNDEAD','eden':'NIGHTELF'}[s],j):
            active.append((s,s,'buildable by the player'))
    ability_base = {}
    if 'war3map.w3a' in names:
        for aid, (orig, amd) in objs(m.read('war3map.w3a'), True).items():
            ability_base[aid] = orig
    print('%s: shops %s'%(f,', '.join('%s(%s)'%(a[0],a[2]) for a in active) or 'none'))
    custom_j=bool(re.search(r'RemoveItemFromStock|RemoveItemFromAllStock|SetItemTypeSlots|SetUnitTypeSlots',j))
    for s,b,how in active:
        md=w3u.get(s,(None,{}))[1]
        # duplicate-slot check: every source that puts an item into this shop
        src=[]
        src+=[(i,'usei') for i in ids(md.get('usei'))]
        umki=md['umki'] if 'umki' in md else DEFAULT_UMKI.get(b,'')
        src+=[(i,'umki'+('' if 'umki' in md else ' (default)')) for i in ids(umki)]
        if b in ('ngme',) and 'usei' not in md: src+=[(i,'usei (default)') for i in DEFAULT['ngme'].split(':')[1].split()]
        if custom_j and re.search(r'RemoveItemFromStock|SetItemTypeSlots',j): pass
        for mm in re.finditer(r"AddItemToStock\([^,]*,\s*'(\w{4})'",j): src.append((mm.group(1),'AddItemToStock'))
        for mm in re.finditer(r"AddItemToAllStock\(\s*'(\w{4})'",j): src.append((mm.group(1),'AddItemToAllStock'))
        seen={}
        for i,w in src: seen.setdefault(i,[]).append(w)
        for i,w in sorted(seen.items()):
            if len(w)>1: E.append('%s offers item %s in %d slots (%s)'%(s,i,len(w),' + '.join(w)))
        if b in DEFAULT_UMKI and 'usei' in md and 'umki' not in md:
            E.append('%s is a race shop: usei is added to its default umki list, set umki instead'%s)
        script_stock = bool(re.search(r'AddItemToStock|AddItemToAllStock', j))
        neutral_wrong = False
        if b in NEUTRAL:
            usei_ids = ids(md.get('usei')) if 'usei' in md else []
            if 'umki' in md and not usei_ids and not script_stock:
                E.append('%s is a neutral shop: it sells through usei (Items Sold); umki (Items Made) does not stock it, so the shop shows no custom items'%s)
                neutral_wrong = True
            elif 'usei' in md and not usei_ids and not script_stock:
                E.append('%s is a neutral shop with an empty usei (Items Sold) list'%s)
                neutral_wrong = True
        if 'uabi' in md:
            ab = ids(md.get('uabi'))
            if not ab:
                E.append('%s has empty uabi: the stock shop abilities were removed, so the shop cannot sell'%s)
            else:
                missing = missing_shop_abilities(b, ab, ability_base)
                if missing:
                    E.append('%s uabi dropped stock shop abilities %s; keep the stock shop abilities (or custom copies of them)'%(s, ','.join(missing)))
        if neutral_wrong:
            pass
        elif b in NEUTRAL and ids(md.get('usei')):
            print('  %s sell list overridden in w3u: %s'%(s, md.get('usei')))
        elif b in DEFAULT_UMKI and 'umki' in md:
            print('  %s sell list overridden in w3u: %s'%(s, md.get('umki')))
        elif 'usei' in md or 'umki' in md:
            print('  %s sell list overridden in w3u: %s'%(s, md.get('usei', md.get('umki'))))
        elif custom_j and re.search(r'AddItemToStock|AddItemToAllStock',j): print('  %s stock replaced by script'%s)
        else: E.append('%s (%s) keeps its default melee sell list [%s]'%(s,how,DEFAULT[b]))
        sold = []
        if b in NEUTRAL: sold += ids(md.get('usei'))
        elif 'umki' in md: sold += ids(md.get('umki'))
        else: sold += ids(md.get('usei'))
        shop_items[s] = sold
    # shop item effect vs tooltip: custom items that share one ability but describe different effects
    by_abil = {}
    for s, sold in shop_items.items():
        for it in sold:
            if it not in w3t: continue
            orig, imd = w3t[it]
            abil = str(imd['iabi']) if 'iabi' in imd else 'base:' + orig
            tip = ''
            for fld in ('utub', 'ides', 'utip'):
                if fld in imd and str(imd[fld]).strip():
                    tip = norm_tip(imd[fld]); break
            by_abil.setdefault(abil, []).append((it, tip, s))
    for abil, rows in by_abil.items():
        ids_seen = []
        for it, tip, s in rows:
            if it not in ids_seen: ids_seen.append(it)
        if len(ids_seen) < 2: continue
        tips = {tip for it, tip, s in rows if tip}
        if len(tips) > 1:
            E.append('shop items %s share ability %s but their tooltips differ, so the item effect does not match every tooltip' % (', '.join(ids_seen), abil))
    sell_trig=bool(re.search(r'EVENT_PLAYER_UNIT_SELL_ITEM|EVENT_PLAYER_UNIT_PAWN_ITEM',j))
    once=set(mm.group(1) for mm in re.finditer(r"AddItemTo(?:All)?Stock\([^,]*,?\s*'(\w{4})'\s*,\s*\d+\s*,\s*1\s*\)",j))
    once|={k for k,(o,md) in w3t.items() if md.get('isto')==1}
    for it in sorted(once):
        md=w3t.get(it,(None,{}))[1]
        if md.get('istr',0)>=3600 or (sell_trig and re.search(r"RemoveItemFrom(?:All)?Stock\([^)]*'%s'"%it,j)): print('  once-only %s OK'%it)
        else: E.append("once-only item %s (stock 1) restocks (istr=%s, no removal on sale)"%(it,md.get('istr','default')))
    for e in E: print('  FAIL',e)
    print('  RESULT','FAIL (%d)'%len(E) if E else 'OK'); return not E

def _selftest():
    import struct, tempfile, io, contextlib
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib', 'wc3'))
    from mpq import write_mpq
    def enc(orig_rows, custom_rows, levels=False):
        def one(orig, new, mods):
            b = orig.encode('latin1') + new.encode('latin1') + struct.pack('<i', len(mods))
            for fid, v in mods.items():
                if isinstance(v, str):
                    b += fid.encode('latin1') + struct.pack('<i', 3)
                    if levels:
                        b += struct.pack('<ii', 0, 0)
                    b += v.encode('utf8') + bytes([0]) + struct.pack('<i', 0)
                elif isinstance(v, float):
                    b += fid.encode('latin1') + struct.pack('<i', 1)
                    if levels:
                        b += struct.pack('<ii', 0, 0)
                    b += struct.pack('<f', v) + struct.pack('<i', 0)
                else:
                    b += fid.encode('latin1') + struct.pack('<i', 0)
                    if levels:
                        b += struct.pack('<ii', 0, 0)
                    b += struct.pack('<i', int(v)) + struct.pack('<i', 0)
            return b
        out = struct.pack('<i', 2)
        out += struct.pack('<i', len(orig_rows))
        for orig, mods in orig_rows:
            out += one(orig, chr(0) * 4, mods)
        out += struct.pack('<i', len(custom_rows))
        for orig, new, mods in custom_rows:
            out += one(orig, new, mods)
        return out
    def pack(path, j, w3u=None, w3t=None, w3a=None):
        files = {'war3map.j': j.encode('utf8')}
        if w3u is not None:
            files['war3map.w3u'] = w3u
        if w3t is not None:
            files['war3map.w3t'] = w3t
        if w3a is not None:
            files['war3map.w3a'] = w3a
        write_mpq(path, files, raw=True)
    fails = []
    def expect(name, path, want_fail, needle=None):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            ok = check(path)
        out = buf.getvalue()
        bad = ((not ok) != want_fail) or (needle is not None and needle not in out)
        print(('  ok   ' if not bad else '  FAIL ') + name)
        if bad:
            print(out)
            fails.append(name)
    td = tempfile.mkdtemp(prefix='shops_')
    nl = chr(10)
    j_shop = nl.join(["function main takes nothing returns nothing", "call CreateUnit(Player(15), 'ngme', 0, 0, 0)", "endfunction", ""])
    j_race = nl.join(["function main takes nothing returns nothing", "call CreateUnit(Player(15), 'hvlt', 0, 0, 0)", "endfunction", ""])
    bad = os.path.join(td, 'bad_umki.w3x')
    pack(bad, j_shop, enc([('ngme', {'umki': 'phea,pman', 'uabi': ''})], []))
    expect('neutral umki and empty uabi fail', bad, True, 'sells through usei')
    bad2 = os.path.join(td, 'bad_uabi.w3x')
    pack(bad2, j_shop, enc([('ngme', {'usei': 'phea,pman', 'uabi': ''})], []))
    expect('empty uabi fails', bad2, True, 'empty uabi')
    good = os.path.join(td, 'good_usei.w3x')
    pack(good, j_shop, enc([('ngme', {'usei': 'phea,pman', 'uabi': 'Aneu,Avul,Apit'})], []))
    expect('neutral usei with stock abilities passes', good, False)
    goodr = os.path.join(td, 'good_race.w3x')
    pack(goodr, j_race, enc([('hvlt', {'umki': 'phea,pman'})], []))
    expect('race shop umki passes', goodr, False)
    bad3 = os.path.join(td, 'bad_items.w3x')
    pack(bad3, j_shop, enc([('ngme', {'usei': 'I001,I002'})], []),
         enc([], [('ratf', 'I001', {'iabi': 'A001', 'utub': 'Gives +3 damage'}),
                  ('ratf', 'I002', {'iabi': 'A001', 'utub': 'Gives +6 armor'})]))
    expect('shared ability with different tooltips fails', bad3, True, 'share ability')
    good3 = os.path.join(td, 'good_items.w3x')
    pack(good3, j_shop, enc([('ngme', {'usei': 'I001,I002'})], []),
         enc([], [('ratf', 'I001', {'iabi': 'A001', 'utub': 'Gives +3 damage'}),
                  ('ratf', 'I002', {'iabi': 'A002', 'utub': 'Gives +6 armor'})]))
    expect('distinct item abilities pass', good3, False)
    print('RESULT check_shops selftest: %s' % ('FAIL' if fails else 'PASS'))
    return not fails

if __name__ == '__main__':
    if '--selftest' in sys.argv:
        sys.exit(0 if _selftest() else 1)
    r = [check(f) for f in sys.argv[1:]]
    sys.exit(0 if all(r) else 1)
