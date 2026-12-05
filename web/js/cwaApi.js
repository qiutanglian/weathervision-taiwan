/**
 * 網頁直連模式：在瀏覽器中呼叫 CWA API，並做與 Python 管線相同的解析與清洗。
 *
 * 授權碼只存在這台電腦的瀏覽器（localStorage），不會寫進任何檔案，也不會進入 Git。
 */
window.WV = window.WV || {};

(function (WV) {
  "use strict";

  const STORAGE_KEY = "weathervision.cwaApiKey";
  const ENDPOINT = "https://opendata.cwa.gov.tw/api/v1/rest/datastore/F-C0032-001";
  const TARGETS = ["Wx", "PoP", "MinT", "MaxT", "CI"];

  // ---------- 授權碼儲存 ----------
  // localStorage 在部分環境（隱私模式、某些 file:// 情境）會丟錯，一律包 try/catch
  WV.apiKey = {
    get() {
      try { return localStorage.getItem(STORAGE_KEY) || ""; } catch { return ""; }
    },
    set(key) {
      try { localStorage.setItem(STORAGE_KEY, key); return true; } catch { return false; }
    },
    clear() {
      try { localStorage.removeItem(STORAGE_KEY); } catch { /* 忽略 */ }
    },
    looksValid(key) {
      return /^CWA-[A-Za-z0-9-]{16,}$/i.test(key.trim());
    },
  };

  // ---------- 清洗（規則與 weathervision/cleaner.py 相同） ----------
  const normalizeCounty = (name) => String(name).replace(/臺/g, "台").trim();

  function toInt(v) {
    const s = String(v ?? "").trim();
    return /^[+-]?\d+$/.test(s) ? parseInt(s, 10) : null;
  }

  function cleanRecord(raw) {
    const pop = toInt(raw.PoP);
    const minT = toInt(raw.MinT);
    const maxT = toInt(raw.MaxT);
    return {
      Wx: (raw.Wx || "").trim() || null,
      PoP: pop !== null && pop >= 0 && pop <= 100 ? `${pop}%` : null,
      MinT: minT !== null ? String(minT) : null,
      MaxT: maxT !== null ? String(maxT) : null,
      CI: (raw.CI || "").trim() || null,
    };
  }

  // ---------- 解析（規則與 weathervision/parser.py 相同） ----------
  WV.parseForecast = function (payload, timeIndex = 0) {
    if (String(payload && payload.success).toLowerCase() !== "true") {
      throw new Error("API 回傳失敗（success 不為 true），請確認授權碼是否正確");
    }
    const locations = payload.records && payload.records.location;
    if (!Array.isArray(locations) || !locations.length) {
      throw new Error("API 回應中沒有縣市資料");
    }

    const data = {};
    let period = null;
    for (const loc of locations) {
      const raw = {};
      for (const el of loc.weatherElement || []) {
        if (!TARGETS.includes(el.elementName)) continue;
        const slot = (el.time || [])[timeIndex];
        if (!slot) continue;
        raw[el.elementName] = (slot.parameter || {}).parameterName;
        if (!period && slot.startTime) period = { startTime: slot.startTime, endTime: slot.endTime };
      }
      data[normalizeCounty(loc.locationName)] = cleanRecord(raw);
    }

    return {
      meta: {
        source: "中央氣象署 Open Data（網頁直連）",
        dataset: "F-C0032-001",
        startTime: period ? period.startTime : "",
        endTime: period ? period.endTime : "",
        generatedAt: new Date().toISOString(),
        mode: "live",
      },
      data,
    };
  };

  // ---------- 呼叫 API ----------
  WV.fetchLiveForecast = async function (key, { timeoutMs = 10000 } = {}) {
    const url = `${ENDPOINT}?Authorization=${encodeURIComponent(key)}&format=JSON`;
    const ctrl = new AbortController();
    const timer = setTimeout(() => ctrl.abort(), timeoutMs);
    let resp;
    try {
      resp = await fetch(url, { signal: ctrl.signal });
    } catch (err) {
      throw new Error(
        err.name === "AbortError" ? "連線逾時，請稍後再試" : "無法連線到中央氣象署 API（可能是網路中斷，或瀏覽器擋下了跨網域請求）。可改用 python -m weathervision 產生資料檔"
      );
    } finally {
      clearTimeout(timer);
    }
    if (resp.status === 401 || resp.status === 403) throw new Error("授權碼無效或已失效");
    if (!resp.ok) throw new Error(`API 錯誤 HTTP ${resp.status}`);
    return WV.parseForecast(await resp.json());
  };
})(window.WV);
