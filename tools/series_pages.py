# 系列款式總覽圖：原廠 S28/F28 型錄（PDF 每頁內嵌 1530×990 原圖）→ series/sNN.jpg（NN＝型錄頁碼）
# 遮掉型錄右上角日期（不放原廠日期）與「$00.00」價格欄；對照表 tools/match/series_pages.json（'分頁|系列' → 頁碼）
import json, re, os, collections
from PIL import Image, ImageDraw
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
SRC = os.environ.get('DK_PDFIMG', R + '../inputs/hi/')
D = json.load(open(R + 'tools/match/base.json')); OCR = json.load(open(R + 'tools/match/catalog_ocr.json'))
M = collections.defaultdict(set)
for it in D:
    m = re.search(r'型錄第 (\d+) 頁', it.get('series') or '')
    if m and it.get('theme'): M[it['sheet'] + '|' + it['theme']].add(int(m.group(1)))
pages = sorted({p for v in M.values() for p in v})
for p in pages:
    f = SRC + 'i-%03d.jpg' % (p - 1)
    im = Image.open(f).convert('RGB'); W, H = im.size; d = ImageDraw.Draw(im)
    sx = W / Image.open(f).size[0]
    for box, t, sc in OCR.get('hi/i-%03d.jpg' % (p - 1), []):
        u = t.upper().replace(' ', '')
        if re.search(r'\d{1,2}\.\d{1,2}\.20\d\d', u) or re.search(r'\$\d|\$0|^\$', u) or re.search(r'^D\.10\d\.?$', u):
            xs = [q[0] for q in box]; ys = [q[1] for q in box]
            x0, y0, x1, y1 = min(xs) - 3, min(ys) - 2, max(xs) + 3, max(ys) + 2
            bg = im.getpixel((max(0, int(x0) - 2), max(0, int(y0) - 2)))
            d.rectangle([x0, y0, x1, y1], fill=bg)
    im.save(R + 'series/s%02d.jpg' % p, quality=90)
json.dump({k: sorted(v) for k, v in sorted(M.items())}, open(R + 'tools/match/series_pages.json', 'w'), ensure_ascii=False, indent=0)
print(len(M), 'series', len(pages), 'pages')
