# DAKINE S28/F28 新版訂貨（2026-12-08 重建，照 DST 27FW main order 架構）：從 Dakine 台灣訂單本產生商品底稿 tools/match/base.json
# 用法：python3 -I tools/build_data.py sources/Dakine_orderbook_TWN.xlsx ；接著跑 tools/apply_web.py 產生 data.js、imgs.js、big/
# - 商品清單、款號、色碼、尺寸、台灣建議售價、MOQ、常青款：全部依訂單本。價格 ≤ 90 是原表佔位數字，當「定價待定」。
# - 中文品名、商品說明、系列：品名對得上原廠 S28/F28 型錄（tools/catalog_s28f28.json，舊版 dk-s28f28-order 整理）的沿用，其餘依品名整理。
# - 圖片：這支不處理。訂單本內嵌圖只有 100px、型錄是整頁截圖，都不夠清楚，不上網頁；高清圖由 apply_web.py 從原廠官網同款同色帶入。
import openpyxl, json, re, sys, os, io, hashlib, base64, collections
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
sys.path.insert(0, R + 'tools')
wb = openpyxl.load_workbook(sys.argv[1]); ws = wb.active
rows = {i: r for i, r in enumerate(ws.iter_rows(min_row=1, values_only=True), start=1) if r[1] and str(r[1]).startswith('D.')}
IMGROW = {}
for im in ws._images:
    IMGROW.setdefault(im.anchor._from.row + 1, im)

CAT = json.load(open(R + 'tools/catalog_s28f28.json'))
OLDIMG = {}

# ---------- 名稱正規化（跟 apply_twn_price.py 同一套） ----------
ALIAS = {
  'Groomer': 'GROOMER M', 'Wally 5 Panel Cap': 'WALLY 5 PANEL', 'Jo Jo': 'JO JO CROSSBODY',
  'Jive Crossbody Bag': 'JIVE CROSSBODY', 'Tie Down Strap 20FT (Single)': 'TIE DOWN STRAP 20FT',
  'Campus Backpack 33L': 'CAMPUS BACKPACK L 33L', 'Campus Backpack 25L': 'CAMPUS BACKPACK M 25L',
  'Split Adventure 38L': 'SPLIT ADVENTURE BACKPACK 38L', 'Split Adventure 28L': 'SPLIT ADVENTURE BACKPACK 28L',
  'Split Adventure Coated 38L': 'SPLIT ADVENTURE BACKPACK COATED 38L',
  'Split Carry On Roller 42L+': 'SPLIT CARRY ON ROLLER BAG 42L+', 'Split 4-Wheel Roller 87L': 'SPLIT 4 WHEEL ROLLER BAG 87L',
  'Heli Daypack LT Backpack 22L': 'HELI DAYPACK LT 22L', 'Heli Daypack LT Backpack 18L': 'HELI DAYPACK LT 18L',
  'Heli Daypack LT Backpack 14L': 'HELI DAYPACK LT 14L', 'Journey Mini Crossbody 2.0': 'JOURNEY MINI CROSSBODY BAG 2.0',
  'Venue MTB Goggle Replacement Lens': 'VENUE MTB GOGGLE REPLACEMENT LENS CLEAR/LIGHT GREY',
}
def N(s):
    s = s.upper()
    s = re.sub(r"(\d+)'\s*X", r"\1FT X", s); s = re.sub(r"(\d+)'", r"\1FT", s); s = s.replace('"', 'IN')
    s = s.replace('W/ EASY CLIP', 'W EASY CLIP').replace('W/ CLIP', 'W EASY CLIP')
    s = re.sub(r'\bPEAHI (\d)', r'PEAHI LEASH \1', s)
    for p in [r'-R\b', r'\bRAIL LOGO\b', r'\bREDESIGN\b', r'\bT\d+(-R)?\b', r'\bE\d\b', r'\bRECYCLED POLY(ESTER)?\b',
              r'\bREYCLED POLYESTER\b', r'\b600D\b', r'\bSOLID COLORS\b', r'\bGRAPHIC/PRINTS\b', r'\bUPDATED LOGO\b']:
        s = re.sub(p, '', s)
    s = s.replace('GLOVE ', 'GLOVES ')
    return re.sub(r'[^A-Z0-9/+]', '', s)
CN = lambda c: re.sub(r'[^A-Z0-9]', '', str(c).upper())
catBy = collections.defaultdict(list)
for c in CAT:
    catBy[N(ALIAS.get(c['en'], c['en']))].append(c)
    # 型錄按尺寸拆過的板袋：去掉 "(5'8")" 也能對
    catBy[N(re.sub(r'\s*\(.*\)$', '', c['en']))].append(c)

# ---------- 尺寸 ----------
def SZ(z):
    z = str(z).strip().upper()
    if z in ('OSFM', 'OS'): return 'FREE SIZE'
    m = re.match(r'^(\d+)FT(?:(\d+)IN)?$', z)
    if m: return f"{m.group(1)}'{m.group(2) or 0}\""
    return z
SZ_ORDER = ['FREE SIZE', 'XS', 'XS/S', 'S', 'S/M', 'M', 'M/L', 'L', 'L/XL', 'XL', 'XXL',
            '148CM', '157CM', '165CM', '175CM', '185CM', '190CM', '200CM',
            "5'2\"", "5'8\"", "6'0\"", "6'3\"", "6'6\"", "7'0\"", "7'6\"", "8'0\"", "8'6\"", "9'2\"", "9'6\"", "10'2\"", "11'0\""]

# ---------- 品名 → 中文品類 ----------
TYPES = [  # (關鍵字, 中文品類, 小品類)
 ('BACKPACK VEST', '背心式背包', '後背包'), ('SNOWBOARD HARDSIDE', '硬殼雪板滾輪袋', '雪板袋'), ('SKI ROLLER HARDSIDE', '硬殼雙板滾輪袋', '雪板袋'),
 ('SNOWBOARD BAG', '雪板袋', '雪板袋'), ('SKI ROLLER BAG', '雙板滾輪袋', '雪板袋'), ('SKI BAG', '雙板袋', '雪板袋'), ('SKI SLEEVE', '雙板套', '雪板袋'),
 ('SKI STRAPS', '雙板綁帶', '雪具配件'), ('BOOT BACKPACK', '雪鞋後背包', '雪鞋袋'), ('BOOT LOCKER', '雪鞋收納袋', '雪鞋袋'), ('BOOT BAG', '雪鞋袋', '雪鞋袋'),
 ('BOOT QUICK DRY', '雪鞋快乾袋', '雪具配件'), ('SURFBOARD ROLLER BAG', '衝浪板滾輪袋', '衝浪板袋'), ('SURFBOARD BAG', '衝浪板袋', '衝浪板袋'),
 ('SURFBOARD SOCK', '衝浪板襪', '衝浪板襪套'), ('BIKE ROLLER BAG', '單車滾輪托運袋', '單車攜車配件'), ('PICKUP PAD', '皮卡尾門載車墊', '單車攜車配件'),
 ('ROLLER DUFFLE', '滾輪旅行袋', '行李箱'), ('ROLLER BAG', '滾輪行李袋', '行李箱'), ('4 WHEEL', '四輪行李箱', '行李箱'), ('CARRY ON', '登機箱', '行李箱'),
 ('HIP PACK', '腰包', '腰包'), ('CROSSBODY', '斜背包', '斜背包'), ('JIVE', '斜背包', '斜背包'), ('TOTE', '托特包', '托特包'), ('DUFFLE', '旅行袋', '旅行袋'),
 ('LUNCH BACKPACK', '保冷便當後背包', '便當袋'), ('BACKPACK', '後背包', '後背包'), ('MINI CHARM', '迷你吊飾', '吊飾'), ('BACKPACK CHARM', '吊飾', '吊飾'),
 ('LUNCH BOX', '保冷便當袋', '便當袋'), ('TRAVEL KIT', '盥洗包', '盥洗包'), ('GROOMER', '盥洗包', '盥洗包'), ('ACCESSORY CASE', '收納包', '收納包'),
 ('SCHOOL CASE', '筆袋', '收納包'), ('WALLET', '錢包', '錢包'), ('GOGGLE STASH', '雪鏡收納袋', '雪鏡配件'), ('GOGGLE CASE', '雪鏡硬殼盒', '雪鏡配件'),
 ('WET/DRY ROLLTOP BAG', '乾濕分離捲頂袋', '衝浪包'),
 ('TRIGGER MITT', '三指手套', '手套'), ('SHORT MITT', '短筒連指手套', '手套'), ('MITT', '連指手套', '手套'), ('SHORT GLOVES', '短筒手套', '手套'),
 ('WRISTGUARD GLOVES', '護腕手套', '手套'), ('GLOVE', '手套', '手套'), ('LINERS', '內層手套', '手套'),
 ('MERINO BEANIE', '美麗諾羊毛毛帽', '毛帽'), ('BEANIE', '毛帽', '毛帽'), ('BALACLAVA', '頭套', '保暖配件'), ('NECK WARMER', '脖圍', '保暖配件'),
 ('NECK TUBE', '頸套', '保暖配件'), ('FLEECE HOOD', '刷毛頭套', '保暖配件'), ('TRUCKER', '網帽', '帽款'), ('BALLCAP', '棒球帽', '帽款'), ('5 PANEL', '五片帽', '帽款'),
 ('SURF CAP', '衝浪帽', '衝浪帽'), ('SURF HAT', '衝浪帽', '衝浪帽'), ('NO ZONE HAT', '遮陽帽', '衝浪帽'), ('HAT', '帽', '帽款'),
 ('REPLACEMENT LENS', '替換鏡片', '雪鏡配件'), ('SNOW GOGGLE', '雪鏡', '雪鏡'), ('MTB GOGGLE', '越野單車護目鏡', '護目鏡'),
 ('MIPS HELMET', 'MIPS 安全帽', '安全帽'), ('HELMET', '安全帽', '安全帽'), ('KNEE PADS', '護膝', '護具'), ('ELBOW PADS', '護肘', '護具'),
 ('KNEE SLEEVES', '護膝套', '護具'), ('ELBOW SLEEVES', '護肘套', '護具'), ('SPINE PROTECTOR', '護背', '護具'), ('WRISTGUARDS', '護腕', '護具'),
 ('RESERVOIR', '水袋', '水袋配件'), ('BITE VALVE', '水袋咬嘴', '水袋配件'),
 ('TRACTION PAD', '衝浪止滑墊', '止滑墊'), ('SURF PAD', '尾門衝浪墊', '車架配件'), ('RACK PADS', '車頂架護墊', '車架配件'), ('TIE DOWN STRAP', '綁帶', '車架配件'),
 ('FIN LEASH', '蛙鞋防丟繩', '趴板配件'), ('FIN SOCKS', '蛙鞋襪', '趴板配件'), ('LEASH', '腳繩', '衝浪腳繩'), ('PEAHI', '大浪腳繩', '衝浪腳繩'),
 ('HOT WAX', '雪板熱蠟', '雪具保養'), ('RUB ON WAX', '雪板塗抹蠟', '雪具保養'), ('SPRAY ON WAX', '雪板噴霧蠟', '雪具保養'), ('WAX', '雪板蠟', '雪具保養'),
 ('BASE CLEANER', '板底清潔劑', '雪具保養'), ('TUNING KIT', '雪板保養工具組', '雪具保養'), ('TUNING IRON', '打蠟熨斗', '雪具保養'),
 ('EDGE TUNER', '修邊器', '雪具保養'), ('SCRAPER MAT', '止滑墊', '雪具配件'), ('SCRAPER', '刮蠟板', '雪具保養'), ('BRUSH', '板底刷', '雪具保養'), ('PTEX', '板底修補棒', '雪具保養'),
 ('STOMP', '雪板止滑貼', '雪具配件'), ('SPIKE MAT', '雪板止滑貼', '雪具配件'), ('MODULAR MAT', '雪板止滑貼', '雪具配件'), ('PYRAMID STUDS', '雪板止滑釘', '雪具配件'),
 ('BINDING HARDWARE', '固定器螺絲組', '雪具配件'), ('DRIVER', '起子', '雪具配件'), ('BC TOOL', '野雪工具', '雪具配件'), ('FIDGET TOOL', '隨身工具', '雪具配件'),
 ('TOOL', '工具', '雪具配件'), ('LOCK', '鎖', '雪具配件'), ('GRIPPER', '車架工具包', '單車配件'), ('HELI STRAP', 'Heli 綁帶', '配件'),
]
TECH = [('GORE-TEX', 'GORE-TEX 防水透氣'), ('WINDSTOPPER', 'WINDSTOPPER 防風'), ('LEATHER', '真皮'), ('MERINO', '美麗諾羊毛'), ('MIPS', 'MIPS 腦部保護'),
        ('D3O', 'D3O 衝擊防護'), ('PHOTOCHROMIC', '感光變色鏡片'), ('COATED', '防潑水塗層'), ('RECYCLED', '回收材質'), ('HIGH PILE FLEECE', '長毛刷毛'), ('FLEECE', '刷毛'),
        ('GEL', '凝膠掌墊'), ('DLX', '加厚 DLX 版'), ('EASY CLIP', 'Easy Clip 快拆')]
USE = {'SNOW': '滑雪／單板', 'BIKE': '越野單車', 'SURF': '衝浪', 'LIFESTYLE': '日常', 'TRAVEL': '旅行'}
KEEP_UP = {'LT', 'DLX', 'MIPS', 'D3O', 'XS', 'L', 'M', 'S', 'XL', 'BC', 'EQ', 'GRD', 'SBX', 'NA', 'EU', 'MTB', 'SUP', 'DK', 'B4BC', 'XL', 'TPU', 'II'}
def ftin(s):
    s = re.sub(r'(\d+)FT(\d+)IN', r"\1'\2\"", s); s = re.sub(r'(\d+)FT\b', r"\1'", s); s = re.sub(r'(\d/\d+)IN\b', r'\1"', s)
    return s.replace(' X ', ' x ')
def nice(w):
    if w in KEEP_UP or re.match(r'^[\d.]+[A-Z]*\+?$', w) or 'GORE' in w or '/' in w: return w
    return w.capitalize()
def typeOf(base):
    for k, zh, cat in TYPES:
        if k in base: return k, zh, cat
    return None, '', '配件'
def zhName(base):
    b = base
    pre = ''
    for k, z in [('WOMENS ', '女款 '), ('YOUTH ', '兒童 '), ('KIDS ', '兒童 '), ('TODDLER ', '幼童 ')]:
        if b.startswith(k): pre = z; b = b[len(k):]
    k, zh, cat = typeOf(base)
    if k and k in b and zh:
        i = b.index(k); left = b[:i].strip(); right = b[i + len(k):].strip()
        left = re.sub(r'\b(SHORT|SNOW)\s*$', '', left).strip() if k in ('MITT', 'GLOVE') else left
        model = ' '.join(nice(w) for w in left.split())
        if k in ('MITT', 'GLOVE', 'SHORT MITT', 'TRIGGER MITT') and right[:1] == 'S': right = right[1:].strip()
        tail = ' '.join(nice(w) for w in right.split()) if right else ''
        return ftin((pre + (model + ' ' if model else '') + zh + (' ' + tail if tail else '')).strip())
    return ftin(pre + ' '.join(nice(w) for w in b.split()))
def gender(base):
    if base.startswith('WOMENS') or ' WOMENS ' in base: return '女'
    if re.match(r'^(YOUTH|KIDS|TODDLER|GROM)\b', base) or 'KIDS ' in base: return '兒童'
    return '中性'

# ---------- 分頁、大類 ----------
def sheetOf(cat, line, base):
    if cat == 'LIFESTYLE' and line == 'HEADWEAR': return '帽款'
    return {'LIFESTYLE': '生活系列', 'TRAVEL': '旅行箱袋', 'SURF': '衝浪', 'BIKE': '單車', 'SNOW': '雪地'}[cat]
def cgOf(cat, line, base, scat):
    if scat in ('雪鏡', '雪鏡配件', '護目鏡') and cat == 'SNOW': return '雪鏡'
    if line == 'GLOVES': return '手套'
    if line == 'PROTECTIVE GEAR': return '護具／安全帽'
    if line == 'HEADWEAR': return '帽款'
    if cat == 'SURF': return '衝浪配件'
    if cat == 'BIKE' and line != 'BAGS': return '單車裝備'
    if scat in ('雪板袋', '雪鞋袋'): return '雪板／雪鞋袋'
    if scat in ('衝浪板袋', '衝浪板襪套'): return '衝浪配件'
    if scat == '單車攜車配件': return '單車裝備'
    if scat in ('雪鏡', '雪鏡配件', '護目鏡'): return '雪鏡'
    if scat in ('雪具保養', '雪具配件'): return '雪具配件'
    if scat in ('毛帽', '保暖配件'): return '帽款'
    if scat == '行李箱': return '行李箱'
    if scat in ('腰包', '斜背包'): return '腰包／斜背'
    if scat in ('托特包', '旅行袋'): return '托特／旅行袋'
    if scat == '後背包': return '後背包'
    if cat == 'BIKE': return '單車裝備'
    return '小物收納'
CG_THEME = {  # 對不上型錄的款：系列＝大類（各分頁共用說明）
 '手套': '手套', '護具／安全帽': '護具與安全帽', '帽款': '帽款與保暖配件', '雪板／雪鞋袋': '雪板袋與雪鞋袋', '雪鏡': '雪鏡與鏡片',
 '雪具配件': '雪具保養與配件', '後背包': '後背包', '腰包／斜背': '腰包與斜背包', '托特／旅行袋': '托特與旅行袋', '行李箱': '行李箱與滾輪袋',
 '小物收納': '收納小物', '衝浪配件': '衝浪配件', '單車裝備': '單車裝備'}
THEME_TXT = {
 ('雪地', '手套'): '滑雪、單板手套與連指手套：GORE-TEX 防水款、真皮 Leather DLX、短筒（Short）、三指（Trigger），女款、兒童與幼童款另列。主打：Titan／Sequoia 2.0 GORE-TEX、Kodiak 2.0、Fillmore、Camaro',
 ('雪地', '雪板袋與雪鞋袋'): '雪板袋、雙板袋、硬殼滾輪袋與雪鞋袋，依板長分尺寸（cm）。主打：Low Roller、High Roller、Boot Locker、Boot Backpack',
 ('雪地', '後背包'): '野雪與滑雪背包：Poacher、Heli 2.0、Heli Pro、Mission，有雪板／雙板外掛、雪崩裝備專用袋，部分款有背心式（Vest）。主打：Heli 2.0 Pro 20L、Poacher 2.0 22L',
 ('雪地', '雪鏡與鏡片'): 'Sector、Domain、Venue 雪鏡與替換鏡片（鍍膜、感光變色、陰天、透明），另有兒童 Playground 雪鏡與雪鏡收納袋。主打：Sector Plus、Domain Plus',
 ('雪地', '護具與安全帽'): '滑雪安全帽（MIPS 與一般）、護腕、護腕手套與護背。主打：Daytripper MIPS、Charger MIPS',
 ('雪地', '帽款與保暖配件'): '毛帽、美麗諾羊毛帽、脖圍、頸套、頭套與刷毛頭套。主打：Ninja 2.0 頭套、Cutter 2.0 毛帽',
 ('雪地', '雪具保養與配件'): '雪板蠟、保養工具組、刮蠟板、修邊器、止滑貼、固定器螺絲與隨身工具，適合店頭加購。主打：Indy Hot Wax、Super Tuning Kit、止滑貼',
 ('雪地', '腰包與斜背包'): '雪地用腰包與隨身小包。', ('雪地', '收納小物'): '雪地用收納小物。', ('雪地', '托特與旅行袋'): '雪地用托特與旅行袋。',
}
GENERIC_TXT = {
 '手套': '手套款式，依手掌尺寸挑選。', '護具與安全帽': '護具與安全帽。', '帽款與保暖配件': '帽款與保暖配件。', '後背包': '後背包款式。',
 '腰包與斜背包': '腰包與斜背包。', '托特與旅行袋': '托特包與旅行袋。', '行李箱與滾輪袋': '行李箱與滾輪袋。', '收納小物': '收納包、錢包、盥洗包等小物。',
 '衝浪配件': '衝浪配件。', '單車裝備': '單車裝備。', '雪板袋與雪鞋袋': '雪板袋與雪鞋袋。', '雪鏡與鏡片': '雪鏡與鏡片。', '雪具保養與配件': '雪具保養與配件。'}
SHEET_ORDER = ['生活系列', '旅行箱袋', '帽款', '衝浪', '單車', '雪地']

def ov_of(base, cat, zhT):
    t = [z for k, z in TECH if k in base and not (k == 'FLEECE' and 'HIGH PILE' in base) and k not in zhT]
    use = USE.get(cat, '')
    if zhT in ('雪板袋', '雙板袋', '雙板套', '雪鞋袋', '雪鏡', '替換鏡片', '雪板熱蠟', '雪板蠟') or zhT.startswith('雪'): use = ''
    if not zhT: return ''
    return (('、'.join(t) + '的') if t else '') + (use + '用' if use and zhT not in ('腳繩',) else '') + zhT + '。'

def clean(t):
    if not t: return t
    parts = re.split(r'(?<=[，。；、])', t)
    keep = [x for x in parts if not re.search(r'SP28|FA28|S28|F28|這季|同步上市|新色|限定色|再加', x)]
    out = ''.join(keep).strip()
    out = re.sub(r'[，、；]+(?=主打：|$)', '。', out); out = re.sub(r'[，、；]+。', '。', out)
    return out
# ---------- 圖片 ----------
NEWIMG = {}
def saveImg(im):
    b = im._data(); h = hashlib.sha1(b).hexdigest()[:12]
    if h in NEWIMG: return h
    I = Image.open(io.BytesIO(b)).convert('RGBA'); bg = Image.new('RGB', I.size, 'white'); bg.paste(I, mask=I.split()[3]); I = bg
    big = I.resize((I.width * 4, I.height * 4), Image.LANCZOS) if I.width < 200 else I
    big.save(R + f'big/{h}.jpg', quality=88)
    t = io.BytesIO(); I.save(t, 'JPEG', quality=85)
    NEWIMG[h] = 'data:image/jpeg;base64,' + base64.b64encode(t.getvalue()).decode()
    return h

# ---------- 組款色 ----------
def baseName(r):
    col = str(r[6]).strip(); sz = str(r[7]).strip(); d = re.sub(r'\s+', ' ', str(r[5])).strip()
    if d.endswith(' ' + sz): d = d[:-len(sz) - 1]
    if d.endswith(' ' + col): d = d[:-len(col) - 1]
    d = d.replace('DAKINE ', '', 1)
    d = re.sub(r'\s+T\d+(-R)?\b', '', d); d = re.sub(r'\bREDESIGN\b', '', d); d = re.sub(r'-R\b', '', d)
    return re.sub(r'\s+', ' ', d).strip()
sc = collections.OrderedDict()
for i, r in rows.items():
    p = r[1].split('.'); k = '.'.join(p[:4])
    sc.setdefault(k, []).append((i, r))

items = []; nC = collections.Counter(); grpN = collections.OrderedDict()
for k, lst in sc.items():
    i0, r0 = lst[0]
    base = baseName(r0); cat, line = r0[3], r0[4]
    m = re.match(r'(.*) (\d+FT(?:\d+IN)?)$', base); length = None
    model = base
    if m and 'SURFBOARD' in base: model, length = m.group(1), m.group(2)
    model = re.sub(r'-R$', '', model).strip()
    kT, zhT, scat = typeOf(base)
    if cat == 'SNOW' and scat == '衝浪腳繩': zhT, scat = '雪板安全繩', '雪具配件'
    sheet = sheetOf(cat, line, base); cg = cgOf(cat, line, base, scat)
    cands = catBy.get(N(ALIAS.get(model, model)), []) or catBy.get(N(base), [])
    cc = [c for c in cands if CN(c['color']) == CN(r0[6])] or \
         [c for c in cands if CN(str(c['color']).split('/')[0]) == CN(str(r0[6]).split('/')[0])]
    c0 = (cc or cands or [None])[0]
    if cc: season = cc[0]['mon']
    elif cat == 'SNOW': season = 'FA28'
    elif cands: season = collections.Counter(c['mon'] for c in cands).most_common(1)[0][0]
    else: season = ''
    # 訂單本內嵌圖是一款一張（不分顏色），會出現白色款配黑色圖，所以不用；只用型錄同色（或主色相同）的款式圖
    doll = cc[0]['doll'] if cc and cc[0].get('doll') and cc[0]['doll'] in OLDIMG else ''
    photos = []; refNote = ''
    if not doll:  # 型錄沒有這個顏色：用型錄同款、顏色最接近的圖，卡片標「參考圖」
        tk = set(re.findall(r'[A-Z]+', str(r0[6]).upper()))
        pool = [c for c in cands if c.get('doll') in OLDIMG]
        if pool:
            best = max(pool, key=lambda c: len(tk & set(re.findall(r'[A-Z]+', str(c['color']).upper()))))
            doll = best['doll']; refNote = f"圖片為型錄同款參考圖（{best['color']}），顏色以色名為準"
    if doll and doll in OLDIMG and doll not in NEWIMG: NEWIMG[doll] = OLDIMG[doll]
    style = '.'.join(r0[1].split('.')[:3]); ccode = r0[1].split('.')[3]
    color = str(r0[6]).strip()
    if length: color = f"{color}・{SZ(length)}"
    gen = gender(base)
    grp = f"{sheet}|{model}"
    # 依價格分組尺寸
    byP = collections.OrderedDict()
    for i, r in lst:
        p = r[9] if (r[9] or 0) > 90 else None
        byP.setdefault(p, []).append(SZ(r[7]))
    for n, (price, sizes) in enumerate(byP.items()):
        sizes = sorted(dict.fromkeys(sizes), key=lambda z: SZ_ORDER.index(z) if z in SZ_ORDER else 99)
        lab = '' if len(byP) == 1 else ('・' + (sizes[0] if len(sizes) == 1 else sizes[0] + '～' + sizes[-1]))
        if c0:
            zh = re.sub(r'（.*?）$', '', c0['zh']); en = re.sub(r'\s*\(.*\)$', '', c0['en'])
            theme, tech, ov, dt, fab, ser, icon = c0['theme'], c0['tech'], c0['ov'], c0['dt'], c0['fab'], c0['series'], c0.get('icon', '')
            scat2 = c0['cat']; gen2 = c0['gen'] if gen == '中性' else gen
            tech = clean(tech); ov = clean(ov); dt = clean(dt)
        else:
            zh = zhName(model); en = ftin(' '.join(nice(w) for w in model.split()))
            theme = CG_THEME.get(cg, cg)
            tech = theme + '：' + THEME_TXT.get((sheet, theme), GENERIC_TXT.get(theme, ''))
            ov = ov_of(base, cat, zhT); dt = ''; fab = ''; ser = ''; icon = ''
            scat2 = scat; gen2 = gen
        if length: zh, en = zh, en
        ever = (r0[2] or '').strip().upper() == 'EVERGREEN'
        it = {
          'id': k + (f'~{n}' if n else ''), 'sheet': sheet, 'no': '', 'mon': '常青款' if ever else '季節款',
          'theme': theme, 'cat': scat2, 'gen': gen2, 'style': style, 'zh': zh, 'en': en, 'color': color + lab, 'cc': ccode, 'sku': k,
          'icon': '常青款' if ever else '', 'fab': fab, 'series': ser, 'ov': ov, 'dt': dt, 'tech': tech,
          'note': refNote, 'season': season, 'launch': '', 'price': price, 'msrp': None, 'moq': r0[8], 'sizes': sizes, 'doll': doll, 'photos': photos,
          'div': 'ACC', 'grp': grp, 'run': (k + f'~{n}') if (length or len(byP) > 1) else grp, 'part': 'top', 'cg': cg, 'drop': '', 'src': ('型錄' if c0 else '訂單本'),
          'bookDesc': base, 'line': f'{cat} {line}',
        }

        items.append(it)

order = {s: i for i, s in enumerate(SHEET_ORDER)}
first = {}
for n, it in enumerate(items): first.setdefault(it['grp'], n)
items.sort(key=lambda x: (order[x['sheet']], first[x['grp']]))
for n, it in enumerate(items, 1): it['no'] = str(n)

os.makedirs(R + 'tools/match', exist_ok=True)
json.dump(items, open(R + 'tools/match/base.json', 'w'), ensure_ascii=False)
c = collections.Counter
print('款色', len(items), '款', len({i['grp'] for i in items}), '定價', sum(1 for i in items if i['price']),
      '沿用型錄', sum(1 for i in items if i['src'] == '型錄'), '季別', collections.Counter(i['season'] for i in items))
print(c(i['sheet'] for i in items)); print(c(i['cg'] for i in items)); print(c(i['gen'] for i in items))
