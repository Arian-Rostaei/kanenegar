#!/usr/bin/env python3
"""یک‌بار-مصرف و بی‌خطر برای اجرای دوباره: خبرهایی که لینک منبعشان به گوگل/آیکون اشاره می‌کند حذف می‌شوند.
اسم رسانه‌ها هم یکدست می‌شود (مثلاً Mining.com → MINING.COM)."""
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import pipeline
import extract
import llm
import textclean


def _paras(a):
    out = []
    for b in a.get("body") or []:
        x = b.get("x", "") if isinstance(b, dict) else str(b)
        if x and "|" not in x[:12]:
            out.append(x.strip())
    return out


BOILER = ("هنوز نظری", "چشم‌انداز و تحلیل", "چیزی اشتباه", "نظر خود", "اشتراک", "تبلیغ")
CONNECT = ("با این حال", "اما ", "همچنین", "او ", "این ")

# تیترهای دستی برای چند خبر که متن خودشان تیتر درستی نداشت
OVERRIDES = {
    "jamie-dimon-said-gold-could-easily-go-to-10-000--8f2099":
        "جیمی دایمون: طلا می‌تواند به ۱۰ هزار دلار برسد؛ اما استراتژیست‌های جی‌پی مورگان کف پیش‌بینی را به ۴۵۰۰ دلار رساندند",
    "op-ed-canada-undermines-one-project-one-review-a-602ccc":
        "یادداشت: کانادا رویکرد «یک پروژه، یک بازبینی» را تضعیف می‌کند",
    "norway-won-t-block-acg-s-220-million-nussir-copp-8c0f74":
        "نروژ جلوی خرید ۲۲۰ میلیون دلاری پروژهٔ مس نوسیر توسط ACG را نمی‌گیرد",
    "op-ed-a-test-and-a-trap-49a3a5":
        "یادداشت: کشتار ۱۱ معدنچی در بلوچستان و خلأهای امنیتی معادن پاکستان",
    "met-coal-miners-plan-50-capacity-boost-despite-g-ee307d":
        "معدنکاران زغال‌سنگ متالورژیک با وجود گذار سبز، ظرفیت را ۵۰ درصد افزایش می‌دهند",
    "saudi-arabia-s-flagship-mining-forum-at-risk-as--fe4b70":
        "همایش اصلی معدن عربستان سعودی در سایهٔ درگیری‌های منطقه در خطر است",
    "core-lithium-ships-first-spodumene-concentrate-f-37ac2b":
        "کور لیتیوم نخستین محمولهٔ کنسانترهٔ اسپودومن را از معدن فینیس صادر کرد",
}


def _good_head(p):
    return (llm._fa_ok(p) and 15 <= len(p) <= 140 and not p.startswith(BOILER + CONNECT)
            and "نقل|" not in p)


def fix_text(a):
    """تیتر/چکیدهٔ نیمه‌انگلیسی را با تیتر فارسیِ خود خبر (اولین پاراگراف) عوض می‌کند."""
    changed = False
    if a.get("id") in OVERRIDES and a.get("title") != OVERRIDES[a["id"]]:
        a["title"] = OVERRIDES[a["id"]]; changed = True
    ps = _paras(a)
    if not llm._fa_ok(a.get("title", "")):
        for p in ps[:2]:
            if _good_head(p):
                a["title"] = p.rstrip(".。 "); changed = True; break
    if len(llm._latin_words(a.get("lede", ""))) > 3:
        for p in ps[:4]:
            if (p.rstrip(".") != a.get("title") and 40 <= len(p) <= 320 and llm._fa_ok(p)
                    and not p.startswith(BOILER)):
                a["lede"] = p; changed = True; break
    return changed


arts = pipeline.load_archive()
keep, bad, fixed, cleaned = [], 0, 0, 0
for a in arts:
    url = (a.get("src") or {}).get("url", "")
    if not url or extract.is_google(url):
        bad += 1
        continue
    name = pipeline.clean_source(a.get("source", ""), url)
    a["source"] = name
    a.setdefault("src", {})["name"] = name
    if fix_text(a):
        fixed += 1
    before = json.dumps([a.get("title"), a.get("lede"), a.get("body")], ensure_ascii=False)
    a["title"] = textclean.money_digits(a.get("title", ""))
    a["lede"] = textclean.money_digits(a.get("lede", ""))
    body = textclean.clean_blocks(a.get("body") or [], a["title"])
    if a.get("mode") != "summary":
        # کپی‌رایت: ترجمهٔ کامل قدیمی به چند پاراگراف + تحلیل خودمان کوتاه می‌شود (نسخهٔ کامل در تاریخچهٔ گیت هست)
        body = textclean.summary_trim(body)
        a["mode"] = "summary"
    a["body"] = body
    if sum(1 for b in body if b.get("t") == "p") < 2:
        bad += 1  # بعد از پاک‌سازی متن فارسی قابل‌انتشاری نماند
        continue
    if json.dumps([a.get("title"), a.get("lede"), a.get("body")], ensure_ascii=False) != before:
        cleaned += 1
    keep.append(a)
if bad or fixed or cleaned or keep != arts:
    pipeline.save(keep)
print(f"[purge] حذف شد: {bad} | تیتر/چکیدهٔ اصلاح‌شده: {fixed} | متن تمیز/کوتاه‌شده: {cleaned} | باقی ماند: {len(keep)}")
