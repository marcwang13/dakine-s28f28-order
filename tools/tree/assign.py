import json,re,collections
import os
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))+'/'
s=open(R+'data.js').read(); D=json.loads(s[s.index('['):s.rindex(']')+1])
def ser(x):
    sh,th,en=x['sheet'],x['theme'],x['en']
    if x['src']=='型錄' and not (sh=='雪地'):
        return th
    n=en.lower()
    if sh=='生活系列':
        if 'campus' in n: return 'CAMPUS 週年／PREMIUM'
        if 'verge' in n: return 'VERGE'
        if 'method' in n: return 'METHOD'
        if 'atlas' in n: return 'ATLAS 2.0'
        if 'street' in n: return 'STREET（96 HELI／MISSION）'
        if 'jive' in n: return 'HIP PACKS'
        if 'lunch' in n: return 'SMALL ACCESSORIES'
    if sh=='旅行箱袋':
        if '365' in n: return '365 TRAVEL'
        if 'split' in n: return 'SPLIT FRANCHISE'
        if 'groomer' in n: return 'TRAVEL KITS'
        if 'coated' in n: return 'NEO COATED TRAVEL'
    if sh=='衝浪':
        if th=='帽款與保暖配件': return '衝浪帽款'
        if 'mayhem' in n: return 'MAYHEM X DAKINE'
        if 'leash' in n and 'bodyboard' in n: return 'BODYBOARD'
        if 'leash' in n: return 'SURF LEASHES'
        if 'jack robinson' in n: return 'SURF TRACTION SIGNATURE'
        if 'traction' in n: return 'SURF TRACTION'
        if 'rolltop' in n: return 'SURF BAGS'
    if sh=='單車':
        if 'hot laps' in n: return 'BIKE HIP PACKS'
        if 'pad' in n or 'roller' in n or 'duffle' in n: return 'BIKE TRAVEL'
        if 'drafter' in n: return 'BIKE BACKPACKS'
        if 'glove' in n: return 'WOMENS & YOUTH GLOVES' if 'womens' in n else 'BIKE GLOVES'
    if sh=='雪地':
        if th=='手套':
            if 'youth' in n or 'toddler' in n: return '兒童手套'
            if 'liner' in n or 'wristguard' in n: return '內襯與護腕手套'
            if 'gore-tex' in n: return 'GORE-TEX 手套'
            return '保暖手套'
        if th in('後背包','收納小物'):
            if 'heli' in n: return 'HELI 2.0'
            if 'poacher' in n: return 'POACHER 2.0'
            return 'MISSION（雪地背包）'
        if th=='雪板袋與雪鞋袋':
            if 'boot' in n: return '雪鞋袋'
            if 'snowboard' in n: return '雪板袋'
            return '雙板袋'
        if th=='雪鏡與鏡片':
            if 'kids' in n: return '兒童雪鏡'
            if 'stash' in n or 'case' in n: return '雪鏡收納'
            return 'SECTOR／DOMAIN／VENUE 雪鏡'
        if th=='護具與安全帽': return '安全帽與護具'
        if th=='帽款與保暖配件': return '毛帽' if 'beanie' in n else '頭套與頸套'
        if th in('雪具保養與配件','BUILDER PACKS & ACCESSORIES'):
            if 'wax' in n: return '雪板蠟'
            if any(k in n for k in ['stomp','mat','stud']): return '止滑墊'
            if any(k in n for k in ['leash','strap','lock']): return '綁帶與鎖具'
            return '保養工具'
    return '??'+sh+'|'+th+'|'+en
LINE={'雪地':{'手套':['GORE-TEX 手套','保暖手套','兒童手套','內襯與護腕手套'],'背包':['HELI 2.0','POACHER 2.0','MISSION（雪地背包）'],'雪板／雪鞋袋':['雪板袋','雙板袋','雪鞋袋'],'雪鏡':['SECTOR／DOMAIN／VENUE 雪鏡','兒童雪鏡','雪鏡收納'],'安全帽與護具':['安全帽與護具'],'保暖配件':['毛帽','頭套與頸套'],'雪具保養':['雪板蠟','保養工具','止滑墊','綁帶與鎖具']}}
for x in D: x['S']=ser(x)
if __name__=='__main__':
    c=collections.defaultdict(list)
    for x in D: c[(x['sheet'],x['S'])].append(x)
    for k,v in c.items():
        print(k,len({y['style'] for y in v}),len(v),collections.Counter(y['mon'] for y in v).most_common(), '|', ', '.join(list(dict.fromkeys(y['en'] for y in v))[:6]))
