import sys; sys.path.insert(0,'cfg'); sys.path.insert(0,'/home/claude/dakine-s28f28-order/tools')
import dk_assign as A; from dk_pos import P as P0
from dk_series import SHEET_INTRO, SERIES
REPO='/home/claude/dakine-s28f28-order'; KEY='dakine'
TITLE='DAKINE S28/F28 系列樹狀圖'; WM='DAKINE'; H1='S28／F28 系列樹狀圖'
LINK='https://marcwang13.github.io/dakine-s28f28-order/'; PDF='DAKINE_S28F28_系列樹狀圖.pdf'
ROOT='DAKINE S28 / F28'; ROOTSUB='2028 春夏・秋冬'; COLS=4; SCOPE='包袋'
PEND=lambda p: p<=90
FOOT='資料來源：DAKINE 訂單系統（Dakine 台灣訂單本＋原廠 S28/F28 型錄、官網商品資料），2026/12 版。建議售價＝台灣建議售價（NTD）。DAKINE 為新代理品牌，沒有去年銷售資料。角色標籤與定位為艾盟仕內部整理，供選貨參考。'
def series(x): return A.ser(x)
def intro(name,v): return SERIES.get(name,('',''))[0]
LI={'生活系列':'日常、上學、通勤用的包款。Heli Daypack LT、J-Connection 2.0、Renovation 2.0 是這季重點，另有 Campus 20 週年、Verge 與新的 Street 街頭版；Value Channel 是量販通路專用款。F28 加一批秋冬色。',
 '旅行箱袋':SHEET_INTRO['旅行箱袋'][0],'帽款':SHEET_INTRO['帽款'][0],'衝浪':SHEET_INTRO['衝浪'][0],'單車':SHEET_INTRO['單車'][0],
 '手套':'F28 款色最多的一塊：GORE-TEX 防水款、一般保暖款、兒童款與內襯手套。','背包':'野雪與雪場背包：Heli 2.0、Poacher 2.0 可外掛雪板，Mission 是雪場日用款。',
 '雪板／雪鞋袋':'單板袋、雙板袋與雪鞋袋，滾輪袋依板長分 cm。','雪鏡':'Sector、Domain、Venue 三款雪鏡與替換鏡片，加上兒童雪鏡與收納袋。',
 '安全帽與護具':'MIPS 雪地安全帽與護腕。','保暖配件':'毛帽、頭套、頸套。','雪具保養':'雪板蠟、保養工具、止滑貼與雪具鎖，櫃台加購。'}
def SH(s): return lambda x:x['sheet']==s
BOOKS=[dict(k='life',t='Adventure Lifestyle',sub='生活包款・旅行・帽款',season='S28＋F28 秋冬色',col='#a63a17',lines=[dict(name=n,match=SH(n),t=LI[n]) for n in ['生活系列','旅行箱袋','帽款']]),
 dict(k='surf',t='Performance Surf',sub='衝浪',season='S28',col='#1f6a86',lines=[dict(name='衝浪',match=SH('衝浪'),t=LI['衝浪'])]),
 dict(k='bike',t='Performance Bike',sub='越野單車',season='S28',col='#5b6b22',lines=[dict(name='單車',match=SH('單車'),t=LI['單車'])]),
 dict(k='snow',t='Performance Snow',sub='雪地',season='F28 秋冬',col='#4b4f86',lines=[dict(name=ln,series=ss,t=LI[ln]) for ln,ss in A.LINE['雪地'].items()])]
P={k:dict(scope=b,map=b,role=r,tag2=t2,ctx=c,tier=ti,pos=pos,intro=it,key=ky) for k,(b,r,t2,c,ti,pos,it,ky) in P0.items()}
MAP=dict(t='包袋系列定位圖',d='橫軸是使用情境（校園日常 → 專業運動），縱軸是產品層級（依機能、材質與系列角色判斷）。圓點大小＝款色數，顏色＝角色。',
 xl=[['校園日常',0.6],['日常通勤',3],['通勤旅行',5],['旅行',7],['專業運動',9.5]],yl=['入門','基本','主力','進階','旗艦'])
SHORT={'SURFBOARD BAGS - TRAVEL':'衝浪旅行板袋','SURFBOARD BAGS - DAY USE':'日常單板袋','SURFBOARD SOCKS':'板襪','BIKE BACKPACKS WOMENS & YOUTH':'女款／兒童單車背包','BIKE BACKPACKS':'單車水袋背包','BIKE HIP PACKS':'單車腰包','BIKE TRAVEL':'載車墊／托運袋','BUILDER PACKS & ACCESSORIES':'Builder 步道背包','SURF BAGS':'乾濕分離包','SMALL ACCESSORIES':'筆袋／便當袋','GROM | MISSION':'Grom／Mission','VALUE CHANNEL':'Value Channel','EQ DUFFLE':'EQ 旅行袋','NEO COATED TRAVEL':'Neo Coated 旅行','SPLIT FRANCHISE':'Split 旅行','365 TRAVEL':'365 旅行箱','TRAVEL KITS':'盥洗包','HIP PACKS':'腰包','TOTES':'托特包','STREET（96 HELI／MISSION）':'Street 街頭版','CAMPUS 週年／PREMIUM':'Campus 週年／Premium','MISSION（雪地背包）':'Mission 雪地背包','HELI DAYPACK LT':'Heli Daypack LT','J-CONNECTION 2.0':'J-Connection 2.0','RENOVATION 2.0':'Renovation 2.0','ATLAS 2.0':'Atlas 2.0','EDUCATED':'Educated','METHOD':'Method','VERGE':'Verge','HELI 2.0':'Heli 2.0 野雪','POACHER 2.0':'Poacher 2.0'}
