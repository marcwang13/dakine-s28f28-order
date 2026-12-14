# 雪地分頁系列（theme）改照 W28 原廠目錄分：PEAK／ALL MOUNTAIN／DAYTRIPPER 三級（目錄 p.4、p.7、p.32、p.59、p.80），
# 加上頭頸、雪鏡、安全帽與護具、雪具保養、聯名（MAYHEM、B4BC）、簽名系列；系列介紹（tech）改寫成目錄內容。
# Neo Coated 旅行系列介紹也換成目錄 p.104 內容。原本的 theme 存在 theme0（樹狀圖分類用）。
# 用法：python3 -I tools/apply_w28_series.py   （apply_w28.py 之後跑；可重複執行）
import json, os, re
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
s = open(R + 'data.js').read(); head, body = s.split('\nwindow.SDR_ITEMS=', 1)
D = json.loads(body[:body.rindex(']') + 1]); tail = body[body.rindex(']') + 1:]
T = {
 '手套｜PEAK 頂級系列': '頂級保暖與耐用度：GORE-TEX 防水層搭 PrimaLoft® Gold 保暖、全皮或皮革＋四向彈性布，給冷天長時間在山上的人。Kodiak 2.0 是保暖等級最高的一雙：GORE-TEX ePE grip 防水層、PrimaLoft Gold、山羊皮外層與掌心、360g 羊毛混紡內裡，手風琴指節、可拆大型腕繩。Blockade、Element 用 GORE-TEX WINDSTOPPER 軟殼。 主打：Kodiak 2.0 GORE-TEX、Excursion GORE-TEX、Baron GORE-TEX、女款 Galaxy',
 '手套｜ALL MOUNTAIN 全山系列': '兼顧機能與造型，什麼雪況都能用：GORE-TEX 或 DK Dry 防水、Hi Loft 保暖。Titan 2.0／女款 Sequoia 2.0 是三合一（外手套＋可拆內套），Leather DLX 為皮革加厚版；Camaro、Fillmore、Fleetwood、Mirage、Impreza、Electra 為短筒款。 主打：Titan 2.0 GORE-TEX、女款 Sequoia 2.0 GORE-TEX、Camaro、Fillmore',
 '手套｜DAYTRIPPER 入門系列': '基本可靠、價格好入手：DK Dry 防水層、Hi Loft 保暖、刷毛內裡，雪場日用。 主打：Scout 2.0、Blazer 2.0、Nova、Prelude、女款 Camino 2.0、Tahoe',
 '手套｜內襯・兒童・其他': '內襯手套（Storm、Rambler）、護腕手套、兒童 Avenger、Tracker、Yukon 與幼童 Brat、Scrambler，以及 Apollo、Mack、Orion 等款。 主打：Storm Liners、Youth Avenger GORE-TEX、Toddler Brat Mitts',
 '背包｜PEAK・Poacher 2.0': '野雪專用。Poacher 2.0 E2 背包與背心款搭 Alpride E2 電子雪崩氣囊（超級電容，系統內含），100% UHMWPE DK CirrusWeave 碳塗層面料、防積雪背板、可收式雙板／單板揹帶、雪崩工具隔層、RECCO 搜救反射片；另有 14／22／32L 不含氣囊款。 主打：Poacher 2.0 E2 35L、E2 Vest DLX 20L、Poacher 2.0 22L',
 '背包｜ALL MOUNTAIN・Heli 2.0': '野雪、直升機滑雪到雪場都能用。Heli 2.0 Pro SBX 22L 內建 Safeback SBX 雪崩求生供氣系統（被埋時延緩窒息），X-Grid 防撕裂布、碳塗層、可收式揹板帶、RECCO；Heli 2.0 Pro 20／26L、S 女版、XS 與 12L。 主打：Heli 2.0 Pro SBX 22L、Heli 2.0 Pro 20L／26L',
 '背包｜DAYTRIPPER・Mission': '雪場與街頭日用：Mission 25L、Mission Pro 25L 可外掛雪板，多用途。 主打：Mission Pro 25L、Mission 25L',
 '雪具袋｜PEAK・Boundary／High Roller': '頂級滾輪雪具袋，搭飛機托運用：雙板 Boundary Roller、單板 High Roller。 主打：High Roller Snowboard Bag、Boundary Ski Roller Bag',
 '雪具袋｜ALL MOUNTAIN': '托運與滾輪旅行：雙板 Fall Line Roller、Tram、Padded Ski Sleeve，單板 Low Roller、Tour；依板長分 cm，Coated 為防潑水塗層版。 主打：Low Roller Snowboard Bag、Fall Line Ski Roller Bag',
 '雪具袋｜DAYTRIPPER': '當日來回用的輕量板袋：Ski Sleeve、Freestyle、Pipe。 主打：Freestyle Snowboard Bag、Pipe Snowboard Bag',
 '雪鞋包': '雪鞋與裝備收納：Boot Backpack 50L 背板開口、防水布內襯雪鞋隔層，大型軟墊安全帽／雪鏡袋；Boot Locker 69L、DLX 70L、Boot Bag 30L、Boot Backpack DLX 75L。 主打：Boot Backpack 50L、Boot Locker 69L',
 '頭頸保暖': '毛帽、頭套、頸套：Cutter 2.0、Tallboy 毛帽，Ninja 2.0 頭套，Prowler 2.0、Bridger 2.0 頸套，Bergen 2.0 高毛絨，美麗諾羊毛款另列。 主打：Cutter 2.0 Beanie、Ninja 2.0 Balaclava、Prowler 2.0 Neck Tube',
 '雪鏡與鏡片': 'Sector、Domain、Venue 雪鏡：射出成型聚碳酸酯柱面雙層鏡片、植物基醋酸內鏡片 5 倍防霧、100% 阻隔 UVA／UVB 與 390nm 以下藍光；DK interLOCK／magLOCK 快換鏡片。Plus 款附第二片 Storm 低光鏡片，另有變色鏡片款、兒童 Playground 與替換鏡片。 主打：Sector Snow Goggle Plus、Domain Snow Goggle Plus、Venue',
 '安全帽與護具': 'Charger MIPS：回收混合結構外殼、MIPS 腦部保護、14 主動＋8 被動通風口、Fidlock 磁吸扣、可拆耳墊（可裝耳機音響）；Forecast MIPS、Daytripper 為入門款；DK Impact 護膝、護肘、護脊與護腕。 主打：Charger MIPS Helmet、Forecast MIPS Helmet',
 '雪具保養與配件': '保養工具組（Super／Deluxe Tuning Kit）、可調溫打蠟熨斗、刮刀、側刃修整工具、BC Tool 等工具；不含 PFC 的雪板蠟；100% 回收 EVA 或鋅合金止滑貼（3M 背膠）；Cool Lock、Micro Lock 雪板鎖。 主打：Super Tuning Kit、Indy Hot Wax、Peak To Peak Stomp',
 '聯名・MAYHEM／B4BC': 'MAYHEM × DAKINE：黑色鑽石紋塗層防撕裂布＋血紅色 TPU 標誌的 Black Blood 配色。B4BC × DAKINE：Pastel Lilac 粉紫色＋反光標誌，支持 Boarding For Breast Cancer 乳癌防治。 主打：Heli 2.0 Pro 26L x Mayhem、High Roller x Mayhem、Boot Locker 69L x B4BC',
 '簽名系列・RED GERARD／KAI JONES／JAMIE ANDERSON': 'Red Gerard：黑色底＋酸黃色撞色。Kai Jones：塗層面料、閃電圖案與重金屬風格標誌。Jamie Anderson：酒紅鑽石紋塗層防撕裂布、大 DAKINE 字樣、玫瑰粉點綴與簽名布章。 主打：Team Poacher 2.0 22L Red Gerard、Team Heli 2.0 Pro 20L Kai Jones、Team Boot Backpack 50L Jamie Anderson',
}
NEO = 'NEO COATED TRAVEL：Neo Coated 系列從雪具袋延伸到全年商品：原本用在滑雪與單板雪具袋上的防潑水塗層，這季加進滾輪袋、後背包、旅行袋。塗層防撕裂布＋塗層拉鍊，旅行、日常、雪場都能用（W28 目錄 p.104）。 主打：Split Roller Bag 2.0 Coated 110L、Split Adventure Coated 38L、EQ Duffle 2.0 Coated 50L、Atlas Backpack 2.0 Coated 28L'
def has(n, *w): return any(x in n for x in w)
def theme(it):
    n = it['en'].lower(); t = it.get('theme0') or it['theme']
    if has(n, 'red gerard', 'kai jones', 'jamie anderson'): return '簽名系列・RED GERARD／KAI JONES／JAMIE ANDERSON'
    if has(n, 'mayhem', 'b4bc'): return '聯名・MAYHEM／B4BC'
    if t == '手套':
        if has(n, 'kodiak', 'excursion', 'baron', 'blockade', 'element', 'galaxy'): return '手套｜PEAK 頂級系列'
        if has(n, 'titan', 'sequoia', 'camaro', 'fillmore', 'fleetwood', 'mirage', 'impreza', 'electra'): return '手套｜ALL MOUNTAIN 全山系列'
        if has(n, 'scout', 'blazer', 'nova', 'prelude', 'crossfire', 'camino', 'tahoe') and 'youth' not in n: return '手套｜DAYTRIPPER 入門系列'
        return '手套｜內襯・兒童・其他'
    if t == '後背包':
        if 'poacher' in n: return '背包｜PEAK・Poacher 2.0'
        if 'heli' in n: return '背包｜ALL MOUNTAIN・Heli 2.0'
        if 'mission' in n: return '背包｜DAYTRIPPER・Mission'
    if t == '雪板袋與雪鞋袋':
        if 'boot' in n: return '雪鞋包'
        if has(n, 'boundary', 'high roller'): return '雪具袋｜PEAK・Boundary／High Roller'
        if has(n, 'freestyle', 'pipe') or n.startswith('ski sleeve'): return '雪具袋｜DAYTRIPPER'
        return '雪具袋｜ALL MOUNTAIN'
    if t == '帽款與保暖配件': return '頭頸保暖'
    if t == '雪鏡與鏡片': return '雪鏡與鏡片'
    if t == '護具與安全帽': return '安全帽與護具'
    if t == '雪具保養與配件': return '雪具保養與配件'
    return None
n = 0
for it in D:
    o = it.pop('w28t', None)
    if o: it['theme'], it['series'], it['tech'] = o
    if it['sheet'] == '雪地':
        th = theme(it)
        if not th: continue
        it['w28t'] = [it['theme'], it['series'], it['tech']]; it['theme0'] = it['theme']
        it['theme'] = it['series'] = th; it['tech'] = th + '：' + T[th]; n += 1
    elif it.get('theme') == 'NEO COATED TRAVEL' or it.get('series') == 'NEO COATED TRAVEL':
        it['w28t'] = [it['theme'], it['series'], it['tech']]; it['tech'] = NEO; n += 1
open(R + 'data.js', 'w').write(head + '\nwindow.SDR_ITEMS=' + json.dumps(D, ensure_ascii=False) + tail)
from collections import Counter
print(n, Counter(i['theme'] for i in D if i['sheet'] == '雪地'))
