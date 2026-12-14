# 前台：雪地分頁系列介紹改用 W28 目錄頁（series/wNNN.jpg）、雪地分頁介紹與形象圖、標頭寫「依原廠 W28 目錄整理」。
# 用法：python3 -I tools/patch_w28_series.py   （patch_w28.py 之後跑；可重複執行）
import os, sys, json, re
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
p = R + 'index.html'; s = open(p).read()
IMG = {
 '雪地|手套｜PEAK 頂級系列': ['w007', 'w008', 'w032'], '雪地|手套｜ALL MOUNTAIN 全山系列': ['w007', 'w032'],
 '雪地|手套｜DAYTRIPPER 入門系列': ['w007', 'w032'], '雪地|手套｜內襯・兒童・其他': ['w006'],
 '雪地|背包｜PEAK・Poacher 2.0': ['w060', 'w061', 'w059'], '雪地|背包｜ALL MOUNTAIN・Heli 2.0': ['w068', 'w069', 'w059'],
 '雪地|背包｜DAYTRIPPER・Mission': ['w059'], '雪地|雪具袋｜PEAK・Boundary／High Roller': ['w080'],
 '雪地|雪具袋｜ALL MOUNTAIN': ['w080'], '雪地|雪具袋｜DAYTRIPPER': ['w080'], '雪地|雪鞋包': ['w079', 'w105'],
 '雪地|頭頸保暖': ['w110'], '雪地|雪鏡與鏡片': ['w123'], '雪地|安全帽與護具': ['w123'], '雪地|雪具保養與配件': ['w149'],
 '雪地|聯名・MAYHEM／B4BC': ['w173', 'w177'], '雪地|簽名系列・RED GERARD／KAI JONES／JAMIE ANDERSON': ['w184', 'w186', 'w189'],
 '旅行箱袋|NEO COATED TRAVEL': ['w104', 'w105'],
}
INTRO = '雪地商品全部依原廠 W28（2028 冬季）目錄整理。Dakine 把手套、背包、雪具袋分成三級：PEAK 頂級（頂級機能、技術精準、職業級耐用）、ALL MOUNTAIN 全山（機能兼造型、用途廣）、DAYTRIPPER 入門（基本可靠、價格好入手）；另有頭頸保暖、雪鏡、安全帽與護具、雪具保養，以及 MAYHEM、B4BC 聯名與 Red Gerard、Kai Jones、Jamie Anderson 簽名系列。'
KEY = 'Kodiak 2.0／Titan 2.0 GORE-TEX 手套、Poacher 2.0 E2／Heli 2.0 Pro SBX 雪崩安全背包、Low Roller 雪板袋、Sector 雪鏡、Charger MIPS 安全帽'
i = s.index('const SERIES_IMG='); j = s.index(';\n', i)
SER = json.loads(s[i + len('const SERIES_IMG='):j]); SER = {k: v for k, v in SER.items() if not k.startswith('雪地|')}; SER.update(IMG)
s = s[:i] + 'const SERIES_IMG=' + json.dumps(SER, ensure_ascii=False) + s[j:]
s = re.sub(r' "雪地":\{t:"[^"]*",k:"[^"]*"\}', ' "雪地":{t:%s,k:%s}' % (json.dumps(INTRO, ensure_ascii=False), json.dumps(KEY, ensure_ascii=False)), s, count=1)
assert INTRO in s, 'SHEET_INTRO 雪地 錨點找不到'
E = [("const SERIES_HERO={};", "const SERIES_HERO={'雪地':'w004'};"),
     (".map(n=>'s'+String(n).padStart(2,'0'));", ".map(n=>typeof n==='string'?n:'s'+String(n).padStart(2,'0'));"),
     ("  let si=SHEET_INTRO[S.sheet];", "  if(S.sheet==='雪地'){ const O=Object.keys(SERIES_IMG).filter(k=>k.startsWith('雪地|')).map(k=>k.slice(3)); ents.sort((a,b)=>(O.indexOf(a.k)+1||99)-(O.indexOf(b.k)+1||99)); }   // 雪地系列照 W28 目錄順序\n  let si=SHEET_INTRO[S.sheet];"),
     ('      <button id="v-tree" type="button">系列樹狀圖</button>', '      <button id="v-tree" type="button">系列樹狀圖</button>\n      <a id="v-cat" class="navlink" href="catalog/DAKINE_W28_catalog_zh.pdf?v=20261214" download="DAKINE_W28_目錄_中文版.pdf" target="_blank" rel="noopener">目錄中文版</a>'),
     (".views button:not([aria-pressed=\"true\"]):hover{border-color:#fff;color:#fff}", ".views button:not([aria-pressed=\"true\"]):hover{border-color:#fff;color:#fff}\n.views a.navlink{border:1.5px solid rgb(255 255 255 / .45);padding:6px 14px;border-radius:999px;font-size:13px;color:color-mix(in srgb,var(--brand-ink) 75%,transparent);text-decoration:none;display:inline-flex;align-items:center}\n.views a.navlink:hover{border-color:#fff;color:#fff}\n@media (max-width:720px){ .views a.navlink{flex:1 1 auto;padding:0 6px;min-height:36px;font-size:12.5px;white-space:nowrap;justify-content:center} }"),
     ("<span>系列介紹（依原廠 S28/F28 型錄整理）</span>", "<span>系列介紹（${S.sheet==='雪地'?'依原廠 W28 冬季目錄整理':'依原廠 S28/F28 型錄整理'}）</span>")]
for a, b in E:
    if b in s: continue
    if s.count(a) != 1: sys.exit(f'錨點 {s.count(a)} 次，停：{a[:60]}')
    s = s.replace(a, b)
s = re.sub(r"const SXV='[^']*';", "const SXV='20261214b';", s, count=1)
open(p, 'w').write(s); print('OK')
