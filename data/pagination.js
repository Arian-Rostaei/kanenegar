/* نمایش اعداد: توکن‌های ترکیبی مثل 3Q26 لاتین می‌مانند؛ اعداد خالص فارسی می‌شوند. */
window.faNum = function (v) {
  var s = String(v), out = "";
  for (var i = 0; i < s.length; i++) {
    var ch = s[i];
    if (ch >= "0" && ch <= "9") {
      var a = i, b = i;
      while (a > 0 && /[A-Za-z0-9]/.test(s[a - 1])) a--;
      while (b < s.length - 1 && /[A-Za-z0-9]/.test(s[b + 1])) b++;
      out += /[A-Za-z]/.test(s.slice(a, b + 1)) ? ch : "۰۱۲۳۴۵۶۷۸۹"[+ch];
    } else out += ch;
  }
  return out;
};

/* صفحه‌بندی: ۱۵ خبر + دکمهٔ قدیمی‌تر | ۳ منبع + دکمهٔ بقیه. هیچ خبری حذف نمی‌شود. */
(function () {
  var STEP = 15, SRC = 3, limit = STEP, expanded = false;

  function btn(anchor, id) {
    var b = document.getElementById(id);
    if (!b) {
      b = document.createElement("button");
      b.id = id;
      b.className = "btn btn-ghost";
      b.style.cssText = "margin:18px auto;display:block;";
      anchor.parentNode.insertBefore(b, anchor.nextSibling);
    }
    return b;
  }

  function feed() {
    var g = document.getElementById("articleGrid");
    if (!g) return;
    var cards = [].slice.call(g.querySelectorAll(".card"));
    var b = btn(g, "feedMore");
    if (!cards.length) { b.style.display = "none"; return; }
    cards.forEach(function (c, i) { c.style.display = i < limit ? "" : "none"; });
    if (cards.length <= limit) { b.style.display = "none"; }
    else {
      b.style.display = "block";
      b.textContent = "دیدن اخبار قدیمی‌تر ↓ (" + (cards.length - limit) + " خبر مانده)";
      b.onclick = function () { limit += STEP; feed(); };
    }
  }

  function sources() {
    var l = document.getElementById("srcList");
    if (!l) return;
    var items = [].slice.call(l.children);
    var b = btn(l, "srcMore");
    items.forEach(function (el, i) { el.style.display = (expanded || i < SRC) ? "" : "none"; });
    if (items.length <= SRC) { b.style.display = "none"; return; }
    b.style.display = "block";
    b.textContent = expanded ? "نمایش کمتر ↑"
      : "دیدن بقیهٔ منابع ↓ (" + (items.length - SRC) + " منبع دیگر)";
    b.onclick = function () { expanded = !expanded; sources(); };
  }

  function hook() {
    var g = document.getElementById("articleGrid"), l = document.getElementById("srcList");
    if (g) new MutationObserver(function () { limit = STEP; feed(); }).observe(g, { childList: true });
    if (l) new MutationObserver(sources).observe(l, { childList: true });
    feed(); sources();
  }

  if (document.readyState === "loading")
    document.addEventListener("DOMContentLoaded", function () { setTimeout(hook, 0); });
  else setTimeout(hook, 0);
})();
