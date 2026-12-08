# DAKINE：把原廠官網（dakine.com 公開商品資料）的高清商品圖、材質、尺寸重量套進 tools/match/base.json → data.js、imgs.js、big/
# 圖片「寧缺勿錯」：品名要對得上（同代款，2.0 不配 1.0），顏色要全名相同；官網只寫主色時，只在訂單本同款沒有其他同主色配色、
#   且副色只是黑／白／灰／銀這類配色時才採用。對不上的不放圖，列在 tools/match/款式圖待補清單.tsv。
# 用法：python3 -I tools/apply_web.py   （web 圖快取在 ../web/img，沒有會自動下載 1600px）
import json, re, os, sys, io, html, hashlib, base64, collections, subprocess
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
CACHE = os.environ.get('DK_WEBIMG', R + '../web/img/')
os.makedirs(CACHE, exist_ok=True); os.makedirs(R + 'big', exist_ok=True)
D = json.load(open(R + 'tools/match/base.json'))
P = json.load(open(R + 'tools/match/web_products.json'))
DROP = set(json.load(open(R + 'tools/match/drop_ids.json'))) if os.path.exists(R + 'tools/match/drop_ids.json') else set()

STOP = {'SURF', 'LEASH', 'X', 'THE', 'DAKINE', 'W', 'WITH'}
def tok(t):
    t = t.upper().replace('’', "'").replace('”', '"')
    t = re.sub(r'\b2\.0\b', ' V2 ', t); t = re.sub(r'\b3\.0\b', ' V3 ', t)
    t = re.sub(r"(\d+)'\s*(\d+)\"", r"\1FT\2IN", t); t = re.sub(r"(\d+)'", r"\1FT", t); t = re.sub(r'(\d/\d+)"', r'\1IN', t); t = t.replace('"', 'IN')
    t = re.sub(r'(\d+)FT\s+(\d+)IN', r'\1FT\2IN', t)
    t = re.sub(r'\b[ML]\s+(\d+L)\b', r'\1', t)
    for p in [r'-R\b', r'\bT\d+(-R)?\b', r'\b600D\b', r'\bRE?Y?CYCLED POLY(ESTER)?\b', r'\bREDESIGN\b', r'\bRAIL LOGO\b', r'\bUPDATED LOGO\b',
              r'\bSOLID COLORS\b', r'\bGRAPHIC/PRINTS\b', r'\bE\d\b']:
        t = re.sub(p, ' ', t)
    t = re.sub(r"\bWOMEN'?S\b", ' WOMENS ', t)
    t = t.replace('W/ ', 'W ').replace('W/', 'W ')
    ws = [w for w in re.split(r'[^A-Z0-9/+]+', t) if w and w not in STOP]
    ws = [{'GLOVES': 'GLOVE', 'MITTS': 'MITT', 'STRAPS': 'STRAP', 'PADS': 'PAD', 'LEASHES': 'LEASH'}.get(w, w) for w in ws]
    return frozenset(ws)
CN = lambda c: re.sub(r'[^A-Z0-9]', '', c.upper())
LEN = re.compile(r'\b\d+FT(\d+IN)?\b')
TRIM = {'WHITE', 'BLACK', 'GREY', 'GRAY', 'SILVER', 'RUBBER', 'CLEAR', ''}

W = collections.defaultdict(list); PB = {}
for p in P:
    base = p['title'].rsplit(' - ', 1)[0] if ' - ' in p['title'] else p['title']
    PB[p['id']] = p
    for v in p['variants']:
        fi = v.get('featured_image') or (p['images'][0] if p['images'] else None)
        if not fi: continue
        W[tok(base)].append(dict(cn=CN(v['option1'] or ''), col=v['option1'] or '', img=fi['src'], pid=p['id'], handle=p['handle']))

# ---------- 材質（官網英文 → 中文） ----------
PART = [('REMOVABLE STORM LINER', '可拆內層手套'), ('REMOVABLE LINER', '可拆內裡'), ('BODY', '主體'), ('LINING', '內裡'), ('SHELL', '外層'),
        ('PALM', '掌面'), ('INSULATION', '保暖層'), ('INSERT', '防水層'), ('STRAP', '背帶'), ('BACK', '背面'), ('OTHER', '其他'), ('EPS LINER', 'EPS 內襯'),
        ('BASE', '底部'), ('TRIM', '飾邊'), ('MESH', '網布'), ('FRAME', '鏡框'), ('LENS', '鏡片'), ('FOAM', '泡棉'), ('CORD', '繩')]
FIB = [('RECYCLED POLYETHYLENE TEREPHTHALATE', '回收 PET'), ('POLYETHYLENE TEREPHTHALATE', 'PET'), ('RECYCLED POLYVINYL CHLORIDE', '回收 PVC'),
       ('POLYVINYL CHLORIDE', 'PVC'), ('NON-P PVC', '無塑化劑 PVC'), ('NON P-PVC', '無塑化劑 PVC'), ('RECYCLED THERMOPLASTIC POLYURETHANE', '回收 TPU'),
       ('THERMOPLASTIC POLYURETHANE', 'TPU'), ('RECYCLED ACRYLONITRILE BUTADIENE STYRENE', '回收 ABS'), ('ACRYLONITRILE BUTADIENE STYRENE', 'ABS'),
       ('RECYCLED EXPANDED POLYSTYRENE', '回收 EPS'), ('EXPANDABLE POLYSTYRENE', 'EPS'), ('EXPANDED POLYSTYRENE', 'EPS'),
       ('ETHYLENE VINYL ACETATE', 'EVA'), ('CELLULOSE ACETATE PROPIONATE', 'CAP 醋酸纖維'), ('ETHYLENE PROPYLENE DIENE MONOMER', 'EPDM 橡膠'),
       ('RECYCLED POLYCARBONATE', '回收聚碳酸酯'), ('POLYCARBONATE', '聚碳酸酯'), ('RECYCLED POLYESTER', '回收聚酯纖維'), ('POLYESTER', '聚酯纖維'),
       ('RECYCLED NYLON', '回收尼龍'), ('NYLON', '尼龍'), ('RECYCLED POLYAMIDE', '回收聚醯胺'), ('RECYCLED POLYAMID', '回收聚醯胺'), ('POLYAMIDE', '聚醯胺'), ('POLYAMID', '聚醯胺'),
       ('POLYURETHANE', '聚氨酯（PU）'), ('POLYPROPLYLENE', '聚丙烯'), ('POLYPROPYLENE', '聚丙烯'), ('POLYETHYLENE', '聚乙烯'), ('POLYTHENE', '聚乙烯'),
       ('GOATSKIN LEATHER', '山羊皮'), ('GOAT LEATHER', '山羊皮'), ('COWHIDE LEATHER', '牛皮'), ('LEATHER', '皮革'), ('MERINO WOOL', '美麗諾羊毛'), ('WOOL', '羊毛'),
       ('COTTON', '棉'), ('ACRYLIC', '壓克力纖維'), ('SPANDEX', '彈性纖維'), ('ELASTANE', '彈性纖維'), ('SILICONE', '矽膠'), ('NEOPRENE', '氯丁橡膠'),
       ('MARINE GRADE STAINLESS STEEL SWIVELS', '海洋級不鏽鋼轉環'), ('STAINLESS STEEL', '不鏽鋼'), ('STAINLESS', '不鏽鋼'), ('RECYCLED TPU', '回收 TPU'), ('TPU', 'TPU'),
       ('RECYCLED EVA', '回收 EVA'), ('LOW IMPACT EVA', '低環境衝擊 EVA'), ('RUBBER', '橡膠'), ('ALUMINUM', '鋁'), ('STEEL', '鋼')]
WORD = [('WITH PFC-FREE DWR', '，無 PFC 防潑水處理'), ('PFC-FREE DWR', '無 PFC 防潑水處理'), ('HI LOFT', '高蓬鬆棉'), ('HI-LOFT', '高蓬鬆棉'),
        ('4-WAY STRETCH', '四向彈性'), ('2-WAY STRETCH', '雙向彈性'), ('MID-WEIGHT', '中磅'), ('FLEECE', '刷毛'), ('TRICOT', '經編布'),
        ('RIPSTOP', '格紋防撕裂布'), ('COATED', '塗層'), ('DIAMOND', '菱格'), ('TOUCH SCREEN COMPATIBLE', '可觸控螢幕'), ('GLOVE', '手套'), ('MITT', '連指'),
        ('RECYCLED', '回收'), ('SYNTHETIC SUEDE', '合成麂皮'), ('WEBBING', '織帶'), ('MOLDED', '模壓'), ('AND', '＋')]
def zhPart(t):
    for a, b in FIB: t = re.sub(r'\b' + re.escape(a) + r'\b', b, t)
    for a, b in WORD: t = re.sub(r'\b' + re.escape(a) + r'\b', b, t)
    t = re.sub(r'\s+', ' ', t).replace(' ，', '，').strip()
    return re.sub(r'\s*,\s*', '、', t)
def materials(body):
    out = []
    for li in re.findall(r'<li>(.*?)</li>', body or '', re.S):
        t = html.unescape(re.sub('<[^>]+>', '', li)).replace('¬Æ', '®').strip().rstrip(';').upper()
        if '%' not in t or 'PROTECTION AGAINST' in t: continue
        lab = ''
        m = re.match(r'^([A-Z ]+?)\s*:\s*(.*)$', t)
        if m:
            for a, b in PART:
                if m.group(1).strip() == a: lab = b; t = m.group(2); break
        t = zhPart(t)
        if re.search(r'[A-Z]{3,}', re.sub(r'GORE-TEX|DK DRY|EPE|GORE|PLUS|WARM|STANDARD|TECHNOLOGY|DAKINE|FRIENDLY|FOAM|AX|REV|PU|RPET|RUBBERTEC|MICROFIBER|DOBBY|LAYER|QUICKCLIP|MATERIALS|LINER|PROVIDES|THUMB|WIPE|OPEN|CELL|PADDED|LIGHTWEIGHT|DURABLE|HARD|SHELL|EAR|PADS|AUDIO|SYSTEM|COMPATIBLE|REMOVABLE|INNER|LENS|SLEEVE|BAG|GOGGLE|DUAL|STRAP|ADJUSTMENT|SECURE|FIT|SILICONE|LINING|BLEND|URETHANE|MICROFLEECE|SWIVELS|MARINE|GRADE|PATTERN|GRIPPER|POLY|EVA|PET|PVC|TPU|ABS|EPS|CAP|EPDM', '', t)):
            continue  # 還有沒翻到的英文字，寧可不放
        t = t.replace('GORE-TEX EPE GORE PLUS WARM TECHNOLOGY', 'GORE-TEX ePE GORE PLUS WARM 技術').replace('GORE-TEX EPE GORE STANDARD TECHNOLOGY', 'GORE-TEX ePE 標準技術').replace('GORE-TEX® EPE', 'GORE-TEX ePE')
        out.append((lab + '：' if lab else '') + t)
    return list(dict.fromkeys(out))
def dims(body):
    out = []
    for li in re.findall(r'<li>(.*?)</li>', body or '', re.S):
        t = html.unescape(re.sub('<[^>]+>', '', li)).strip()
        m = re.search(r'\[\s*([\d.]+\s*x\s*[\d.]+(?:\s*x\s*[\d.]+)?)\s*cm\s*\]', t, re.I)
        if m:
            pre = re.match(r'^\s*([A-Za-z ]+?)\s*-', t)
            lab = {'packed': '收納後', 'expanded': '展開'}.get(pre.group(1).strip().lower(), '') if pre else ''
            out.append(f"{lab + ' ' if lab else ''}尺寸 {m.group(1).replace(' ', '')} cm".strip())
        m = re.search(r'\[\s*([\d.]+)\s*kgs?\s*\]', t, re.I)
        if m: out.append(f'重量 {m.group(1)} kg')
        m = re.match(r'^\s*([\d.]+)\s*L\s*$', t)
        if m: out.append(f'容量 {m.group(1)}L')
    return list(dict.fromkeys(out))[:4]

# ---------- 配對 ----------
bygrp = collections.defaultdict(list)
for it in D: bygrp[it['grp']].append(it)
def match(it):
    t = tok(it['bookDesc']); cand = W.get(t)
    if not cand:
        t2 = frozenset(w for w in t if not LEN.fullmatch(w))
        if t2 != t: cand = W.get(t2)
    if not cand: return None, None
    col = it['color'].split('・')[0]
    c = CN(col)
    m = [w for w in cand if w['cn'] == c]
    if m: return 'exact', m[0]
    seg = [x.strip() for x in col.upper().split('/')]
    sib = [x for x in bygrp[it['grp']] if CN(x['color'].split('/')[0]) == CN(seg[0])]
    m = [w for w in cand if w['cn'] == CN(seg[0])]
    if m and len(sib) == 1 and all(x in TRIM for x in seg[1:]): return 'main', m[0]
    return 'model', cand[0]

def fetch(u):
    f = CACHE + hashlib.md5(u.split('?')[0].encode()).hexdigest()[:12] + '.jpg'
    if not os.path.exists(f):
        subprocess.run(['curl', '-s', '-A', 'Mozilla/5.0', '-o', f, u + ('&' if '?' in u else '?') + 'width=1600'], check=False)
    return f
THUMB = {}
def saveImg(u):
    src = fetch(u); h = hashlib.md5(u.split('?')[0].encode()).hexdigest()[:12]
    if h in THUMB: return h
    im = Image.open(src)
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA'); bg = Image.new('RGB', im.size, 'white'); bg.paste(im, mask=im.split()[3]); im = bg
    im = im.convert('RGB')
    if max(im.size) < 1000: return None   # 不夠清楚不放
    b = im.copy(); b.thumbnail((1400, 1400), Image.LANCZOS); b.save(R + f'big/{h}.jpg', quality=88, optimize=True)
    t = im.copy(); t.thumbnail((360, 360), Image.LANCZOS); bb = io.BytesIO(); t.save(bb, 'JPEG', quality=78)
    THUMB[h] = 'data:image/jpeg;base64,' + base64.b64encode(bb.getvalue()).decode()
    return h

# ---------- 型錄裁圖（PDF 目錄原生解析度裁下，不放大；只在型錄色名＝訂單本色名時採用，見 catalog_map.json） ----------
CMAP = json.load(open(R + 'tools/match/catalog_map.json')) if os.path.exists(R + 'tools/match/catalog_map.json') else {}
def saveCat(i):
    f = R + 'tools/match/' + CMAP[i]['file']
    im = Image.open(f).convert('RGB')
    h = hashlib.md5(open(f, 'rb').read()).hexdigest()[:12]
    if h not in THUMB:
        im.save(R + f'big/{h}.jpg', quality=92, optimize=True)
        t = im.copy(); t.thumbnail((360, 360), Image.LANCZOS); bb = io.BytesIO(); t.save(bb, 'JPEG', quality=85)
        THUMB[h] = 'data:image/jpeg;base64,' + base64.b64encode(bb.getvalue()).decode()
    return h

XANCHOR = set(json.load(open(R + 'tools/match/excel_anchor_ids.json'))) if os.path.exists(R + 'tools/match/excel_anchor_ids.json') else set()
# ---------- 訂單本內嵌小圖（Excel xl/media，100x100，原生尺寸；最低優先：dakine.com 與型錄都沒圖才用；excel_map.json 只收逐張目視確認顏色相符的款色） ----------
XMAP = json.load(open(R + 'tools/match/excel_map.json')) if os.path.exists(R + 'tools/match/excel_map.json') else {}
def saveXl(i):
    f = R + 'tools/match/' + XMAP[i]['file']
    im = Image.open(f).convert('RGB')
    h = hashlib.md5(open(f, 'rb').read()).hexdigest()[:12]
    if h not in THUMB:
        im.save(R + f'big/{h}.jpg', quality=92, optimize=True)
        t = im.copy(); t.thumbnail((360, 360), Image.LANCZOS); bb = io.BytesIO(); t.save(bb, 'JPEG', quality=88)
        THUMB[h] = 'data:image/jpeg;base64,' + base64.b64encode(bb.getvalue()).decode()
    return h

# ---------- 訂單本內嵌小圖「共用」（Marc 同意：先放共用的小圖，有圖就好）；最低優先，在 Excel 同色之後 ----------
XSHARED = json.load(open(R + 'tools/match/excel_shared_map.json')) if os.path.exists(R + 'tools/match/excel_shared_map.json') else {}
def saveShared(i):
    f = R + 'tools/match/' + XSHARED[i]['file']
    im = Image.open(f).convert('RGB')
    h = hashlib.md5(open(f, 'rb').read()).hexdigest()[:12]
    if h not in THUMB:
        im.save(R + f'big/{h}.jpg', quality=92, optimize=True)
        t = im.copy(); t.thumbnail((360, 360), Image.LANCZOS); bb = io.BytesIO(); t.save(bb, 'JPEG', quality=88)
        THUMB[h] = 'data:image/jpeg;base64,' + base64.b64encode(bb.getvalue()).decode()
    return h

SEASON = {'SP28': 'S28 春夏', 'FA28': 'F28 秋冬'}
st = collections.Counter(); miss = []
for it in D:
    kind, w = match(it)
    if it['id'] in DROP and kind in ('main',): kind = 'model'
    body = PB[w['pid']]['body_html'] if w else ''
    mats = materials(body); dm = dims(body)
    it['doll'] = ''; it['photos'] = []
    if kind in ('exact', 'main'):
        h = saveImg(w['img'])
        if h: it['doll'] = h; it['imgSrc'] = 'dakine.com/products/' + w['handle']
    if not it['doll'] and it['id'] in CMAP:
        it['doll'] = saveCat(it['id']); it['imgSrc'] = '型錄第 %d 頁（PDF 裁圖，色名 %s）' % (CMAP[it['id']]['page'], CMAP[it['id']]['catcolor']); kind = 'catalog'
    if not it['doll'] and it['id'] in XMAP:
        it['doll'] = saveXl(it['id']); it['imgSrc'] = '訂單本內嵌小圖（Excel，100px，原生尺寸）'; kind = 'excel'
    if not it['doll'] and it['id'] in XSHARED:
        it['doll'] = saveShared(it['id']); it['imgSrc'] = '訂單本內嵌小圖（Excel 共用小圖，可能是同款其他顏色，色別以實品為準；100px，原生尺寸）'; kind = 'excel_shared'
    st[kind or 'none'] += 1
    if mats: it['fab'] = '材質：' + '；'.join(mats)
    if dm:
        it['dt'] = (it.get('dt') or '').rstrip() + ('\n' if it.get('dt') else '') + '\n'.join('• ' + x for x in dm)
    sea = it.pop('season', '')
    if not sea and it['sheet'] in ('衝浪', '單車'): sea = 'SP28'
    it['drop'] = SEASON.get(sea, '季別待確認'); it['mon'] = it['drop']
    it['icon'] = '常青款' if it.get('icon') == '常青款' or it.get('mon') == '常青款' else it.get('icon', '')
    it['series'] = it.get('theme') or ''
    it['style'] = it['style'] or ''
    if not it['doll']:
        why = {'model': '官網有同款但沒有這個新配色', None: '官網查無此款（新款或改版）'}.get(kind, '官網圖不夠清楚')
        if it['id'] in XANCHOR:
            why += '；訂單本有內嵌小圖，但小圖裡的顏色與這個配色不符（多為同款其他顏色共用的圖），未採用'
        miss.append((it['id'], it['sheet'], it['zh'], it['en'], it['color'], why))
# 常青款旗標：base.json 的 mon 原本是 常青款／季節款
for it, b in zip(D, json.load(open(R + 'tools/match/base.json'))):
    it['icon'] = '常青款' if b['mon'] == '常青款' else ''
open(R + 'data.js', 'w').write('// DAKINE S28/F28 商品資料（%d 款色）：tools/build_data.py（台灣訂單本）＋ tools/apply_web.py（官網高清圖、材質）。price＝台灣建議售價(NTD)，null＝定價待定；moq＝原表 MOQ；mon／drop＝季別（不放原廠日期）。\nwindow.SDR_ITEMS=' % len(D) + json.dumps(D, ensure_ascii=False) + ';\n')
open(R + 'imgs.js', 'w').write('window.SDR_IMG=' + json.dumps(THUMB) + ';\n')
used = {it['doll'] for it in D if it['doll']}
for f in os.listdir(R + 'big'):
    if f.endswith('.jpg') and f[:-4] not in used: os.remove(R + 'big/' + f)
with open(R + 'tools/match/款式圖待補清單.tsv', 'w') as f:
    f.write('款色\t分頁\t中文品名\t英文品名\t顏色\t原因\n')
    for r in miss: f.write('\t'.join(map(str, r)) + '\n')
print('配對', dict(st), '有圖', len(used), '款色有圖', sum(1 for i in D if i['doll']), '缺圖', len(miss),
      '有材質', sum(1 for i in D if i.get('fab')), '季別', collections.Counter(i['drop'] for i in D))
