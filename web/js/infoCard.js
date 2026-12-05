/**
 * 右側 CWA 風格資訊卡與天氣圖示。
 */
window.WV = window.WV || {};

(function (WV) {
  "use strict";

  const NA = "無資料";

  /**
   * 依天氣現象文字挑圖示。
   * 判斷順序很重要：「雷」要排在「雨」前面，否則「午後雷陣雨」會被判成一般雨天。
   */
  WV.weatherIcon = function (wx) {
    if (!wx) return "❔";
    if (wx.includes("雷")) return "⛈️";
    if (wx.includes("雪")) return "🌨️";
    if (wx.includes("雨")) return "🌧️";
    if (wx.includes("陰")) return "☁️";
    if (wx.includes("雲")) return "⛅";
    return "☀️";
  };

  function tempRange(w) {
    const lo = w.MinT, hi = w.MaxT;
    if (lo == null && hi == null) return NA;
    return `${lo ?? "--"}°C ~ ${hi ?? "--"}°C`;
  }

  function setText(id, text) {
    document.getElementById(id).textContent = text;
  }

  WV.showCard = function (name, weather) {
    const w = weather || {};
    document.getElementById("wv-card-placeholder").hidden = true;
    document.getElementById("wv-card-content").hidden = false;

    setText("wv-county", name);
    setText("wv-icon", WV.weatherIcon(w.Wx));
    setText("wv-wx", w.Wx || NA);
    setText("wv-pop", w.PoP || NA);
    setText("wv-temp", tempRange(w));
    setText("wv-ci", w.CI || NA);
  };

  WV.resetCard = function () {
    document.getElementById("wv-card-placeholder").hidden = false;
    document.getElementById("wv-card-content").hidden = true;
  };

  /** 標題下方顯示預報時段，頁尾顯示資料來源與更新時間。 */
  WV.renderMeta = function (meta) {
    const fmt = (s) => (s ? s.slice(5, 16).replace("-", "/") : ""); // "2026-12-05 12:00:00" → "12/05 12:00"
    const m = meta || {};

    setText(
      "wv-period",
      m.startTime ? `預報時段 ${fmt(m.startTime)} – ${fmt(m.endTime)}` : "台灣縣市天氣預報互動地圖"
    );

    setText(
      "wv-mode",
      m.mode === "live" ? "· 網頁即時取得" : m.mode === "file" ? "· 本機資料檔" : ""
    );

    let updated = "";
    if (m.generatedAt) {
      const d = new Date(m.generatedAt);
      updated = Number.isNaN(d.getTime())
        ? m.generatedAt
        : d.toLocaleString("zh-TW", { hour12: false, year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit" });
    }
    setText("wv-generated", updated ? `· 更新於 ${updated}` : "");
  };
})(window.WV);
