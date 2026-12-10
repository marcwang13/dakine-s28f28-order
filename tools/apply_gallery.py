# DAKINE：每個款色的「細節圖」圖庫（Marc 2026-12-10：一個 SKU 可以很多張，照雪地 7 款 PDF 那種多角度＋規格圖）。
# 來源：主圖對到的商品頁全部圖片——Dakine 官網（web_products.json 該商品全部 images）或 evo.com（evo_products.json 該色 variant 的圖）。
#   同款同色 → 標「Dakine 官網／evo.com」；本款他色 → 標「本款『XX』色細節圖，顏色以實品為準」；
#   原示意圖是官網同款舊季／同款他色（不是近似款）→ 標「同款舊季細節圖，顏色以實品為準」。近似款不放。
# 寫進 data.js：gal（圖檔 hash 陣列，檔案在 big/<hash>.jpg，長邊 1000px）、galCap（說明）。前台見 tools/patch_gallery.py。
# 用法：python3 -I tools/apply_gallery.py   （apply_color_ref.py 之後跑；可重複執行，圖片快取在 ../gal/img）
import json, os, re, io, hashlib, subprocess, collections
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
CACHE = os.environ.get('DK_GALIMG', R + '../gal/img/'); os.makedirs(CACHE, exist_ok=True)
P = json.load(open(R + 'tools/match/web_products.json')); byh = {p['handle']: p for p in P}
EV = json.load(open(R + 'tools/match/evo/evo_products.json')); evh = {p['handle']: p for p in EV}
s = open(R + 'data.js').read(); head, body = s.split('\nwindow.SDR_ITEMS=', 1)
D = json.loads(body[:body.rindex(']') + 1]); tail = body[body.rindex(']') + 1:]
def off(h): return [x['src'].split('?')[0] for x in byh[h]['images']] if h in byh else []
def evo(h, col):
    # evo 圖片順序：某色主圖（帶 variant_ids）後面接著沒標 variant 的圖都是同一色（背面、細節）
    p = evh.get(h)
    if not p: return []
    col = col.lower(); vid2c = {v['id']: (v.get('option1') or '').lower() for v in p['variants']}
    out, cur = [], None
    for im in sorted(p['images'], key=lambda x: x.get('position', 0)):
        vs = im.get('variant_ids') or []
        if vs: cur = vid2c.get(vs[0])
        elif col in (im.get('alt') or '').lower(): cur = col
        if cur == col: out.append(im['src'].split('?')[0])
    return list(dict.fromkeys(out))
def gallery(i):
    src = str(i.get('imgSrc', ''))
    m = re.match(r'(本款他色（)?dakine\.com/products/([^）\s]+)', src)
    if m: return off(m.group(2)), ('他色' if m.group(1) else '官網')
    m = re.match(r'(本款他色（)?evo\.com：([^（]+)（([^）]+)）', src)
    if m: return evo(m.group(2), m.group(3)), ('他色' if m.group(1) else 'evo')
    if i.get('ref') and '近似款' not in i['ref']:
        m = re.search(r'dakine\.com/products/([\w-]+)', src)
        if m: return off(m.group(1)), '舊季'
    return [], None
plan = {}
for i in D:
    for k in ('gal', 'galCap'): i.pop(k, None)
    L, kind = gallery(i)
    if L: plan[i['id']] = (L, kind)
# FALLBACK（2026-12-10 Marc：這些也要）：還沒有細節圖的款色
#  a) 同款（grp）有別的顏色是官網／evo 同款同色圖 → 借那組（黑色優先），標本款他色
#  b) 整款都沒有 → 官網或 evo 同款名的任何顏色（黑色優先），標同款其他顏色
_src = open(R + 'tools/apply_web.py').read(); _ns = {'__file__': R + 'tools/apply_web.py'}; exec(_src[:_src.index("CN = lambda")], _ns); _tok = _ns['tok']
_F = {'BACKPACK','BAG','BIKE','PACK','SNOW','SKI','SNOWBOARD','MENS','UNISEX','KIDS','TRAVEL','MTB','SURF','HAT','HYDRATION','SET','OF','2','REPLACEMENT'}
_PL = {'MITTENS':'MITT','GOGGLES':'GOGGLE','BEANIES':'BEANIE','SOCKS':'SOCK'}
def _mt(x): return frozenset(_PL.get(w, w) for w in _tok(x.replace("Women's", 'Womens')) if w not in _F and not re.fullmatch(r'\d+/\d+IN', w))
pool = collections.defaultdict(list)   # 款名 → [(色名, 圖庫, 來源)]
for p in P:
    m = re.match(r'^(.*?)\s+-\s+([^-]+)$', p['title'])
    if m and p['images']: pool[_mt(m.group(1))].append((m.group(2).strip(), off(p['handle']), 'Dakine 官網'))
for p in EV:
    cols = list(dict.fromkeys(v.get('option1') or '' for v in p['variants']))
    for c in cols:
        L = evo(p['handle'], c)
        if L: pool[_mt(re.sub(r'^Dakine\s+', '', p['title']))].append((c, L, 'evo.com'))
blk = lambda c: 0 if re.match(r'black(?! coated)', c, re.I) else 1
grp = collections.defaultdict(list)
for i in D: grp[i['grp']].append(i)
SIB = {}
for i in D:
    if i['id'] in plan: continue
    sib = [x for x in grp[i['grp']] if x['id'] in plan and plan[x['id']][1] in ('官網', 'evo')]
    if sib:
        x = sorted(sib, key=lambda x: (('COATED' in x['color']) != ('COATED' in i['color']), blk(x['color']), -len(plan[x['id']][0])))[0]
        plan[i['id']] = (plan[x['id']][0], '他色'); SIB[i['id']] = x['color']; continue
    c = pool.get(_mt(i['en']), [])
    if c:
        col, L, src = sorted(c, key=lambda t: (blk(t[0]), -len(t[1])))[0]
        plan[i['id']] = (L, '同款'); SIB[i['id']] = f'{src}「{col}」'
urls = sorted({u for L, _ in plan.values() for u in L})
def get(u):
    h = hashlib.md5(u.encode()).hexdigest()[:12]; out = R + f'big/{h}.jpg'
    if os.path.exists(out): return u, h
    f = CACHE + h + '.bin'
    if not os.path.exists(f) or os.path.getsize(f) < 2000:
        subprocess.run(['curl', '-s', '-L', '-m', '60', '-o', f, u + '?width=1200'], check=False)
    try:
        im = Image.open(f); im.load()
        if im.mode in ('RGBA', 'LA', 'P'):
            im = im.convert('RGBA'); bg = Image.new('RGB', im.size, 'white'); bg.paste(im, mask=im.split()[3]); im = bg
        im = im.convert('RGB'); im.thumbnail((1000, 1000), Image.LANCZOS); im.save(out, quality=80, optimize=True)
        return u, h
    except Exception: return u, None
with ThreadPoolExecutor(8) as ex: H = dict(ex.map(get, urls))
st = collections.Counter(); nimg = 0
for i in D:
    if i['id'] not in plan: continue
    L, kind = plan[i['id']]; hs = [H[u] for u in L if H.get(u)]
    if not hs: continue
    i['gal'] = hs
    sib = re.search(r'本款「([^」]+)」', i.get('ref', '') or '')
    sibc = SIB.get(i['id']) or (sib.group(1) if sib else '他色')
    i['galCap'] = {'官網': 'Dakine 官網', 'evo': 'evo.com',
                   '他色': f"本款「{sibc}」色細節圖，顏色以實品為準",
                   '同款': f"同款其他顏色細節圖（{sibc}），顏色以實品為準",
                   '舊季': '同款舊季／他區細節圖（官網），顏色以實品為準'}[kind]
    st[kind] += 1; nimg += len(hs)
open(R + 'data.js', 'w').write(head + '\nwindow.SDR_ITEMS=' + json.dumps(D, ensure_ascii=False) + tail)
print('細節圖款色', dict(st), '合計', sum(st.values()), '／圖片張數（含重複）', nimg, '／不重複', len({h for h in H.values() if h}))
