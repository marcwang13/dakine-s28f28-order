# DAKINE：示意圖款色改成「本款他色款式圖＋官網同色示意」（Marc 2026-12-10 規則：
#   同一款只要有一個顏色有真圖，其他顏色的主圖用那張看款式；顏色另外抓官網任何商品的同色圖，只看顏色，不用同款）。
# - crf／crfCap：顏色示意圖（Dakine 官網＋evo.com 任一商品，色名＝訂單本全名，或＝主色那一段），前台放在「顏色示意」按鈕（原實體圖位置），Excel 放實體圖欄＋備註註明。
# - 同款有真圖（dakine.com／型錄／訂單本同色圖，不含共用小圖），且原本示意圖是近似款或色別不對 → 主圖換成本款他色真圖（黑色款優先），黃標「本款他色」。
#   原本示意圖已是官網同款同色系舊季圖的，主圖保留，只加顏色示意。
# - 同款沒有真圖：主圖維持原本示意圖，有同色就加顏色示意。
# 用法：python3 -I tools/apply_color_ref.py   （apply_web.py → apply_ref.py → apply_web_extra.py 之後跑；可重複執行）
import json, os, re, io, base64, hashlib, subprocess, collections
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
CACHE = os.environ.get('DK_WEBIMG', R + '../web/img/'); os.makedirs(CACHE, exist_ok=True)
P = json.load(open(R + 'tools/match/web_products.json'))
s = open(R + 'data.js').read(); head, body = s.split('\nwindow.SDR_ITEMS=', 1)
D = json.loads(body[:body.rindex(']') + 1]); tail = body[body.rindex(']') + 1:]
t = open(R + 'imgs.js').read(); THUMB = json.loads(t[t.index('=') + 1:t.rindex(';')])
CN = lambda c: re.sub(r'[^A-Z0-9]', '', c.upper())
web = collections.defaultdict(list)
for p in P:
    m = re.match(r'^(.*?)\s+-\s+([^-]+)$', p['title'])
    if m and p['images']:
        web[CN(m.group(2))].append(dict(mdl=m.group(1).strip(), col=m.group(2).strip(), handle=p['handle'], img=p['images'][0]['src'].split('?')[0], pt=p.get('product_type', ''), src='Dakine 官網', url='https://www.dakine.com/products/' + p['handle']))
# 2026-12-10 加入 evo.com 的 Dakine 款色（色名比官網多很多，含 S28／F28 新色）
EVO = json.load(open(R + 'tools/match/evo/evo_colors.json'))
for e in EVO:
    if e['col'] in ('Default Title', ''): continue
    web[CN(e['col'])].append(dict(mdl=e['mdl'], col=e['col'], handle='', img=e['img'], pt=e.get('pt', ''), src='evo.com', url=e['url']))
WORDS = lambda c: [w for w in re.split(r'[^A-Z0-9]+', c.upper()) if w and w != 'COMBO']
starts = collections.defaultdict(list)   # 主色開頭（evo 常寫 Dark Blue Navy Combo、Neon Coral Pear Coated）
for k, v in list(web.items()):
    for w in v: starts[' '.join(WORDS(w['col'])[:3])].append(w)
def by_prefix(seg):
    p = WORDS(seg); out = []
    for k, v in starts.items():
        if k.split()[:len(p)] == p: out += v
    return out
# 同色候選排序：包袋優先（色塊大、看得清楚），其次手套／帽，最後小配件
RANK = lambda w: (0 if re.search(r'Backpack|Duffle|Tote|Hip Pack|Bag', w['mdl']) else 1 if re.search(r'Glove|Mitt|Hat|Trucker|Beanie|Cap', w['mdl']) else 2, w['mdl'])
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
SRC_RANK = lambda x, me=None: ((('COATED' in x['color']) != ('COATED' in (me or {}).get('color', ''))), 0 if re.match(r'BLACK(?! COATED)', x['color']) else 1, 0 if str(x.get('imgSrc', '')).startswith('dakine.com') else 1 if str(x.get('imgSrc', '')).startswith('型錄') else 2)
_src = open(R + 'tools/apply_web.py').read(); _ns = {'__file__': R + 'tools/apply_web.py'}; exec(_src[:_src.index("CN = lambda")], _ns); _tok = _ns['tok']
_F = {'BACKPACK','BAG','PACK','MENS','UNISEX','HAT','SET','OF','2'}
_mt = lambda x: frozenset(w for w in _tok(x.replace("Women's", 'Womens')) if w not in _F)
def diffmodel(i):   # 示意圖寫的款名（「…」）和本款不同，例：Boot Backpack 50L 借到 Boot BackPack DLX 75L
    m = re.search(r'「([^」]+)」', i.get('ref') or '')
    return bool(m) and _mt(m.group(1)) != _mt(i['en'])
real = lambda x: x.get('doll') and not x.get('ref') and not x.get('refTag') and '共用' not in str(x.get('imgSrc', ''))
grp = collections.defaultdict(list)
for i in D: grp[i['grp']].append(i)
for i in D:   # 重跑：先清掉上次的結果
    for k in ('crf', 'crfCap'): i.pop(k, None)
    if i.get('refTag'):
        i['doll'], i['ref'], i['imgSrc'] = i.pop('refOrig'); i.pop('refTag')
MAP = {}; st = collections.Counter()
for i in D:
    if not i.get('ref'): continue
    col = i['color'].split('・')[0]; seg = col.split('/')[0].strip()
    c = [] if seg in ('ASSORTED', '') else (web.get(CN(col)) or web.get(CN(seg)) or by_prefix(seg))   # ASSORTED 不是顏色
    w = sorted(c, key=RANK)[0] if c else None
    sib0 = sorted([x for x in grp[i['grp']] if real(x)], key=lambda x: SRC_RANK(x, i))
    if w and seg.startswith('BLACK') and ('同色系' in i['ref'] or (sib0 and sib0[0]['color'].startswith('BLACK') and ('近似款' in i['ref'] or '色別非本色' in i['ref'] or '本款其他顏色' in i['ref']))):
        w = None   # 黑色款：主圖本來就是黑的，不用再放黑色示意
    sib = sorted([x for x in grp[i['grp']] if real(x)], key=lambda x: SRC_RANK(x, i))
    near = diffmodel(i) or '近似款' in i['ref'] or '色別非本色' in i['ref'] or '本款其他顏色' in i['ref']   # 原示意圖不是本款、或是本款但顏色不對
    if w:
        i['crf'] = save(w['img'])
        i['crfCap'] = f"顏色示意：{w['src']}「{w['mdl']}」{w['col']} 色（不是本款，只看顏色）"
    same = [x for x in sib if x['doll'] == i['doll']]   # 原示意圖其實就是本款他色的那張真圖（例：Charger 白色借黑色圖）
    if same: sib = same
    if sib and (near or same):
        x = sib[0]; i['refOrig'] = [i['doll'], i['ref'], i.get('imgSrc', '')]
        i['doll'] = x['doll']; i['refTag'] = '本款他色'
        i['ref'] = f"款式圖是本款「{x['color']}」色，看款式用；" + ('顏色請看「顏色示意」' if w else '這個顏色官網還沒有圖，色別以實品為準')
        i['imgSrc'] = '本款他色（' + str(x.get('imgSrc', '')) + '）'
    st[('本款他色' if i.get('refTag') else '原示意圖') + ('＋顏色示意' if w else '')] += 1
    MAP[i['id']] = dict(color=i['color'], crf=w and dict(mdl=w['mdl'], col=w['col'], src=w['src'], url=w['url']), sib=sib[0]['id'] if (sib and i.get('refTag')) else '')
json.dump(MAP, open(R + 'tools/match/color_ref_map.json', 'w'), ensure_ascii=False, indent=1)
open(R + 'data.js', 'w').write(head + '\nwindow.SDR_ITEMS=' + json.dumps(D, ensure_ascii=False) + tail)
used = {i['doll'] for i in D if i.get('doll')} | {i['crf'] for i in D if i.get('crf')}
open(R + 'imgs.js', 'w').write('window.SDR_IMG=' + json.dumps({k: v for k, v in THUMB.items() if k in used}) + ';\n')
print(dict(st))
