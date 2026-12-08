import json,re,os,hashlib,subprocess,collections
from PIL import Image
from choose import *
IMGD='/workspace/dakine-order/ref/img/'; os.makedirs(IMGD,exist_ok=True)
def fetch(u):
    f=IMGD+hashlib.md5(u.split('?')[0].encode()).hexdigest()[:12]+'.jpg'
    if not os.path.exists(f) or os.path.getsize(f)<2000:
        subprocess.run(['curl','-s','-L','-m','60','-A','Mozilla/5.0','-o',f,u+('&' if '?' in u else '?')+'width=1600'])
    try:
        im=Image.open(f); im.load(); return f,max(im.size)
    except Exception: return f,0
def ranked(en,color):
    out=[]
    seen=set()
    for t,p,ns_ in candidates(en):
        c=colscore(color,p['color'])
        nb=0
        if c<1: nb={'black':0.3,'grey':0.2,'white':0.1}.get(family(p['color']),-0.1 if family(p['color']) is None else 0)
        sc=t+c+nb+srec(p['season'])/100000+(0.05 if p['region']=='us' else 0)
        k=p['img'].split('?')[0]
        out.append((sc,t,c,p))
    out.sort(key=lambda x:-x[0])
    res=[];
    for x in out:
        k=x[3]['img'].split('?')[0]
        if k in seen: continue
        seen.add(k); res.append(x)
    return res
grp=collections.defaultdict(list)
for i in D: grp[i['grp']].append(i)
tg=[i for i in D if not i['doll'] or 'Excel 共用' in i.get('imgSrc','')]
def real(i): return i['doll'] and 'Excel 共用' not in i.get('imgSrc','')
ref={}; stats=collections.Counter(); left=[]
for i in tg:
    shared=bool(i['doll'])
    sib=[x for x in grp[i['grp']] if x is not i and x['id'] not in {t['id'] for t in tg} or (x is not i and real(x))]
    sib=[x for x in grp[i['grp']] if x is not i and real(x)]
    rk=ranked(i['en'],i['color'])
    if not rk: left.append(i); stats['nomatch']+=1; continue
    top=rk[0]
    has_any=any(x['doll'] for x in grp[i['grp']] if x is not i and 'Excel 共用' not in x.get('imgSrc',''))
    # decide
    use=None; case=None
    good=[x for x in rk if x[1]>=2.5 and x[2]>=1.6]
    if shared:
        if good: use=good[0]; case='共用圖升級（同款同色系）'
    elif has_any or sib:
        if good: use=good[0]; case='同款他季同色系'
        elif sib: use='SIB'; case='同款他色（本款已有圖）'
        else: use=rk[0]; case='同款他色'
    else:
        use=rk[0]; case='無圖款：舊款／近似款'
    if use is None: stats['keep_shared']+=1; continue
    if use=='SIB':
        # nearest-colour sibling by colscore
        s2=max(sib,key=lambda x:colscore(i['color'],x['color']))
        ref[i['id']]=dict(case=case,kind='sib',sib=s2['id'],doll=s2['doll'],model=s2['en'],color=s2['color'],url='',src='本款已有的其他顏色圖');
        stats[case]+=1; continue
    # download with fallback to next candidate on small image
    cands=[use]+[x for x in rk if x is not use and x[1]==use[1] and x[2]>=use[2]-0.01][:3]
    ok=None
    for sc,t,c,p in cands:
        f,mx=fetch(p['img'])
        if mx>=800: ok=(sc,t,c,p,f,mx); break
        if mx>=480 and (ok is None or mx>ok[5]): ok=(sc,t,c,p,f,mx)
    if not ok:
        left.append(i); stats['dl_fail_'+case]+=1; continue
    sc,t,c,p,f,mx=ok
    ref[i['id']]=dict(case=case,kind='web',tier=t,colscore=c,model=p['model'],color=p['color'],region=p['region'],season=p['season'],url=p['url'],img=p['img'].split('?')[0],file=os.path.basename(f),px=mx)
    stats[case]+=1
json.dump(ref,open('ref_map.json','w'),ensure_ascii=False,indent=0)
print(stats); print(len(ref),'left',len(left))
json.dump([i['id'] for i in left],open('left.json','w'))
