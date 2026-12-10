# 前台套「顏色示意」（2026-12-10）：data.js 的 crf／crfCap 放在原「實體圖」位置，按鈕叫「顏色示意」；黃標文字用 refTag（例：本款他色）。
# 用法：python3 -I tools/patch_color_ref.py   （adapt_from_dstc.py 重產 index.html 後要再跑；已套過會跳過，錨點找不到就停）
import os, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
p = R + 'index.html'; s = open(p).read()
if 'crfOnly' in s: print('已套過'); sys.exit()
E = [
 ("// 單色款式圖：", "// 顏色示意（2026-12-10）：沒有實體圖的款色，放官網其他商品的同色圖，只看顏色\nITEMS.forEach(i=>{ if(i.crf&&!(i.photos||[]).length){ i.photos=[i.crf]; i.phcap=[i.crfCap]; i.crfOnly=true; } });\n// 單色款式圖："),
 ("${it.rpBorrowOnly?'同款實體圖':'實體圖'}${ph.length>1?' '+ph.length:''}</button>", "${it.crfOnly?'顏色示意':(it.rpBorrowOnly?'同款實體圖':'實體圖')}${ph.length>1?' '+ph.length:''}</button>"),
 ("<button data-pic=\"photo\"${ph.length?'':' disabled title=\"實體圖待更新\"'}${(it.rpBorrow||it.rpNote)?` title=\"${esc(it.rpBorrow||it.rpNote)}\"`:''}>", "<button data-pic=\"photo\"${ph.length?'':' disabled title=\"實體圖待更新\"'}${(it.rpBorrow||it.rpNote||it.crfCap)?` title=\"${esc(it.rpBorrow||it.rpNote||it.crfCap)}\"`:''}>"),
 ("`<span class=\"refb\" title=\"${esc(it.ref)}\">示意圖</span>`", "`<span class=\"refb\" title=\"${esc(it.ref)}\">${esc(it.refTag||'示意圖')}</span>`"),
 ("`<span class=\"refb\">示意圖</span>`", "`<span class=\"refb\">${esc(it.refTag||'示意圖')}</span>`"),
 ("<button data-lbk=\"photo\" aria-pressed=\"${isP}\">實體圖</button>", "<button data-lbk=\"photo\" aria-pressed=\"${isP}\">${it.crfOnly?'顏色示意':'實體圖'}</button>"),
 ("const h=(it.photos&&it.photos[0])||it.doll;", "const h=(it.photos&&!it.crfOnly&&it.photos[0])||it.doll;"),
 ("it.rpNote?'【實體圖】'+it.rpNote:''].filter(Boolean).join('\\n'),it.price||null", "it.rpNote?'【實體圖】'+it.rpNote:'',it.crfOnly?'【顏色示意】實體圖欄放的是'+it.crfCap.replace(/^顏色示意：/,''):'',it.refTag?'【款式圖】'+it.ref:''].filter(Boolean).join('\\n'),it.price||null"),
]
for a, b in E:
    n = s.count(a)
    if n != 1: sys.exit(f'錨點 {n} 次，停：{a[:60]}')
    s = s.replace(a, b)
open(p, 'w').write(s); print('OK', len(E))
