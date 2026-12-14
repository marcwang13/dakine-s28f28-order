import fitz, re, json, collections
doc=fitz.open('W28.pdf'); out=[]; stories=[]
STY=re.compile(r'^D\.\d{3}\.\d{4}$')
for pno in range(doc.page_count):
    pg=doc[pno]; W=pg.rect.width
    lines=[]
    for b in pg.get_text('dict')['blocks']:
        for l in b.get('lines',[]):
            t=''.join(s['text'] for s in l['spans']).strip()
            if t: lines.append(dict(t=t,x=l['bbox'][0],y=l['bbox'][1],x1=l['bbox'][2],y1=l['bbox'][3],sz=max(s['size'] for s in l['spans'])))
    lines.sort(key=lambda r:(round(r['y']),r['x']))
    heads=[k for k,r in enumerate(lines) if STY.match(r['t']) and r['x']<W*0.35]
    imgs=[dict(xref=i['xref'],bb=i['bbox']) for i in pg.get_image_info(xrefs=True) if i['xref'] and (i['bbox'][2]-i['bbox'][0])>40]
    if not heads:
        txt=' '.join(r['t'] for r in lines)
        refs=re.findall(r'D\.\d{3}\.\d{4}',txt)
        if refs or len(txt)>200: stories.append(dict(page=pno+1,text=txt,refs=refs,imgs=len(imgs)))
        continue
    codes=[lines[k]['y'] for k in heads]
    blkimgs={k:[] for k in range(len(heads))}
    for m in imgs:
        if m['bb'][0]<W*0.28: continue
        cy=(m['bb'][1]+m['bb'][3])/2
        above=[j for j in range(len(heads)) if codes[j]-45<=cy]   # 圖屬於上方最近的款（同款多列圖）
        bi=above[-1] if above else 0
        lab=[l for l in lines if l['sz']<9 and l['y']>=m['bb'][3]-6 and l['y']<=m['bb'][3]+25 and l['x']<m['bb'][2] and l['x1']>m['bb'][0] and not re.match(r'^\d+$',l['t'])]
        if lab: blkimgs[bi].append(dict(color=' '.join(x['t'] for x in sorted(lab,key=lambda x:(x['y'],x['x']))),xref=m['xref'],w=m['bb'][2]-m['bb'][0],px=m.get('px',0)))
    for hi,k in enumerate(heads):
        y0=lines[k]['y']
        nml=[r for r in lines[:k] if r['x']<W*0.35 and 0<y0-r['y']<45 and r['sz']>=lines[k]['sz']*1.1 and r['t'] not in ('SNOW','DAKINE | DAKINE NA WINTER 2028 FUTURES')]
        ynext=lines[heads[hi+1]]['y']-40 if hi+1<len(heads) else pg.rect.height
        body=[r for r in lines if r['y']>y0 and r['y']<ynext and r['x']<W*0.27 and r['sz']<9]
        bul=[]
        for r in body:
            t=r['t']
            if t.startswith('•') or not bul: bul.append(t.lstrip('•').strip())
            else: bul[-1]+=' '+t
        out.append(dict(page=pno+1,name=' '.join(r['t'] for r in nml),code=lines[k]['t'],bullets=bul,imgs=sorted(blkimgs[hi],key=lambda c:c['xref'])))
json.dump(out,open('styles.json','w'),ensure_ascii=False,indent=1); json.dump(stories,open('stories.json','w'),ensure_ascii=False,indent=1)
print('styles',len(out),'unique codes',len({o['code'] for o in out}),'imgs',sum(len(o['imgs']) for o in out),'story pages',len(stories))
