/**
 * 進入點：載入資料並初始化地圖。
 *
 * 天氣資料的取得順序：
 * 1. 網頁中已設定 API 授權碼 → 直接向中央氣象署取得最新預報
 * 2. 單一 HTML 版（--standalone）內嵌的資料 window.__WV_WEATHER__
 * 3. data/weather_data.json（由 python -m weathervision 產生）
 * 都沒有時，地圖以灰色顯示並開啟設定對話框。
 */
window.WV = window.WV || {};

(function (WV) {
  "use strict";

  const mapEl = document.getElementById("wv-map");
  let topoCache = null;

  function notice(text) {
    const el = document.getElementById("wv-notice");
    el.textContent = text || "";
    el.hidden = !text;
  }

  async function loadTopo() {
    if (topoCache) return topoCache;
    topoCache = window.__WV_TOPO__ || (await d3.json("data/taiwan-country.topo.json"));
    return topoCache;
  }

  /** 依優先順序取得天氣資料；回傳 { weather, liveError }。 */
  async function loadWeather() {
    let liveError = null;

    const key = WV.apiKey.get();
    if (key) {
      try {
        return { weather: await WV.fetchLiveForecast(key), liveError };
      } catch (err) {
        liveError = err;
      }
    }

    if (window.__WV_WEATHER__) {
      return { weather: { ...window.__WV_WEATHER__, meta: { ...window.__WV_WEATHER__.meta, mode: "file" } }, liveError };
    }

    try {
      const weather = await d3.json("data/weather_data.json");
      if (weather) {
        weather.meta = { ...(weather.meta || {}), mode: "file" };
        return { weather, liveError };
      }
    } catch {
      /* 檔案不存在，繼續往下 */
    }

    return { weather: null, liveError };
  }

  function showMapError(html) {
    mapEl.innerHTML = `<div class="wv-map__error"><strong>地圖載入失敗</strong><br>${html}</div>`;
  }

  /**
   * 載入（或重新載入）資料並繪製地圖。
   * @param {object} [preloaded] 已取得的天氣資料（設定對話框驗證時取得），可省去重複請求
   */
  async function render(preloaded) {
    let topo;
    try {
      topo = await loadTopo();
      if (!topo || !topo.objects) throw new Error("檔案內容不是 TopoJSON（缺少 objects）");
    } catch (err) {
      console.error(err);
      topoCache = null;
      const reason = String(err && err.message ? err.message : err);
      let hint;
      if (location.protocol === "file:") {
        hint = "你是直接雙擊開啟 <code>index.html</code> 的，瀏覽器不允許這種方式讀取本機檔案。<br>" +
          "請在專案資料夾執行 <code>python -m http.server 8000 --directory web</code>，再開啟 <code>http://localhost:8000</code>；" +
          "或改用 <code>python -m weathervision --standalone</code> 產生的 <code>dist/weathervision.html</code>。";
      } else if (/404/.test(reason)) {
        hint = "找不到地圖檔 <code>web/data/taiwan-country.topo.json</code>。請把地圖檔放進 <code>web\\data\\</code> 資料夾，檔名要完全一致。";
      } else {
        hint = `地圖檔 <code>web/data/taiwan-country.topo.json</code> 無法讀取：${reason}`;
      }
      showMapError(`${hint}<br><small>（這和 API 授權碼無關）</small>`);
      notice("");
      return false;
    }

    const { weather, liveError } = preloaded
      ? { weather: preloaded, liveError: null }
      : await loadWeather();

    if (liveError && weather) {
      notice(`⚠️ 即時資料取得失敗（${liveError.message}），目前顯示本機檔案的資料。`);
    } else if (!weather) {
      notice("尚未取得天氣資料：請按右上角「⚙️ API 設定」輸入授權碼，或先執行 python -m weathervision。");
    } else {
      notice("");
    }

    const data = weather ? weather.data || weather : {}; // 相容舊的扁平格式
    WV.resetCard();
    WV.renderMeta(weather ? weather.meta : null);
    WV.renderLegend(document.getElementById("wv-legend-list"));
    WV.drawMap(mapEl, topo, data);

    if (!weather) {
      WV.settings.open(liveError ? `無法取得資料：${liveError.message}` : undefined);
    }
    return true;
  }

  WV.app = { reload: render };

  render().catch((err) => {
    console.error(err);
    showMapError(`繪製地圖時發生錯誤：${err.message}<br>請按 F12 開啟主控台，把紅色錯誤訊息提供給開發者。`);
  });
})(window.WV);
