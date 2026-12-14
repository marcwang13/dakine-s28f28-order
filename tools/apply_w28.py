# DAKINE W28 原廠目錄（DAK_W28_INTL.pdf，NA WINTER 2028 FUTURES，194 頁）→ data.js（2026-12-14）
# 目錄抽出：tools/match/w28/w28_catalog.json（款號→頁碼、英文規格條列、中文翻譯、各色商品圖 big/<hash>.jpg）
# 每個在目錄裡的款色：
#  ・dt＝目錄規格條列（中文），原本有的尺寸／重量／容量行保留在後面；fab＝表布／內裡／保暖／掌心等材質行
#  ・w28＝{p:頁碼, sec:目錄章節}，卡片與 Excel 備註寫「原廠目錄 W28 p.N」
#  ・同色目錄圖：放細節圖第一張；圖夠大（或原本是示意圖）就換成主圖，拿掉示意／顏色示意標記
#  ・目錄沒有同色：目錄他色圖放細節圖前面，標「目錄他色」
# 顏色配對：全名相同 → 色字集合相同 → 主色（第一段）唯一對到；聯名前綴（ANDERSON、JONES、MAYHEM、B4BC…）先拿掉。
# 用法：python3 -I tools/apply_w28.py   （apply_gallery.py 之後跑，最後一步；可重複執行，會先還原上次改的欄位）
# 要重跑 apply_web～apply_gallery 前，先 python3 -I tools/apply_w28.py --undo
import json, os, io, re, base64, sys
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
C = json.load(open(R + 'tools/match/w28/w28_catalog.json'))
s = open(R + 'data.js').read(); head, body = s.split('\nwindow.SDR_ITEMS=', 1)
D = json.loads(body[:body.rindex(']') + 1]); tail = body[body.rindex(']') + 1:]
t = open(R + 'imgs.js').read(); THUMB = json.loads(t[t.index('=') + 1:t.rindex(';')])
F = ('doll', 'gal', 'galCap', 'galCaps', 'imgSrc', 'ref', 'refTag', 'crf', 'crfCap', 'dt', 'fab', 'w28')
for it in D:
    o = it.pop('w28o', None)
    if o is not None:
        for k in F:
            if k in o: it[k] = o[k]
            else: it.pop(k, None)
if '--undo' in sys.argv:   # 重跑前面步驟前先還原
    open(R + 'data.js', 'w').write(head + '\nwindow.SDR_ITEMS=' + json.dumps(D, ensure_ascii=False) + tail); print('已還原'); sys.exit()
SEC = [(5, 'SNOW GLOVES 手套'), (58, 'SNOW PACKS 雪地背包'), (79, 'SNOW TRAVEL 雪具袋'), (103, 'ADVENTURE TRAVEL 旅行'),
       (109, 'ADVENTURE LIFESTYLE 生活'), (110, 'SNOW HEADWEAR 頭頸'), (123, 'SNOW PROTECTION 護具'), (149, 'SNOW ACCESSORIES 配件'),
       (172, 'COLLABORATIONS 聯名'), (183, 'SIGNATURE SERIES 簽名系列')]
def sec(p): return [n for a, n in SEC if p >= a][-1] if p >= 5 else ''
PFX = {'GERARD', 'ANDERSON', 'B4BC', 'MAYHEM', 'JONES', 'TEAM'}
def tok(c): return [x for x in re.sub(r'[^A-Z0-9 ]', ' ', c.upper().split('・')[0]).split() if x != 'COATED']
def strip(t):
    while len(t) > 1 and t[0] in PFX: t = t[1:]
    return t
MAN = {'BLACK/BLACK': 'CLEAR BLACK', 'WHITE/WHITE': 'CLEAR WHITE', 'CLEAR/WHITE': 'CLEAR', 'WHITE BLACK GRID/BLACK': 'WHITE X GRID', 'YELLOW/': 'STORM YELLOW DK'}
MAN_STYLE = {'D.101.1011': {'WHITE/WHITE': 'OFF WHITE'}}   # Plumeria Stomps
NCOL = {}
def match(it, im):
    c0 = it['color'].split('・')[0]
    want = MAN_STYLE.get(it['style'], {}).get(c0) or MAN.get(c0)
    if want:
        for x in im:
            if x['color'] == want: return x
    cols = {x['color'] for x in im}
    if len(cols) == 1 and NCOL.get(it['style']) == 1 and (strip(tok(next(iter(cols)))) != tok(next(iter(cols))) or 'B4BC' in next(iter(cols))):
        return max(im, key=lambda x: x['px'])   # 聯名／簽名款：目錄只有一色、訂單本也只有一色
    dn = tok(it['color'])
    for x in im:
        if tok(x['color']) == dn: return x
    for x in im:
        if set(strip(tok(x['color']))) == set(strip(dn)): return x
    segs = [strip(tok(z)) for z in it['color'].split('・')[0].split('/') if tok(z)]
    p = segs[0] if segs else []
    best = [x for x in im if strip(tok(x['color']))[:len(p)] == p or
            ([strip(tok(z)) for z in x['color'].split('/') if tok(z)] or [[]])[0] == p]
    if len({x['color'] for x in best}) == 1: return max(best, key=lambda x: x['px'])
    return None
FABK = re.compile(r'\b(shell|lining|liner|insulation|palm|fabric|material|membrane|leather|merino|fleece|acrylic|polyester|nylon|denier|cordura)\b|%', re.I)
KEEP = re.compile(r'尺寸|重量|容量|\d\s*(cm|mm|L|g|kg|公升|公分)\b', re.I)
def thumb(h):
    if h in THUMB: return
    im = Image.open(R + f'big/{h}.jpg'); im.thumbnail((200, 200), Image.LANCZOS)
    b = io.BytesIO(); im.convert('RGB').save(b, 'JPEG', quality=72)
    THUMB[h] = 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()
for it in D: NCOL[it['style']] = NCOL.get(it['style'], 0) + 1
st = dict(spec=0, same=0, main=0, other=0)
for it in D:
    e = C.get(it['style'])
    if not e: continue
    it['w28o'] = {k: it[k] for k in F if k in it}
    pg = e['pages'][0]; it['w28'] = {'p': pg, 'sec': sec(pg)}
    if e['bul_zh']:
        old = [l for l in (it.get('dt') or '').split('\n') if l.strip() and KEEP.search(l)]
        new = ['• ' + z for z in e['bul_zh']]
        it['dt'] = '\n'.join(new + [l for l in old if l.lstrip('•・ ') not in e['bul_zh']])
        fab = [z for b, z in zip(e['bul_en'], e['bul_zh']) if FABK.search(b)]
        if fab: it['fab'] = '；'.join(fab)
        st['spec'] += 1
    im = e['imgs']
    if not im: continue
    g0 = list(it.get('gal') or []); cap0 = it.get('galCap') or '細節圖'
    caps0 = list(it.get('galCaps') or [cap0] * len(g0))
    x = match(it, im)
    if x:
        st['same'] += 1
        pre = [x['h']]; pc = [f'原廠目錄 W28 p.{x["page"]}｜{x["color"]}']
        good = True   # 2026-12-14 Marc：一律以 W28 目錄圖為準
        if good:
            st['main'] += 1
            if it.get('doll') and it['doll'] not in g0: g0.insert(0, it['doll']); caps0.insert(0, '原本主圖（' + (it.get('refTag') or ('示意圖' if it.get('ref') else '官網')) + '）')
            it['doll'] = x['h']; thumb(x['h']); it['imgSrc'] = f'原廠目錄 W28 p.{x["page"]}（{x["color"]}）'
            for k in ('ref', 'refTag', 'crf', 'crfCap'): it.pop(k, None)
    else:
        st['other'] += 1
        seen = set(); pre = []; pc = []
        for y in im:
            if y['color'] in seen: continue
            seen.add(y['color']); pre.append(y['h']); pc.append(f'原廠目錄 W28 p.{y["page"]}｜目錄他色 {y["color"]}（款式參考，顏色以本色為準）')
    g = []; caps = []
    for h, c in list(zip(pre, pc)) + list(zip(g0, caps0)):
        if h in g or h == it.get('doll') and h not in pre: continue
        g.append(h); caps.append(c)
    it['gal'] = g; it['galCaps'] = caps; it['galCap'] = caps[0] if caps else cap0
open(R + 'data.js', 'w').write(head + '\nwindow.SDR_ITEMS=' + json.dumps(D, ensure_ascii=False) + tail)
used = {i['doll'] for i in D if i.get('doll')}
open(R + 'imgs.js', 'w').write('window.SDR_IMG=' + json.dumps({k: v for k, v in THUMB.items() if k in used}) + ';\n')
print(st)
