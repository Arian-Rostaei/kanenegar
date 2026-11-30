"""ترجمهٔ کامل متن‌های بلند با پیوستگی بین بخش‌ها.
پروتکل خروجی: متن ساده (نه JSON) تا بریدن خروجی باعث بدنهٔ خالی نشود.
دروازهٔ کیفیت فقط هنگام ورود؛ خبر منتشرشده هرگز بازنویسی نمی‌شود.
"""
import json
import os
import re
import urllib.request

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")

CATS = ["copper", "precious", "battery", "rare", "iron", "geo", "market",
        "industry", "politics", "defense", "analysis"]

GLOSSARY = [
    ("Ecuador", "اکوادور"), ("Armenia", "ارمنستان"), ("Chile", "شیلی"), ("Peru", "پرو"),
    ("Argentina", "آرژانتین"), ("Bolivia", "بولیوی"), ("Colombia", "کلمبیا"),
    ("Venezuela", "ونزوئلا"), ("Guyana", "گویان"), ("Suriname", "سورینام"),
    ("Brazil", "برزیل"), ("Mexico", "مکزیک"), ("Panama", "پاناما"), ("Canada", "کانادا"),
    ("United States", "ایالات متحده"), ("USA", "آمریکا"), ("China", "چین"),
    ("Japan", "ژاپن"), ("South Korea", "کره جنوبی"), ("North Korea", "کره شمالی"),
    ("Indonesia", "اندونزی"), ("Philippines", "فیلیپین"), ("India", "هند"),
    ("Pakistan", "پاکستان"), ("Australia", "استرالیا"), ("Papua New Guinea", "پاپوآ گینه نو"),
    ("Russia", "روسیه"), ("Kazakhstan", "قزاقستان"), ("Uzbekistan", "ازبکستان"),
    ("Mongolia", "مغولستان"), ("Myanmar", "میانمار"), ("Vietnam", "ویتنام"),
    ("Thailand", "تایلند"), ("Malaysia", "مالزی"), ("Singapore", "سنگاپور"),
    ("Iran", "ایران"), ("Iraq", "عراق"), ("Turkey", "ترکیه"), ("Saudi Arabia", "عربستان سعودی"),
    ("United Arab Emirates", "امارات متحده عربی"), ("UAE", "امارات"), ("Qatar", "قطر"),
    ("Oman", "عمان"), ("Egypt", "مصر"), ("Libya", "لیبی"), ("Algeria", "الجزایر"),
    ("Morocco", "مراکش"), ("Tunisia", "تونس"), ("Sudan", "سودان"), ("Ethiopia", "اتیوپی"),
    ("Kenya", "کنیا"), ("Tanzania", "تانزانیا"),
    ("Democratic Republic of Congo", "جمهوری دموکراتیک کنگو"), ("DRC", "کنگو"),
    ("Congo", "کنگو"), ("Zambia", "زامبیا"), ("Zimbabwe", "زیمبابوه"),
    ("South Africa", "آفریقای جنوبی"), ("Ghana", "غنا"), ("Guinea", "گینه"),
    ("Mali", "مالی"), ("Burkina Faso", "بورکینافاسو"), ("Niger", "نیجر"),
    ("Nigeria", "نیجریه"), ("Cameroon", "کامرون"), ("Gabon", "گابن"),
    ("Angola", "آنگولا"), ("Mozambique", "موزامبیک"), ("Madagascar", "ماداگاسکار"),
    ("Botswana", "بوتسوانا"), ("Namibia", "نامیبیا"), ("Sierra Leone", "سیرالئون"),
    ("Liberia", "لیبریا"), ("Ivory Coast", "ساحل عاج"), ("Senegal", "سنگال"),
    ("Mauritania", "موریتانی"), ("Eritrea", "اریتره"), ("Somalia", "سومالی"),
    ("Uganda", "اوگاندا"), ("Rwanda", "رواندا"), ("Malawi", "مالاوی"),
    ("BHP", "بی‌اچ‌پی"), ("Rio Tinto", "ریو تینتو"), ("Glencore", "گلنکور"),
    ("Freeport", "فری‌پورت"), ("Codelco", "کودلکو"), ("Vale", "واله"),
    ("First Quantum", "فرست کوانتوم"), ("Teck", "تک"), ("Newmont", "نیومانت"),
    ("Barrick", "بریک"), ("Albemarle", "آلبمارل"), ("SQM", "اس‌کیو‌ام"),
    ("Antofagasta", "آنتوفاگاستا"), ("Anglo American", "انگلو امریکن"),
    ("Zijin", "زیجین"), ("CMOC", "سی‌ام‌او‌سی"), ("Jiangxi Copper", "جیانگشی مس"),
    ("Norilsk", "نوریلسک"), ("Grasberg", "گراسبرگ"), ("Simandou", "سیماندو"),
    ("Escondida", "اسکوندیدا"), ("Kamoa-Kakula", "کاموآ-کاکولا"),
    ("Thacker Pass", "تکر پس"), ("Oyu Tolgoi", "اویو تولگوی"),
    ("EPA", "آژانس حفاظت محیط زیست آمریکا"), ("Goldgroup", "گلدگروپ"),
    ("Lithium Americas", "لیتیوم آمریکاز"), ("Standard Lithium", "استاندارد لیتیوم"),
]

FIXES = [
    ("عکدک", "اکوادور"), ("عکوادور", "اکوادور"), ("اکوادر", "اکوادور"),
    ("آرمانستان", "ارمنستان"), ("آرمنستان", "ارمنستان"), ("ارمنیستان", "ارمنستان"),
    ("چیلی", "شیلی"), ("فریپورت", "فری‌پورت"), ("ریوتینتو", "ریو تینتو"), ("نیومنت", "نیومانت"),
]

_WA = "; ".join(en + "=" + fa for en, fa in GLOSSARY)

_RULES = (
    "قواعد خروجی: فقط متن فارسی. هر پاراگراف در یک خط جدا و بین پاراگراف‌ها یک خط خالی. "
    "سرفصل فرعی فقط اگر خود متن سرفصل دارد، خطی که با «## » شروع شود. "
    "نقل‌قول خطی که با «> » شروع شود و در صورت داشتن گوینده «> متن || گوینده». "
    "هیچ JSON، هیچ ```، هیچ توضیح اضافه، هیچ تیتر یا مقدمهٔ خودت. "
    "قواعد وفاداری: همهٔ پاراگراف‌های بخش داده‌شده را کامل ترجمه کن؛ خلاصه نکن، حذف نکن، اضافه نکن. "
    "همهٔ عددها، درصدها، واحدها و تاریخ‌ها دقیقاً همان مقدار متن اصلی باشند؛ سال را هرگز عوض نکن. "
    "کل متن باید فارسی باشد؛ فقط اسم‌های خاصِ خارج از واژه‌نامه لاتین بمانند. "
    "وسط متن به انگلیسی سوییچ نکن. واژه‌نامه: " + _WA + " . "
    "نظرات کاربران/کامنت‌ها/مرتبط/تبلیغ را ترجمه نکن."
)

SYS_BODY = "تو مترجم ارشد معدن، فلزات و ژئوپلیتیک منابع هستی. " + _RULES

SYS_CONT = ("تو مترجم ارشد هستی و در حال ادامهٔ ترجمهٔ همان مقاله‌ای. " + _RULES +
            " این بخش ادامه است: با همان لحن، همان معادل‌ها و همان زبان فارسی ادامه بده. "
            "هیچ تیتر/مقدمه/جمع‌بندی تکراری ننویس و بخش قبلی را دوباره ترجمه نکن.")

SYS_META = (
    "تو دبیر خبر فارسی هستی. از متن خبر، فقط یک JSON کوچک و معتبر بساز با کلیدهای: "
    'title (تیتر فارسی جذاب، حداکثر ۱۲ کلمه)، lede (چکیدهٔ فارسی یک‌خطی)، '
    'category (یکی از: ' + "|".join(CATS) + ')، tags (۳ تا ۶ برچسب فارسی)، '
    'highlights (دقیقاً سه جملهٔ فارسیِ متفاوت و غیرتکراری از نکات کلیدی خبر). '
    "همهٔ مقادیر فارسی باشند. هیچ متن خارج از JSON ننویس."
)

SYS_ANALYSIS = (
    "تو تحلیل‌گر بازار فلزات هستی. فقط بر پایهٔ متن ترجمه‌شدهٔ داده‌شده، یک پاراگراف فارسی "
    "منسجم (۴ تا ۷ جمله) بنویس دربارهٔ چشم‌انداز و اثر این رویداد بر قیمت/عرضه/تقاضای فلز مربوطه "
    "و پیامد صنعتی یا سیاسی. دانش بیرونی یا عدد جدید اضافه نکن. اگر اطلاعات محدود است صادقانه بگو. "
    "فقط خود پاراگراف را بنویس، بدون تیتر و بدون توضیح اضافه."
)

PREFER = ["kimi-k2", "qwen3-32b", "gpt-oss-120b", "llama-4-maverick",
          "llama-4-scout", "llama-3.3-70b", "llama-3.1-8b"]


def _ua(h):
    h = dict(h); h["User-Agent"] = UA; return h


def _post(url, headers, payload, timeout=180):
    req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"),
                                 headers=_ua(headers), method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def _get(url, headers, timeout=30):
    req = urllib.request.Request(url, headers=_ua(headers), method="GET")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def _live(base, key):
    try:
        d = _get(base + "/models", {"Authorization": "Bearer " + key})
        ids = sorted({x.get("id", "") for x in d.get("data", []) if x.get("id")})
        if ids:
            return ids
    except Exception as e:
        print("  [llm] فهرست مدل‌ها:", str(e)[:80])
    return ["moonshotai/kimi-k2-instruct", "qwen/qwen3-32b", "openai/gpt-oss-120b",
            "meta-llama/llama-4-maverick-17b-128e-instruct", "llama-3.3-70b-versatile"]


def _models(base, key):
    live = _live(base, key)
    out = []
    forced = os.environ.get("AGENT_LLM_MODEL", "").strip()
    if forced and forced.lower() != "auto":
        out += [m.strip() for m in forced.split(",") if m.strip()]
    for kw in PREFER:
        for m in live:
            if kw in m and m not in out:
                out.append(m)
    for m in live:
        if m not in out:
            out.append(m)
    return out


def _call(system, user, max_tokens=8000, temperature=0.15):
    key = os.environ.get("AGENT_LLM_API_KEY", "").strip()
    if not key:
        return None
    provider = os.environ.get("AGENT_LLM_PROVIDER", "openai").lower()
    if provider == "gemini":
        model = os.environ.get("AGENT_LLM_MODEL", "gemini-1.5-flash")
        try:
            d = _post("https://generativelanguage.googleapis.com/v1beta/models/" + model +
                      ":generateContent?key=" + key, {"Content-Type": "application/json"},
                      {"contents": [{"role": "user", "parts": [{"text": system + "\n\n" + user}]}],
                       "generationConfig": {"temperature": temperature, "maxOutputTokens": max_tokens}})
            return d["candidates"][0]["content"]["parts"][0]["text"]
        except Exception as e:
            print("  [llm] gemini:", str(e)[:80]); return None
    if provider == "anthropic":
        model = os.environ.get("AGENT_LLM_MODEL", "claude-3-5-sonnet-latest")
        try:
            d = _post("https://api.anthropic.com/v1/messages",
                      {"Content-Type": "application/json", "x-api-key": key,
                       "anthropic-version": "2023-06-01"},
                      {"model": model, "max_tokens": max_tokens, "temperature": temperature,
                       "system": system, "messages": [{"role": "user", "content": user}]})
            return d["content"][0]["text"]
        except Exception as e:
            print("  [llm] anthropic:", str(e)[:80]); return None
    base = os.environ.get("AGENT_LLM_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    for model in _models(base, key):
        try:
            d = _post(base + "/chat/completions",
                      {"Content-Type": "application/json", "Authorization": "Bearer " + key},
                      {"model": model, "temperature": temperature, "max_tokens": max_tokens,
                       "messages": [{"role": "system", "content": system},
                                    {"role": "user", "content": user}]})
            txt = d["choices"][0]["message"]["content"]
            if txt and txt.strip():
                print("  [llm] مدل:", model)
                return txt
        except Exception as e:
            print("  [llm]", model, "رد شد:", str(e)[:70])
    return None


def _json(text):
    t = (text or "").strip()
    m = re.search(r"```(?:json)?\s*(.*?)```", t, re.S)
    if m:
        t = m.group(1).strip()
    try:
        return json.loads(t)
    except Exception:
        pass
    m = re.search(r"\{.*\}", t, re.S)
    if m:
        try:
            return json.loads(m.group(0))
        except Exception:
            return None
    return None


def _clean_out(t):
    t = (t or "").strip()
    t = re.sub(r"^```[a-z]*\s*", "", t)
    t = re.sub(r"\s*```$", "", t)
    return t.strip()


def _split(text, size=5200):
    paras = [p for p in text.split("\n") if p.strip()]
    chunks, cur = [], ""
    for p in paras:
        if cur and len(cur) + len(p) + 1 > size:
            chunks.append(cur); cur = p
        else:
            cur = (cur + "\n" + p) if cur else p
    if cur:
        chunks.append(cur)
    return chunks or [text]


def _parse_body(text):
    out, buf = [], []

    def flush():
        if buf:
            p = " ".join(buf).strip()
            if p:
                out.append(p)
            buf.clear()

    for raw in _clean_out(text).split("\n"):
        ln = raw.strip()
        if not ln:
            flush(); continue
        if ln.startswith("## "):
            flush(); out.append("زیرتیتر|" + ln[3:].strip()); continue
        if ln.startswith("> "):
            flush()
            q = ln[2:].strip()
            if "||" in q:
                a, b = q.split("||", 1)
                out.append("نقل|" + a.strip() + "||" + b.strip())
            else:
                out.append("نقل|" + q)
            continue
        buf.append(ln)
    flush()
    return out


def _fa(s):
    return len(re.findall(r"[\u0600-\u06FF]", s or ""))


def _la(s):
    return len(re.findall(r"[A-Za-z]", s or ""))


def _en_digits(s):
    return (s or "").translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789"))


def _src_years(src):
    s = src or ""
    y = set(re.findall(r"(?:19|20)\d{2}", s))
    for yy in re.findall(r"\b[1-4]Q(\d{2})\b", s):
        y.add("20" + yy)
    for yy in re.findall(r"Q[1-4]\s*((?:19|20)\d{2})", s):
        y.add(yy)
    for yy in re.findall(r"\bFY\s?(\d{2})\b", s):
        y.add("20" + yy)
    return y


def normalize_text(s):
    if not isinstance(s, str):
        return s
    for w, r in FIXES:
        s = s.replace(w, r)
    for en, fa in GLOSSARY:
        s = re.sub(r"\b" + re.escape(en) + r"\b", fa, s, flags=re.I)
    return s


def _translate_chunk(chunk, idx, total, title, source, tail):
    n_src = len([p for p in chunk.split("\n") if p.strip()])
    head = ("عنوان مقاله: " + title + "\nمنبع: " + source +
            "\nبخش " + str(idx + 1) + " از " + str(total) +
            " — تعداد پاراگراف‌های این بخش: " + str(n_src) + "\n")
    if idx > 0 and tail:
        head += "\n<<< پایان بخش قبلیِ ترجمه‌شده (فقط برای پیوستگی، دوباره ترجمه نکن) >>>\n" + tail + "\n<<< پایان >>>\n"
    user = head + "\n=== متن اصلی این بخش ===\n" + chunk + "\n=== پایان ===\n"
    system = SYS_BODY if idx == 0 else SYS_CONT
    out = _clean_out(_call(system, user))
    got = _parse_body(out)
    if len(got) < max(2, int(n_src * 0.6)):
        print(f"  [llm] بخش {idx+1} ناقص ({len(got)}/{n_src}) → تلاش دوباره")
        retry = _clean_out(_call(system, user +
                                 "\nتوجه: خروجی قبلی ناقص بود. باید دست‌کم " + str(n_src) +
                                 " پاراگراف فارسی برگردانی و هیچ پاراگرافی را جا نیندازی."))
        if len(_parse_body(retry)) > len(got):
            out = retry
    return out


def translate_article(title, text, source_name, url, full=False):
    if not os.environ.get("AGENT_LLM_API_KEY", "").strip():
        print("  [llm] کلید تنظیم نشده.")
        return None
    text = (text or "").strip()
    if len(text) < 400:
        print("  [llm] متن کافی نیست؛ رد شد.")
        return None

    chunks = _split(text, 5200)
    pieces, tail = [], ""
    for i, ch in enumerate(chunks):
        out = _translate_chunk(ch, i, len(chunks), title, source_name, tail)
        if not out:
            print(f"  [llm] بخش {i+1} ناموفق.")
            continue
        pieces.append(out)
        tail = out[-450:]
    body = _parse_body("\n\n".join(pieces))
    if not body:
        print("  [llm] بدنه خالی؛ رد شد.")
        return None

    meta = _json(_call(SYS_META, "عنوان اصلی: " + title + "\nمنبع: " + source_name +
                       "\n\nمتن خبر:\n" + text[:6000], max_tokens=900)) or {}

    prose = [p for p in body if not p.startswith(("زیرتیتر|", "نقل|"))]
    total_fa = sum(_fa(p) for p in prose)
    bad = sum(1 for p in prose if _fa(p) < _la(p))
    src_chars = len(text)
    out_chars = sum(len(p) for p in prose)
    problems = []
    if len(prose) < 3 or total_fa < 400:
        problems.append("بدنهٔ فارسی ناکافی")
    if prose and bad > max(1, len(prose) // 4):
        problems.append("پاراگراف‌های غیرفارسی")
    if out_chars < src_chars * 0.45:
        problems.append("پوشش ناکافی متن")
    sy = _src_years(text)
    if sy:
        oy = set(re.findall(r"(?:19|20)\d{2}", _en_digits("\n".join(body))))
        if oy - sy:
            problems.append("سال ناهمخوان: " + ",".join(sorted(oy - sy)))
    if problems:
        print("  [llm] ⛔ رد شد در دروازهٔ ورود:", "; ".join(problems))
        return None

    joined = "\n".join(prose)[:9000]
    analysis = _clean_out(_call(SYS_ANALYSIS, "=== متن ترجمه‌شده ===\n" + joined + "\n=== پایان ===",
                                max_tokens=900))
    if analysis and _fa(analysis) > 60:
        body.append("زیرتیتر|چشم‌انداز و تحلیل")
        body.append(analysis)

    hl, seen = [], set()
    for h in (meta.get("highlights") or []):
        h = normalize_text(str(h).strip())
        k = re.sub(r"\s+", " ", h)
        if h and k not in seen and _fa(h) > 8:
            seen.add(k); hl.append(h)
    for p in prose:
        if len(hl) >= 3:
            break
        first = re.split(r"(?<=[.!?؟])\s+", p)[0].strip()
        k = re.sub(r"\s+", " ", first)
        if len(first) > 30 and k not in seen:
            seen.add(k); hl.append(first)
    hl = hl[:3]

    cat = meta.get("category")
    if cat not in CATS:
        cat = "market"
    tags = [normalize_text(str(t)) for t in (meta.get("tags") or [])][:6]

    print(f"  [llm] ✅ پذیرفته شد — {len(prose)} پاراگراف، {out_chars} نویسه، پوشش {int(out_chars/max(1,src_chars)*100)}٪")
    return {
        "title": normalize_text(str(meta.get("title") or title)),
        "lede": normalize_text(str(meta.get("lede") or "")),
        "category": cat,
        "tags": tags,
        "highlights": hl,
        "facts": [[h, ""] for h in hl],
        "body": [normalize_text(p) for p in body],
    }
