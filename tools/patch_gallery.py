# 前台「細節圖」（2026-12-10）：data.js 的 gal（多張）放進實體圖位置，按鈕叫「細節圖 N」；有顏色示意 crf 時接在最後。
# 用法：python3 -I tools/patch_gallery.py   （patch_color_ref.py 之後跑；已套過會跳過，錨點找不到就停）
import os, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
p = R + 'index.html'; s = open(p).read()
if 'galOnly' in s: print('已套過'); sys.exit()
E = [
 ("ITEMS.forEach(i=>{ if(i.crf&&!(i.photos||[]).length){ i.photos=[i.crf]; i.phcap=[i.crfCap]; i.crfOnly=true; } });",
  "// 細節圖（2026-12-10）：官網／evo 商品頁的多角度、細節、規格圖，一個款色多張；顏色示意接在最後\n"
  "ITEMS.forEach(i=>{ if((i.photos||[]).length) return; const g=i.gal||[], n=g.length; if(n){ i.photos=[...g]; i.phcap=g.map((_,k)=>`${i.galCap}｜${k+1}/${n}`); i.galOnly=true; i.galN=n; } if(i.crf){ i.photos=[...(i.photos||[]),i.crf]; i.phcap=[...(i.phcap||[]),i.crfCap]; if(!n) i.crfOnly=true; } });"),
 ("${it.crfOnly?'顏色示意':(it.rpBorrowOnly?'同款實體圖':'實體圖')}${ph.length>1?' '+ph.length:''}</button>",
  "${it.galOnly?'細節圖 '+it.galN+(it.crf?'＋色':''):(it.crfOnly?'顏色示意':(it.rpBorrowOnly?'同款實體圖':'實體圖'))}${(!it.galOnly&&ph.length>1)?' '+ph.length:''}</button>"),
 ("<button data-lbk=\"photo\" aria-pressed=\"${isP}\">${it.crfOnly?'顏色示意':'實體圖'}</button>",
  "<button data-lbk=\"photo\" aria-pressed=\"${isP}\">${it.galOnly?'細節圖':(it.crfOnly?'顏色示意':'實體圖')}</button>"),
 ("const hasImg = h=>!!(h&&(IMG[h]||RP[h]));", "const GALSET=new Set(ITEMS.flatMap(i=>i.gal||[]));   // 細節圖沒有縮圖，Excel 直接抓 big/\nconst hasImg = h=>!!(h&&(IMG[h]||RP[h]||GALSET.has(h)));"),
 ("const h=(it.photos&&!it.crfOnly&&it.photos[0])||it.doll;", "const h=it.doll||(it.photos&&!it.crfOnly&&it.photos[0]);"),
]
for a, b in E:
    n = s.count(a)
    if n != 1: sys.exit(f'錨點 {n} 次，停：{a[:70]}')
    s = s.replace(a, b)
open(p, 'w').write(s); print('OK', len(E))
