# DAKINE：用美國零售商 evo.com 的 Dakine 商品資料補「同款同色」高清圖（Marc 2026-12-10：不要只看官網，任何平台都找）。
# 資料：tools/match/evo/evo_colors.json（evo.com/collections/dakine/products.json 全部頁面整理：款名、色名、該色主圖、商品網址；2026-12-10 抓）。
# 配對：款名 token 相同（忽略 Backpack／Bag／Bike／Hat／Set of 2 等字、Mittens＝Mitts、衝浪腳繩粗細）；
#   顏色＝全名相同 → 主色相同（訂單本第一段＝evo 色名，可多 WAXED）→ evo 色名以主色開頭、只多 COMBO／RIPSTOP 等描述字，且同款訂單本沒有別的顏色同主色。
# 只處理還不是 dakine.com 同款同色圖的款色；套上後拿掉示意圖黃標，imgSrc 記 evo 網址。
# 用法：python3 -I tools/apply_evo.py   （apply_web_extra.py 之後、apply_color_ref.py 之前跑；可重複執行）
import json, os, re, io, base64, hashlib, subprocess, collections, sys
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
CACHE = os.environ.get('DK_EVOIMG', R + '../evo/img/'); os.makedirs(CACHE, exist_ok=True)
E = json.load(open(R + 'tools/match/evo/evo_colors.json'))
OV = json.load(open(R + 'tools/match/evo/exclude.json')) if os.path.exists(R + 'tools/match/evo/exclude.json') else []
s = open(R + 'data.js').read(); head, body = s.split('\nwindow.SDR_ITEMS=', 1)
D = json.loads(body[:body.rindex(']') + 1]); tail = body[body.rindex(']') + 1:]
t = open(R + 'imgs.js').read(); THUMB = json.loads(t[t.index('=') + 1:t.rindex(';')])
src = open(R + 'tools/apply_web.py').read(); ns = {'__file__': R + 'tools/apply_web.py'}; exec(src[:src.index("CN = lambda")], ns); tok = ns['tok']
F = {'BACKPACK','BAG','BIKE','PACK','SNOW','SKI','SNOWBOARD','MENS','UNISEX','KIDS','TRAVEL','MTB','SURF','HAT','HYDRATION','SET','OF','2','REPLACEMENT'}
PL = {'MITTENS':'MITT','GOGGLES':'GOGGLE','BEANIES':'BEANIE','SOCKS':'SOCK'}
def mt(x): return frozenset(PL.get(w, w) for w in tok(x.replace("Women's", 'Womens')) if w not in F and not re.fullmatch(r'\d+/\d+IN', w))
W = lambda c: [w for w in re.split(r'[^A-Z0-9]+', c.upper()) if w and w != 'COMBO']
DESC = {'RIPSTOP', 'STRIPE', 'WAXED', 'OXFORD', 'II'}
def save(u):
    h = hashlib.md5(u.encode()).hexdigest()[:12]
    if os.path.exists(R + f'big/{h}.jpg') and h in THUMB: return h
    f = CACHE + h + '.jpg'
    if not os.path.exists(f) or os.path.getsize(f) < 2000:
        subprocess.run(['curl', '-s', '-L', '-m', '60', '-o', f, u + '?width=1600'], check=True)
    im = Image.open(f); im.load()
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA'); bg = Image.new('RGB', im.size, 'white'); bg.paste(im, mask=im.split()[3]); im = bg
    im = im.convert('RGB')
    b = im.copy(); b.thumbnail((1400, 1400), Image.LANCZOS); b.save(R + f'big/{h}.jpg', quality=88, optimize=True)
    th = im.copy(); th.thumbnail((200, 200), Image.LANCZOS); bb = io.BytesIO(); th.save(bb, 'JPEG', quality=72)
    THUMB[h] = 'data:image/jpeg;base64,' + base64.b64encode(bb.getvalue()).decode()
    return h
# 先還原 apply_color_ref.py 上次的結果，再還原上次 evo 套用（evoOrig），讓重跑結果一致
for i in D:
    for k in ('crf', 'crfCap'): i.pop(k, None)
    if i.get('refTag'): i['doll'], i['ref'], i['imgSrc'] = i.pop('refOrig'); i.pop('refTag')
    if i.get('evoOrig'):
        o = i.pop('evoOrig'); i['doll'] = o[0]; i['imgSrc'] = o[2]
        if o[1]: i['ref'] = o[1]
byM = collections.defaultdict(list)
for e in E: byM[mt(e['mdl'])].append(e)
grp = collections.defaultdict(list)
for i in D: grp[i['grp']].append(i)
prim = lambda i: W([x for x in i['color'].split('・')[0].split('/') if x.strip()][0])
st = collections.Counter(); MAP = {}
# 人工確認的配對（2026-12-10 地毯式檢查：款名寫法不同，例：訂單本 Replacement Lens Mirrored／官網 Replacement Lens；Renovation 2.0 的 Coated Combo 色名）
MAN = json.load(open(R + 'tools/match/evo/manual_map.json')) if os.path.exists(R + 'tools/match/evo/manual_map.json') else {}
for i in D:
    m = MAN.get(i['id'])
    if not m or str(i.get('imgSrc', '')).startswith('dakine.com/products/'): continue
    i['evoOrig'] = [i['doll'], i.pop('ref', ''), i.get('imgSrc', '')]
    i['doll'] = save(m['img'])
    i['imgSrc'] = ('dakine.com/products/' + m['url'].split('/products/')[1]) if m['src'] == '官網' else ('evo.com：' + m['url'].split('/products/')[1] + '（' + m['col'] + '）')
    st['人工確認'] += 1
for i in D:
    if str(i.get('imgSrc', '')).startswith('dakine.com/products/') or i['id'] in OV or i['id'] in MAN: continue
    c = byM.get(mt(i['en']), [])
    if not c: continue
    full, p = W(i['color'].split('・')[0]), prim(i)
    hit = how = None
    for e in c:
        if W(e['col']) == full: hit, how = e, '全名'; break
    if not hit:
        for e in c:
            ew = W(e['col'])
            if ew == p or (ew[:len(p)] == p and set(ew[len(p):]) <= {'WAXED'}): hit, how = e, '主色'; break
    if not hit and sum(1 for x in grp[i['grp']] if prim(x) == p) == 1:
        for e in c:
            ew = W(e['col'])
            if len(p) and ew[:len(p)] == p and len(ew) - len(p) <= 2 and not (set(ew[len(p):]) & {'COATED', 'REFLECTIVE'}): hit, how = e, '主色＋描述字'; break
    if not hit: continue
    i['evoOrig'] = [i['doll'], i.pop('ref', ''), i.get('imgSrc', '')]
    i['doll'] = save(hit['img']); i['imgSrc'] = 'evo.com：' + hit['url'].split('/products/')[1] + '（' + hit['col'] + '）'
    st[how] += 1; MAP[i['id']] = dict(color=i['color'], evo=hit['mdl'], col=hit['col'], url=hit['url'], how=how)
json.dump(MAP, open(R + 'tools/match/evo/evo_map.json', 'w'), ensure_ascii=False, indent=1)
open(R + 'data.js', 'w').write(head + '\nwindow.SDR_ITEMS=' + json.dumps(D, ensure_ascii=False) + tail)
used = {i['doll'] for i in D if i.get('doll')}
open(R + 'imgs.js', 'w').write('window.SDR_IMG=' + json.dumps({k: v for k, v in THUMB.items() if k in used}) + ';\n')
print('evo 同款同色', dict(st), '合計', sum(st.values()), '／示意圖剩', sum(1 for i in D if i.get('ref')))
