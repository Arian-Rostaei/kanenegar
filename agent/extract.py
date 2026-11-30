"""استخراج بدنهٔ کامل مقاله: JSON-LD articleBody → پاراگراف‌ها → fallback چگالی متن.
نظرات/مرتبط/تبلیغ/منو حذف می‌شوند. متن بلند کامل برگردانده می‌شود.
"""
import base64
import json
import re
import urllib.request
from html.parser import HTMLParser

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")

SKIP_TAGS = {"script", "style", "nav", "header", "footer", "aside", "form", "svg",
             "noscript", "iframe", "button", "select", "figure", "figcaption", "time"}
STRICT = {"p", "h1", "h2", "h3", "h4", "li", "blockquote", "pre", "td"}
BAD_ATTR = ("comment", "disqus", "respond", "related", "share", "social", "newsletter",
            "subscribe", "advert", "promo", "recommend", "sidebar", "menu", "breadcrumb",
            "author-bio", "tag-list", "footer", "nav", "outbrain", "taboola", "most-popular",
            "paywall", "cookie", "modal", "popup")

CUT_MARKERS = [
    "leave a reply", "leave a comment", "post a comment", "add a comment", "reader comments",
    "comments (", "comments:", "subscribe to", "newsletter", "related articles", "related news",
    "more from", "recommended for you", "you may also like", "advertisement", "share this article",
    "about the author", "author bio", "tags:", "read more:", "نظرات", "دیدگاه‌ها", "پاسخ دهید",
    "ارسال دیدگاه", "خبرهای مرتبط", "مطالب مرتبط", "اشتراک‌گذاری", "تبلیغات",
]


def fetch(url, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,*/*"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        raw = r.read()
    for enc in ("utf-8", "cp1252", "latin-1"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", "ignore")


def resolve_url(url):
    if "news.google.com" not in url:
        return url
    try:
        page = fetch(url)
        m = re.search(r'data-n-au="([^"]+)"', page)
        if m:
            return m.group(1)
        m = re.search(r'href="(https?://(?!news\.google|www\.google|policies\.google|'
                      r'support\.google|accounts\.google)[^"]+)"', page)
        if m:
            return m.group(1)
        m = re.search(r"/articles/([A-Za-z0-9_\-]+)", url)
        if m:
            s = m.group(1)
            raw = base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))
            mm = re.search(rb"https?://[^\x00-\x20\"<>]+", raw)
            if mm:
                return mm.group(0).decode("utf-8", "ignore")
    except Exception:
        pass
    return url


def _jsonld_body(page):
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
                body = cur.get("articleBody")
                if isinstance(body, str) and len(body) > 400:
                    return body
                stack.extend(v for v in cur.values() if isinstance(v, (dict, list)))
            elif isinstance(cur, list):
                stack.extend(v for v in cur if isinstance(v, (dict, list)))
    return ""


class _Extractor(HTMLParser):
    def __init__(self, loose=False):
        super().__init__(convert_charrefs=True)
        self.loose = loose
        self.stack = []
        self.block = []
        self.parts = []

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
        t = "".join(self.parts)
        t = re.sub(r"[ \t]+", " ", t)
        lines = [ln.strip() for ln in t.split("\n")]
        if self.loose:
            lines = [ln for ln in lines if len(ln) > 45]
        else:
            lines = [ln for ln in lines if len(ln) > 2]
        seen, out = set(), []
        for ln in lines:
            if ln not in seen:
                seen.add(ln)
                out.append(ln)
        return "\n".join(out)


def _cut_comments(txt):
    low = txt.lower()
    cut = len(txt)
    for mk in CUT_MARKERS:
        i = low.find(mk.lower())
        if i > 300:
            cut = min(cut, i)
    return txt[:cut].strip()


def extract_text(url, limit=60000):
    try:
        page = fetch(url)
    except Exception:
        return ""
    body = _jsonld_body(page)
    if len(body) > 400:
        return _cut_comments(re.sub(r"\n{3,}", "\n\n", body))[:limit]
    for loose in (False, True):
        p = _Extractor(loose)
        try:
            p.feed(page)
        except Exception:
            pass
        txt = _cut_comments(p.text())
        if len(txt) > 700:
            return txt[:limit]
    m = re.search(r'<meta[^>]+(?:property|name)=["\'](?:og:description|description)["\']'
                  r'[^>]+content=["\']([^"\']+)', page, re.I)
    return (m.group(1) if m else "")[:limit]
