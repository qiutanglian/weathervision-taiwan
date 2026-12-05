# 🌦️ WeatherVision Taiwan

### 台灣天氣預報互動地圖系統

[![Deploy](https://github.com/qiutanglian/weathervision-taiwan/actions/workflows/deploy-pages.yml/badge.svg)](https://github.com/qiutanglian/weathervision-taiwan/actions/workflows/deploy-pages.yml)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![D3.js](https://img.shields.io/badge/D3.js-v7-F9A03C?logo=d3dotjs&logoColor=white)
![TopoJSON](https://img.shields.io/badge/TopoJSON-v3-4B8BBE)
![Tests](https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white)
![Data](https://img.shields.io/badge/Data-CWA%20Open%20Data-0A7E8C)
![License](https://img.shields.io/badge/License-MIT-green)

WeatherVision Taiwan 會從**中央氣象署（CWA）Open Data API** 抓取全台 22 縣市的 36 小時天氣預報，用 Python 解析、清洗成精簡的 JSON 結構，再用 **D3.js + TopoJSON** 畫成可互動的 SVG 台灣地圖。地圖依**降雨機率（PoP）** 分四級上色；滑過或點擊縣市，就會顯示天氣現象、溫度區間與舒適度。

這個專案涵蓋一條完整的資料流程：**API 抓取 → JSON 解析 → 資料清洗 → 資料繫結 → 互動視覺化**，並以 GitHub Actions 每 3 小時自動更新資料、部署到 GitHub Pages。

### 🔗 [Live Demo：qiutanglian.github.io/weathervision-taiwan](https://qiutanglian.github.io/weathervision-taiwan/)

![Demo](docs/images/demo.png)
<!-- 請將實際截圖或 GIF 放到 docs/images/demo.png -->

---

## 📑 目錄

- [功能展示](#-功能展示)
- [系統架構](#-系統架構)
- [資料流](#-資料流-data-flow)
- [技術棧](#-技術棧)
- [專案結構](#-專案結構)
- [安裝方式](#-安裝方式)
- [執行方式](#-執行方式)
- [核心實作說明](#-核心實作說明)
- [部署到 GitHub Pages](#-部署到-github-pages)
- [技術特色](#-技術特色)
- [疑難排解](#-疑難排解)
- [未來規劃](#-未來規劃)
- [資料來源與授權](#-資料來源與授權)

---

## ✨ 功能展示

| 功能 | 說明 |
|------|------|
| 🗺️ 全台縣市地圖 | 台灣本島＋**澎湖縣、金門縣、連江縣（馬祖）** 插圖，共 22 縣市 |
| 🎨 降雨機率色階 | 依 PoP 分四級上色，另以灰色標示「無資料」 |
| 🖱️ Hover 互動 | 縣市邊框高亮，Tooltip 跟隨游標顯示降雨機率與天氣現象 |
| 👆 點擊查詢 | 點擊縣市後，以 CWA 風格資訊卡顯示完整預報 |
| ⌨️ 鍵盤操作 | 用 Tab 切換縣市、Enter 查看資訊卡 |
| 🕒 預報時段 | 標題下方顯示資料涵蓋的預報時段與更新時間 |
| ⚙️ 網頁設定金鑰 | 在網頁上輸入 API 授權碼，直接向氣象署取得最新預報，不用先跑 Python |
| 📦 單一 HTML 輸出 | 一行指令打包成可直接雙擊開啟、也能在 Colab 顯示的單一檔案 |

### 氣象要素對照

| 代碼 | 名稱 | 範例 |
|------|------|------|
| `Wx` | 天氣現象 | 多雲時晴 |
| `PoP` | 降雨機率 | 20% |
| `MinT` | 最低溫度 | 21°C |
| `MaxT` | 最高溫度 | 28°C |
| `CI` | 舒適度 | 舒適 |

---

## 🏗️ 系統架構

系統分成三層：**資料擷取層（Python）**、**資料層（JSON / TopoJSON）**、**視覺化層（D3.js）**。兩端只靠 `weather_data.json` 交換資料，前後端互不耦合。

天氣資料有兩條取得路徑：

- **Python 管線**：`python -m weathervision` 抓取、清洗後寫出 `weather_data.json`（適合排程、部署、離線展示）
- **網頁直連**：在網頁「⚙️ API 設定」輸入授權碼，瀏覽器直接呼叫 API，並以相同規則解析與清洗（適合快速查看最新資料）

```mermaid
flowchart LR
    subgraph EXT["外部資料來源"]
        API["CWA Open Data API<br/>F-C0032-001<br/>一般天氣預報 36 小時"]
    end

    subgraph PY["Python 資料管線 weathervision/"]
        CFG["config.py<br/>讀取 .env 的 CWA_API_KEY"]
        FET["fetcher.py<br/>requests.get + timeout + retry"]
        PAR["parser.py<br/>解析 records / location / weatherElement"]
        CLN["cleaner.py<br/>臺→台、單位格式化、缺值處理"]
        EXP["exporter.py<br/>原子寫入 JSON、打包單一 HTML"]
    end

    subgraph DATA["資料層 web/data"]
        WJ["weather_data.json<br/>meta + data"]
        TOPO["taiwan-country.topo.json"]
    end

    subgraph FE["前端視覺化 web/js"]
        MAIN["main.js<br/>決定資料來源、初始化"]
        LIVE["cwaApi.js / settings.js<br/>網頁直連 API、金鑰存在瀏覽器"]
        MAP["map.js<br/>投影、離島插圖、資料繫結"]
        COLOR["colorScale.js<br/>PoP 四級色階 + 圖例"]
        UI["tooltip.js / infoCard.js<br/>Hover 與點擊資訊卡"]
    end

    DIST["dist/weathervision.html<br/>單一 HTML（資料內嵌）"]
    USER(("使用者"))

    CFG --> FET
    API -- "HTTPS / JSON" --> FET
    FET --> PAR
    PAR --> CLN
    CLN --> EXP
    EXP --> WJ
    EXP -.->|"--standalone"| DIST
    WJ --> MAIN
    TOPO --> MAIN
    API -. "瀏覽器直接呼叫" .-> LIVE
    LIVE --> MAIN
    MAIN --> MAP
    COLOR --> MAP
    MAP --> UI
    UI --> USER
    DIST --> USER
    USER -- "hover / click / 鍵盤" --> MAP
```

### 各層職責

| 層級 | 模組 | 職責 |
|------|------|------|
| 設定 | `config.py` | 讀取環境變數、API 端點、資料集代碼與輸出路徑 |
| 擷取 | `fetcher.py` | 呼叫 API；逾時與 5xx 以指數退避重試，4xx 直接失敗；錯誤訊息不含金鑰 |
| 解析 | `parser.py` | 走訪 `records → location → weatherElement`，取出五項要素與預報時段 |
| 清洗 | `cleaner.py` | 縣市名稱正規化（臺→台）、加上單位、缺值設為 `null` |
| 輸出 | `exporter.py` | 原子寫入 `weather_data.json`；可打包成單一 HTML |
| 網頁直連 | `web/js/cwaApi.js`、`settings.js` | 在瀏覽器呼叫 API，用與 Python 相同的規則解析與清洗；金鑰存在 localStorage |
| 視覺化 | `web/js/*.js` | 讀取 TopoJSON、繪製地圖、依縣市名稱繫結天氣資料、處理互動 |

---

## 🔄 資料流 (Data Flow)

```mermaid
flowchart TD
    A["CWA API 回應 JSON"] --> B{"success 是否為 true"}
    B -- 否 --> E1["回報錯誤並中止<br/>保留上一版 weather_data.json"]
    B -- 是 --> C["records"]
    C --> D["location 陣列<br/>22 個縣市"]
    D --> F["locationName<br/>例：臺中市"]
    D --> G["weatherElement 陣列"]
    G --> H1["Wx 天氣現象"]
    G --> H2["PoP 降雨機率"]
    G --> H3["MinT 最低溫"]
    G --> H4["MaxT 最高溫"]
    G --> H5["CI 舒適度"]
    H1 --> I["time[0].parameter.parameterName<br/>取最近一個時段"]
    H2 --> I
    H3 --> I
    H4 --> I
    H5 --> I
    F --> J["名稱正規化<br/>臺中市 → 台中市"]
    I --> K["清洗：PoP 加 %、缺值設為 null"]
    J --> L["組合 meta + data"]
    K --> L
    L --> M["weather_data.json"]
    M --> N["D3.js 以縣市名稱<br/>對應 TopoJSON 圖徵"]
    N --> O["PoP 數值 → 色階填色<br/>null → 灰色"]
    O --> P["互動式 SVG 地圖"]
```

### 轉換前（API 原始資料，節錄）

```json
{
  "success": "true",
  "records": {
    "datasetDescription": "三十六小時天氣預報",
    "location": [
      {
        "locationName": "臺中市",
        "weatherElement": [
          {
            "elementName": "Wx",
            "time": [
              {
                "startTime": "2026-12-05 12:00:00",
                "endTime": "2026-12-05 18:00:00",
                "parameter": { "parameterName": "多雲", "parameterValue": "4" }
              }
            ]
          },
          {
            "elementName": "PoP",
            "time": [
              { "parameter": { "parameterName": "20", "parameterUnit": "百分比" } }
            ]
          }
        ]
      }
    ]
  }
}
```

### 轉換後（weather_data.json）

```json
{
  "meta": {
    "source": "中央氣象署 Open Data",
    "dataset": "F-C0032-001",
    "startTime": "2026-12-05 12:00:00",
    "endTime": "2026-12-05 18:00:00",
    "generatedAt": "2026-12-05T11:30:00+08:00"
  },
  "data": {
    "台中市": {
      "Wx": "多雲",
      "PoP": "20%",
      "MinT": "21",
      "MaxT": "28",
      "CI": "舒適"
    }
  }
}
```

原本要走 5 層巢狀結構才能拿到值，轉換後 `data` 只剩 `縣市 → 要素` 兩層，前端用 `weatherData[countyName]` 就能直接取值。`meta` 記錄預報時段，讓使用者知道畫面上是哪個時間的資料。

---

## 🧰 技術棧

| 類別 | 技術 | 用途 |
|------|------|------|
| 資料擷取 | **Python 3.10+**、`requests` | 呼叫 CWA RESTful API |
| 設定管理 | `python-dotenv` | 從 `.env` 讀取 API 金鑰，避免寫死在程式碼 |
| 資料處理 | `json`（標準函式庫） | 解析、清洗、序列化 |
| 測試 | `pytest` | 以固定的 API 回應樣本與假 Session 測試，不需連網 |
| 視覺化 | **D3.js v7** | 地理投影、SVG 繪製、資料繫結、色階 |
| 地圖資料 | **TopoJSON** / `topojson-client` | 台灣縣市邊界資料 |
| 前端 | HTML5、CSS3、JavaScript (ES2020) | 版面、資訊卡樣式、互動邏輯 |
| 資料來源 | 中央氣象署 Open Data | 資料集 `F-C0032-001` |

---

## 📁 專案結構

```
weathervision-taiwan/
├── README.md
├── LICENSE
├── pyproject.toml               # 套件設定、命令列進入點、pytest 設定
├── requirements.txt
├── .env.example                 # API 金鑰範本（真正的 .env 不進版控）
├── .gitignore
├── .github/
│   └── workflows/
│       └── deploy-pages.yml     # 測試、抓取資料、部署到 GitHub Pages
│
├── weathervision/               # Python 套件（在專案根目錄即可執行，不需安裝）
│   ├── __init__.py
│   ├── __main__.py              # 命令列進入點：python -m weathervision
│   ├── config.py                # 環境變數、金鑰讀寫、常數、輸出路徑
│   ├── fetcher.py               # API 請求（timeout、重試、錯誤處理）
│   ├── parser.py                # JSON 巢狀結構解析
│   ├── cleaner.py               # 名稱正規化、單位、缺值處理
│   └── exporter.py              # 原子寫入 JSON、打包單一 HTML
│
├── web/
│   ├── index.html
│   ├── css/
│   │   └── style.css            # 地圖、Tooltip、CWA 風格資訊卡
│   ├── js/
│   │   ├── colorScale.js        # PoP 色階與圖例（同一份設定）
│   │   ├── tooltip.js           # Hover 提示
│   │   ├── infoCard.js          # 點擊資訊卡、天氣圖示、預報時段
│   │   ├── map.js               # D3 投影、離島插圖、資料繫結、互動
│   │   ├── cwaApi.js            # 網頁直連 API、解析與清洗
│   │   ├── settings.js          # API 授權碼設定對話框
│   │   └── main.js              # 決定資料來源並初始化
│   └── data/
│       ├── taiwan-country.topo.json   # 台灣縣市界（自行放入）
│       └── weather_data.json          # 由 Python 產生
│
├── tests/
│   ├── conftest.py
│   ├── fixtures/
│   │   └── sample_response.json # 結構與 F-C0032-001 相同的測試樣本
│   ├── test_config_cli.py
│   ├── test_fetcher.py
│   ├── test_parser.py
│   ├── test_cleaner.py
│   └── test_exporter.py
│
├── dist/                        # --standalone 產物（不進版控）
│   └── weathervision.html
│
└── docs/
    └── images/
        └── demo.png
```

**設計原則**

- **關注點分離**：抓取、解析、清洗、輸出各自獨立成模組，每一段都能單獨測試。
- **前後端解耦**：Python 和前端只透過 `weather_data.json` 交換資料，以後換掉任何一端都不影響另一端。
- **金鑰不進版控**：API 金鑰只放在 `.env`，repo 裡只附 `.env.example`。
- **失敗不破壞現況**：抓取或解析失敗時不覆寫既有資料，地圖仍顯示上一版。

---

## ⚙️ 安裝方式

### 1. 取得 CWA API 授權碼

到 [中央氣象署氣象資料開放平臺](https://opendata.cwa.gov.tw/) 註冊會員，在「會員資訊」頁面取得 API 授權碼。

### 2. 下載專案

```bash
git clone https://github.com/qiutanglian/weathervision-taiwan.git
cd weathervision-taiwan
```

### 3. 建立虛擬環境並安裝套件

```bash
python -m venv .venv

# macOS / Linux
source .venv/bin/activate
# Windows
.venv\Scripts\activate

pip install -r requirements.txt
```

> 之後的指令都要在**專案根目錄**（看得到 `weathervision` 資料夾的那一層）執行。

### 4. 設定 API 授權碼（三種方式擇一）

**方式 A：第一次執行時直接貼上（最簡單）**

```bash
python -m weathervision
```

```
[config] 尚未設定授權碼。
請貼上中央氣象署授權碼（https://opendata.cwa.gov.tw/ → 會員資訊）
授權碼> CWA-XXXXXXXX-XXXX-XXXX-XXXX-XXXXXXXXXXXX
[config] 已存到 ...\weathervision-taiwan\.env（此檔已列入 .gitignore，不會上傳到 GitHub）
```

之後要更換授權碼，執行 `python -m weathervision --set-key` 即可。

**方式 B：手動編輯設定檔**

在專案根目錄建立 `.env`（可以複製 `.env.example` 再改名），內容只要一行：

```env
CWA_API_KEY=CWA-XXXXXXXX-XXXX-XXXX-XXXX-XXXXXXXXXXXX
```

> Windows 檔案總管不好建立以 `.` 開頭的檔名，可以用記事本「另存新檔」，存檔類型選「所有檔案」，檔名輸入 `.env`。

**方式 C：在網頁上設定**

開啟地圖後按右上角「⚙️ API 設定」，貼上授權碼並按「儲存並更新」。網頁會直接向氣象署取得最新預報，不需要先執行 Python。授權碼只存在你電腦上的這個瀏覽器（localStorage），不會寫入專案檔案。

> ⚠️ **請勿把 `.env` 或真實金鑰 commit 到 GitHub。** `.gitignore` 已經排除 `.env`。

### 5. 放入地圖檔

把台灣縣市界 TopoJSON 放到 `web/data/taiwan-country.topo.json`。程式會讀取 `objects.counties`（不存在時改用第一個物件），縣市名稱欄位支援 `COUNTYNAME` 或 `name`。

---

## ▶️ 執行方式

### Step 1：抓取並產生天氣資料

```bash
python -m weathervision
```

```
[fetch]  F-C0032-001 ... OK
[parse]  22 個縣市，要素 Wx / PoP / MinT / MaxT / CI
[clean]  縣市名稱正規化（臺 → 台）、單位格式化
[export] web/data/weather_data.json
         預報時段 2026-12-05 12:00:00 ~ 2026-12-05 18:00:00
```

常用參數：

| 參數 | 說明 |
|------|------|
| `--time-index {0,1,2}` | 選擇第幾個 12 小時時段（0 = 最近） |
| `--standalone` | 另外輸出單一 HTML 到 `dist/weathervision.html` |
| `--from-file PATH` | 讀取本機的 API 回應檔，不呼叫 API（離線開發用） |
| `--set-key [KEY]` | 設定或更換授權碼並存到 `.env` |

### Step 2：開啟地圖（擇一）

**方法 A：本機伺服器**

```bash
python -m http.server 8000 --directory web
```

用瀏覽器打開 <http://localhost:8000>。地圖的天氣資料依下列順序取得：

1. 網頁「⚙️ API 設定」中已儲存授權碼 → 直接向氣象署取得最新預報
2. `web/data/weather_data.json`（由 `python -m weathervision` 產生）
3. 都沒有時，地圖以灰色顯示並自動開啟設定視窗

**方法 B：單一 HTML**

```bash
python -m weathervision --standalone
```

直接雙擊 `dist/weathervision.html` 即可開啟，也可以在 Colab / Jupyter 中顯示：

```python
from IPython.display import HTML
HTML(open("dist/weathervision.html", encoding="utf-8").read())
```

> 💡 為什麼需要兩種方式？瀏覽器不允許用 `file://` 開啟的頁面以 `fetch()` 讀取本機 JSON。方法 A 透過 HTTP 讀取；方法 B 則把資料與 CSS / JS 全部內嵌在同一個檔案裡。

### 執行測試

```bash
pytest
```

測試使用 `tests/fixtures/` 的樣本與假的 HTTP Session，不需要網路或 API 金鑰（共 37 個測試）。

---

## 🌐 部署到 GitHub Pages

`.github/workflows/deploy-pages.yml` 會自動完成以下流程：

```mermaid
flowchart LR
    T["觸發<br/>push main / 每 3 小時 / 手動"] --> A["安裝套件"]
    A --> B["pytest 測試"]
    B --> C["python -m weathervision<br/>抓取最新預報"]
    C --> D["上傳 web/ 資料夾"]
    D --> E["部署到 GitHub Pages"]
```

在自己的 fork 中啟用：

1. **Settings → Pages → Build and deployment → Source** 選 **GitHub Actions**
2. **Settings → Secrets and variables → Actions → New repository secret**，名稱 `CWA_API_KEY`，值為中央氣象署授權碼
3. 到 **Actions** 分頁執行「Deploy to GitHub Pages」

授權碼以 GitHub Secret 加密保存，不會出現在程式碼或執行紀錄中。若抓取失敗（例如未設定 Secret），網站仍會部署，訪客可在網頁的「⚙️ API 設定」輸入自己的授權碼。

> 注意：repo 連續 60 天沒有活動時，GitHub 會自動停用排程，屆時到 Actions 頁面重新啟用即可。

---

## 🧠 核心實作說明

### Python：解析巢狀 JSON（`parser.py`）

```python
for loc in payload["records"]["location"]:
    values = {}
    for element in loc["weatherElement"]:
        if element["elementName"] in TARGET_ELEMENTS:          # Wx / PoP / MinT / MaxT / CI
            slot = element["time"][time_index]
            values[element["elementName"]] = slot["parameter"]["parameterName"]
    result[loc["locationName"]] = values
```

### Python：清洗（`cleaner.py`）

```python
def normalize_county(name: str) -> str:
    """氣象署用「臺」、多數地圖檔用「台」，統一成「台」以利配對。"""
    return name.replace("臺", "台").strip()

# PoP "20" → "20%"；無法解析或不在 0–100 → None（前端顯示「無資料」，不會誤畫成 0%）
pop = _to_int(raw.get("PoP"))
out["PoP"] = f"{pop}%" if pop is not None and 0 <= pop <= 100 else None
```

### D3.js：色階與資料繫結（`colorScale.js`、`map.js`）

```javascript
// [0,20) [20,50) [50,80) [80,100]
WV.popScale = d3.scaleThreshold()
  .domain([20, 50, 80])
  .range(["#e0f2fe", "#80b1d3", "#2171b5", "#084594"]);

svg.append("g")
  .selectAll("path")
  .data(mainFeatures)
  .join("path")
  .attr("d", mainPath)
  .attr("class", "county")
  .attr("fill", d => WV.popColor((weatherData[WV.countyName(d)] || {}).PoP))
  .on("mouseenter", showTooltip)
  .on("click", selectCounty);
```

### 離島插圖

澎湖、金門、馬祖各自使用獨立的 `d3.geoMercator()` 投影，畫在左側的插圖框中，並以 `clipPath` 裁切。如果不裁切，東引、烏坵等較遠的島嶼會以插圖的大比例尺畫到框外、散落在本島地圖上。

### 降雨機率色階

| PoP 區間 | 意義 | 顏色 |
|----------|------|------|
| 0 – 19% | 降雨機會低 | `#e0f2fe` |
| 20 – 49% | 可能短暫降雨 | `#80b1d3` |
| 50 – 79% | 降雨機會高 | `#2171b5` |
| 80 – 100% | 幾乎確定降雨 | `#084594` |
| 無資料 | API 缺值或名稱對不上 | `#e2e8f0` |

---

## 🚀 技術特色

1. **完整的資料管線**：從 API 抓取、解析、清洗、輸出到視覺化，每一段都由獨立模組負責，並有 37 個單元測試。
2. **巢狀 JSON 扁平化**：把 CWA 的 5 層巢狀結構轉成 `縣市 → 要素` 的兩層結構，前端查詢只需 O(1)。
3. **跨資料源名稱對齊**：處理氣象署（臺）和地圖檔（台）用字不同的問題；名稱對不上時會在 console 列出，方便除錯。
4. **缺值不偽裝**：缺值保留為 `null` 並以灰色顯示，而不是當成 0%（那會把「沒資料」畫成「不會下雨」）。
5. **可靠的擷取**：逾時與伺服器錯誤以指數退避重試，授權錯誤立即失敗；JSON 以「先寫暫存檔再取代」的方式寫入，失敗時保留上一版。
6. **D3 資料繫結**：用 `selection.data().join()` 把地理圖徵和天氣資料綁在一起；色階與圖例共用同一份設定。
7. **離島完整呈現**：澎湖、金門、馬祖以獨立投影的插圖呈現，並以 `clipPath` 裁切。
8. **無障礙**：縣市可用鍵盤操作、有 `aria-label`，並支援 `prefers-reduced-motion`。
9. **安全的金鑰管理**：金鑰只存在 `.env` 或使用者自己的瀏覽器，不進版控；錯誤訊息不會帶出網址或金鑰。
10. **兩種資料路徑、同一套規則**：Python 管線與網頁直連使用相同的解析與清洗規則，結果一致。
11. **CI/CD 自動化**：GitHub Actions 在每次推送與每 3 小時執行測試、抓取最新資料並部署，網站資料不需人工維護。

---

## 🛠️ 疑難排解

| 狀況 | 處理方式 |
|------|----------|
| `No module named weathervision` | 先 `cd` 到專案根目錄（看得到 `weathervision` 資料夾的那一層）再執行 |
| `找不到 CWA_API_KEY` | 執行 `python -m weathervision --set-key`，或確認專案根目錄有 `.env` |
| `請求被拒絕 HTTP 401` | 授權碼錯誤或已失效，到開放平臺重新取得 |
| `SSLCertVerificationError` | 先執行 `pip install -U certifi requests` 更新憑證；**不要**用 `verify=False` 關閉驗證 |
| 地圖空白，顯示「地圖載入失敗」 | 確認 `web/data/taiwan-country.topo.json` 存在，且是用 `http://localhost` 開啟（或改用 `--standalone` 產生的單一 HTML） |
| 地圖全部是灰色 | 還沒有天氣資料：在網頁按「⚙️ API 設定」輸入授權碼，或執行 `python -m weathervision` |
| 網頁顯示「即時資料取得失敗」 | 授權碼失效或網路問題；網頁會改用本機的 `weather_data.json`，可到設定視窗更新授權碼 |
| 某些縣市是灰色 | 打開瀏覽器 console，查看 `[WeatherVision]` 開頭的名稱比對警告 |

---

## 🔮 未來規劃

### 功能擴充

- [ ] **時段切換**：在前端加入滑桿，一次輸出 3 個時段並即時切換
- [ ] **要素切換**：讓地圖可以改用溫度（MinT / MaxT）上色，不只看降雨機率
- [ ] **鄉鎮層級**：串接鄉鎮預報資料集（F-D0047 系列），點擊縣市後下鑽到鄉鎮地圖
- [ ] **即時觀測**：加入自動氣象站觀測資料（O-A0001-001），在地圖上標出測站點位
- [ ] **天氣警特報**：串接警特報資料，在地圖上標示警報區域

### 工程改善

- [x] **自動更新**：GitHub Actions 每 3 小時抓取最新資料（金鑰存在 GitHub Secrets）
- [x] **線上展示**：部署到 GitHub Pages，提供 Live Demo 連結
- [ ] **響應式設計**：手機版改為底部滑出式資訊卡，並支援觸控縮放
- [ ] **歷史資料**：把每次抓取的資料存進 SQLite，製作趨勢圖
- [ ] **後端 API 化**：用 FastAPI 包成 REST 服務，前端改為動態請求
- [ ] **前端測試**：以 Playwright 做端對端測試（Hover、點擊、鍵盤操作）

---

## 📚 課程學習重點

| # | 主題 | 本專案中的實作 |
|---|------|----------------|
| 1 | JSON 資料解析 | 走訪 `success → records → location → weatherElement` |
| 2 | API 資料抓取 | `requests.get()` 搭配授權碼參數、逾時與重試 |
| 3 | JSON 資料清洗 | 名稱正規化、單位格式化、缺值處理、結構扁平化 |
| 4 | 資料視覺化 | 分級著色地圖（choropleth map）與圖例 |
| 5 | D3.js 資料繫結 | `data().join()` 連結地理圖徵與天氣資料 |
| 6 | 使用者互動設計 | Hover 高亮、Tooltip、點擊資訊卡、鍵盤操作 |

---

## 📄 資料來源與授權

- 氣象資料：[中央氣象署氣象資料開放平臺](https://opendata.cwa.gov.tw/)，依[政府資料開放授權條款](https://data.gov.tw/license)使用
- 地圖資料：台灣縣市界 TopoJSON（請註明實際使用的來源與授權）
- 程式碼授權：[MIT License](LICENSE)

---

<p align="center">Made with ☁️ + 📊 in Taiwan</p>
