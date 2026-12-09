import json,os,sys,collections
from PIL import Image
sys.path.insert(0,'.')
from assign import D,R,LINE
from pos import P
sys.path.insert(0,R+'tools'); from dk_series import SHEET_INTRO,SERIES
os.makedirs('img',exist_ok=True)
LI={'生活系列':('日常、上學、通勤用的包款。Heli Daypack LT、J-Connection 2.0、Renovation 2.0 是這季重點，另有 Campus 20 週年、Verge 與新的 Street 街頭版；Value Channel 是量販通路專用款。F28 加一批秋冬色。','Heli Daypack LT、J-Connection 2.0、Campus 20 週年、Verge'),
 '旅行箱袋':(SHEET_INTRO['旅行箱袋'][0].replace('防潑水塗層（Neo Coated）版本','防潑水塗層（Neo Coated）版本，EQ 旅行袋也有塗層版'),SHEET_INTRO['旅行箱袋'][1]),
 '帽款':SHEET_INTRO['帽款'],'衝浪':SHEET_INTRO['衝浪'],'單車':SHEET_INTRO['單車'],
 '手套':('F28 款色最多的一塊：GORE-TEX 防水款、一般保暖款、兒童款與內襯手套，連指手套（Mitts）跟五指手套成對。','Titan 2.0、Sequoia 2.0、Scout 2.0'),
 '背包':('野雪與雪場背包：Heli 2.0、Poacher 2.0 可外掛雪板，Mission 是雪場日用款。','Heli 2.0 Pro、Poacher 2.0'),
 '雪板／雪鞋袋':('單板袋、雙板袋與雪鞋袋，滾輪袋依板長分 cm，選手款與 Mayhem、B4BC 聯名另列。','Low Roller、Fall Line、Boot Locker'),
 '雪鏡':('Sector、Domain、Venue 三款雪鏡與替換鏡片，加上兒童雪鏡與雪鏡收納袋。','Sector Plus、Domain Plus'),
 '安全帽與護具':('MIPS 雪地安全帽與護腕。','Charger MIPS'),
 '保暖配件':('毛帽、頭套、頸套，雪季走量也能帶到生活通路。','Cutter 2.0、Ninja 2.0'),
 '雪具保養':('雪板蠟、保養工具、止滑貼與雪具鎖，櫃台加購。','Indy Hot Wax、Super Tuning Kit'),
}
BOOKS=[('life','Adventure Lifestyle','生活包款・旅行・帽款','S28 春夏＋F28 秋冬色','#a63a17',{'生活系列':None,'旅行箱袋':None,'帽款':None}),
 ('surf','Performance Surf','衝浪','S28 春夏','#1f6a86',{'衝浪':None}),
 ('bike','Performance Bike','越野單車','S28 春夏','#5b6b22',{'單車':None}),
 ('snow','Performance Snow','雪地','F28 秋冬','#4b4f86',LINE['雪地'])]
by=collections.defaultdict(list)
for x in D: by[x['S']].append(x)
def sdata(name):
    v=by[name]; b,role,t2,ctx,tier,pos,intro,key=P[name]
    if not intro: intro,key=SERIES.get(name,('',''))
    seen,imgs=set(),[]
    for x in v:
        if x['style'] not in seen: seen.add(x['style']); imgs.append(x['doll'])
    for x in v:
        if x['doll'] not in imgs: imgs.append(x['doll'])
    out=[]
    for h in imgs[:4]:
        f=f'img/{h}.jpg'
        if not os.path.exists(f):
            im=Image.open(R+'big/'+h+'.jpg').convert('RGB'); im.thumbnail((220,220)); im.save(f,quality=82)
        out.append(f)
    return dict(name=name,styles=len({x['style'] for x in v}),colors=len(v),pmin=min([x['price'] for x in v if x['price']] or [0]) or None,pmax=max([x['price'] for x in v if x['price']] or [0]) or None,pend=sum(1 for x in v if not x['price']),fa=sum(1 for x in v if x['mon']=='F28 秋冬' and x['sheet']!='雪地'),
        bag=b,role=role,tag2=t2,ctx=ctx,tier=tier,pos=pos,intro=intro,key=key,img=out)
books=[]
for k,t,sub,season,col,lines in BOOKS:
    L=[]
    for ln,names in lines.items():
        if names is None:
            names=sorted({x['S'] for x in D if x['sheet']==ln},key=lambda n:-len(by[n]))
        ss=[sdata(n) for n in names]
        L.append(dict(name=ln,t=LI[ln][0],k=LI[ln][1],series=ss))
    books.append(dict(k=k,t=t,sub=sub,season=season,col=col,lines=L))
html=open('tpl.html').read().replace('/*DATA*/',json.dumps(books,ensure_ascii=False))
open('dakine_tree.html','w').write(html)
print(sum(len(l['series']) for b in books for l in b['lines']))
