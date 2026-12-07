/* Technical documentation page: copy buttons, the print button, and the live usage counters (one GET to the engine's
   /api/counters when the page opens, then every 60 seconds while the tab is visible; totals only, nothing is sent). */
(function () {
  "use strict";
  function status(btn, msg) {
    var s = btn.parentNode.querySelector(".copystatus"); if (s) s.textContent = msg;
  }
  function selectText(node) {
    var r = document.createRange(); r.selectNodeContents(node);
    var sel = window.getSelection(); sel.removeAllRanges(); sel.addRange(r);
  }
  document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll(".copybtn").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var code = document.getElementById(btn.getAttribute("data-target")); if (!code) return;
        var text = code.textContent;
        function fail() { selectText(code); status(btn, "Copy did not work. The text is selected: copy it with your keyboard."); }
        try {
          if (navigator.clipboard && navigator.clipboard.writeText) {
            navigator.clipboard.writeText(text).then(function () { status(btn, "Copied."); }, fail);
          } else fail();
        } catch (e) { fail(); }
      });
    });
    var pr = document.getElementById("print");
    if (pr) pr.addEventListener("click", function () { window.print(); });
  });
  /* live usage counters */
  function loadCounters() {
    var cfg = window.SIGNAL || {}, st = document.querySelector("[data-count-status]");
    if (!st) return;
    if (!cfg.live) { st.textContent = "Counters are not available in this copy: it is not connected to the SIGNAL engine."; return; }
    fetch((cfg.api || "") + "/api/counters", { cache: "no-store" }).then(function (r) {
      if (!r.ok) throw new Error(r.status); return r.json();
    }).then(function (d) {
      document.querySelectorAll("[data-count]").forEach(function (n) {
        var v = d[n.getAttribute("data-count")]; n.textContent = typeof v === "number" ? v.toLocaleString("en-US") : "\u2013";
      });
      var t = new Date(d.as_of), since = d.first_search_at ? new Date(d.first_search_at) : null;
      var opts = { day: "numeric", month: "short", year: "numeric", hour: "numeric", minute: "2-digit", timeZone: "America/Chicago" };
      st.textContent = "Totals since the run log began" + (since ? " (" + since.toLocaleDateString("en-US", { day: "numeric", month: "short", year: "numeric", timeZone: "America/Chicago" }) + ")" : "") +
        ", updated " + t.toLocaleString("en-US", opts) + " Central, every minute while this page is open. Live AI calls are the announcements the AI rated plus Ask SIGNAL answers (" +
        (d.assistant_answers || 0).toLocaleString("en-US") + "). Counted from the engine's run log; no inputs or visitors are shown.";
    }).catch(function () { st.textContent = "The counters could not be loaded right now; the engine may be waking up. They will retry in a minute."; });
  }
  document.addEventListener("DOMContentLoaded", function () {
    loadCounters();
    setInterval(function () { if (!document.hidden) loadCounters(); }, 60000);
    document.addEventListener("visibilitychange", function () { if (!document.hidden) loadCounters(); });
  });
})();
