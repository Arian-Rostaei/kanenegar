"use strict";
(function () {
  var DICT = {
    fa: {
      brand:"کانه‌نگار", brandSub:"رصدخانهٔ معدن و فلزات",
      navHome:"خانه", navFeed:"مقالات", navMarket:"نبض بازار", navStocks:"سهام معدنی", navAbout:"روش کار",
      langLabel:"زبان", breaking:"فوری",
      feedEyebrow:"◆ آرشیو ترجمه‌شده", feedTitle:"تازه‌ترین مقالات معدن و فلزات",
      feedSub:"گزیده‌ای از اخبار معتبر جهان و آسیا — ترجمهٔ فارسی، همراه با لینک مستقیم به منبع اصلی",
      exportBtn:"خروجی آرشیو (JSON)", searchPh:"جستجو در عنوان، متن، برچسب یا منبع…",
      sortNew:"جدیدترین ابتدا", sortOld:"قدیمی‌ترین ابتدا", sortLong:"طولانی‌ترین مطالعه",
      savedOnly:"فقط نشان‌شده‌ها",
      gwMarketBadge:"میز معاملات · به‌روزرسانی زنده", gwMarketTitle:"نبض بازار فلزات، در صفحه‌ای مستقل",
      gwMarketDesc:"قیمت طلا، نقره، پلاتین و پالادیم را لحظه‌ای ببین، روی هر فلز کلیک کن و نمودار روزانه، ماهانه و سالانه را با جدول قیمت‌های قبلی باز کن.",
      gwMarketF1:"نمودار زنده / ۱ هفته / ۱ ماه / ۶ ماه / ۱ سال", gwMarketF2:"تازه‌سازی خودکار از ۱۵ ثانیه تا ۱۵ دقیقه",
      gwMarketF3:"میز کنترل با بیش از ۱۵ ابزار زنده", gwMarketF4:"خروجی CSV و PNG، واحد اونس/گرم/کیلو/تن",
      gwMarketCta:"ورود به نبض بازار", gwMarketHint:"صفحهٔ مستقل market.html — بدون نیاز به ورود یا ثبت‌نام",
      gold:"طلا", silver:"نقره", platinum:"پلاتین", palladium:"پالادیم", ozUsd:"اونس تروا · دلار",
      gwMarketNote:"نمودارهای این کارت‌ها نمونهٔ نمایشی‌اند؛ قیمت و تاریخچهٔ واقعی و زنده داخل صفحهٔ نبض بازار بارگذاری می‌شود.",
      gwStocksBadge:"دادهٔ زندهٔ TradingView · ۳۰+ شرکت", gwStocksTitle:"سهام غول‌های معدنی و فلزی جهان",
      gwStocksDesc:"از بی‌اچ‌پی و ریو تینتو تا فری‌پورت، نیومانت، آلبمارل، کامکو و لیناس. قیمت لحظه‌ای، نمودار تعاملی پیشرفته و نمای کلی بازار به تفکیک صنعت.",
      gwStocksF1:"نمودار پیشرفتهٔ TradingView با ابزارهای تحلیل", gwStocksF2:"نمای کلی بازار در ۴ تب صنعتی",
      gwStocksF3:"مس، طلا، فولاد، لیتیوم، اورانیوم و کمیاب", gwStocksF4:"قیمت و نمودار واقعی و زندهٔ بازار",
      gwStocksCta:"ورود به سهام معدنی", gwStocksHint:"صفحهٔ مستقل stocks.html — NYSE · LSE · ASX · TSX · HKEX · NSE",
      fcx:"فری‌پورت", nem:"نیومانت", alb:"آلبمارل", ccj:"کامکو",
      fcxProd:"مس · طلا · مولیبدن", nemProd:"بزرگ‌ترین طلاکار جهان", albProd:"لیتیوم · برم", ccjProd:"اورانیوم · سوخت هسته‌ای",
      diversified:"چندفلزی", ironore:"سنگ‌آهن", trading:"تجارت کالا", steel:"فولاد",
      gwStocksNote:"این پیش‌نمایش نمایشی است. داخل صفحهٔ سهام، قیمت و نمودار واقعی و زنده از TradingView بارگذاری می‌شود.",
      aboutEyebrow:"◆ شفافیت کامل", aboutTitle:"ایجنت کانه‌نگار چگونه کار می‌کند؟",
      aboutSub:"هر روز به‌صورت خودکار از منابع جهانی و آسیایی رصد، گزینش و به فارسی ترجمه می‌شود.",
      step1T:"رصد منابع معتبر", step1D:"ایجنت رسانه‌های تخصصی معدن، خبرگزاری‌های مالی و منابع آسیایی/آسیای شرقی را برای اخبار زمین‌شناسی، معادن و فلزات جستجو می‌کند.",
      step2T:"خواندن متن کامل و گزینش", step2D:"متن کامل مقاله از خود منبع خوانده می‌شود؛ خبرهای کم‌اهمیت کنار گذاشته می‌شوند و حداکثر دو خبر از هر رسانه انتخاب می‌شود تا تنوع حفظ شود.",
      step3T:"ترجمهٔ وفادارانه و تحلیل چندوجهی", step3D:"هر خبر بند‌به‌بند به فارسی ترجمه و از لنزهای صنعت، سیاست/ژئوپلیتیک، کاربردهای نظامی و تحلیل قیمت بررسی می‌شود.",
      step4T:"انتشار با ذکر منبع", step4D:"هر مقاله با نام رسانه، عنوان اصلی و لینک مستقیم منتشر می‌شود. آرشیو فقط افزوده می‌شود؛ خبر منتشرشده بازنویسی یا حذف نمی‌گردد.",
      sourcesEyebrow:"◆ منابع این نسخه", sourcesTitle:"رسانه‌ها و نهادهای رصدشده",
      honesty:"⚠️ ترجمه‌ها توسط ایجنت هوش مصنوعی تهیه شده‌اند و ممکن است خطای جزئی داشته باشند. برای استناد رسمی همواره به منبع اصلی لینک‌شده مراجعه کنید. دادهٔ قیمت و سهام صرفاً اطلاع‌رسانی است و توصیهٔ سرمایه‌گذاری نیست.",
      footDesc:"رصدخانهٔ مستقل اخبار زمین‌شناسی، معادن و فلزات — ترجمهٔ فارسی اخبار معتبر جهان و آسیا با ذکر منبع، به‌همراه نبض بازار و سهام معدنی.",
      footSections:"بخش‌ها", footTools:"ابزارها", footSaved:"مقالات نشان‌شده من", footSources:"فهرست منابع",
      backTop:"بازگشت به بالا ↑", copyright:"© کانه‌نگار — محتوا با ذکر منبع منتشر می‌شود.", lastScan:"آخرین رصد ایجنت:",
      closeArticle:"بستن مقاله", readerMarketT:"قیمت زندهٔ فلز این خبر", readerMarketD:"نمودار روزانه، ماهانه و سالانه",
      readerStocksT:"سهام شرکت‌های این صنعت", readerStocksD:"۳۰+ شرکت در بورس‌های جهان",
      agentNote:"این مقاله توسط ایجنت کانه‌نگار از منبع زیر رصد و به فارسی ترجمه شده است. برای مطالعهٔ کامل و استناد رسمی، منبع اصلی را باز کنید.",
      priceChart:"نمودار قیمت", range1m:"روزانه (۱ ماه)", range6m:"ماهانه (۶ ماه)", range1y:"سالانه (۱ سال)",
      share:"هم‌رسانی", readMore:"مطالعهٔ کامل", source:"منبع", minRead:"دقیقه مطالعه",
      allCats:"همه", noResults:"نتیجه‌ای یافت نشد", noResultsD:"فیلترها را تغییر دهید یا عبارت دیگری جستجو کنید.",
      copied:"کپی شد", linkCopied:"پیوند کپی شد", saved:"نشان شد", unsaved:"نشان برداشته شد",
      prev:"قبلی", next:"بعدی", related:"مطالب مرتبط",
      enFallback:"نسخهٔ انگلیسی این مقاله هنوز تولید نشده است. متن فارسی نمایش داده می‌شود.",
      openOriginal:"باز کردن منبع اصلی", shareArticle:"هم‌رسانی این مقاله", copyLink:"کپی پیوند",
      backHome:"بازگشت به خانه", showing:"نمایش", of:"از", article:"مقاله"
    },
    en: {
      brand:"Kanenegar", brandSub:"Mining & Metals Observatory",
      navHome:"Home", navFeed:"Articles", navMarket:"Market Pulse", navStocks:"Mining Stocks", navAbout:"How it works",
      langLabel:"Language", breaking:"Breaking",
      feedEyebrow:"◆ Translated Archive", feedTitle:"Latest Mining & Metals Articles",
      feedSub:"Curated news from trusted global and Asian sources — translated with direct links to the original.",
      exportBtn:"Export Archive (JSON)", searchPh:"Search title, body, tags or source…",
      sortNew:"Newest first", sortOld:"Oldest first", sortLong:"Longest read",
      savedOnly:"Saved only",
      gwMarketBadge:"Trading Desk · Live Updates", gwMarketTitle:"Metals Market Pulse, on its own page",
      gwMarketDesc:"Watch gold, silver, platinum and palladium live. Click any metal to open daily, monthly and yearly charts with a table of previous prices.",
      gwMarketF1:"Live / 1W / 1M / 6M / 1Y charts", gwMarketF2:"Auto-refresh from 15s to 15min",
      gwMarketF3:"Control desk with 15+ live tools", gwMarketF4:"CSV & PNG export, oz/g/kg/t units",
      gwMarketCta:"Enter Market Pulse", gwMarketHint:"Standalone market.html — no login required",
      gold:"Gold", silver:"Silver", platinum:"Platinum", palladium:"Palladium", ozUsd:"Troy ounce · USD",
      gwMarketNote:"These cards show sample charts; real live prices and history load inside the Market Pulse page.",
      gwStocksBadge:"Live TradingView data · 30+ companies", gwStocksTitle:"Stocks of the world's mining & metals giants",
      gwStocksDesc:"From BHP and Rio Tinto to Freeport, Newmont, Albemarle, Cameco and Lynas. Live prices, advanced interactive charts and a sector-by-sector market overview.",
      gwStocksF1:"Advanced TradingView chart with analysis tools", gwStocksF2:"Market overview in 4 sector tabs",
      gwStocksF3:"Copper, gold, steel, lithium, uranium & rare earths", gwStocksF4:"Real live market prices and charts",
      gwStocksCta:"Enter Mining Stocks", gwStocksHint:"Standalone stocks.html — NYSE · LSE · ASX · TSX · HKEX · NSE",
      fcx:"Freeport", nem:"Newmont", alb:"Albemarle", ccj:"Cameco",
      fcxProd:"Copper · Gold · Molybdenum", nemProd:"World's largest gold miner", albProd:"Lithium · Bromine", ccjProd:"Uranium · Nuclear fuel",
      diversified:"Diversified", ironore:"Iron ore", trading:"Commodity trading", steel:"Steel",
      gwStocksNote:"This is a sample preview. Inside the stocks page, real live prices and charts load from TradingView.",
      aboutEyebrow:"◆ Full Transparency", aboutTitle:"How does the Kanenegar agent work?",
      aboutSub:"Every day it automatically monitors, selects and translates from global and Asian sources.",
      step1T:"Monitor trusted sources", step1D:"The agent searches specialist mining media, financial wires and Asian/East-Asian sources for geology, mining and metals news.",
      step2T:"Read full text & select", step2D:"The full article is read from the source itself; low-value items are dropped and at most two per outlet are kept to preserve diversity.",
      step3T:"Faithful translation & multi-angle analysis", step3D:"Each story is translated paragraph by paragraph and examined through industry, politics/geopolitics, defense and price-analysis lenses.",
      step4T:"Publish with attribution", step4D:"Each article is published with the outlet name, original title and a direct link. The archive is append-only; published stories are never rewritten or deleted.",
      sourcesEyebrow:"◆ Sources in this build", sourcesTitle:"Monitored outlets and institutions",
      honesty:"⚠️ Translations are produced by an AI agent and may contain minor errors. For formal citation always refer to the linked original source. Price and stock data is informational only and not investment advice.",
      footDesc:"An independent observatory of geology, mining and metals news — faithful translations of trusted global and Asian sources with attribution, plus market pulse and mining stocks.",
      footSections:"Sections", footTools:"Tools", footSaved:"My saved articles", footSources:"Source list",
      backTop:"Back to top ↑", copyright:"© Kanenegar — content published with attribution.", lastScan:"Last agent scan:",
      closeArticle:"Close article", readerMarketT:"Live price of this metal", readerMarketD:"Daily, monthly and yearly charts",
      readerStocksT:"Stocks in this sector", readerStocksD:"30+ companies on world exchanges",
      agentNote:"This article was monitored and translated by the Kanenegar agent from the source below. For the full text and formal citation, open the original source.",
      priceChart:"Price chart", range1m:"Daily (1M)", range6m:"Monthly (6M)", range1y:"Yearly (1Y)",
      share:"Share", readMore:"Read full", source:"Source", minRead:"min read",
      allCats:"All", noResults:"No results found", noResultsD:"Change the filters or try a different search.",
      copied:"Copied", linkCopied:"Link copied", saved:"Saved", unsaved:"Removed from saved",
      prev:"Previous", next:"Next", related:"Related",
      enFallback:"The English version of this article has not been generated yet. Showing the Persian text.",
      openOriginal:"Open original source", shareArticle:"Share this article", copyLink:"Copy link",
      backHome:"Back to home", showing:"Showing", of:"of", article:"article"
    }
  };

  var lang = "fa";
  try { lang = localStorage.getItem("kanenegar-lang") || "fa"; } catch (e) {}
  if (lang !== "fa" && lang !== "en") lang = "fa";

  function t(key) {
    return (DICT[lang] && DICT[lang][key] != null) ? DICT[lang][key] : (DICT.fa[key] != null ? DICT.fa[key] : key);
  }
  function getLang() { return lang; }

  function applyDir() {
    document.documentElement.lang = lang;
    document.documentElement.dir = lang === "fa" ? "rtl" : "ltr";
    document.body.classList.toggle("lang-en", lang === "en");
  }

  function translateDOM() {
    document.querySelectorAll("[data-i18n]").forEach(function (el) {
      var v = t(el.getAttribute("data-i18n"));
      if (v != null) el.textContent = v;
    });
    document.querySelectorAll("[data-i18n-ph]").forEach(function (el) {
      el.placeholder = t(el.getAttribute("data-i18n-ph"));
    });
    document.querySelectorAll("[data-i18n-title]").forEach(function (el) {
      el.title = t(el.getAttribute("data-i18n-title"));
    });
    var code = document.getElementById("langCode");
    if (code) code.textContent = lang === "fa" ? "EN" : "فا";
    if (document.getElementById("articleGrid") || document.querySelector(".feed")) {
      document.title = lang === "fa"
        ? "کانه‌نگار | رصدخانهٔ اخبار زمین‌شناسی، معدن و فلزات"
        : "Kanenegar | Geology, Mining & Metals News Observatory";
    }
  }

  function articleUrl(a) {
    return "article.html?id=" + encodeURIComponent(a.id || a.slug || "");
  }

  function toast(msg) {
    var box = document.getElementById("toasts");
    if (!box) return;
    var el = document.createElement("div");
    el.className = "toast";
    el.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 3l7 4v5c0 4.5-3 7.5-7 9-4-1.5-7-4.5-7-9V7Z"/><path d="m9 12 2 2 4-4"/></svg><span></span>';
    el.querySelector("span").textContent = msg;
    box.appendChild(el);
    setTimeout(function () { el.classList.add("out"); setTimeout(function () { el.remove(); }, 300); }, 2600);
  }

  function findArticleByTitle(title) {
    var list = window.ARTICLES_DATA || [];
    var norm = String(title || "").trim();
    for (var i = 0; i < list.length; i++) {
      var a = list[i];
      if (String(a.title || "").trim() === norm) return a;
      if (a.en && String(a.en.title || "").trim() === norm) return a;
    }
    return null;
  }

  function enhanceCards() {
    var grid = document.getElementById("articleGrid");
    if (!grid) return;
    grid.querySelectorAll(".card").forEach(function (card) {
      var titleEl = card.querySelector(".card-title");
      if (!titleEl) return;
      var art = findArticleByTitle(titleEl.textContent);
      if (!art) return;
      card.dataset.articleId = art.id || "";

      if (!card.dataset.shareWired) {
        card.dataset.shareWired = "1";
        var share = document.createElement("button");
        share.className = "card-share";
        share.type = "button";
        share.setAttribute("aria-label", t("share"));
        share.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><path d="m8.6 10.5 6.8-4M8.6 13.5l6.8 4"/></svg>';
        share.addEventListener("click", function (ev) {
          ev.stopPropagation(); ev.preventDefault();
          var url = new URL(articleUrl(art), location.href).href;
          if (navigator.share) { navigator.share({ title: art.title, url: url }).catch(function () {}); }
          else { navigator.clipboard.writeText(url).then(function () { toast(t("linkCopied")); }).catch(function () {}); }
        });
        card.appendChild(share);

        card.addEventListener("click", function (ev) {
          if (ev.target.closest(".save-btn") || ev.target.closest(".card-share") || ev.target.closest("a")) return;
          ev.stopPropagation();
          window.location.href = articleUrl(art);
        }, true);
      }

      if (lang === "en" && art.en && art.en.title) {
        titleEl.textContent = art.en.title;
        var ledeEl = card.querySelector(".card-lede");
        if (ledeEl && art.en.lede) ledeEl.textContent = art.en.lede;
      } else if (lang === "fa") {
        titleEl.textContent = art.title;
        var ledeFa = card.querySelector(".card-lede");
        if (ledeFa && art.lede) ledeFa.textContent = art.lede;
      }
      var shareBtn = card.querySelector(".card-share");
      if (shareBtn) shareBtn.setAttribute("aria-label", t("share"));
    });
  }

  function setLang(l) {
    lang = (l === "en") ? "en" : "fa";
    try { localStorage.setItem("kanenegar-lang", lang); } catch (e) {}
    applyDir();
    translateDOM();
    enhanceCards();
    document.dispatchEvent(new CustomEvent("langchange", { detail: { lang: lang } }));
    ["renderAll", "renderFeed", "renderTicker", "renderArticles", "applyFilters"].forEach(function (fn) {
      if (typeof window[fn] === "function") { try { window[fn](); } catch (e) {} }
    });
    setTimeout(enhanceCards, 60);
  }

  function init() {
    applyDir();
    translateDOM();
    var btn = document.getElementById("langToggle");
    if (btn) btn.addEventListener("click", function () { setLang(lang === "fa" ? "en" : "fa"); });
    var grid = document.getElementById("articleGrid");
    if (grid) {
      new MutationObserver(function () { enhanceCards(); }).observe(grid, { childList: true, subtree: true });
    }
    enhanceCards();
    document.addEventListener("langchange", function () { setTimeout(enhanceCards, 40); });
  }

  window.KANENEGAR_I18N = { t: t, lang: getLang, setLang: setLang, articleUrl: articleUrl, toast: toast };

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
