/**
 * D3 地圖：投影、繪製本島與離島插圖、資料繫結、互動事件。
 */
window.WV = window.WV || {};

(function (WV) {
  "use strict";

  const WIDTH = 550;
  const HEIGHT = 680;
  const OUTLYING = ["澎湖縣", "金門縣", "連江縣"];

  // 本島與離島使用手動校正的投影參數，而不是 fitExtent：
  // 部分縣市界資料的高雄市含東沙、南沙，自動縮放會把本島縮得很小。
  const MAIN_PROJECTION = { center: [121.15, 23.95], scale: 8500, offsetX: 50 };

  // 離島插圖：只框住主要島群，較遠的離島（東引、烏坵）由 clipPath 裁掉，
  // 否則它們會以插圖的大比例尺畫到框外、散落在本島地圖上。
  const INSETS = [
    { name: "連江縣", box: [15, 140, 110, 110], center: [119.97, 26.11], scale: 15500 },
    { name: "金門縣", box: [15, 265, 110, 110], center: [118.34, 24.45], scale: 16000 },
    { name: "澎湖縣", box: [15, 390, 110, 110], center: [119.55, 23.47], scale: 8800 },
  ];

  /** 地圖檔的縣市名稱欄位可能是 COUNTYNAME 或 name；一律把「臺」換成「台」。 */
  WV.countyName = function (feature) {
    const p = feature.properties || {};
    return String(p.COUNTYNAME || p.name || "").replace(/臺/g, "台").trim();
  };

  WV.drawMap = function (container, topo, weatherData) {
    const objectKey = topo.objects.counties ? "counties" : Object.keys(topo.objects)[0];
    const features = topojson.feature(topo, topo.objects[objectKey]).features;

    reportUnmatched(features, weatherData);

    d3.select(container).selectAll("*").remove();
    const svg = d3.select(container)
      .append("svg")
      .attr("viewBox", `0 0 ${WIDTH} ${HEIGHT}`)
      .attr("preserveAspectRatio", "xMidYMid meet");

    // ---------- A. 台灣本島 ----------
    const mainFeatures = features.filter((f) => !OUTLYING.includes(WV.countyName(f)));
    const mainPath = d3.geoPath(
      d3.geoMercator()
        .center(MAIN_PROJECTION.center)
        .scale(MAIN_PROJECTION.scale)
        .translate([WIDTH / 2 + MAIN_PROJECTION.offsetX, HEIGHT / 2])
    );

    svg.append("g")
      .attr("class", "main-island")
      .selectAll("path")
      .data(mainFeatures)
      .join("path")
      .attr("d", mainPath)
      .call(bindCounty, weatherData);

    // ---------- B. 離島插圖 ----------
    const defs = svg.append("defs");

    INSETS.forEach((inset, i) => {
      const feature = features.find((f) => WV.countyName(f) === inset.name);
      if (!feature) return;

      const [x, y, w, h] = inset.box;
      const clipId = `wv-inset-clip-${i}`;
      defs.append("clipPath")
        .attr("id", clipId)
        .append("rect")
        .attr("x", x).attr("y", y)
        .attr("width", w).attr("height", h)
        .attr("rx", 10);

      const g = svg.append("g").attr("class", "inset");

      g.append("rect")
        .attr("class", "inset-frame")
        .attr("x", x).attr("y", y)
        .attr("width", w).attr("height", h)
        .attr("rx", 10);

      const insetPath = d3.geoPath(
        d3.geoMercator()
          .center(inset.center)
          .scale(inset.scale)
          .translate([x + w / 2, y + h / 2 + 6])
      );

      g.append("g")
        .attr("clip-path", `url(#${clipId})`)
        .append("path")
        .datum(feature)
        .attr("d", insetPath)
        .call(bindCounty, weatherData);

      // 標籤畫在島嶼之後，才不會被島嶼蓋住；pointer-events 關閉以免擋住點擊
      g.append("text")
        .attr("class", "inset-label")
        .attr("x", x + 10).attr("y", y + 20)
        .text(inset.name);
    });

    return svg;
  };

  /** 本島與離島共用：上色、無障礙屬性、滑鼠與鍵盤事件。 */
  function bindCounty(selection, weatherData) {
    selection
      .attr("class", "county")
      .attr("fill", (d) => WV.popColor((weatherData[WV.countyName(d)] || {}).PoP))
      .attr("tabindex", 0)
      .attr("role", "button")
      .attr("aria-label", (d) => {
        const name = WV.countyName(d);
        const w = weatherData[name];
        return w && w.PoP ? `${name}，降雨機率 ${w.PoP}` : `${name}，無資料`;
      })
      .on("mouseenter", function (event, d) {
        d3.select(this).raise(); // 移到最上層，避免高亮邊框被相鄰縣市蓋住
        WV.tooltip.show(WV.countyName(d), weatherData[WV.countyName(d)]);
      })
      .on("mousemove", (event) => WV.tooltip.move(event))
      .on("mouseleave", () => WV.tooltip.hide())
      .on("click", function (event, d) {
        select(this, d, weatherData);
      })
      .on("keydown", function (event, d) {
        if (event.key === "Enter" || event.key === " ") {
          event.preventDefault();
          select(this, d, weatherData);
        }
      });
  }

  function select(node, d, weatherData) {
    d3.selectAll(".county.is-selected").classed("is-selected", false);
    d3.select(node).classed("is-selected", true).raise();
    const name = WV.countyName(d);
    WV.showCard(name, weatherData[name]);
  }

  /** 名稱對不上時在 console 提示，方便除錯資料對齊問題。 */
  function reportUnmatched(features, weatherData) {
    if (!Object.keys(weatherData).length) return; // 尚未載入資料時不提示
    const mapNames = new Set(features.map(WV.countyName));
    const noWeather = [...mapNames].filter((n) => !(n in weatherData));
    const noShape = Object.keys(weatherData).filter((n) => !mapNames.has(n));
    if (noWeather.length) console.warn("[WeatherVision] 地圖有、天氣資料沒有：", noWeather);
    if (noShape.length) console.warn("[WeatherVision] 天氣資料有、地圖沒有：", noShape);
  }
})(window.WV);
