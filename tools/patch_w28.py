# 前台：W28 原廠目錄（2026-12-14）。細節圖每張各自說明（galCaps）、商品細節加「原廠目錄 W28 p.N」、Excel 備註【原廠目錄】。
# 用法：python3 -I tools/patch_w28.py   （patch_gallery.py 之後跑；已套過會跳過，錨點找不到就停）
import os, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
p = R + 'index.html'; s = open(p).read()
if 'it.w28' in s: print('已套過'); sys.exit()
DET = "${open?`<div class=\"detail\">${it.dt?"
E = [
 ("i.phcap=g.map((_,k)=>`${i.galCap}｜${k+1}/${n}`);", "i.phcap=g.map((_,k)=>`${(i.galCaps&&i.galCaps[k])||i.galCap}｜${k+1}/${n}`);", 1),
 (DET, "${open?`<div class=\"detail\">${it.w28?`<div><h4>原廠目錄</h4><p>W28 型錄 p.${it.w28.p}${it.w28.sec?'・'+esc(it.w28.sec):''}（規格依原廠目錄翻譯）</p></div>`:''}${it.dt?", 2),
 ("it.refTag?'【款式圖】'+it.ref:''].filter(Boolean)", "it.refTag?'【款式圖】'+it.ref:'',it.w28?'【原廠目錄】W28 p.'+it.w28.p:''].filter(Boolean)", 1),
]
for a, b, n in E:
    c = s.count(a)
    if c != n: sys.exit(f'錨點 {c} 次（應 {n}），停：{a[:70]}')
    s = s.replace(a, b)
open(p, 'w').write(s); print('OK', len(E))
