# DAKINE：apply_web.py 嚴格配色沒配到、但 dakine.com 有同款同色的款色，改用官網正確顏色的高清圖（2026-12-10 逐張目視確認）。
# 對照：tools/match/web_extra_map.json（款色 id → 官網 handle、圖網址、官網色名、配對方式）。
# 配對方式：全名相同／色號對到（同色號在別款已確認的官網色名）／主色相同（訂單本「BLACK/CASTLEROCK」對官網「Black」）／多字顏色相符（雪鏡、鏡片、衝浪板袋）。
# 目視排除（款式或配色和官網不同）：Rail Tech Ballcap、Gripper、Seeker Backpack 10L／Hip Pack 6L、Sender D3O Knee Pads。
# 用法：python3 -I tools/apply_web_extra.py   （在 apply_web.py、apply_ref.py 之後跑；可重複執行）
import json, os, io, base64, hashlib, subprocess
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
CACHE = os.environ.get('DK_WEBIMG', R + '../web/img/'); os.makedirs(CACHE, exist_ok=True)
M = json.load(open(R + 'tools/match/web_extra_map.json'))
s = open(R + 'data.js').read(); head, body = s.split('\nwindow.SDR_ITEMS=', 1)
D = json.loads(body[:body.rindex(']') + 1]); tail = body[body.rindex(']') + 1:]
t = open(R + 'imgs.js').read(); THUMB = json.loads(t[t.index('=') + 1:t.rindex(';')])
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
n = 0
for it in D:
    m = M.get(it['id'])
    if not m: continue
    it['doll'] = save(m['img']); it.pop('ref', None)
    it['imgSrc'] = 'dakine.com/products/' + m['handle']; n += 1
open(R + 'data.js', 'w').write(head + '\nwindow.SDR_ITEMS=' + json.dumps(D, ensure_ascii=False) + tail)
used = {i['doll'] for i in D if i['doll']}
open(R + 'imgs.js', 'w').write('window.SDR_IMG=' + json.dumps({k: v for k, v in THUMB.items() if k in used}) + ';\n')
print('改用官網圖', n, '／示意圖剩', sum(1 for i in D if i.get('ref')), '／官網圖', sum(1 for i in D if str(i.get('imgSrc', '')).startswith('dakine.com')))
