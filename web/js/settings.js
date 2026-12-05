/**
 * API 授權碼設定對話框。
 * 儲存後呼叫 WV.app.reload() 重新載入資料並重繪地圖。
 */
window.WV = window.WV || {};

(function (WV) {
  "use strict";

  const $ = (id) => document.getElementById(id);

  function setStatus(text, kind = "") {
    const el = $("wv-settings-status");
    el.textContent = text;
    el.dataset.kind = kind;
  }

  function mask(key) {
    return key.length > 12 ? `${key.slice(0, 8)}…${key.slice(-4)}` : "已設定";
  }

  WV.settings = {
    open(message) {
      const saved = WV.apiKey.get();
      $("wv-key-input").value = saved;
      setStatus(
        message || (saved ? `目前使用的授權碼：${mask(saved)}` : "尚未設定授權碼"),
        message ? "error" : ""
      );
      $("wv-settings").showModal();
      $("wv-key-input").focus();
    },
    close() {
      $("wv-settings").close();
    },
  };

  function init() {
    const dialog = $("wv-settings");
    const input = $("wv-key-input");
    const saveBtn = $("wv-key-save");

    $("wv-settings-btn").addEventListener("click", () => WV.settings.open());
    $("wv-key-cancel").addEventListener("click", () => WV.settings.close());

    $("wv-key-toggle").addEventListener("click", (e) => {
      const show = input.type === "password";
      input.type = show ? "text" : "password";
      e.currentTarget.textContent = show ? "隱藏" : "顯示";
      e.currentTarget.setAttribute("aria-pressed", String(show));
    });

    $("wv-key-clear").addEventListener("click", async () => {
      WV.apiKey.clear();
      input.value = "";
      setStatus("已清除。地圖改用本機的 weather_data.json。", "ok");
      await WV.app.reload();
    });

    $("wv-settings-form").addEventListener("submit", async (event) => {
      event.preventDefault(); // 驗證成功才關閉
      const key = input.value.trim().replace(/^["']|["']$/g, "");

      if (!WV.apiKey.looksValid(key)) {
        setStatus("格式不對：授權碼應以 CWA- 開頭，例如 CWA-XXXXXXXX-XXXX-…", "error");
        return;
      }

      saveBtn.disabled = true;
      setStatus("正在向中央氣象署驗證並取得資料…", "busy");
      try {
        const weather = await WV.fetchLiveForecast(key); // 先確認能用才儲存
        if (!WV.apiKey.set(key)) {
          setStatus("這個瀏覽器不允許儲存設定（可能是隱私模式），本次仍會顯示最新資料。", "error");
        }
        const mapOk = await WV.app.reload(weather);
        if (mapOk) {
          WV.settings.close();
        } else {
          setStatus("✅ 授權碼正確，已取得天氣資料；但地圖檔載入失敗，請關閉視窗查看地圖區的說明。", "error");
        }
      } catch (err) {
        setStatus(`無法取得資料：${err.message}`, "error");
      } finally {
        saveBtn.disabled = false;
      }
    });

    // 點對話框外的背景也可以關閉
    dialog.addEventListener("click", (e) => {
      if (e.target === dialog) WV.settings.close();
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})(window.WV);
