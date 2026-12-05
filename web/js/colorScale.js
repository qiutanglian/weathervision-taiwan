/**
 * 降雨機率（PoP）色階與圖例。
 * 色階和圖例共用同一組設定，修改分級時只需要改這裡。
 */
window.WV = window.WV || {};

(function (WV) {
  "use strict";

  // 分界點：[0,20) [20,50) [50,80) [80,100]
  const BREAKS = [20, 50, 80];
  const COLORS = ["#e0f2fe", "#80b1d3", "#2171b5", "#084594"];
  const LABELS = [
    "0 – 19%　降雨機會低",
    "20 – 49%　可能短暫降雨",
    "50 – 79%　降雨機會高",
    "80 – 100%　幾乎確定降雨",
  ];

  WV.NO_DATA_COLOR = "#e2e8f0";

  WV.popScale = d3.scaleThreshold().domain(BREAKS).range(COLORS);

  /** "20%" → 20；null、空字串或非數字 → null（不能把缺值當成 0%） */
  WV.parsePop = function (value) {
    if (value === null || value === undefined) return null;
    const n = parseInt(String(value), 10);
    return Number.isFinite(n) ? n : null;
  };

  WV.popColor = function (value) {
    const n = WV.parsePop(value);
    return n === null ? WV.NO_DATA_COLOR : WV.popScale(n);
  };

  WV.renderLegend = function (listEl) {
    const items = COLORS.map((color, i) => ({ color, label: LABELS[i] })).reverse();
    items.push({ color: WV.NO_DATA_COLOR, label: "無資料" });

    d3.select(listEl)
      .selectAll("li")
      .data(items)
      .join("li")
      .html("")
      .call((li) => {
        li.append("span").attr("class", "wv-legend__swatch").style("background", (d) => d.color);
        li.append("span").text((d) => d.label);
      });
  };
})(window.WV);
