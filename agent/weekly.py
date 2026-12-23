"""هفته‌نامهٔ کانه‌نگار — هر جمعه خلاصهٔ مهم‌ترین خبرهای هفته را می‌سازد.

خروجی: data/weekly.json (همهٔ شماره‌ها، تازه‌ترین اول) و data/weekly.js برای صفحهٔ weekly.html.
هر شماره سه بخش کوتاه دارد: معدن و فلزات، بازار و اقتصاد، علم و زمین‌شناسی.
"""
import datetime as dt
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import llm  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
ARTS = DATA / "articles.json"
OUT_JSON = DATA / "weekly.json"
OUT_JS = DATA / "weekly.js"

DAYS = 7
PER_SECTION = 3  # کوتاه بماند: حداکثر ۹ خبر در هر شماره

SECTIONS = [
    ("mining", "معدن و فلزات", {"copper", "precious", "battery", "rare", "iron", "industry", "politics", "defense"}),
    ("market", "بازار، سهام و اقتصاد", {"market", "analysis", "stocks"}),
    ("science", "علم و زمین‌شناسی", {"geo"}),
]

SYS_WEEKLY = (
    "تو سردبیر هفته‌نامهٔ فارسی «کانه‌نگار» دربارهٔ معدن، فلزات، زمین‌شناسی و بازار فلزات هستی. "
    "از فهرست خبرهای هفته، مهم‌ترین‌ها را انتخاب کن: برای هر بخش حداکثر ۳ خبر، "
    "خبرهای تکراری یا یک ماجرا را فقط یک بار بیاور، خبرهای کم‌اهمیت محلی را کنار بگذار. "
    "برای هر خبر فقط یک جملهٔ کوتاه فارسی (حداکثر ۳۰ کلمه) بنویس که بگوید چه شد و چرا مهم است. "
    "یک مقدمهٔ ۲ جمله‌ای هم دربارهٔ روند کلی هفته بنویس. همهٔ متن فارسی روان باشد، نه عربی، بدون کلمهٔ لاتین. "
    "فقط JSON برگردان با این شکل: "
    '{"intro": "...", "mining": [{"id": "...", "text": "..."}], "market": [...], "science": [...]}'
)


def load_articles():
    return json.loads(ARTS.read_text(encoding="utf-8"))


def section_of(cat):
    for key, _, cats in SECTIONS:
        if cat in cats:
            return key
    return "mining"


def week_items(arts, today):
    start = (today - dt.timedelta(days=DAYS - 1)).isoformat()
    return [a for a in arts if a.get("date", "") >= start and a.get("date", "") <= today.isoformat()]


def fa_ok(t):
    if not t or len(t) < 15:
        return False
    if re.search(r"[A-Za-z]{3,}", t) and len(re.findall(r"[A-Za-z]+", t)) > 2:
        return False
    if re.search(r"[ةإ]", t):
        return False
    return True


def fallback(items):
    """بدون مدل زبانی: از هر بخش تازه‌ترین خبرها با منابع متفاوت."""
    out = {"intro": "مروری کوتاه بر مهم‌ترین خبرهای معدن، فلزات، بازار و زمین‌شناسی در هفته‌ای که گذشت."}
    for key, _, _ in SECTIONS:
        seen, lst = set(), []
        for a in items:
            if section_of(a["cat"]) != key or a["source"] in seen:
                continue
            seen.add(a["source"])
            lst.append({"id": a["id"], "text": a.get("lede") or a["title"]})
            if len(lst) >= PER_SECTION:
                break
        out[key] = lst
    return out


def build(items):
    by_id = {a["id"]: a for a in items}
    lines = []
    for a in items[:120]:
        sec = dict((k, n) for k, n, _ in SECTIONS)[section_of(a["cat"])]
        lines.append(f'{a["id"]} | {sec} | {a["source"]} | {a["title"]} — {a.get("lede", "")[:160]}')
    res = llm._call(SYS_WEEKLY, "خبرهای این هفته:\n" + "\n".join(lines), max_tokens=2500, temperature=0.2)
    plan = llm._json(res["text"]) if res else None
    if not isinstance(plan, dict):
        print("[weekly] خروجی مدل نامعتبر بود؛ از روش جایگزین استفاده شد.")
        plan = fallback(items)

    fb = fallback(items)
    sections = []
    for key, name, _ in SECTIONS:
        picked, used = [], set()
        for row in (plan.get(key) or []):
            if not isinstance(row, dict):
                continue
            a = by_id.get(str(row.get("id", "")).strip())
            if not a or a["id"] in used:
                continue
            text = llm.normalize_text(str(row.get("text", "")).strip()) if hasattr(llm, "normalize_text") else str(row.get("text", "")).strip()
            if not fa_ok(text):
                text = a.get("lede") or a["title"]
            used.add(a["id"])
            picked.append({"id": a["id"], "title": a["title"], "text": text,
                           "source": a["source"], "date": a["date"], "cat": a["cat"]})
            if len(picked) >= PER_SECTION:
                break
        if not picked:  # بخش خالی نماند
            for row in fb.get(key, []):
                a = by_id[row["id"]]
                picked.append({"id": a["id"], "title": a["title"], "text": row["text"],
                               "source": a["source"], "date": a["date"], "cat": a["cat"]})
        if picked:
            sections.append({"key": key, "name": name, "items": picked})

    intro = str(plan.get("intro", "")).strip()
    if not fa_ok(intro):
        intro = fb["intro"]
    return intro, sections


def main():
    today = dt.date.fromisoformat(os.environ["WEEKLY_DATE"]) if os.environ.get("WEEKLY_DATE") else dt.datetime.utcnow().date()
    items = week_items(load_articles(), today)
    if len(items) < 5:
        print(f"[weekly] فقط {len(items)} خبر در هفته؛ شماره‌ای ساخته نشد.")
        return
    issues = json.loads(OUT_JSON.read_text(encoding="utf-8")) if OUT_JSON.exists() else []
    issues = [i for i in issues if i.get("date") != today.isoformat()]  # اجرای دوباره همان روز جایگزین می‌شود
    intro, sections = build(items)
    issue = {
        "no": (max([i["no"] for i in issues]) + 1) if issues else 1,
        "date": today.isoformat(),
        "from": (today - dt.timedelta(days=DAYS - 1)).isoformat(),
        "intro": intro,
        "sections": sections,
        "count": len(items),
    }
    issues = [issue] + issues
    OUT_JSON.write_text(json.dumps(issues, ensure_ascii=False, indent=1), encoding="utf-8")
    OUT_JS.write_text("/* هفته‌نامهٔ کانه‌نگار */\nwindow.KN_WEEKLY = " +
                      json.dumps(issues, ensure_ascii=False) + ";\n", encoding="utf-8")
    n = sum(len(s["items"]) for s in sections)
    print(f"[weekly] شمارهٔ {issue['no']} ساخته شد: {n} خبر از {len(items)} خبر هفته.")


if __name__ == "__main__":
    main()
