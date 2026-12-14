# W28 目錄中文版：每頁原圖＋左欄規格條列蓋白底、換成中文；款名下加中文品名；形象頁加中文說明框
import fitz, json, re, runpy, io, sys
W='/home/claude/w28/'; R='/home/claude/dakine-s28f28-order/'
T=[]
for f in ('tr1.py','tr2.py','tr3.py'): T+=runpy.run_path(W+f)['T']
TR=dict(zip(json.load(open(W+'bullets.json')),T))
s=open(R+'data.js').read(); D=json.loads(s[s.index('=[')+1:s.rindex(']')+1])
ZH={}
for d in D: ZH.setdefault(d['style'],d['zh'])
HERO=runpy.run_path('hero_zh.py')['H']
src=fitz.open(W+'W28.pdf'); out=fitz.open()
STY=re.compile(r'^D\.\d{3}\.\d{4}$')
FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
BOLD='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
ZOOM=float(sys.argv[1]) if len(sys.argv)>1 else 1.7
import html as H_
def hbox(pg,rect,items,size,title=None):
    css="* {font-family: sans-serif; color:#1e1e1e; font-size:%.1fpt; line-height:1.3} ul{margin:0;padding-left:%.1fpt} li{margin:0 0 .5pt 0} h4{margin:0 0 3pt 0; font-size:%.1fpt; color:#a63a17}"%(size,size*1.05,size*1.25)
    h=(f'<h4>{H_.escape(title)}</h4>' if title else '')+'<ul>'+''.join(f'<li>{H_.escape(t)}</li>' for t in items)+'</ul>'
    pg.insert_htmlbox(rect,h,css=css,scale_low=0.4)
miss=0
for pno in range(src.page_count):
    sp=src[pno]; Wd,Ht=sp.rect.width,sp.rect.height
    pix=sp.get_pixmap(matrix=fitz.Matrix(ZOOM,ZOOM))
    pg=out.new_page(width=Wd,height=Ht)
    pg.insert_image(pg.rect,stream=pix.tobytes('jpeg',jpg_quality=80))
    pg.insert_font(fontname='cn',fontfile=FONT); pg.insert_font(fontname='cnb',fontfile=BOLD)
    lines=[]
    for b in sp.get_text('dict')['blocks']:
        for l in b.get('lines',[]):
            t=''.join(x['text'] for x in l['spans']).strip()
            if t: lines.append(dict(t=t,bb=fitz.Rect(l['bbox']),sz=max(x['size'] for x in l['spans'])))
    lines.sort(key=lambda r:(round(r['bb'].y0),r['bb'].x0))
    heads=[k for k,r in enumerate(lines) if STY.match(r['t']) and r['bb'].x0<Wd*0.35]
    for hi,k in enumerate(heads):
        y0=lines[k]['bb'].y1; code=lines[k]['t']
        ynext=lines[heads[hi+1]]['bb'].y0-40 if hi+1<len(heads) else Ht
        body=[r for r in lines if r['bb'].y0>lines[k]['bb'].y0 and r['bb'].y0<ynext and r['bb'].x0<Wd*0.27 and r['sz']<9]
        bul=[]
        for r in body:
            t=r['t']
            if t.startswith('•') or not bul: bul.append(t.lstrip('•').strip())
            else: bul[-1]+=' '+t
        zh=[]
        for b in bul:
            if b in TR: zh.append(TR[b])
            else: miss+=1; zh.append(b)
        # 中文品名：款號右邊
        if code in ZH:
            cr=lines[k]['bb']; pg.insert_textbox(fitz.Rect(cr.x1+4,cr.y0-1.5,Wd*0.28,cr.y1+3),ZH[code],fontsize=6.5,fontname='cnb',color=(0.65,0.23,0.09))
        if not body: continue
        bb=fitz.Rect(body[0]['bb'])
        for r in body: bb|=r['bb']
        box=fitz.Rect(bb.x0-1,bb.y0-1,Wd*0.275,bb.y1+1)
        # 下方若還有空間（到圖示列前），讓中文可多用一點高度
        icons=[i['bbox'] for i in sp.get_image_info() if i['bbox'][0]<Wd*0.28 and i['bbox'][1]>bb.y1-2 and i['bbox'][1]<ynext]
        lim=min([ib[1] for ib in icons],default=min(ynext,Ht-10))-3
        tbox=fitz.Rect(box.x0,box.y0,box.x1,max(box.y1,lim))
        pg.draw_rect(box,color=None,fill=(1,1,1),overlay=True)
        hbox(pg,tbox,zh,min(7,body[0]['sz']+0.5))
    if (pno+1) in HERO:
        txt,pos=HERO[pno+1]
        x0,y0,x1,y1=pos; r=fitz.Rect(Wd*x0,Ht*y0,Wd*x1,Ht*y1)
        pg.draw_rect(r,color=(0.65,0.23,0.09),fill=(1,1,1),fill_opacity=1,width=0.8,overlay=True)
        L=txt.split('\n'); ttl=L[0] if len(L)>1 else None; rest=L[1:] if len(L)>1 else L
        hbox(pg,r+(7,6,-7,-5),rest,10,ttl)
out.subset_fonts()
out.save(sys.argv[2] if len(sys.argv)>2 else 'out.pdf',garbage=3,deflate=True)
print('未翻譯條列',miss)
