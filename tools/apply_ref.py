# DAKINE：沒有圖／只有共用錯色小圖的款色，補「示意圖」（舊款、同款他季同色系、近似款、同款他色）。
# 輸入：tools/match/ref_map.json（ref/select_ref.py 產出：款色 id → 來源圖 URL、配對說明；選圖用的官網商品清單見 tools/match/ref_tools/）。
# 動作：下載來源圖（官網 CDN，width=1600）→ big/<md5(url)[:12]>.jpg（長邊 ≤1400）＋ imgs.js 縮圖 → data.js 款色 doll／ref／imgSrc。
# 用法：python3 -I tools/apply_ref.py   （可重複執行；圖片快取在 ../ref/img，沒有會自動下載）
import json, os, re, io, base64, hashlib, subprocess, collections
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
CACHE = os.environ.get('DK_REFIMG', R + '../ref/img/'); os.makedirs(CACHE, exist_ok=True)
REF = json.load(open(R + 'tools/match/ref_map.json'))
s = open(R + 'data.js').read(); head, body = s.split('\nwindow.SDR_ITEMS=', 1)
D = json.loads(body[:body.rindex(']') + 1]); tail = body[body.rindex(']') + 1:]
t = open(R + 'imgs.js').read(); THUMB = json.loads(t[t.index('=') + 1:t.rindex(';')])
BY = {i['id']: i for i in D}
def fetch(u):
    f = CACHE + hashlib.md5(u.split('?')[0].encode()).hexdigest()[:12] + '.jpg'
    if not os.path.exists(f) or os.path.getsize(f) < 2000:
        subprocess.run(['curl', '-s', '-L', '-m', '60', '-A', 'Mozilla/5.0', '-o', f, u + '?width=1600'], check=False)
    return f
def save(u):
    h = hashlib.md5(u.split('?')[0].encode()).hexdigest()[:12]
    if os.path.exists(R + f'big/{h}.jpg') and h in THUMB: return h
    im = Image.open(fetch(u)); im.load()
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA'); bg = Image.new('RGB', im.size, 'white'); bg.paste(im, mask=im.split()[3]); im = bg
    im = im.convert('RGB')
    b = im.copy(); b.thumbnail((1400, 1400), Image.LANCZOS); b.save(R + f'big/{h}.jpg', quality=88, optimize=True)
    th = im.copy(); th.thumbnail((200, 200), Image.LANCZOS); bb = io.BytesIO(); th.save(bb, 'JPEG', quality=72)
    THUMB[h] = 'data:image/jpeg;base64,' + base64.b64encode(bb.getvalue()).decode()
    return h
def label(r):
    tail = '；實品以 S28/F28 新品為準'
    if r['kind'] == 'sib': return '示意圖：本款其他顏色的圖，色別以實品為準' + tail
    if r['tier'] >= 2.0 and r['colscore'] >= 1.6: return f"示意圖：官網舊款／他區同款「{r['model']}」{r['color']}色圖（同色系）" + tail
    if r['tier'] >= 2.0: return f"示意圖：官網舊款／他區同款「{r['model']}」{r['color']}色圖（色別非本色）" + tail
    return f"示意圖：近似款「{r['model']}」{r['color']}色圖（非本款）" + tail
st = collections.Counter()
for i in D: i.pop('ref', None)
for k, r in REF.items():
    it = BY[k]
    if r['kind'] == 'sib': h = r['doll']
    else: h = save(r['img'])
    it['doll'] = h; it['ref'] = label(r)
    it['imgSrc'] = '示意圖（' + (r['url'] or '同款其他顏色') + '）'
    st[r['case']] += 1
open(R + 'data.js', 'w').write(head + '\nwindow.SDR_ITEMS=' + json.dumps(D, ensure_ascii=False) + tail)
used = {i['doll'] for i in D if i['doll']}
open(R + 'imgs.js', 'w').write('window.SDR_IMG=' + json.dumps({k: v for k, v in THUMB.items() if k in used}) + ';\n')
print(dict(st), '款色有圖', sum(1 for i in D if i['doll']), '示意圖', sum(1 for i in D if i.get('ref')))
