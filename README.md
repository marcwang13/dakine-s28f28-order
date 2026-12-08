# DAKINE S28/F28 經銷線上訂貨

全新版本（2026-12-08，Grok Bot），取代舊的 `dk-s28f28-order`。照 DESCENTE 27FW 正式訂貨（DSTC，`dst-27fw-main-order`）架構複製，用 PXG FW27 的 `tools/adapt_from_dstc.py` 改寫：一張卡片＝一款（同款多色列在一起），性別／大類／分頁篩選，尺寸格填數量，下單總覽、下單分析，Excel 訂單本（含款式圖）匯出／匯入。交接規則看 DSTC repo 的 `ORDER_SYSTEMS_HANDOFF.md`（唯一正本）。

**傳單模式**：`config.js` 的 `SUBMIT_URL` 是空的，沒有收單 Apps Script／後台試算表，也沒有登入或管理入口。經銷商挑款填量後下載 Excel 訂單本傳給業務。

## 資料
- 來源：Dakine 台灣訂單本（`DAKINE ORDER` 工作表，2,088 列）→ 1,183 款色／488 款。原檔放 `sources/`，**不進 repo**。
- 補充：原廠「SPRING 2028 + FALL 2028」Sales Sample Colors 型錄 PDF（61 頁，整頁圖，OCR 後在 `tools/match/catalog_ocr.json`）；dakine.com 公開商品資料（材質、尺寸、重量、高解析圖，`tools/match/web_products.json`）。
- 價格：訂單本「(EX Asia)TWN SRP22」＝台灣建議售價（NT$），1,141 款色。≤90 的是佔位數字，當「定價待定」（42 款色）。
- 季別：S28 春夏 569、F28 秋冬 563、季別待確認 51。**到貨月份原廠還沒給**，網頁不放任何原廠日期；拿到後在 `mon` 填「ETA X月」（原廠月份＋1）。
- 分頁：生活系列 228、旅行箱袋 69、帽款 24、衝浪 209、單車 102、雪地 551。
- 大類 13 類：手套、衝浪配件、後背包、帽款、雪板／雪鞋袋、小物收納、雪鏡、腰包／斜背、雪具配件、護具／安全帽、托特／旅行袋、行李箱、單車裝備。
- 材質中文：797 款色（dakine.com 材質翻譯，`fab`）；尺寸／重量併在 `dt`。

## 圖片
- 只用高解析圖（dakine.com 原圖 ≥1000px，存 `big/<hash>.jpg` 長邊 1400、縮圖在 `imgs.js`）。配色要名稱完全對上才用，寧缺勿錯：211 款色有圖。
- 訂單本內嵌圖（100px）和型錄裁圖解析度不夠，不用。沒圖的 972 款色列在 `tools/match/款式圖待補清單.tsv`，要原廠給高解析單色圖。
- `series/sNN.jpg`：型錄系列頁（48 張，已遮掉日期、價格），系列介紹用。

## 重建
```
python3 tools/build_data.py      # 訂單本 → tools/match/base.json（需要 sources/ 原檔）
python3 tools/apply_web.py       # 配 dakine.com 圖、材質 → data.js、imgs.js、big/、待補清單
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
