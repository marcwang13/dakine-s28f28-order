import json,re,sys
sys.path.insert(0,'/workspace/dakine-order/site/tools')
W2='/workspace/dakine-order/web2/'
BASES={'us':'https://www.dakine.com','au':'https://dakine.com.au','uk':'https://dakine.co.uk','eu_de':'https://eu.dakine.com/de-de','jp':'https://www.dakine.jp'}
def season(p):
    for t in p['tags']:
        m=re.fullmatch(r'(20\d\d)([sfw])',t,re.I)
        if m: return t.lower()
    return ''
pool=[]
seen=set()
for r in ['us','au','uk','eu_de']:
    for p in json.load(open(W2+r+'.json')):
        t=p['title']
        if ' - ' in t: model,suf=t.rsplit(' - ',1)
        else: model,suf=t,None
        imgs=p['images']
        if not imgs: continue
        byid={i['id']:i['src'] for i in imgs}
        cols={}
        if suf:
            cols[suf]=imgs[0]['src']
        else:
            for v in p['variants']:
                c=v['option1']
                if c in ('Default Title',None): continue
                fi=v.get('featured_image')
                s=fi['src'] if fi else (byid.get(v.get('image_id')) or None)
                if s and c not in cols: cols[c]=s
            if not cols: cols[''] = imgs[0]['src']
        for c,s in cols.items():
            k=(model.lower(),c.lower(),s.split('?')[0])
            if k in seen: continue
            seen.add(k)
            pool.append(dict(region=r,model=model,color=c,img=s,url=f"{BASES[r]}/products/{p['handle']}",season=season(p),ptype=p.get('product_type') or '',title=t))
json.dump(pool,open('pool.json','w'))
print(len(pool))
import collections
print(collections.Counter(x['region'] for x in pool))
