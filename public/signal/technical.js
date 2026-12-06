/* Technical documentation page: copy buttons and the print button. Static page: no network calls. */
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
})();
