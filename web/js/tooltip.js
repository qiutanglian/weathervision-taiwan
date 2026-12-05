/**
 * 跟隨游標的 Tooltip，以 #wv-app 為定位基準。
 */
window.WV = window.WV || {};

(function (WV) {
  "use strict";

  const OFFSET = 15;
  let tipEl = null;
  let containerEl = null;

  function ensure() {
    if (!tipEl) {
      tipEl = document.getElementById("wv-tooltip");
      containerEl = document.getElementById("wv-app");
    }
  }

  WV.tooltip = {
    show(name, weather) {
      ensure();
      const pop = weather && weather.PoP ? weather.PoP : "無資料";
      const wx = weather && weather.Wx ? weather.Wx : "";
      tipEl.replaceChildren();
      const title = document.createElement("strong");
      title.textContent = name;
      tipEl.append(title, document.createElement("br"), `降雨機率 ${pop}`);
      if (wx) tipEl.append(document.createElement("br"), wx);
      tipEl.hidden = false;
    },

    move(event) {
      ensure();
      const box = containerEl.getBoundingClientRect();
      let x = event.clientX - box.left + OFFSET;
      const y = event.clientY - box.top + OFFSET;
      // 靠近右邊緣時改放在游標左側，避免被裁切
      if (x + tipEl.offsetWidth > box.width - 8) {
        x = event.clientX - box.left - tipEl.offsetWidth - OFFSET;
      }
      tipEl.style.left = `${x}px`;
      tipEl.style.top = `${y}px`;
    },

    hide() {
      ensure();
      tipEl.hidden = true;
    },
  };
})(window.WV);
