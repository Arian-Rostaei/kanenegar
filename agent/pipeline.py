#!/usr/bin/env python3
"""ایجنت خبری: آرشیو فقط-افزودنی. خبر منتشرشده هرگز بازنویسی یا حذف نمی‌شود."""
import datetime as dt
import hashlib
import html
import json
import os
import re
import time
import sys
import urllib.request
import urllib.error
import xml.etree.ElementTree as ET
from urllib.parse import urlparse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import feeds
import llm
import extract
import desks
import textclean

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
ART_JSON = DATA / "articles.json"
ART_JS = DATA / "articles.js"

MAX_NEW = int(os.environ.get("AGENT_MAX_NEW", "12"))
MAX_PER_SOURCE = int(os.environ.get("AGENT_MAX_PER_SOURCE", "2"))
MAX_PER_SOURCE_DAY = int(os.environ.get("AGENT_MAX_PER_SOURCE_DAY", "4"))
MAX_ANALYSIS = int(os.environ.get("AGENT_MAX_ANALYSIS", "3"))
MAX_GEO = int(os.environ.get("AGENT_MAX_GEO", "3"))
RECENT_DAYS = int(os.environ.get("AGENT_RECENT_DAYS", "4"))
# پیش‌فرض: خلاصهٔ بازنویسی‌شده (کپی‌رایت). فقط با AGENT_FULL_TRANSLATION=1 ترجمهٔ کامل.
FULL = os.environ.get("AGENT_FULL_TRANSLATION", "0") == "1"
MAX_TOTAL = int(os.environ.get("AGENT_MAX_TOTAL", "0"))  # 0 = بدون سقف؛ آرشیو هیچ‌وقت خبری را خودکار حذف نمی‌کند
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")


def log(*a):
    print("[agent]", *a)


def load_archive():
    if ART_JSON.exists():
        try:
            return json.loads(ART_JSON.read_text(encoding="utf-8"))
        except Exception as e:
            log("هشدار: آرشیو خوانده نشد:", e)
    return []


def fetch_feed(feed):
    items = []
    try:
        req = urllib.request.Request(feed["url"], headers={"User-Agent": UA})
        for attempt in range(3):
            try:
                with urllib.request.urlopen(req, timeout=30) as r:
                    root = ET.fromstring(r.read())
                break
            except urllib.error.HTTPError as he:
                if he.code == 429 and attempt < 2:
                    time.sleep(8 * (attempt + 1))
                    continue
                raise
    except Exception as e:
        log(f"فید {feed['name']}:", str(e)[:90])
        return items
    ns = {"atom": "http://www.w3.org/2005/Atom"}
    entries = root.findall(".//item") or root.findall(".//atom:entry", ns)
    for it in entries[:30]:
        def txt(tags):
            for t in tags:
                n = it.find(t)
                if n is None and ":" not in t:
                    n = it.find("atom:" + t, ns)
                if n is not None and (n.text or "").strip():
                    return n.text.strip()
            return ""
        title = html.unescape(txt(["title"]))
        link = txt(["link"])
        if not link:
            n = it.find("atom:link", ns)
            link = n.get("href", "") if n is not None else ""
        desc = html.unescape(re.sub(r"<[^>]+>", " ", txt(["description", "summary", "content"]) or ""))
        if not (title and link):
            continue
        source = feed["name"]
        if feed.get("type") == "gnews" and " - " in title:
            head, _, tail = title.rpartition(" - ")
            if 2 <= len(tail) <= 40:
                source, title = tail.strip(), head.strip()
        items.append({"title": title, "link": link.strip(),
                      "summary": desc.strip()[:900], "source": source,
                      "kind": feed.get("kind", "news"), "cap": feed.get("cap", MAX_PER_SOURCE),
                      "general": feed.get("name") in GENERAL_FEEDS or bool(feed.get("region")),
                      "region": bool(feed.get("region")), "feed": feed["url"],
                      "desk_hint": feed.get("desk"), "fa": bool(feed.get("fa")),
                      "feed_cap": feed.get("feed_cap", 1), "prio": feed.get("prio", 2)})
    return items


# فیدهای خبری عمومی (نه تخصصی معدن): فیلتر سخت‌گیرانه‌تر
GENERAL_FEEDS = {"Nikkei Asia", "SCMP", "Yonhap", "China Daily", "Asia Times", "BBC Business",
                 "The Guardian", "Al Jazeera", "CNBC"}


def _hit(blob, k):
    k = k.lower()
    tail = r"[a-z]*" if k.endswith(("geolog", "metallurg", "mineralog")) else r"(?:s|es)?(?![a-z])"
    return re.search(r"(?<![a-z])" + re.escape(k) + tail, blob) is not None


def _has(blob, words):
    return any(_hit(blob, k) for k in words)


# کلمه‌های چندمعنا (سپردهٔ بانکی، رزمایش، مترو، مین زمینی، ...) به‌تنهایی کافی نیستند
WEAK = {"gold", "золот", "deposit", "drill", "underground", "mine", "miner", "concentrate", "refinery",
        "steel", "metals", "vale", "exploration", "teck", "lme"}


def _mining_hit(blob):
    strong = [k for k in feeds.KEYWORDS if k.lower() not in WEAK]
    if _has(blob, strong):
        return True
    hits = {k for k in WEAK if _hit(blob, k)}
    return len(hits) >= 2 and bool(hits - {"deposit", "drill", "underground", "vale"})


FA_STOCK = re.compile(r"(?<![\u0600-\u06FF])(?:فملی|فولاد|کچاد|کگل|کگهر|فخوز|ومعادن|فزر|فسرب|فباهنر|کروی|تکنار|کاما|کنور|کبافق|کدما|فارس|سهام معدنی|معدنی‌ها|کانه|فلزات اساسی|فلزات گرانبها|سنگ‌آهن|سنگ آهن|مس سرچشمه)(?![\u0600-\u06FF])")


def relevant(it):
    if it.get("fa"):
        return bool(FA_STOCK.search(it["title"]))
    blob = (it["title"] + " " + it["summary"]).lower()
    blob = POSSESSIVE_MINE.sub(" ", blob)  # «mine» در معنای «مال من» (mine were bad) معدن نیست
    if _has(it["title"].lower(), feeds.NEG_WORDS):
        return False
    if QUAKE_SMALL.search(it["title"]) or JUNK_TITLE.search(it["title"]):
        return False  # زلزله‌های کوچک محلی و صفحه‌های قیمت/ترکیب صندوق ارزش خبری ندارند
    if it.get("kind") == "geo":
        return _has(blob, feeds.GEO_WORDS)
    if not (_mining_hit(blob) if it.get("general") else _has(blob, feeds.KEYWORDS)):
        return False
    if it.get("kind") == "analysis":
        return _has(blob, feeds.ANALYSIS_WORDS)
    if it.get("kind") == "geo":
        return _has(blob, feeds.GEO_WORDS)
    return True


STOP = {"the", "a", "an", "of", "in", "to", "for", "and", "on", "at", "as", "by", "with", "is", "after", "from"}


def words(t):
    return {w for w in norm(t).split() if len(w) > 2 and w not in STOP}


def same_story(title, others):
    """اگر تیتر با تیتر خبری که همین اجرا اضافه شده بیش از نیمه هم‌پوشانی داشت، تکراری است."""
    w = words(title)
    for o in others:
        ow = words(o)
        if w and ow and len(w & ow) / min(len(w), len(ow)) >= 0.5:
            return True
    return False


# نام‌های پرتکرار که به‌تنهایی نشانهٔ «همان ماجرا» نیستند
COMMON_NAMES = {"gold", "silver", "copper", "china", "chinese", "us", "u.s.", "usa", "canada", "canadian", "mining",
                "mine", "metals", "metal", "iron", "ore", "lithium", "nickel", "the", "new", "world", "global",
                "price", "prices", "rare", "earth", "earths", "bank", "group", "resources", "minerals", "corp",
                "inc", "ltd", "says", "first", "north", "south", "west", "east", "american", "australia",
                "australian", "africa", "african", "india", "indian", "trump", "december", "2026", "2027", "2028",
                "scientists", "discover", "discovers", "survey", "geological", "says", "sees", "forecast",
                "project", "projects", "drill", "results", "earth", "earth's", "earths", "study", "could",
                "will", "with", "from", "after", "over", "into", "update", "updates", "announces", "reports",
                "forecasts", "expects", "outlook", "price", "deadly"}


def names(t):
    """نام‌های خاص (کلمه‌های بزرگ‌حرف) تیتر انگلیسی."""
    out = set()
    for w in re.findall(r"[A-Z][A-Za-z\-']+", t or ""):
        lw = w.lower().strip("'")
        if len(lw) > 3 and lw not in COMMON_NAMES:
            out.add(lw)
    return out


def saturated(title, recent_titles, limit=2):
    """اگر یک ماجرا (مثلاً «Los Bronces») در چند روز اخیر دست‌کم limit بار پوشش داده شده، رد می‌شود."""
    if same_story(title, recent_titles):
        return True
    n = names(title)
    if len(n) < 2:
        return False
    hits = sum(1 for o in recent_titles if len(n & names(o)) >= 2)
    return hits >= limit


FA_STOP = set("""و در به از که این آن با برای را تا بر یک های ها می شد شده شود است اند کرد کند کرده دارد خواهد سال پس پیش روی میان درباره خود نیز یا اما هم بین بیش کمتر بیشتر جدید تازه گزارش اعلام""".split())


def fa_words(t):
    t = re.sub(r"[«»:؛،,.!؟?()\[\]\"']", " ", t or "").replace("\u200c", "")
    return {w for w in t.split() if len(w) > 2 and w not in FA_STOP and not w.startswith("می")}


def _marks(t):
    t = (t or "").translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹٫٬", "0123456789.,"))
    return set(re.findall(r"\d[\d,.]*", t)) | {x.lower() for x in re.findall(r"[A-Za-z][A-Za-z\-]+", t)}


def same_story_fa(title, others):
    """هم‌پوشانی تیترهای فارسی (حتی وقتی منبع‌ها به زبان‌های مختلف‌اند). برمی‌گرداند: اندیس خبر مشابه یا None."""
    w = fa_words(title)
    if len(w) < 3:
        return None
    for i, o in enumerate(others):
        ow = fa_words(o)
        inter = len(w & ow)
        if not ow or inter < 3 or inter / min(len(w), len(ow)) < 0.6:
            continue
        # عددها و نام‌های لاتین (۴۲ کشته، UBS، ۶۲۵۰ دلار) اگر هر دو تیتر دارند باید مشترک باشند
        n1, n2 = _marks(title), _marks(o)
        if n1 and n2 and not (n1 & n2):
            continue
        return i
    return None


QUAKE_SMALL = re.compile(r"\b(?:magnitude|M)\s?-?([0-3]\.\d|4\.[0-4])\b|\b([0-3]\.\d|4\.[0-4])[- ]magnitude", re.I)
POSSESSIVE_MINE = re.compile(r"\b(?:of mine|mine (?:was|were|is|are|too)|yours and mine|unfortunately mine)\b")
JUNK_TITLE = re.compile(r"\bprice today\s*\||\bper ounce\s*\|\s*24|\bstock forecast\b|\bprice analysis today\s*\||\bstock price and data\b|\bETF\b.*\b(holdings|composition)\b|\bstock (price|quote)\b|\bprice (and|&) (composition|holdings)\b", re.I)


def clean_source(name, url):
    n = re.sub(r"\s+", " ", (name or "")).strip()
    low = n.lower()
    if low in feeds.SOURCE_ALIASES:
        return feeds.SOURCE_ALIASES[low]
    if not n or any(low.startswith(g) for g in feeds.GENERIC_SOURCE) or len(n) > 40:
        host = urlparse(url or "").netloc.lower().replace("www.", "")
        return feeds.SOURCE_ALIASES.get(host, host or "نامشخص")
    return n


def skip_domain(url):
    host = urlparse(url or "").netloc.lower()
    return any(host == d or host.endswith("." + d) for d in feeds.SKIP_DOMAINS)


def norm(t):
    return re.sub(r"[^a-z0-9 ]", "", (t or "").lower()).strip()


def to_body(paras):
    out = []
    for p in paras:
        p = re.sub(r"\s+", " ", str(p)).strip()
        if not p:
            continue
        if p.startswith("زیرتیتر|"):
            out.append({"t": "h", "x": p.split("زیرتیتر|", 1)[1].strip()})
        elif p.startswith("نقل|"):
            seg = p.split("نقل|", 1)[1]
            if "||" in seg:
                q, by = seg.split("||", 1)
                out.append({"t": "q", "x": q.strip(), "by": by.strip()})
            else:
                out.append({"t": "q", "x": seg.strip()})
        else:
            out.append({"t": "p", "x": p})
    return out


def build(item, fa, real_url):
    base = re.sub(r"[^a-z0-9]+", "-", item["title"].lower()).strip("-")[:48] or "news"
    return {
        "id": base + "-" + hashlib.md5(real_url.encode()).hexdigest()[:6],
        "cat": fa.get("category", "market"),
        "date": dt.date.today().isoformat(),
        "title": textclean.money_digits(fa.get("title") or item["title"]),
        "lede": textclean.money_digits(fa.get("lede") or ""),
        "tags": fa.get("tags") or [],
        "highlights": fa.get("highlights") or [],
        "facts": fa.get("facts") or [],
        "body": textclean.clean_blocks(to_body(fa.get("body") or []), fa.get("title") or ""),
        "mode": "full" if FULL else "summary",
        "source": item["source"],
        "kind": item.get("kind", "news"),
        "src": {"name": item["source"], "url": real_url, "orig": item["title"]},
    }


SITE = "https://arian-rostaei.github.io/kanenegar/"


def write_feeds(articles):
    """feed.xml (RSS) و sitemap.xml را از روی آرشیو می‌سازد."""
    from email.utils import format_datetime
    from urllib.parse import quote

    def art_url(a):
        return SITE + "article.html?id=" + quote(a.get("id", ""))

    def rfc822(d):
        try:
            t = dt.datetime.fromisoformat(d).replace(hour=12, tzinfo=dt.timezone.utc)
        except Exception:
            t = dt.datetime.now(dt.timezone.utc)
        return format_datetime(t)

    items = []
    for a in articles[:50]:
        items.append(
            "<item>"
            f"<title>{html.escape(a.get('title', ''))}</title>"
            f"<link>{html.escape(art_url(a))}</link>"
            f"<guid isPermaLink=\"false\">{html.escape(a.get('id', ''))}</guid>"
            f"<pubDate>{rfc822(a.get('date', ''))}</pubDate>"
            f"<description>{html.escape(a.get('lede', ''))}</description>"
            f"<source url=\"{html.escape(a.get('src', {}).get('url', ''))}\">"
            f"{html.escape(a.get('source', ''))}</source>"
            "</item>")
    rss = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<rss version="2.0"><channel>'
           '<title>کانه‌نگار</title>'
           f'<link>{SITE}</link>'
           '<description>اخبار معدن و فلزات جهان، ترجمه‌شده به فارسی با ذکر منبع</description>'
           '<language>fa</language>' + "".join(items) + '</channel></rss>\n')
    (ROOT / "feed.xml").write_text(rss, encoding="utf-8")

    urls = [f"<url><loc>{SITE}</loc></url>",
            f"<url><loc>{SITE}market.html</loc></url>",
            f"<url><loc>{SITE}stocks.html</loc></url>"]
    for a in articles:
        urls.append(f"<url><loc>{html.escape(art_url(a))}</loc>"
                    f"<lastmod>{html.escape(a.get('date', ''))}</lastmod></url>")
    sm = ('<?xml version="1.0" encoding="UTF-8"?>\n'
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
          + "".join(urls) + '</urlset>\n')
    (ROOT / "sitemap.xml").write_text(sm, encoding="utf-8")


HEAVY = ("body", "facts", "highlights")


def word_count(a):
    n = sum(len(str(b.get("x", "")).split()) for b in (a.get("body") or []) if isinstance(b, dict))
    return n + len(str(a.get("lede", "")).split())


def write_split(articles):
    """فهرست سبک برای صفحهٔ اصلی + یک فایل جدا برای هر مقاله."""
    light = []
    for a in articles:
        x = {k: v for k, v in a.items() if k not in HEAVY and k != "en"}
        x["wc"] = word_count(a)
        light.append(x)
    (DATA / "articles-index.js").write_text(
        "/* فهرست سبک مقالات (بدون متن کامل). */\nwindow.ARTICLES_DATA = " +
        json.dumps(light, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
    one = DATA / "a"
    one.mkdir(parents=True, exist_ok=True)
    keep = set()
    for a in articles:
        name = re.sub(r"[^A-Za-z0-9_-]", "_", a.get("id", "")) + ".json"
        keep.add(name)
        (one / name).write_text(json.dumps(a, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    for f in one.glob("*.json"):
        if f.name not in keep:
            f.unlink()


def save(articles):
    DATA.mkdir(parents=True, exist_ok=True)
    ART_JSON.write_text(json.dumps(articles, ensure_ascii=False, indent=1), encoding="utf-8")
    ART_JS.write_text("/* آرشیو مقالات — فقط افزوده می‌شود. */\nwindow.ARTICLES_DATA = " +
                      json.dumps(articles, ensure_ascii=False) + ";\n", encoding="utf-8")
    write_split(articles)
    write_feeds(articles)
    log(f"آرشیو: {len(articles)} مقاله")


def pick_round_robin(cands, used_today):
    """از هر منبع به نوبت برمی‌دارد تا یک رسانه همهٔ سهم را نگیرد. تحلیل‌ها جلوتر می‌آیند."""
    by_src = {}
    for it in cands:
        by_src.setdefault(it["source"], []).append(it)
    order = sorted(by_src, key=lambda k: ({"analysis": 0, "geo": 1}.get(by_src[k][0]["kind"], 2), k == "MINING.COM"))
    out, per = [], {}
    while True:
        moved = False
        for src in order:
            q = by_src[src]
            if not q:
                continue
            cap = q[0].get("cap", MAX_PER_SOURCE)
            if per.get(src, 0) >= cap * 2 or used_today.get(src, 0) + per.get(src, 0) >= MAX_PER_SOURCE_DAY * 2:
                q.clear()
                continue
            it = q.pop(0)
            it["rnd"] = per.get(src, 0)
            out.append(it)
            per[src] = per.get(src, 0) + 1
            moved = True
        if not moved:
            return out


def main():
    archive = load_archive()
    today = dt.date.today().isoformat()
    seen_urls = {a.get("src", {}).get("url") for a in archive}
    seen_ids = {a.get("id") for a in archive}
    seen_titles = {norm(a.get("src", {}).get("orig", "")) for a in archive}
    try:  # مقاله‌هایی که دستی حذف شده‌اند دوباره اضافه نشوند
        for r in json.load(open(os.path.join(ROOT, "data", "removed.json"), encoding="utf-8")):
            seen_urls.add(r.get("url")); seen_ids.add(r.get("id")); seen_titles.add(norm(r.get("orig", "")))
    except Exception:
        pass
    since = (dt.date.today() - dt.timedelta(days=RECENT_DAYS)).isoformat()
    recent_titles = [a.get("src", {}).get("orig", "") for a in archive if (a.get("date") or "") >= since]
    used_today = {}
    for a in archive:
        if a.get("date") == today:
            used_today[a.get("source")] = used_today.get(a.get("source"), 0) + 1

    cands, seen_now = [], set()
    for feed in feeds.FEEDS:
        got = fetch_feed(feed)
        log(f"{feed['name']} ({feed.get('kind', 'news')}): {len(got)} خبر")
        for it in got:
            key = norm(it["title"])
            if it["link"] in seen_urls or key in seen_titles or key in seen_now:
                continue
            if relevant(it):
                seen_now.add(key)
                cands.append(it)
    log(f"نامزد تازه: {len(cands)}")

    picked = pick_round_robin(cands, used_today)
    # ترتیب: تحلیل‌ها، بعد سهم ثابت MINING.COM، بعد بقیهٔ رسانه‌ها (نوبتی)
    # اول از هر منبع یک خبر (دور اول)، بعد دور دوم؛ داخل هر دور: اقتصادی، علمی، منطقه‌ای، بقیه
    picked.sort(key=lambda x: (x.get("rnd", 0), {"analysis": 0, "geo": 1}.get(x["kind"], x.get("prio", 2) if x.get("region") else (3 if x["source"] == "MINING.COM" else 4))))
    # میزها: اول از هر میز تخصصی یک خبر، بعد بقیه
    for it in picked:
        it["desk"] = it.get("desk_hint") or ("analysis" if it["kind"] == "analysis" else ("geo" if it["kind"] == "geo" else desks.guess(it["title"], it.get("summary", ""))))
    first, rest, seen_desk = [], [], set()
    for it in picked:
        (rest if it["desk"] in seen_desk else first).append(it)
        seen_desk.add(it["desk"])
    picked = first + rest
    added, per, n_analysis, n_geo = [], {}, 0, 0
    merged_n = [0]
    per_feed = {}
    for it in picked:
        if len(added) >= MAX_NEW:
            break
        if it["kind"] == "analysis" and n_analysis >= MAX_ANALYSIS:
            continue
        if it["kind"] == "geo" and n_geo >= MAX_GEO:
            continue
        if it.get("region") and per_feed.get(it["feed"], 0) >= it.get("feed_cap", 1):
            continue
        real = extract.resolve_url(it["link"])
        if not real:
            log(f"لینک واقعی پیدا نشد → رد: {it['title'][:55]}")
            continue
        if same_story(it["title"], [a["src"]["orig"] for a in added]):
            log(f"همان خبر از رسانهٔ دیگر → رد: {it['title'][:55]}")
            continue
        if saturated(it["title"], recent_titles + [a["src"]["orig"] for a in added]):
            log(f"ماجرای تکراری در روزهای اخیر → رد: {it['title'][:55]}")
            continue
        if re.search(r"/(videos?|live|podcasts?|gallery)/", real):
            log(f"ویدیو/زنده → رد: {real[:60]}")
            continue
        if skip_domain(real):
            log(f"پشت دیوار پرداخت → رد: {real[:60]}")
            continue
        src = clean_source(it["source"], real)
        it["source"] = src
        cap = it.get("cap", MAX_PER_SOURCE) if src != "MINING.COM" else 2
        if per.get(src, 0) >= cap or used_today.get(src, 0) + per.get(src, 0) >= MAX_PER_SOURCE_DAY:
            continue
        if real in seen_urls:
            continue
        text = extract.extract_text(real)
        if len(text) < 600:
            log(f"متن ناکافی ({len(text)}) → رد: {it['title'][:55]}")
            continue
        log(f"متن منبع ({len(text)} نویسه) — {src} [{it['kind']}]: {it['title'][:55]}")
        llm.DESK_PERSONA = desks.persona(it.get("desk", ""))
        try:
            fa = llm.translate_article(it["title"], text, src, real, full=FULL)
        except Exception as e:
            log("خطا:", str(e)[:140]); fa = None
        if not fa:
            continue
        art = build(it, fa, real)
        au = extract.LAST_AUTHOR
        if au and au.lower() not in (src or "").lower():
            art["src"]["author"] = au
        if it.get("desk_hint") == "stocks":
            art["cat"] = "stocks"
        if it["kind"] == "analysis" and art["cat"] in ("market", "industry", "precious", "copper"):
            art["cat"] = "analysis"
        if it["kind"] == "geo" and art["cat"] in ("market", "industry", "politics"):
            art["cat"] = "geo"
        d = desks.DESKS.get(art["cat"])
        if d:
            art["desk"] = {"name": d["name"], "fa": d["fa"]}
        if art["id"] in seen_ids or art["src"]["url"] in seen_urls:
            continue
        # همان ماجرا به زبان دیگر/از رسانهٔ دیگر: به‌جای خبر تازه، منبع به خبر قبلی اضافه می‌شود
        since2 = (dt.date.today() - dt.timedelta(days=1)).isoformat()
        pool = added + [a for a in archive if (a.get("date") or "") >= since2]
        j = same_story_fa(art.get("title", ""), [a.get("title", "") for a in pool])
        if j is not None:
            host = pool[j]
            also = host.setdefault("also", [])
            if art["src"]["url"] not in [x.get("url") for x in also] and art["src"]["url"] != host.get("src", {}).get("url"):
                also.append({"name": art["src"].get("name") or src, "url": art["src"]["url"]})
                merged_n[0] += 1
            seen_urls.add(art["src"]["url"])
            log(f"همان ماجرا → به «{host.get('title','')[:40]}» منبع اضافه شد")
            continue
        seen_ids.add(art["id"]); seen_urls.add(art["src"]["url"])
        per[src] = per.get(src, 0) + 1
        per_feed[it["feed"]] = per_feed.get(it["feed"], 0) + 1
        if it["kind"] == "analysis":
            n_analysis += 1
        if it["kind"] == "geo":
            n_geo += 1
        added.append(art)

    if not added:
        log("خبر تازهٔ سالمی نبود؛ آرشیو دست‌نخورده ماند." + (f" ({merged_n[0]} منبع به خبرهای قبلی افزوده شد)" if merged_n[0] else ""))
        save(archive)
        return

    merged = added + archive
    if MAX_TOTAL:
        merged = merged[:MAX_TOTAL]
    save(merged)
    log("✅ " + str(len(added)) + " خبر جدید (" + str(n_analysis) + " تحلیل): "
        + ", ".join(sorted({a['source'] for a in added})))


if __name__ == "__main__":
    main()
