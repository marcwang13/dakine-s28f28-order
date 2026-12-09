# 把 DSTC 範本 index.html（dst-27fw-main-order，先複製成 index.html.dstc_base）改成 DAKINE S28/F28 新版 index.html。
# 照 PXG FW27（pxg-fw27-order/tools/adapt_from_dstc.py）的做法：每條取代都檢查次數，對不上就列出來停下，範本更新後重跑、逐條核對。
import re, sys, os, json
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
sys.path.insert(0, R + 'tools')
from dk_series import SHEET_INTRO as SI0
VER = sys.argv[1] if len(sys.argv) > 1 else '20261208d'
s = open(R + 'index.html.dstc_base').read()
FAIL = []
def rep(a, b, cnt=None, regex=False):
    global s
    n = len(re.findall(a, s)) if regex else s.count(a)
    if n == 0 or (cnt is not None and n != cnt):
        FAIL.append((n, a[:110])); return
    s = re.sub(a, b, s) if regex else s.replace(a, b)
def cut(start, end, new=''):
    global s
    try: i = s.index(start); j = s.index(end, i) + len(end)
    except ValueError: FAIL.append(('cut', start[:80])); return
    s = s[:i] + new + s[j:]

# --- 標題、品牌、色系（DAKINE：炭黑＋鏽橘） ---
rep('<title>DESCENTE 27FW 正式訂貨（27Q3Q4）</title>', '<title>DAKINE S28/F28 經銷訂貨</title>', 1)
rep('/* DSTC filter: four levels, four shapes */', '/* DAKINE：沿用 DSTC 篩選版面 */', 1)
rep('--acc:#0b57c2; --acc-ink:#ffffff; --acc-soft:#e1ecfb;', '--acc:#a63a17; --acc-ink:#ffffff; --acc-soft:#f6e3db;', 1)
rep('--brand:#0a3f94; --brand-ink:#ffffff; --brand-2:#072d6c;', '--brand:#1d1d1b; --brand-ink:#ffffff; --brand-2:#000000;', 1)
rep('--acc:#6aa5f5; --acc-ink:#0b1019; --acc-soft:#16294a;', '--acc:#e0703f; --acc-ink:#140c08; --acc-soft:#3a2117;', 2)
rep('--brand:#14408c; --brand-ink:#ffffff; --brand-2:#0c2b61;', '--brand:#1d1d1b; --brand-ink:#ffffff; --brand-2:#000000;', 2)
rep(':root{--heat:#0b57c2;--btn-pri:#0b57c2;--btn-sec-bg:#eef4fd;--btn-sec-bd:#0b57c2;--btn-sec-fg:#0b57c2}', ':root{--heat:#a63a17;--btn-pri:#a63a17;--btn-sec-bg:#f8ece6;--btn-sec-bd:#a63a17;--btn-sec-fg:#a63a17}', 1)
rep('--heat:#3f7fd9;--btn-pri:#1f5bb5;--btn-sec-bg:#16294a;--btn-sec-bd:#3f7fd9;--btn-sec-fg:#cfe0fb', '--heat:#e0703f;--btn-pri:#c25a2c;--btn-sec-bg:#3a2117;--btn-sec-bd:#e0703f;--btn-sec-fg:#f7d9cb', 2)
rep('--bg:#f2f4f8; --surface:#ffffff; --sunk:#e6ebf2; --line:#d2dae6; --fg:#121a26; --muted:#5d6979;', '--bg:#f5f3f1; --surface:#ffffff; --sunk:#ebe7e3; --line:#d9d3cd; --fg:#1d1d1b; --muted:#6b645e;', 1)
rep('--bg:#0b1019; --surface:#131a26; --sunk:#1b2433; --line:#2b384d; --fg:#e8eef7; --muted:#97a5ba;', '--bg:#0f0d0c; --surface:#181513; --sunk:#221e1b; --line:#3a332e; --fg:#efebe7; --muted:#a8a09a;', 2)
rep("const OV_COL=['#0a3f94','#3f7fd9','#8fb8ee','#c9dcf6',", "const OV_COL=['#1d1d1b','#a63a17','#e0703f','#f2b79b',", 1)
rep('#0a3f94', '#1d1d1b'); rep('FF0A3F94', 'FF1D1D1B')
rep('<b>DESCENTE</b><span>27FW 正式訂貨</span>', '<b>DAKINE</b><span>S28/F28 經銷訂貨</span>', 1)
rep('DESCENTE 業務', 'DAKINE 業務')

# --- 移除過往參考 UI（DAKINE 沒有前季銷售對照） ---
cut('    <div class="dnote" id="refnote">', '</details></div>\n')
cut('      <div class="lv lv-rg">', '</div></div>\n')
cut('        <label class="toggle"><input type="checkbox" id="hotsort">', '</label>\n')
rep("$('#hotsort').addEventListener('change',e=>{ S.hot=e.target.checked; renderList(); toListTop(); });\n", '', 1)
rep("document.getElementById('rgs').addEventListener('click',e=>{ const b=e.target.closest('[data-rg]'); if(b) setRefReg(b.dataset.rg); });\n", '', 1)

# --- 字串、key、前綴（localStorage 用 dks28-，跟舊版 dk-s28- 分開） ---
rep('dstc-27fw-', 'dks28-')
rep("'dstc-admin',", "'dstc-admin','dks28-admin',", 1)
rep("'dstc-", "'dks28-")
rep('DSTC27-', 'DK28-')
rep('DESCENTE 27FW 27Q3Q4', 'DAKINE S28/F28'); rep('DESCENTE_27Q3Q4', 'DAKINE_S28F28'); rep('DESCENTE 27Q3Q4', 'DAKINE S28/F28')
rep('韓幣 MSRP(₩)', '建議售價(NT$)'); rep('韓幣金額(₩)', '零售金額(NT$)')
rep('<div class="stat" hidden><small>韓幣金額</small>', '<div class="stat"><small>零售金額 NT$</small>', 1)
rep('金額暫以韓幣 MSRP（₩）計，台灣定價待定', '金額以台灣建議售價（NT$）計，定價待定的款色以 0 計', 1)
rep('｜台灣定價待定、尺寸參考前季等「資料待更新說明」見「總表」G 欄。', '｜定價待定、到貨月份等「資料待更新說明」見「總表」G 欄。', 1)
rep('。web=true 時不出現任何韓幣字樣', '', 1)

# --- 資料檔 ---
rep('<script src="ref.js?v=20261119u"></script>\n', '', 1)
for f in ['config', 'data', 'imgs', 'pc', 'rp', 'story']:
    rep(re.escape(f + '.js?v=') + r'\w+', f + '.js?v=' + VER, 1, regex=True)
rep('window.DSTC_', 'window.DK_'); rep('DSTC_REF.s', 'DK_REF.s'); rep('window.DST_STORY', 'window.DK_STORY')
rep('// 實體圖（rp.js）：DSTC_RPI', '// 實體圖（rp.js）：DK_RPI', 1)
rep('// 同款借圖（rp.js DSTC_RPB）', '// 同款借圖（rp.js DK_RPB）', 1)
rep('// 不一定正確的自己實拍（rp.js DSTC_RPN）', '// 不一定正確的自己實拍（rp.js DK_RPN）', 1)

# --- 一款一卡：同款各色用 grp 分組（DAKINE 同一款 T1／T2 配色是不同款號） ---
rep('data-unit="${esc(it.style)}"', 'data-unit="${esc(it.grp)}"')
rep("function unitsOf(items){ const m=new Map(); items.forEach(it=>{ if(!m.has(it.style)) m.set(it.style,[]); m.get(it.style).push(it); }); return [...m.values()]; }",
    "function unitsOf(items){ const m=new Map(); items.forEach(it=>{ if(!m.has(it.grp)) m.set(it.grp,[]); m.get(it.grp).push(it); }); return [...m.values()]; }", 1)
rep('rerenderUnit(BY[id].style)', 'rerenderUnit(BY[id].grp)')
rep('ITEMS.filter(x=>x.style===it.style)', 'ITEMS.filter(x=>x.grp===it.grp)')

# --- 分頁、大類、性別、季別 ---
rep("const SHEETS = ['NEO-ARCHIVE','TRAINING','RUNNING','INSPIRED','SNOW','WOMENS SNOW','PREMIUM TECH ESSENTIAL','WOMENS','ACC 配件','FTW RUNNING','FTW MOVEWEAR'];",
    "const SHEETS = ['生活系列','旅行箱袋','帽款','衝浪','單車','雪地'];", 1)
rep("const TAB_ORDER = ['RUNNING','INSPIRED','TRAINING','SNOW','WOMENS SNOW','PREMIUM TECH ESSENTIAL','WOMENS','ACC 配件','NEO-ARCHIVE','FTW RUNNING','FTW MOVEWEAR'];", "const TAB_ORDER = SHEETS.slice();", 1)
rep("const MONTH_ORDER = ['5月','6月','7月','8月','9月','10月','11月','12月'];", "const MONTH_ORDER = ['S28 春夏','F28 秋冬','季別待確認'];", 1)
CG = ['後背包', '腰包／斜背', '托特／旅行袋', '行李箱', '小物收納', '帽款', '手套', '雪板／雪鞋袋', '雪鏡', '護具／安全帽', '雪具配件', '衝浪配件', '單車裝備']
rep("const CG_ORDER=['上身','下身','配件','鞋類']; const GEN_ORDER=['男','女','中性'];",
    "const CG_ORDER=" + json.dumps(CG, ensure_ascii=False) + "; const GEN_ORDER=['中性','女','兒童'];", 1)
rep("function cgOf(i){ return i.div==='FTW'?'鞋類':i.div==='ACC'?'配件':i.part==='bottom'?'下身':'上身'; }", "function cgOf(i){ return i.cg||'小物收納'; }", 1)
rep("let S = {sheet:'TRAINING',", "let S = {sheet:'生活系列',", 1)
rep("const GEN_COL={'男':'#2f3e52','女':'#d8656c','中性':'#a48a6b'};", "const GEN_COL={'中性':'#1d1d1b','女':'#d8656c','兒童':'#e0a23f'};", 1)
rep("return ['男','女','中性'].filter(g=>m[g]).map(g=>m[g]);", "return ['中性','女','兒童'].filter(g=>m[g]).map(g=>m[g]);", 1)
rep("  const GEN_ORDER=['男','女','中性'];\n", "  const GEN_ORDER=['中性','女','兒童'];\n", 1)

# --- 卡片：台灣建議售價、季別（不放原廠日期）、MOQ、常青款 ---
rep("const big = h=>`big/${h}.jpg`;", "const big = h=>`big/${h}.jpg`;\nconst whenOf=it=>it.drop||'';  // 只顯示季別（S28 春夏／F28 秋冬），不放原廠上市日期\nconst grpPrices=it=>[...new Set(ITEMS.filter(x=>x.grp===it.grp).map(x=>x.price||0))].sort((a,b)=>a-b);\nconst priceTxt=it=>{ const ps=grpPrices(it).filter(Boolean); if(!ps.length) return '定價待定'; return '建議售價 NT$ '+fmt(ps[0])+(ps.length>1?'～'+fmt(ps[ps.length-1]):'')+(grpPrices(it).includes(0)?'（部分色定價待定）':''); };", 1)
rep("${it.icon?`<span class=\"tag\">${esc(it.icon)}</span>`:''}${it.eb?`<span class=\"tag eb\">${esc(ebLabel(it.eb))}</span>`:''}${refBadge(it)}${refColorHTML(it)}</div>",
    "${it.icon?`<span class=\"tag\">${esc(it.icon)}</span>`:''}${whenOf(it)?`<span class=\"tag eb\">${esc(whenOf(it))}</span>`:''}</div>", 1)
rep("<div class=\"code\">${esc(it.style||'')}${it.sku?' ／ '+esc(it.sku):''}${it.theme&&it.theme!=='CORE'?' ／ '+esc(it.theme)+(it.drop?' '+esc(it.drop):''):''}</div>",
    "<div class=\"code\">${esc(it.style||'')}${it.sku?' ／ '+esc(it.sku):''}${it.moq?' ／ MOQ '+esc(it.moq):''}</div>", 1)
rep("<div class=\"ordtop\"><div class=\"price\"><small>台灣定價待定</small></div>", "<div class=\"ordtop\"><div class=\"price\">${it.price?`<small>建議售價 NT$</small>${fmt(it.price)}`:'<small>定價待定</small>'}</div>", 1)
rep("<div class=\"share\">尺寸待更新（目前參考前季）${(it.photos||[]).length?'':'・實體圖待更新'}</div>", "", 1)
rep("${sh?(sh.ref?`<div class=\"share\">格子下方 %＝${esc(sh.k)}尺寸銷售佔比</div>`:`<div class=\"share\">上季 尺寸銷售佔比參考・<b>${esc(sh.k)}</b>${it.cat===\"短褲\"?\"（依長褲腰圍）\":\"\"}</div>`):\"\"}", "", 1)
rep("${it.theme&&it.theme!=='CORE'?' ／ '+esc(it.theme)+(it.drop?' '+esc(it.drop):''):''}・台灣定價待定・尺寸待更新（目前參考前季）${its.some(x=>!(x.photos||[]).length)?'・實體圖待更新':''}${refShare(it)?`・尺寸格下方 %＝${esc(refShare(it).k)}尺寸銷售佔比`:''}",
    "${whenOf(it)?' ／ '+esc(whenOf(it)):''}・${esc(priceTxt(it))}${it.moq?'・MOQ '+esc(it.moq):''}", 1)
rep("${it.icon?`<span class=\"tag\">${esc(it.icon)}</span>`:''}${refBadge(it)}</div>", "${it.icon?`<span class=\"tag\">${esc(it.icon)}</span>`:''}</div>", 1)
rep("<div class=\"meta\"><span class=\"tag c\">${esc(it.cc||'')}</span>${refColorHTML(it)}${it.eb?`<span class=\"tag eb\">${esc(ebLabel(it.eb))}</span>`:''}</div>",
    "<div class=\"meta\"><span class=\"tag c\">${esc(it.cc||'')}</span>${grpPrices(it).length>1?`<span class=\"tag\">${it.price?'NT$ '+fmt(it.price):'定價待定'}</span>`:''}</div>", 1)
rep("${refBtnHTML(it)}", "", 2)
rep("${refHTML(it)}\n", "", 2)
rep("const hay=[i.zh,i.en,i.ko,i.style,i.sku,i.color,i.cc,i.cat,i.theme]", "const hay=[i.zh,i.en,i.style,i.sku,i.color,i.cc,i.cat,i.theme,i.drop]", 1)
rep(".replace((it.run==='U'?/(<label class=\"sz[^\"]*\"><span>M<small)/:/(?!)/),'<span class=\"szbr\"></span>$1')", "", 2)
rep("<h4>材質與版型</h4>", "<h4>材質</h4>", 2)
rep("<button data-pic=\"doll\">款式圖</button>", "<button data-pic=\"doll\">商品圖</button>", 1)

# --- 資料待更新說明 ---
i = s.index('function dataNotes(web){'); j = s.index('\n}\n', i) + 3
s = s[:i] + r'''function dataNotes(web){
  const nNoP=ITEMS.filter(i=>!i.price).length, nImg=ITEMS.filter(i=>i.doll).length, nUnk=ITEMS.filter(i=>i.drop==='季別待確認').length;
  const L=[nNoP?`台灣建議售價依 Dakine 台灣訂單本；${nNoP}／${ITEMS.length} 款色原表尚未定價，標「定價待定」，定價後另行更新`:'台灣建議售價依 Dakine 台灣訂單本',
    '最終可下單款式、台灣主打款，待確認',
    `到貨月份（ETA）待原廠提供；目前只分季別：S28 春夏、F28 秋冬${nUnk?`（${nUnk} 款色季別待確認）`:''}`,
    `商品圖：${nImg}／${ITEMS.length} 款色已放款式圖（dakine.com 高清圖、型錄裁圖、訂單本內嵌小圖；內嵌小圖若是同款其他顏色共用的，也先放上，色別以實品為準），其餘為 S28/F28 新配色或新款，原廠高清圖待補`,
    '中文品名、商品說明、材質由艾盟仕依原廠型錄與官網英文資料整理；款號、色碼、尺寸、MOQ 依訂單本'];
  return L;
}
''' + s[j:]

# --- 系列介紹：文字依原廠 S28/F28 型錄整理；系列款式總覽＝型錄頁（series/sNN.jpg，已遮掉型錄日期與價格欄） ---
SER = json.load(open(R + 'tools/match/series_pages.json'))
i = s.index('const SHEET_INTRO={'); j = s.index('const SXV=', i)
SI = {k: v for k, v in SI0.items() if k != 'Value Channel'}
SI['雪地'] = ('滑雪與單板商品：手套與連指手套、野雪與滑雪背包、雪板袋與雪鞋袋、雪鏡與鏡片、安全帽與護具、毛帽與保暖配件，以及雪板蠟、保養工具和止滑貼。', 'Titan／Sequoia GORE-TEX 手套、Heli 2.0／Poacher 背包、Low Roller 雪板袋、Sector 雪鏡')
SI['生活系列'] = ('日常、上學、通勤用的包款：Campus、Verge、Heli Daypack、Method、Atlas、365 等長銷後背包，加上腰包、斜背包、托特與收納小物。', 'Campus 後背包、Verge 後背包、Heli Daypack LT、Method 後背包')
SI['帽款'] = ('生活帽款，分高帽冠、低帽冠、中帽冠三種版型，以網帽（Trucker）為主。', 'Vacation Trucker、Peak to Peak Trucker、Rail Tech Ballcap')
s = s[:i] + 'const SHEET_INTRO={\n' + ',\n'.join(' %s:{t:%s,k:%s}' % (json.dumps(k, ensure_ascii=False), json.dumps(v[0], ensure_ascii=False), json.dumps(v[1], ensure_ascii=False)) for k, v in SI.items()) + \
    '\n};\nconst THEME_KEY={};\nconst SERIES_HERO={};\nconst SERIES_IMG=' + json.dumps(SER, ensure_ascii=False) + ';\n' + s[j:]
rep("const SXV='20261119a';", "const SXV='" + VER + "';", 1)
rep('<span>系列介紹（原廠 27Q3Q4 Convention Sheet）</span>', '<span>系列介紹（依原廠 S28/F28 型錄整理）</span>', 1)
rep("+' 款式總覽'", "+' 型錄頁'")
# 季節商品資訊 pick：'分頁|' 或 '分頁|系列'
rep("if(it.sheet!==sh||it.theme!==th||seen.has(it.style)) continue;", "if(it.sheet!==sh||(th&&it.theme!==th&&it.cat!==th)||seen.has(it.grp)) continue;", 1)
rep("seen.add(it.style); out.push({h,cap:th,nm:it.zh}); if(out.length>=2) break;", "seen.add(it.grp); out.push({h,cap:th||it.cat,nm:it.zh,id:it.id}); if(out.length>=(th?2:3)) break;", 1)

# --- 尺寸：每款各自一組（run＝grp），同款各色共用格子 ---
i = s.index("const SHOE=[];"); j = s.index("const SIZE_COLS={};", i)
s = s[:i] + r'''// DAKINE 尺寸：依訂單本。FREE SIZE（OSFM）、手套 XS–XXL、雪板袋 cm、衝浪板袋／板襪 呎吋；每款（run＝grp）只開訂單本有的尺寸
const SZ_ORDER=['FREE SIZE','XS','XS/S','S','S/M','M','M/L','L','L/XL','XL','XXL','148CM','157CM','165CM','175CM','185CM','190CM','200CM',`5'2"`,`5'8"`,`6'0"`,`6'3"`,`6'6"`,`7'0"`,`7'6"`,`8'0"`,`8'6"`,`9'2"`,`9'6"`,`10'2"`,`11'0"`];
const RUNS={}; ITEMS.forEach(i=>{ const r=RUNS[i.run]=RUNS[i.run]||[]; i.sizes.forEach(z=>{ if(!r.includes(z)) r.push(z); }); }); for(const k in RUNS) RUNS[k].sort((a,b)=>SZ_ORDER.indexOf(a)-SZ_ORDER.indexOf(b));
const SZ_NUM={};
''' + s[j:]

# --- 大類圖示 ---
i = s.find(" '上身':'<svg"); j = s.find("</svg>'", s.find(" '鞋類':'<svg", i)) + len("</svg>'")
P = lambda d: '<svg viewBox="0 0 24 24" aria-hidden="true">' + d + '</svg>'
ic = {
 '後背包': P('<path d="M8 6V5a4 4 0 0 1 8 0v1"/><rect x="5" y="6" width="14" height="15" rx="3"/><path d="M9 13h6v4H9z"/>'),
 '腰包／斜背': P('<path d="M3 12h18"/><rect x="6" y="9" width="12" height="7" rx="3"/>'),
 '托特／旅行袋': P('<path d="M5 9h14l-1 11H6z"/><path d="M9 9V6a3 3 0 0 1 6 0v3"/>'),
 '行李箱': P('<rect x="6" y="6" width="12" height="13" rx="2"/><path d="M10 6V3h4v3M9 22v-3M15 22v-3"/>'),
 '小物收納': P('<rect x="4" y="8" width="16" height="9" rx="2"/><path d="M4 11h16"/>'),
 '帽款': P('<path d="M4 15a8 8 0 0 1 16 0z"/><path d="M12 15h9"/>'),
 '手套': P('<path d="M7 21v-6L4 11l2-2 3 3V4h2v6V3h2v7V4h2v7l2-2 2 2-4 6v4z"/>'),
 '雪板／雪鞋袋': P('<rect x="9" y="2" width="6" height="20" rx="3"/><path d="M9 8h6M9 16h6"/>'),
 '雪鏡': P('<path d="M3 9h18v6a2 2 0 0 1-2 2h-4l-3-3-3 3H5a2 2 0 0 1-2-2z"/>'),
 '護具／安全帽': P('<path d="M4 15a8 8 0 0 1 16 0v2H4z"/><path d="M12 7v4"/>'),
 '雪具配件': P('<path d="M4 20l16-16M14 4h6v6"/>'),
 '衝浪配件': P('<path d="M12 2c4 4 5 10 0 20-5-10-4-16 0-20z"/><path d="M12 7v10"/>'),
 '單車裝備': P('<circle cx="6" cy="16" r="4"/><circle cx="18" cy="16" r="4"/><path d="M6 16l4-8h5l3 8M10 8l4 8"/>'),
}
if i < 0: FAIL.append(('cut', 'icons'))
else: s = s[:i] + ',\n'.join(" %r:'%s'" % (k, v) for k, v in ic.items()) + s[j:]

# --- 下單分析：大類跟網頁一樣 ---
rep("const AN_GROUPS=[['上衣',['短袖T恤','長袖T恤','短袖POLO衫','長袖POLO衫']],['外套',['羽絨外套','輕量羽絨外套','外套']],['背心',['羽絨背心','背心']],['長褲',['長褲']]];",
    "// DAKINE：大類跟網頁一樣\nconst AN_GROUPS=CG_ORDER.map(g=>[g,[]]);", 1)
rep("  if(!it) return '找不到商品';\n  const cat=String(it.cat||'');", "  if(!it) return '找不到商品';\n  return cgOf(it);\n  const cat=String(it.cat||'');", 1)
CGTXT = '大類跟網頁一樣：' + '、'.join(CG) + '。'
for a in ["notes?'這季目錄都是服裝，沒有配件和鞋。上衣是 T 恤和 POLO；外套含羽絨外套、輕量羽絨和 GORE-TEX 外套；背心含羽絨背心。':''"]:
    if a in s: rep(a, "notes?'" + CGTXT + "':''", 1)
a = "'這季目錄都是服裝，沒有配件和鞋。大類依品類：上衣是 T 恤和 POLO，外套含羽絨外套、輕量羽絨和 GORE-TEX 外套，背心含羽絨背心。款色是款號加顏色；"
if a in s: rep(a, "'" + CGTXT + "款色是款號加顏色；", 1)
a = "系列取商品資料的系列欄，寫成「產品線｜主題」，例如 PREMIUM TECH ESSENTIAL｜TOUGH、SNOW｜CANON。訂貨窗口不另外拆開。沒有系列欄的款，改用主題。"
if a in s: rep(a, "系列取型錄的系列名稱，例如 CAMPUS 2.0、SURF LEASHES；型錄沒有的款用大類。")
rep("const anG=(typeof anGroup==='function')?anGroup:(sheet=>{", "const anG=it=>cgOf(it); const anG0=(sheet=>{", 1)
rep("anG(it.sheet)", "anG(it)", 2); rep("anG(r.it.sheet)", "anG(r.it)", 1); rep("anG(x.it.sheet)", "anG(x.it)", 5)
rep("out.push({k:it.id,sheet:it.sheet,mon:it.mon,", "out.push({k:it.id,sheet:it.sheet,mon:(it.drop||it.mon),", 1)
# --- 傳單模式（還沒設收單網址）不顯示經銷商 Email 驗證列 ---
rep("const box=$('#acct'); if(!AUTH||adminEditing()){ box.hidden=true; return; }", "const box=$('#acct'); if(!AUTH||adminEditing()||!String((window.SDR_CONFIG||{}).SUBMIT_URL||'').trim()){ box.hidden=true; return; }", 1)
rep("const HO_DISC=0.5;   // 折數統一 5 折，可在交單檔「總表」改", "const HO_DISC=0.5;   // DAKINE 交單折數未確認，暫沿用 5 折；可在交單檔「總表」B4 改", 1)
rep("const IMG_ROOT='DST 27FW Main Order';", "const IMG_ROOT='DAKINE S28F28';", 1)
rep("`DST 27FW ${fsName(sh)} 商品圖.zip`", "`DAKINE S28F28 ${fsName(sh)} 商品圖.zip`", 1)
rep('全部：DST 27FW Main Order/', '全部：DAKINE S28F28/', 1)
rep("fsName(it.sheet),fsName(it.gen||'中性'),f.n", "fsName(it.sheet),f.n", 1)
rep("高清圖約 630MB", "商品圖約 SIZEMB", 1)
mb = sum(os.path.getsize(R + 'big/' + f) for f in os.listdir(R + 'big')) // 1048576 + 1
s = s.replace('商品圖約 SIZEMB', f'商品圖約 {mb}MB')
# Excel 欄位：主題→系列、Drop→季別
rep("const FIXED=['KEY','No.','款式圖','實體圖','主題','Drop',", "const FIXED=['KEY','No.','商品圖','實體圖','系列','季別',", 1)
rep("'主題':16,'Drop':9,", "'系列':16,'季別':9,", 1)
rep("'款式圖':14,", "'商品圖':14,", 1)
rep("const SKIP=/MSRP|", "const SKIP=/MSRP|NT\\$|季別|", 1)
left = [w for w in ['DESCENTE', '₩', '韓幣', '27Q3Q4', 'DSTC_', 'DST_STORY'] if w in s]
# Excel 訂單本加 MOQ 欄（Marc 2026-12-08「要把moq加上去訂單本」）：品類分頁與分店配貨都放在建議售價右邊；匯入時 MOQ 不當尺寸
rep("'材質與科技','備註','建議售價(NT$)'];", "'材質與科技','備註','建議售價(NT$)','MOQ'];", 1)
rep("'ETA':10,'建議售價(NT$)':10};", "'ETA':10,'建議售價(NT$)':10,'MOQ':7};", 1)
rep("it.rpNote?'【實體圖】'+it.rpNote:''].filter(Boolean).join('\\n'),it.price||null];",
    "it.rpNote?'【實體圖】'+it.rpNote:''].filter(Boolean).join('\\n'),it.price||null,it.moq||null];", 1)
rep("'合計','建議售價(NT$)','零售金額(NT$)'];", "'合計','建議售價(NT$)','MOQ','零售金額(NT$)'];", 1)
rep("const c0=9, c1=8+B.length, cT=c1+1, cP=cT+1, cA=cP+1;", "const c0=9, c1=8+B.length, cT=c1+1, cP=cT+1, cM=cP+1, cA=cM+1;   // cM＝MOQ 欄", 1)
rep("ws.getColumn(cT).width=8; ws.getColumn(cP).width=11; ws.getColumn(cA).width=13;", "ws.getColumn(cT).width=8; ws.getColumn(cP).width=11; ws.getColumn(cM).width=7; ws.getColumn(cA).width=13;", 1)
rep("      const pc=row.getCell(cP); pc.value=it.price||null; pc.numFmt='#,##0'; pc.font=F; pc.border=border;\n",
    "      const pc=row.getCell(cP); pc.value=it.price||null; pc.numFmt='#,##0'; pc.font=F; pc.border=border;\n      const mc=row.getCell(cM); mc.value=it.moq||null; mc.font=F; mc.border=border; mc.alignment={horizontal:'center'};\n", 1)
rep("const SKIP=/MSRP|NT\\$|季別|", "const SKIP=/MSRP|NT\\$|MOQ|季別|", 1)
# 系列樹狀圖入口（Marc 2026-12-09：訂單系統要同步放系列樹狀圖，放在季節商品資訊旁邊）；樹狀圖本體在 tree/，由 tools/tree/ 產生
rep('      <button id="v-story" type="button">季節商品資訊</button>\n', '      <button id="v-story" type="button">季節商品資訊</button>\n      <button id="v-tree" type="button">系列樹狀圖</button>\n', 1)
rep("$('#v-story').addEventListener('click',openStory);", "$('#v-story').addEventListener('click',openStory);\n$('#v-tree').addEventListener('click',()=>window.open('tree/?v=20261209','_blank'));", 1)
open(R + 'index.html', 'w').write(s)
print('FAIL', len(FAIL)); [print(' ', f) for f in FAIL]
print('left', {w: s.count(w) for w in left})
