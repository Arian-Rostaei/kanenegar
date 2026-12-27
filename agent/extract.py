import html
"""استخراج بدنهٔ مقاله؛ نظرات/مرتبط/تبلیغ با الگوی سرخط و فیلتر ظرف حذف می‌شوند."""
import base64
import json
import re
import urllib.parse
import urllib.request
from html.parser import HTMLParser

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")

SKIP_TAGS = {"script", "style", "nav", "header", "footer", "aside", "form", "svg",
             "noscript", "iframe", "button", "select", "figure", "figcaption", "time"}
STRICT = {"p", "h1", "h2", "h3", "h4", "li", "blockquote", "pre", "td"}
BAD_ATTR = ("comment", "disqus", "respond", "reply", "discussion", "conversation",
            "related", "share", "social", "newsletter", "subscribe", "advert", "promo",
            "recommend", "sidebar", "menu", "breadcrumb", "author-bio", "author-box",
            "tag-list", "footer", "nav", "outbrain", "taboola", "most-popular", "trending",
            "paywall", "cookie", "modal", "popup", "feedback", "post-nav")

CUT_LINE = re.compile(
    r"^\s*(?:\d+\s+)?(?:comments?|discussion|replies|leave a (?:reply|comment)|post a comment"
    r"|add a comment|reader comments|show comments|view comments|join the conversation"
    r"|subscribe|newsletter|related (?:articles?|news|posts?)|more from|you may also like"
    r"|recommended|advertisement|share this|about the author|author bio|tags"
    r"|نظرات|دیدگاه‌?ها|پاسخ دهید|ارسال دیدگاه|خبرهای مرتبط|مطالب مرتبط|اشتراک‌گذاری|تبلیغات)"
    r"\s*[:\(]?\s*\d*\s*$", re.I | re.M)

CUT_SUB = ["leave a reply", "leave a comment", "post a comment", "add a comment",
           "reader comments", "join the conversation", "subscribe to", "related articles",
           "related news", "more from", "recommended for you", "you may also like",
           "advertisement", "share this article", "about the author", "author bio",
           "نظرات", "دیدگاه‌ها", "پاسخ دهید", "ارسال دیدگاه", "خبرهای مرتبط",
           "مطالب مرتبط", "اشتراک‌گذاری", "تبلیغات"]


def fetch(url, timeout=30):
    # نشانی‌های فارسی (مثل بورس‌نیوز) باید درصد-کدگذاری شوند
    url = urllib.parse.quote(url, safe=":/?#[]@!$&'()*+,;=%~")
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,*/*"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        raw = r.read()
    for enc in ("utf-8", "cp1252", "latin-1"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", "ignore")


GOOGLE_HOST = re.compile(r"^https?://([a-z0-9-]+\.)*(google\.[a-z.]+|googleusercontent\.com|gstatic\.com|"
                         r"googleapis\.com|youtube\.com|doubleclick\.net)(/|$)", re.I)


def is_google(url):
    return bool(GOOGLE_HOST.match(url or ""))


def _gnews_batch(gid):
    """لینک واقعی خبر را از API داخلی گوگل‌نیوز می‌گیرد (روش جدید کدگذاری لینک‌ها)."""
    sg = ts = None
    for base in ("https://news.google.com/articles/", "https://news.google.com/rss/articles/"):
        try:
            page = fetch(base + gid, timeout=25)
        except Exception:
            continue
        a = re.search(r'data-n-a-sg="([^"]+)"', page)
        b = re.search(r'data-n-a-ts="([^"]+)"', page)
        if a and b:
            sg, ts = a.group(1), b.group(1)
            break
    if not sg:
        return None
    inner = ["garturlreq",
             [["X", "X", ["X", "X"], None, None, 1, 1, "US:en", None, 1, None, None, None, None, None, 0, 1],
              "X", "X", 1, [1, 1, 1], 1, 1, None, 0, 0, None, 0],
             gid, int(ts), sg]
    freq = [[["Fbv4je", json.dumps(inner), None, "generic"]]]
    body = urllib.parse.urlencode({"f.req": json.dumps(freq)}).encode()
    req = urllib.request.Request(
        "https://news.google.com/_/DotsSplashUi/data/batchexecute", data=body,
        headers={"User-Agent": UA, "Content-Type": "application/x-www-form-urlencoded;charset=UTF-8"})
    with urllib.request.urlopen(req, timeout=25) as r:
        txt = r.read().decode("utf-8", "ignore")
    arr = json.loads(txt.split("\n\n", 1)[1])
    real = json.loads(arr[0][2])[1]
    return real if isinstance(real, str) and real.startswith("http") else None


def resolve_url(url):
    """لینک گوگل‌نیوز را به لینک خود رسانه تبدیل می‌کند؛ اگر نشد None برمی‌گرداند."""
    if "news.google.com" not in (url or ""):
        return None if is_google(url) else url
    m = re.search(r"/articles/([A-Za-z0-9_\-]+)", url)
    if not m:
        return None
    gid = m.group(1)
    try:
        real = _gnews_batch(gid)
        if real and not is_google(real):
            return real
    except Exception:
        pass
    try:
        raw = base64.urlsafe_b64decode(gid + "=" * (-len(gid) % 4))
        mm = re.search(rb"https?://[^\x00-\x20\"<>]+", raw)
        if mm:
            real = mm.group(0).decode("utf-8", "ignore")
            if not is_google(real):
                return real
    except Exception:
        pass
    return None


def _jsonld(page):
    for m in re.finditer(r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',
                         page, re.S | re.I):
        try:
            data = json.loads(m.group(1).strip())
        except Exception:
            continue
        stack = [data]
        while stack:
            cur = stack.pop()
            if isinstance(cur, dict):
                b = cur.get("articleBody")
                if isinstance(b, str) and len(b) > 400:
                    return b
                stack.extend(v for v in cur.values() if isinstance(v, (dict, list)))
            elif isinstance(cur, list):
                stack.extend(v for v in cur if isinstance(v, (dict, list)))
    return ""


class _Ex(HTMLParser):
    def __init__(self, loose=False):
        super().__init__(convert_charrefs=True)
        self.loose = loose
        self.stack, self.block, self.parts = [], [], []

    def _bad(self, attrs):
        for k, v in attrs:
            if k in ("id", "class") and v and any(b in v.lower() for b in BAD_ATTR):
                return True
        return False

    def handle_starttag(self, tag, attrs):
        if tag in SKIP_TAGS or self._bad(attrs):
            self.block.append(tag)
        self.stack.append(tag)
        if tag in ("br", "p", "li", "h1", "h2", "h3", "h4", "blockquote", "div"):
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if self.block and self.block[-1] == tag:
            self.block.pop()
        if self.stack and self.stack[-1] == tag:
            self.stack.pop()
        if tag in ("p", "li", "h1", "h2", "h3", "h4", "blockquote", "div"):
            self.parts.append("\n")

    def handle_data(self, data):
        if self.block or not self.stack:
            return
        inner = self.stack[-1]
        if self.loose:
            if inner not in SKIP_TAGS:
                self.parts.append(data)
        elif inner in STRICT:
            self.parts.append(data)

    def text(self):
        t = re.sub(r"[ \t]+", " ", "".join(self.parts))
        lines = [ln.strip() for ln in t.split("\n")]
        lines = [ln for ln in lines if len(ln) > (45 if self.loose else 2)]
        seen, out = set(), []
        for ln in lines:
            if ln not in seen:
                seen.add(ln); out.append(ln)
        return "\n".join(out)


def _cut(txt):
    m = CUT_LINE.search(txt)
    cut = m.start() if m and m.start() > 300 else len(txt)
    low = txt.lower()
    for mk in CUT_SUB:
        i = low.find(mk.lower())
        if i > 300:
            cut = min(cut, i)
    return txt[:cut].strip()


LAST_AUTHOR = ""   # نام نویسندهٔ آخرین صفحه‌ای که extract_text خواند

_BAD_AUTH = re.compile(r"http|www\.|@|staff|editor|desk|team|newsroom|admin|contributor|correspondent|agency|press|news|wire|\bnone\b|unknown|reuters|bloomberg|\bafp\b|associated|\bgroup\b|\bcorp|\binc\b|\bltd\b|eurasianet|^иа |\d", re.I)


def _clean_author(x):
    x = html.unescape(re.sub(r"<[^>]+>", " ", str(x or ""))).strip()
    x = re.sub(r"^(?:by|written by|author)\s*:?\s+", "", x, flags=re.I)
    x = re.sub(r"\s+", " ", x).strip(" ,;|-").split(", ")[0]
    if not x or len(x) > 60 or _BAD_AUTH.search(x) or len(x.split()) > 5 or (x.isupper() and len(x) <= 6) or len(x) < 3:
        return ""
    return x


def _names(v):
    if isinstance(v, str): return [v]
    if isinstance(v, dict):
        if (v.get("@type") or "").lower() in ("organization", "newsmediaorganization"): return []
        return [v.get("name", "")]
    if isinstance(v, list):
        out = []
        for i in v: out += _names(i)
        return out
    return []


def extract_author(page, source=""):
    """نام نویسنده را از JSON-LD یا متاتگ‌ها می‌خواند؛ اگر نبود رشتهٔ خالی."""
    cands = []
    for m in re.finditer(r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', page, re.S | re.I):
        try: data = json.loads(m.group(1).strip())
        except Exception: continue
        stack = [data]
        while stack and not cands:
            cur = stack.pop()
            if isinstance(cur, dict):
                if "author" in cur and (cur.get("articleBody") or "Article" in str(cur.get("@type", "")) or "Posting" in str(cur.get("@type", ""))):
                    cands = _names(cur["author"])
                stack.extend(v for v in cur.values() if isinstance(v, (dict, list)))
            elif isinstance(cur, list):
                stack.extend(v for v in cur if isinstance(v, (dict, list)))
        if cands: break
    if not cands:
        for key in ("author", "parsely-author", "sailthru.author", "byl", "dc.creator", "article:author"):
            m = re.search(r'<meta[^>]+(?:name|property)=["\']' + re.escape(key) + r'["\'][^>]+content=["\']([^"\']+)', page, re.I) \
                or re.search(r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+(?:name|property)=["\']' + re.escape(key) + r'["\']', page, re.I)
            if m: cands = re.split(r"\s*(?:,| and | & )\s*", m.group(1)); break
    out, src = [], (source or "").lower()
    for c in cands:
        c = _clean_author(c)
        if c and c.lower() != src and c.lower() not in src and c not in out:
            out.append(c)
    return "، ".join(out[:3])


def extract_text(url, limit=60000):
    global LAST_AUTHOR
    LAST_AUTHOR = ""
    try:
        page = fetch(url)
    except Exception:
        return ""
    try: LAST_AUTHOR = extract_author(page)
    except Exception: LAST_AUTHOR = ""
    body = _jsonld(page)
    if len(body) > 400:
        return _cut(re.sub(r"\n{3,}", "\n\n", body))[:limit]
    for loose in (False, True):
        p = _Ex(loose)
        try:
            p.feed(page)
        except Exception:
            pass
        txt = _cut(p.text())
        if len(txt) > 700:
            return txt[:limit]
    paras = [html.unescape(re.sub(r"<[^>]+>", " ", x)).strip() for x in re.findall(r"<p[^>]*>(.*?)</p>", page, re.S)]
    paras = [re.sub(r"\s+", " ", x) for x in paras if len(x) > 60]
    if sum(len(x) for x in paras) > 600:
        return _cut("\n\n".join(paras))[:limit]
    m = re.search(r'<meta[^>]+(?:property|name)=["\'](?:og:description|description)["\']'
                  r'[^>]+content=["\']([^"\']+)', page, re.I)
    return (m.group(1) if m else "")[:limit]
