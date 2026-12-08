import json,re,collections,sys
src=open('/workspace/dakine-order/site/tools/apply_web.py').read()
ns={}
exec("import re\n"+src[src.index("STOP ="):src.index("CN = ")],ns)
tok=ns['tok']
s=open('/workspace/dakine-order/site/data.js').read()
j=s[s.index('window.SDR_ITEMS=')+17:]; D=json.loads(j[:j.rindex(']')+1])
pool=json.load(open('pool.json'))
SIZE=re.compile(r'^(\d+(L|FT|FT\d+IN|G|OZ|IN|MM|CM|M|ML|\+)?|\d+L\+|V\d|COATED|RECYCLED|REYCLED|POLYESTER|POLY|MAYHEM|PRO|PACKAGE|SNOW|SURF|MIPS|BUNDLE|\d+/\d+IN|X|W27|SOLID|COLORS|GRAPHIC/PRINTS|E\d|DLX|NA|EU)$')
def fam(t): return frozenset(w for w in tok(t) if not SIZE.match(w))
# ---- colour families ----
FAMS=[('black',r'BLACK|ONYX|MOONLESS|JET'),('white',r'WHITE|SNOWY|BONE|CREAM|IVORY|EGGSHELL'),
 ('navy',r'NAVY|DARK BLUE|NIGHT SKY|MIDNIGHT|INDIGO|DARK NIGHT|DEEP BLUE'),
 ('blue',r'BLUE|DENIM|COBALT|OCEAN|TEAL|AQUA|SKY|CERULEAN|ASTER|LAGOON|TIDE|HARBOR|CYAN|PACIFIC'),
 ('grey',r'GR[AE]Y|CHARCOAL|CARBON|CASTLEROCK|ASPHALT|SLATE|SILVER|STEEL|GRAPHITE|ODYSSEY|TURTLEDOVE|GEYSER|PEWTER|SMOKE|SILT'),
 ('olive',r'OLIVE|MOSS|KHAKI|FATIGUE'),
 ('green',r'GREEN|SPRUCE|SAGE|JADE|PINE|FOREST|CYPRESS|BASIL|PEAR|WILDWOOD|LIME|MINT|ARTICHOKE|CLOVER|HUNTER|FERN|EVERGREEN|WOODLAND|LEAF'),
 ('red',r'\bRED\b|TOMATO|SALSA|GERANIUM|CRIMSON|CARDINAL|BURGUNDY|WINE|ZINFANDEL|CHERRY|BRICK|MAROON|RUBY|CHILI|POPPY|SCARLET'),
 ('pink',r'PINK|ROSE|CORAL|PEONY|MAGENTA|FUCHSIA|WATERMELON|BLUSH|ROSEWATER|PEACH|BERRY|ORCHID|FLAMINGO|DUST|BLOOM'),
 ('orange',r'ORANGE|PUMPKIN|RUST|TANGERINE|PAPAYA|AMBER|COPPER|SUNSET|CLAY'),
 ('yellow',r'YELLOW|DIJON|MUSTARD|LEMON|GOLD|ROSIN|BANANA|SUN\b|CITRUS'),
 ('purple',r'PURPLE|VIOLET|LILAC|LAVENDER|PLUM|MAUVE|GRAPE|PERIWINKLE'),
 ('brown',r'BROWN|COFFEE|MOCHA|TAN\b|SAND|BEIGE|MUSHROOM|STONE|WHEAT|TOBACCO|CHOCOLATE|DESERT|TOAST|OAT|BISQUE|CHICORY|KANGAROO|TAUPE|CAMEL|BARK|DRIFTWOOD|TIMBER|HAZE')]
def family(c):
    c=c.upper()
    for f,r in FAMS:
        if re.search(r,c): return f
    return None
NEAR={('navy','blue'),('blue','navy'),('olive','green'),('green','olive')}
def colscore(tc,pc):
    segs=[x.strip().upper() for x in tc.split('・')[0].split('/') if x.strip()]
    pcu=pc.upper().strip()
    if not segs or segs[0] in ('','ASSORTED') or 'ASSORTED' in segs: return 1.5
    cn=lambda x:re.sub(r'[^A-Z0-9]','',x)
    if cn('/'.join(segs))==cn(pcu) or cn(' '.join(segs))==cn(pcu): return 3.0
    if cn(segs[0])==cn(pcu): return 2.8
    if any(cn(x)==cn(pcu) for x in segs): return 2.3
    ff=family(segs[0]); pf=family(pcu)
    if pcu in ('','DEFAULT TITLE'): return 0
    if ff and pf:
        if ff==pf: 
            # bonus if second segment family also appears in pool name
            return 2.0
        if (ff,pf) in NEAR: return 1.6
    if any(family(x)==pf and pf for x in segs[1:]): return 1.2
    return 0
SEAS={'':0}
def srec(s):
    m=re.match(r'(20\d\d)([sfw])',s)
    return int(m.group(1))+(0.5 if m.group(2)!='s' else 0) if m else 2000
# overrides: target EN (exact) -> regex over pool model title (similar item), tier 1.0
OV=json.load(open('overrides.json')) if __import__('os').path.exists('overrides.json') else {}
pm=collections.defaultdict(list)
for p in pool: pm[fam(p['model'])].append(p)
fams=list(pm)
def candidates(en):
    """yield (tier, pool entry, name_sim)"""
    ex=tok(en); f=fam(en)
    res=[]
    if en in OV:
        rg=re.compile(OV[en],re.I)
        for p in pool:
            if rg.search(p['model']): res.append((1.0,p,0.0))
        return res
    for p in pm.get(f,[]):
        t=3.0 if tok(p['model'])==ex else 2.5
        res.append((t,p,0))
    if res: return res
    # fuzzy
    best=0;bg=[]
    for g in fams:
        if not f or not g: continue
        j=len(f&g)/len(f|g)
        if j>best+1e-9: best=j;bg=[g]
        elif abs(j-best)<1e-9: bg.append(g)
    if best>=0.6:
        for g in bg:
            for p in pm[g]: res.append((1.0 if best<0.8 else 2.0,p,best))
    return res
def pick(en,color,ptier_min=0):
    cs=candidates(en)
    if not cs: return None
    best=None
    for t,p,ns_ in cs:
        c=colscore(color,p['color'])
        sc=t+c+srec(p['season'])/100000+(0.05 if p['region']=='us' else 0)
        if best is None or sc>best[0]: best=(sc,t,c,p)
    return best
if __name__=='__main__':
    tg=[i for i in D if not i['doll'] or 'Excel 共用' in i.get('imgSrc','')]
    sty=collections.OrderedDict()
    for i in tg: sty.setdefault((i['sheet'],i['en']),[]).append(i)
    nm=[]
    for (sh,en),its in sty.items():
        r=[pick(en,i['color']) for i in its]
        if not any(r): nm.append((sh,en,len(its))); continue
        ex=next(x for x in r if x)
        print(sh,'|',en,'|',len(its),'| tier',ex[1],'|',ex[3]['model'],'|',collections.Counter(round(x[2],1) if x else -1 for x in r).most_common(4))
    print('NOMATCH')
    for x in nm: print(x)
