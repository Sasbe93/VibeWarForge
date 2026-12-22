#!/usr/bin/env python3
"""check_voiced_dialogue: every dialogue line in a WC3 mission must carry a sound handle (voiced).

Parameter indices for dialogue functions are derived independently from external/jass/Blizzard.j,
tools/wc3/jass_story.j, and the map's own war3map.j signatures — never trusted blindly from
voice_tts.SPECS. If voice_tts.SPECS disagrees with the real JASS signatures, this check FAILs.

Exempt only with a design reason: 'VOICE_OPT_OUT: <reason>' in war3map.j or the Design_Note*.md next to the map.
Usage: check_voiced_dialogue.py map.w3x [...]"""
import sys,os,re,glob
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from w3common import open_map
import voice_tts as V

DIALOGUE_FUNCS=('StorySay','StorySayType','StoryLine','TransmissionFromUnitWithNameBJ','TransmissionFromUnitTypeWithNameBJ')

def _split_args(s):
    out=[];d=0;q=False;cur=''
    for i,ch in enumerate(s):
        if q:
            cur+=ch
            if ch=='"' and (i==0 or s[i-1]!='\\'): q=False
            continue
        if ch=='"': q=True
        elif ch in '([': d+=1
        elif ch in ')]': d-=1
        if ch==',' and d==0: out.append(cur); cur=''
        else: cur+=ch
    out.append(cur); return [a.strip() for a in out]

def _sig_spec(params_str):
    P=[(x.strip().split()[0],x.strip().split()[-1]) for x in params_str.split(',') if x.strip() and x.strip()!='nothing']
    def idx(typ,names):
        for i,(t,n) in enumerate(P):
            if t==typ and n.lower() in names: return i
        return None
    sp=(idx('string',('unitname','name','speaker')),
        idx('string',('message','text','msg')),
        idx('sound',('snd','soundhandle','s')),
        idx('real',('dur','timeval','duration','d')))
    return None if None in sp else sp

def independent_specs(map_j=''):
    """Parse real JASS signatures independently of voice_tts.SPECS."""
    here=os.path.dirname(os.path.abspath(__file__))
    root=os.path.abspath(os.path.join(here,'..','..'))
    hdr=os.environ.get('JASS_HEADERS') or os.path.join(root,'external','jass')
    sources=[]
    for p in (os.path.join(here,'jass_story.j'),os.path.join(hdr,'Blizzard.j')):
        if os.path.isfile(p): sources.append(open(p,encoding='utf-8',errors='replace').read())
    if map_j: sources.append(map_j)
    specs={}
    for text in sources:
        for m in re.finditer(r'(?m)^\s*function\s+(\w+)\s+takes\s+([^\n]*?)\s+returns\s+\w+',text):
            fn,ps=m.groups()
            if fn in DIALOGUE_FUNCS:
                sp=_sig_spec(ps)
                if sp is not None: specs[fn]=sp
    return specs

def independent_wrappers(j,base_specs):
    W={}
    for m in re.finditer(r'(?ms)^function (\w+) takes ([^\n]*?) returns \w+\n(.*?)^endfunction',j):
        fn,params,body=m.groups()
        if fn.startswith(('Story','Voice')) or ' sound ' not in ' '+params+' ': continue
        P=[x.strip().split()[-1] for x in params.split(',') if x.strip()]
        for c in re.finditer(r'call (\w+)\((.*)\)',body):
            sp=base_specs.get(c.group(1)) or W.get(c.group(1))
            if not sp: continue
            a=_split_args(c.group(2))
            if max(i for i in sp if i is not None)>=len(a) or a[sp[2]] not in P: continue
            i_of=lambda i:(P.index(a[i]) if i is not None and a[i] in P else None)
            if i_of(sp[1]) is None: continue
            W[fn]=(i_of(sp[0]),i_of(sp[1]),P.index(a[sp[2]]),i_of(sp[3])); break
    return W

def check(path):
    m,_=open_map(path); j=m.read('war3map.j').decode('utf8','replace')
    notes=''.join(open(f,encoding='utf8',errors='replace').read() for f in glob.glob(os.path.join(os.path.dirname(os.path.abspath(path)),'Design_Note*.md')))
    opt=re.search(r'VOICE_OPT_OUT:\s*(\S.{5,})',j+'\n'+notes)
    E=[]; WATCH=[]; fn=''
    real_specs=independent_specs(j)
    # Detect generator/check table drift instead of sharing blindness
    for fn_name, real_sp in real_specs.items():
        if fn_name in V.SPECS and V.SPECS[fn_name]!=real_sp:
            E.append('voice_specs_drift: voice_tts.SPECS[%r]=%s disagrees with JASS signature %s'%(fn_name,V.SPECS[fn_name],real_sp))
    base_specs=dict(real_specs)
    for k,v in V.SPECS.items():
        base_specs.setdefault(k,v)
    W=independent_wrappers(j,base_specs); specs=dict(base_specs,**W)
    calls_seen=0
    for n,l in enumerate(j.split('\n')):
        s=l.strip()
        if s.startswith('function '): fn=s.split()[1]
        if fn.startswith(('Story','Voice')) or fn in W: continue
        c=re.match(r'call (\w+)\((.*)\)',s)
        if not c or c.group(1) not in specs: continue
        a=_split_args(c.group(2)); sp=specs[c.group(1)]
        if sp[2]>=len(a):
            E.append('j:%d %s call has fewer args (%d) than sound parameter index %d: %s'%(n+1,c.group(1),len(a),sp[2],s[:110]))
            continue
        calls_seen+=1
        if a[sp[2]]=='null':
            E.append('j:%d %s speaks without sound: %s'%(n+1,c.group(1),s[:110]))
    for p in re.findall(r'CreateSound\("(war3mapImported\\\\vo_[^"]+)"',j):
        try: ok=m.read(p.replace('\\\\','\\')) is not None
        except Exception: ok=False
        if not ok: E.append('voice file missing in map: '+p)
    if calls_seen==0 and not E:
        WATCH.append('0 dialogue calls inspected')
    if E and opt: print('  exempt (VOICE_OPT_OUT: %s) - %d unvoiced line(s)'%(opt.group(1).strip()[:80],len(E))); E=[]
    for w in WATCH: print('  WATCH '+w)
    for e in E[:25]: print('  FAIL '+e)
    nv=len(re.findall(r'CreateSound\("war3mapImported\\\\vo_',j))
    print('%s RESULT %s (%d dialogue calls inspected, %d voiced lines, %d FAIL, %d WATCH)'%(path,'FAIL' if E else 'OK',calls_seen,nv,len(E),len(WATCH)))
    return E

if __name__=='__main__':
    bad=0
    for p in sys.argv[1:]: bad+=bool(check(p))
    sys.exit(1 if bad else 0)
