# DAKINE S28/F28 經銷線上訂貨

全新版本（2026-12-08，Grok Bot），取代舊的 `dk-s28f28-order`。照 DESCENTE 27FW 正式訂貨（DSTC，`dst-27fw-main-order`）架構複製，用 PXG FW27 的 `tools/adapt_from_dstc.py` 改寫：一張卡片＝一款（同款多色列在一起），性別／大類／分頁篩選，尺寸格填數量，下單總覽、下單分析，Excel 訂單本（含款式圖）匯出／匯入。交接規則看 DSTC repo 的 `ORDER_SYSTEMS_HANDOFF.md`（唯一正本）。

**正式收單（2026-12-10 開通）**：Apps Script `apps-script/Code.gs`（照 DSTC），綁在系統帳號底下的試算表「DAKINE S28F28 線上訂單」，專案名「DAKINE S28F28 收單」；網頁應用程式網址在 `config.js`。Email 驗證碼登入、送單、通知信、我的訂單、管理頁都開了。

## 資料
- 來源：Dakine 台灣訂單本（`DAKINE ORDER` 工作表，2,088 列）→ 1,183 款色／488 款。原檔放 `sources/`，**不進 repo**。
- 補充：原廠「SPRING 2028 + FALL 2028」Sales Sample Colors 型錄 PDF（61 頁，整頁圖，OCR 後在 `tools/match/catalog_ocr.json`）；dakine.com 公開商品資料（材質、尺寸、重量、高解析圖，`tools/match/web_products.json`）。
- 價格：訂單本「(EX Asia)TWN SRP22」＝台灣建議售價（NT$），1,141 款色。≤90 的是佔位數字，當「定價待定」（42 款色）。
- 季別：S28 春夏 569、F28 秋冬 563、季別待確認 51。**到貨月份原廠還沒給**，網頁不放任何原廠日期；拿到後在 `mon` 填「ETA X月」（原廠月份＋1）。
- 分頁：生活系列 228、旅行箱袋 69、帽款 24、衝浪 209、單車 102、雪地 551。
- 大類 13 類：手套、衝浪配件、後背包、帽款、雪板／雪鞋袋、小物收納、雪鏡、腰包／斜背、雪具配件、護具／安全帽、托特／旅行袋、行李箱、單車裝備。
- 材質中文：797 款色（dakine.com 材質翻譯，`fab`）；尺寸／重量併在 `dt`。

## 圖片
- 601 款色有真圖（見下），其餘 582 款色已補示意圖，（`tools/match/款式圖待補清單.tsv`）。配色要名稱完全對上才用，寧缺勿錯。
  - 211 款色：dakine.com 原圖 ≥1000px，存 `big/<hash>.jpg` 長邊 1400、縮圖在 `imgs.js`。
  - 86 款色：型錄 PDF 原生解析度裁圖（約 100～330px，不放大；只在型錄色名＝訂單本色名時採用），裁圖放 `tools/match/catalog_crops/`，對照表 `tools/match/catalog_map.json`，`apply_web.py` 讀入。解析度比官網圖低，有高清圖時以官網圖取代（把 id 從 `catalog_map.json` 拿掉）。Daylight LT 衝浪板袋型錄只有兩個袋型（上＝Thruster／Hybrid、下＝Noserider）共用一個 SILVER／BLACK 色，各尺寸共用同一張。
  - 57 款色：訂單本 xlsx 內嵌小圖（`xl/media`，100×100px，原生尺寸不放大、不銳化），對照表 `tools/match/excel_map.json`，圖檔 `tools/match/excel_imgs/`。優先順序最低：dakine.com 與型錄都沒圖才用，之後有高清圖會自動蓋過。只採用逐張目視確認「圖中顏色＝該款色顏色」的；訂單本常把同一張小圖貼在同款多個顏色的列上（例：365 Backpack 21L 的 NEON GREEN／GERANIUM／WILDWOOD 那幾列貼的是黑色背包圖），這種不採用。產生對照表的腳本：`/workspace/dakine-order/xlsx_img/build_excel.py`（不在 repo）。
  - 247 款色：訂單本內嵌小圖「共用」（Marc 2026-12-08：先放共用的小圖，有圖就好）。訂單本同一張小圖貼在同款多個顏色的列上時也照放（含之前判定圖中顏色不符的 12 款色，都是同一個商品），小圖旁邊的價格／說明小字、淡色格線已用白底蓋掉。對照表 `tools/match/excel_shared_map.json`，圖檔 `tools/match/excel_shared_imgs/`（104 張），產生腳本 `/workspace/dakine-order/xlsx_img/build_shared.py`（不在 repo）。優先順序最低：dakine.com > 型錄 > 訂單本小圖（同色）> 訂單本共用小圖。卡片上不加新標示，來源記在 `imgSrc`。
  - 2026-12-10 細節圖（Marc：一個 SKU 可以很多張）：`python3 -I tools/apply_gallery.py`（apply_color_ref.py 之後）把主圖對到的官網／evo 商品頁全部圖片（多角度、細節、Key Features、尺寸規格）放進 data.js `gal`／`galCap`，圖檔在 big/（長邊 1000px）；858 款色有細節圖、不重複約 2,300 張。前台 `python3 -I tools/patch_gallery.py`（patch_color_ref.py 之後）：實體圖按鈕改「細節圖 N」，顏色示意接在最後；Excel 實體圖欄放第一張。evo 圖片順序規則：某色主圖後面沒標 variant 的圖算同一色。後備（同日下午）：沒有圖庫的款色借同款他色的官網／evo 整組圖（塗層款優先借塗層款、其次黑色），整款都沒有就用官網／evo 同款名任何顏色；示意圖寫的款名和本款不同（例 Boot Backpack 50L 借到 DLX 75L）視為近似款，主圖換本款他色。現在 994 款色有細節圖，剩 189 款色（94 款，多是 S28/F28 新款或 2.0 版，官網和 evo 都還沒有）。
  - 2026-12-10 evo.com 補圖（Marc「任何平台都找」）：美國零售商 evo.com 的 Dakine 全部商品（2,522 款、6,241 款色，色名幾乎就是訂單本的 S28 色名）整理在 `tools/match/evo/evo_colors.json`。`python3 -I tools/apply_evo.py`（apply_web_extra.py 之後、apply_color_ref.py 之前）把同款同色的 193 款色換成 evo 高清圖（imgSrc 記 `evo.com：…`），逐張目視；款式不同而排除的放 `tools/match/evo/exclude.json`（Coastline Trucker、Rail Tech Ballcap、Gripper、Seeker 兩款、Sender 護膝）。顏色示意的圖庫也加入 evo 款色。地毯式檢查（款名寫法不同也比）後補 35 款色人工確認配對 `tools/match/evo/manual_map.json`（雪鏡替換鏡片 Mirrored／Storm／Clear、Renovation 2.0 Coated Combo、Heli Daypack LT Neon Coral、Pickup Pad 大小號、EU／NA 保養工具、Race Run、River 腳繩）；其餘近似的都是不同商品（Mayhem 聯名、DLX、Gel、XL、Ripstop、配色不同），不換。剩下沒有顏色示意的多是 F28 雪地新色（COFFEE、ACID YELLOW、LUMINOUS BLUE、PINK DUST、WHITE X GRID…），官網和 evo 都還沒有。
  - 2026-12-10 顏色示意（Marc 規則：同一款有一個顏色有真圖，其他顏色用那張看款式；顏色另抓官網任何商品的同色圖，不用同款）：`python3 -I tools/apply_color_ref.py`（apply_web_extra.py 之後跑）＋前台 `python3 -I tools/patch_color_ref.py`（adapt_from_dstc.py 重產 index.html 後要再跑）。data.js 欄位 `crf`／`crfCap`（顏色示意圖，前台放在原實體圖按鈕，按鈕名「顏色示意」；Excel 放實體圖欄，備註註明）、`refTag`（黃標文字，「本款他色」）、`refOrig`（換圖前的示意圖，重跑時還原）。原示意圖不是本款或顏色不對、且同款有真圖的，主圖換本款他色真圖（黑色款優先）；原示意圖已是官網同款同色系的保留。黑色款不另放黑色示意。對照 `tools/match/color_ref_map.json`。官網（美國站）只有 F26 以前的色名，S28／F28 新色（COFFEE、PINK DUST、NEON CORAL、ACID YELLOW、DARK BLUE、LUMINOUS BLUE、WHITE BLACK GRID…）找不到同色圖。
  - 2026-12-10 官網圖補配（Marc「很多圖官網有」）：apply_web.py 嚴格配色沒配到、但 dakine.com 有同款同色的 124 款色改用官網高清圖（主色相同，例如訂單本 BLACK/CASTLEROCK 對官網 Black；色號對到；雪鏡／鏡片／板袋多字顏色相符），逐張目視確認，排除款式不同的 Rail Tech Ballcap、Gripper、Seeker 兩款、Sender 護膝。其中 97 款色原本是示意圖。對照 `tools/match/web_extra_map.json`，套用 `python3 -I tools/apply_web_extra.py`（在 apply_ref.py 之後跑）。現在官網圖 335、示意圖 645。
  - 2026-12-08 17:10 補示意圖（Marc「至少讓我有東西對照」）：缺圖 582→0，現在 1,183 款色全有圖；742 款色帶「示意圖」黃標（不是 S28/F28 實品）。來源＝官網商品清單（美國／AU 舊款／UK／EU 站）的舊款、同款他季同色系或近似款圖；原本沒圖 582（無圖款 477、同款他季同色系 65、同款他色 40）＋共用小圖 247 款色裡 160 換成同款同色系圖，87 維持共用小圖（`tools/match/仍用共用小圖清單.tsv`）。對照 `tools/match/示意圖對照.tsv`、`tools/match/ref_map.json`；套用 `python3 -I tools/apply_ref.py`（在 apply_web.py 之後跑）；選圖程式 `tools/match/ref_tools/`。原廠給單色高清圖後要換掉示意圖（改 `doll`、刪 `ref`）。
  - 雪地 551 款色型錄沒有收，（舊資訊）雪地仍缺圖 466 款色；其餘缺圖多是訂單本配色名與型錄／官網色名不同。
- `series/sNN.jpg`：型錄系列頁（48 張，已遮掉日期、價格），系列介紹用。

## Excel 訂單本 MOQ 欄
- 下載的 Excel 訂單本在「建議售價(NT$)」右邊加一欄 `MOQ`（原表 MOQ，`data.js` 的 `moq`）：各品類分頁（總數版）與連鎖版的「分店配貨」分頁都有。
- 匯入對照：`importBook` 的 `SKIP` 加上 `MOQ`，MOQ 欄不會被當成尺寸。網頁卡片版面不變。

## 系列樹狀圖（tree/）
- 頁首「季節商品資訊」右邊的「系列樹狀圖」按鈕，開新分頁到 `tree/`（網頁版，可篩包袋、點系列展開；右上角可下載 PDF）。
- 資料直接從 `data.js` 統計：分頁 → 產品線 → 系列（訂單本才有的款依品名併進系列，雪地分 7 組）、款數、款色數、台灣建議售價區間（≤90 佔位價算「部分待定」）。角色標籤與定位圖是艾盟仕內部判斷。
- 重產：`cd tools/tree && python3 build.py && python3 pdf.py`，再把 `dakine_tree.html`→`tree/index.html`、`img/`→`tree/img/`、PDF→`tree/`。系列對照在 `assign.py`，角色／定位／介紹在 `pos.py`。

## 重建
```
python3 tools/build_data.py      # 訂單本 → tools/match/base.json（需要 sources/ 原檔）
python3 tools/apply_web.py       # 配 dakine.com 圖、材質 → data.js、imgs.js、big/、待補清單
python3 -I tools/apply_ref.py    # 示意圖
python3 -I tools/apply_web_extra.py  # 官網同款同色補配（2026-12-10）
python3 -I tools/apply_evo.py        # evo.com 同款同色（2026-12-10）
python3 -I tools/apply_color_ref.py  # 本款他色款式圖＋官網同色示意（2026-12-10）
python3 -I tools/patch_color_ref.py  # 前台「顏色示意」按鈕（adapt_from_dstc.py 之後）
python3 -I tools/apply_gallery.py    # 細節圖圖庫（2026-12-10）
python3 -I tools/patch_gallery.py    # 前台「細節圖」按鈕
python3 tools/series_pages.py    # 型錄頁 → series/
python3 tools/adapt_from_dstc.py # DSTC index.html.dstc_base → index.html
```
DSTC 有新功能時：把 DSTC `index.html` 複製成 `index.html.dstc_base` 再跑 `adapt_from_dstc.py`。

## 檔案
| 檔案 | 說明 |
|---|---|
| `index.html` | 前台（DAKINE 版，炭黑＋鏽橘主題，localStorage `dks28-`，訂單編號 `DK28-`） |
| `data.js` | 商品資料 `window.SDR_ITEMS` |
| `imgs.js` | 款式縮圖 |
| `big/` | 款式大圖 |
| `story.js` | 季節商品資訊 `window.DK_STORY` |
| `series/` | 系列介紹圖 |
| `config.js` | `SUBMIT_URL`（空＝傳單模式） |
| `pc.js`／`rp.js` | 多色裁切圖／實體圖（目前空） |
| `vendor/client-zip.js` | Excel 匯出用 |
| `tools/` | 資料建置腳本與中間檔 |

## 開通收單時
照 DSTC 建 `apps-script/Code.gs`＋試算表，網址填 `config.js`；WHL 內部站（`dakine-s28f28`）把試算表 ID 填進 `tools/preorder_counts.py`、`tools/preorders_sync.py`、`internal/preorder-view.js`，03 卡片／結構圖換回一般卡片。

## 2026-12-14 W28 原廠目錄（DAK_W28_INTL.pdf）
- `tools/match/w28/`：目錄解析（parse.py）、規格條列英中對照（bullets.json＋tr1～3.py）、`w28_catalog.json`（246 款：頁碼、規格、各色商品圖）。
- `tools/apply_w28.py`（apply_gallery.py 之後最後跑）：559 個 F28 款色換成目錄規格（中文）＋材質，514 個對到目錄同色圖（512 個換成主圖），其餘 42 個放目錄他色圖當款式參考。重跑前面步驟前先 `--undo`。
- `tools/patch_w28.py`（patch_gallery.py 之後）：細節圖每張各自說明、商品細節加「原廠目錄 W28 p.N」、Excel 備註【原廠目錄】。
- 12/14 下午：目錄解析修正（同款第二列圖片原本歸錯款），重抽圖 `tools/match/w28/extract.py`；目錄同色圖一律當主圖（551／559 款色）；止滑貼、聯名簽名款等用手動色名對照。
- `tools/apply_w28_series.py`（apply_w28.py 之後）：雪地分頁系列改照 W28 目錄 PEAK／ALL MOUNTAIN／DAYTRIPPER 三級＋頭頸、雪鏡、安全帽、保養、聯名、簽名系列，系列介紹改寫；Neo Coated 介紹換目錄 p.104。原本分類存 theme0（樹狀圖用）。
- `tools/patch_w28_series.py`：雪地系列介紹放目錄頁（series/wNNN.jpg）、照目錄順序排、標頭「依原廠 W28 冬季目錄整理」。story.js 季節商品資訊改以 W28 為主，S28 放最後。
- 12/14：W28 目錄中文版 PDF（catalog/DAKINE_W28_catalog_zh.pdf，194 頁，產生器 tools/match/w28/build.py＋hero_zh.py），頁首「目錄中文版」下載。
