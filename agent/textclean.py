"""پاک‌سازی متن خبرها: کپشن عکس، جمله‌های بی‌ربط صفحه، پاراگراف انگلیسی، تکرار تیتر،
و یکدست کردن عدد و پول به فارسی. هم برای خبرهای تازه و هم آرشیو استفاده می‌شود."""
import re

FA_DIG = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
BOILER = ("چیزی اشتباه", "هنوز نظری", "نظر خود را", "برای دریافت", "مشترک شوید", "عضو خبرنامه",
          "مطالب مرتبط", "تبلیغ", "Something went wrong", "No comments")
META_RE = re.compile(r"(خطای فنی|غیرقابل[‌ ]?خواندن|کاملاً نامفهوم|متن اصلی (خبر )?(ناقص|نامفهوم|در دسترس)|جزئیات (دقیق )?.{0,30}در متن (موجود|ارائه‌شده) نیست|امکان استخراج اطلاعات)")
CAPTION_RE = re.compile(r"(\(\s*\)|اعتبار\s*:|تصویر\s*:|عکس\s*:|Credit\s*:|Image\s*:|Photo\s*:|Source\s*:)", re.I)
SCALE = {"B": "میلیارد", "bn": "میلیارد", "billion": "میلیارد", "M": "میلیون", "m": "میلیون",
         "mn": "میلیون", "million": "میلیون", "K": "هزار", "k": "هزار", "trillion": "تریلیون", "T": "تریلیون"}


def _fa_n(s):
    return len(re.findall(r"[\u0600-\u06FF]", s or ""))


def _la_n(s):
    return len(re.findall(r"[A-Za-z]", s or ""))


def money_digits(s):
    """$5,000 → ۵٬۰۰۰ دلار | $2.4B → ۲٫۴ میلیارد دلار | ارقام لاتین → فارسی."""
    if not isinstance(s, str):
        return s

    def cur(m):
        sym, num, sc, word = m.group(1), m.group(2), m.group(3) or "", m.group(4) or ""
        unit = {"$": "دلار", "US$": "دلار", "€": "یورو", "£": "پوند", "A$": "دلار استرالیا",
                "C$": "دلار کانادا"}.get(sym, "دلار")
        scale = SCALE.get(sc.strip(), "")
        if not scale and word:
            scale = word
        return " ".join(x for x in (num, scale, unit) if x)

    s = re.sub(r"(US\$|A\$|C\$|\$|€|£)\s?(\d[\d,]*(?:\.\d+)?)(?:\s?(B|bn|M|mn|K|k|T|billion|million|trillion)\b)?"
               r"(?:\s(میلیارد|میلیون|هزار|تریلیون))?", cur, s)
    s = re.sub(r"(?<=\d),(?=\d{3})", "٬", s)
    s = re.sub(r"(?<=\d)\.(?=\d)", "٫", s)
    s = s.translate(FA_DIG)
    s = re.sub(r"(?<=[۰-۹])%", "٪", s)
    return re.sub(r"\s{2,}", " ", s).strip()


def _words(t):
    return {w for w in re.findall(r"[\u0600-\u06FFA-Za-z0-9۰-۹]{3,}", t or "")}


def _same(a, b):
    wa, wb = _words(a), _words(b)
    return bool(wa and wb) and len(wa & wb) / min(len(wa), len(wb)) >= 0.6


def clean_blocks(blocks, title=""):
    """blocks: فهرست {'t','x'} یا رشته. خروجی: همان قالب، تمیز شده."""
    out = []
    for i, b in enumerate(blocks or []):
        b = dict(b) if isinstance(b, dict) else {"t": "p", "x": str(b)}
        x = (b.get("x") or "").strip()
        if not x:
            continue
        if x.startswith(BOILER):
            continue
        x = x.replace("**", "").replace("__", "")
        # پاراگرافی که با «تیتر:» شروع شود تیترِ تکراری/خراب مدل است
        if re.match(r"^\s*(?:تیتر|عنوان)(?:\s*(?:فارسی|خبری|اصلی))?\s*[:：]", x):
            continue
        # متنِ «مدل نتوانست بخواند» خبر نیست
        if META_RE.search(x):
            continue
        if b.get("t") != "q" and CAPTION_RE.search(x) and len(x) < 220:
            continue
        if b.get("t") in ("p", "h") and _la_n(x) > _fa_n(x):
            continue
        if i < 2 and title and _same(x, title):
            continue
        b["x"] = money_digits(x)
        if b.get("by"):
            b["by"] = money_digits(b["by"])
        out.append(b)
    # حذف سرتیتر خالی (سرتیتری که پاراگرافی بعدش نیست)
    res = []
    for j, b in enumerate(out):
        if b.get("t") == "h" and (j == len(out) - 1 or out[j + 1].get("t") == "h"):
            continue
        res.append(b)
    return res


def summary_trim(blocks, keep=6):
    """برای رعایت کپی‌رایت: فقط چند پاراگراف اولِ گزارش + بخش تحلیل خودمان می‌ماند."""
    out, n, i = [], 0, 0
    blocks = list(blocks or [])
    an = next((k for k, b in enumerate(blocks) if b.get("t") == "h" and "تحلیل" in b.get("x", "")), None)
    head = blocks if an is None else blocks[:an]
    quotes = 0
    for b in head:
        if b.get("t") == "h":
            continue
        if b.get("t") == "q":
            if quotes < 1 and n < keep:
                out.append(b); quotes += 1
            continue
        if n < keep:
            out.append(b); n += 1
    if an is not None:
        out.extend(blocks[an:an + 2])
    return out
