#!/usr/bin/env python3
"""ایجنت خبری: آرشیو فقط-افزودنی. خبر منتشرشده هرگز بازنویسی یا حذف نمی‌شود."""
import datetime as dt
import hashlib
import html
import json
import os
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import feeds
import llm
import extract

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
ART_JSON = DATA / "articles.json"
ART_JS = DATA / "articles.js"

MAX_NEW = int(os.environ.get("AGENT_MAX_NEW", "6"))
MAX_PER_SOURCE = int(os.environ.get("AGENT_MAX_PER_SOURCE", "2"))
MAX_TOTAL = int(os.environ.get("AGENT_MAX_TOTAL", "400"))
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
        with urllib.request.urlopen(req, timeout=30) as r:
            root = ET.fromstring(r.read())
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
                      "summary": desc.strip()[:900], "source": source})
    return items


def relevant(it):
    blob = (it["title"] + " " + it["summary"]).lower()
    return any(k.lower() in blob for k in feeds.KEYWORDS)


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
        "title": fa.get("title") or item["title"],
        "lede": fa.get("lede") or item["summary"][:220],
        "tags": fa.get("tags") or [],
        "highlights": fa.get("highlights") or [],
        "facts": fa.get("facts") or [],
        "body": to_body(fa.get("body") or []),
        "source": item["source"],
        "src": {"name": item["source"], "url": real_url, "orig": item["title"]},
    }


def save(articles):
    DATA.mkdir(parents=True, exist_ok=True)
    ART_JSON.write_text(json.dumps(articles, ensure_ascii=False, indent=1), encoding="utf-8")
    ART_JS.write_text("/* آرشیو مقالات — فقط افزوده می‌شود. */\nwindow.ARTICLES_DATA = " +
                      json.dumps(articles, ensure_ascii=False) + ";\n", encoding="utf-8")
    log(f"آرشیو: {len(articles)} مقاله")


def main():
    archive = load_archive()
    seen_urls = {a.get("src", {}).get("url") for a in archive}
    seen_ids = {a.get("id") for a in archive}
    seen_titles = {norm(a.get("src", {}).get("orig", "")) for a in archive}

    cands = []
    for feed in feeds.FEEDS:
        got = fetch_feed(feed)
        log(f"{feed['name']}: {len(got)} خبر")
        for it in got:
            if it["link"] in seen_urls or norm(it["title"]) in seen_titles:
                continue
            if relevant(it):
                cands.append(it)
    log(f"نامزد تازه: {len(cands)}")

    picked, per = [], {}
    for it in cands:
        if len(picked) >= MAX_NEW * 3:
            break
        if per.get(it["source"], 0) >= MAX_PER_SOURCE * 2:
            continue
        per[it["source"]] = per.get(it["source"], 0) + 1
        picked.append(it)

    added = []
    for it in picked:
        if len(added) >= MAX_NEW:
            break
        real = extract.resolve_url(it["link"])
        text = extract.extract_text(real)
        if len(text) < 600:
            log(f"متن ناکافی ({len(text)}) → رد: {it['title'][:55]}")
            continue
        log(f"ترجمهٔ کامل ({len(text)} نویسه) — {it['source']}: {it['title'][:55]}")
        try:
            fa = llm.translate_article(it["title"], text, it["source"], real, full=True)
        except Exception as e:
            log("خطا:", str(e)[:140]); fa = None
        if not fa:
            continue
        art = build(it, fa, real)
        if art["id"] in seen_ids or art["src"]["url"] in seen_urls:
            continue
        seen_ids.add(art["id"]); seen_urls.add(art["src"]["url"])
        added.append(art)

    if not added:
        log("خبر تازهٔ سالمی نبود؛ آرشیو دست‌نخورده ماند.")
        save(archive)
        return

    merged = added + archive
    merged = merged[:MAX_TOTAL]
    save(merged)
    log("✅ " + str(len(added)) + " خبر جدید: " + ", ".join(sorted({a['source'] for a in added})))


if __name__ == "__main__":
    main()
