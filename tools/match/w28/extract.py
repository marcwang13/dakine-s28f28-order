# W28 目錄：styles.json → w28_catalog.json＋big/<hash>.jpg（含透明遮罩 smask，白底）
import json,runpy,hashlib,io,os,sys,fitz
from PIL import Image
W=sys.argv[1]; R=sys.argv[2]
T=[]
for f in ('tr1.py','tr2.py','tr3.py'): T+=runpy.run_path(os.path.join(W,f))['T']
B=json.load(open(os.path.join(W,'bullets.json'))); TR=dict(zip(B,T))
S=json.load(open(os.path.join(W,'styles.json'))); doc=fitz.open(os.path.join(W,'W28.pdf'))
done={}; out={}; miss=set()
def img(x):
    pix=fitz.Pixmap(doc,x); sm=doc.extract_image(x).get('smask',0)
    if pix.alpha: pix=fitz.Pixmap(pix,0)
    if pix.n-pix.alpha>=4 or pix.colorspace.n!=3: pix=fitz.Pixmap(fitz.csRGB,pix)
    if sm:
        try: pix=fitz.Pixmap(pix,fitz.Pixmap(doc,sm))
        except Exception: pass
    im=Image.open(io.BytesIO(pix.tobytes('png'))); im.load()
    if im.mode in('RGBA','LA','P'):
        im=im.convert('RGBA'); bg=Image.new('RGB',im.size,'white'); bg.paste(im,mask=im.split()[3]); im=bg
    return im.convert('RGB')
for o in S:
    e=out.setdefault(o['code'],dict(name=o['name'],pages=[],bul_en=[],bul_zh=[],imgs=[]))
    e['pages'].append(o['page'])
    for b in o['bullets']:
        if b not in TR: miss.add(b); continue
        if b not in e['bul_en']: e['bul_en'].append(b); e['bul_zh'].append(TR[b])
    for c in o['imgs']:
        x=c['xref']
        if x not in done:
            h=hashlib.md5(f'w28:{x}'.encode()).hexdigest()[:12]; f=R+f'big/{h}.jpg'
            if not os.path.exists(f):
                im=img(x); im.thumbnail((1200,1200),Image.LANCZOS); im.save(f,quality=85)
            done[x]=(h,Image.open(f).size)
        h,sz=done[x]
        if not any(i['h']==h for i in e['imgs']): e['imgs'].append(dict(color=c['color'],h=h,page=o['page'],px=sz[0]*sz[1]))
json.dump(out,open(R+'tools/match/w28/w28_catalog.json','w'),ensure_ascii=False,indent=1)
print(len(out),'styles',sum(len(e['imgs']) for e in out.values()),'imgs','未翻譯',len(miss))
