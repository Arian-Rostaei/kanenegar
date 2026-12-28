"""ترجمهٔ کامل و پاراگراف‌بندی‌شده با تشخیص بریدن خروجی و ترمیم خودکارِ تکه‌ها."""
import json
import os
import re
import time
import urllib.error
import urllib.request

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")

CATS = ["stocks", "precious", "battery", "rare", "iron", "geo", "market",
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
    ("Bloomberg", "بلومبرگ"), ("Reuters", "رویترز"), ("Financial Times", "فایننشال تایمز"),
]

FIXES = [
    ("عکدک", "اکوادور"), ("عکوادور", "اکوادور"), ("اکوادر", "اکوادور"),
    ("آرمانستان", "ارمنستان"), ("آرمنستان", "ارمنستان"), ("ارمنیستان", "ارمنستان"),
    ("چیلی", "شیلی"), ("فریپورت", "فری‌پورت"), ("ریوتینتو", "ریو تینتو"), ("نیومنت", "نیومانت"),
]

# فقط ۲۸ مورد پرکاربرد در پرامپت می‌آید؛ باقی به‌صورت قطعی در normalize اعمال می‌شود.
_WA = "; ".join(en + "=" + fa for en, fa in GLOSSARY[:28])

_RULES = (
    "قواعد قالب: خروجی فقط متن فارسی. هر پاراگراف دقیقاً در یک خط. بین پاراگراف‌ها یک خط خالی. "
    "سرفصل فرعی فقط اگر خود متن سرفصل دارد: خطی که با «## » شروع شود. "
    "نقل‌قول: خطی که با «> » شروع شود؛ اگر گوینده دارد «> متن || گوینده». "
    "هیچ JSON، هیچ ```، هیچ توضیح، هیچ تیتر یا مقدمه از خودت. "
    "قواعد وفاداری: همهٔ پاراگراف‌های بخش داده‌شده را کامل ترجمه کن؛ خلاصه نکن، حذف نکن، اضافه نکن. "
    "هر جمله را کامل تمام کن؛ هیچ جمله‌ای را نیمه‌کاره رها نکن. "
    "همهٔ عددها، درصدها، واحدها و تاریخ‌ها دقیقاً همان مقدار متن اصلی؛ سال را هرگز عوض نکن. "
    "تمام متن فارسی باشد؛ وسط متن به انگلیسی سوییچ نکن؛ فقط اسم خاصِ خارج از واژه‌نامه لاتین بماند. "
    "نظرات کاربران، کامنت‌ها، خبرهای مرتبط و تبلیغ را ترجمه نکن. "
    "قانون دقت: هر عدد، درصد، تاریخ، سال و نام را دقیقاً همان‌طور که در متن منبع آمده بیاور؛ هیچ عددی را خودت حساب، گرد یا حدس نزن و عددی که در منبع نیست ننویس. "
    "واژه‌نامهٔ نمونه: " + _WA
)

SYS_BODY = "تو مترجم ارشد معدن، فلزات و ژئوپلیتیک منابع هستی. " + _RULES
SYS_CONT = ("تو مترجم ارشد هستی و ادامهٔ ترجمهٔ همان مقاله را می‌نویسی. " + _RULES +
            " با همان لحن و همان معادل‌ها ادامه بده؛ بخش قبلی را تکرار نکن و تیتر/مقدمه ننویس.")

SYS_SUMMARY = (
    "تو خبرنگار ارشد فارسی در حوزهٔ معدن، فلزات و زمین‌شناسی هستی. از روی متن انگلیسی داده‌شده یک گزارش "
    "کوتاه فارسی با جمله‌بندی خودت بنویس. ترجمهٔ جمله‌به‌جمله نکن و ساختار متن اصلی را کپی نکن؛ "
    "گزارش باید کامل و خودبسنده باشد تا خواننده بدون رفتن به منبع اصلی بفهمد چه شده: "
    "چه اتفاقی افتاده، چه کسی/کدام شرکت یا نهاد، کجا و کی، عددهای کلیدی (قیمت، حجم، درصد، مبلغ)، "
    "چرا مهم است و زمینهٔ پیشین آن، و قدم بعدی یا پیش‌بینی‌ها. پاراگراف اول کل خبر را در دو جمله بگوید. "
    "۵ تا ۷ پاراگراف، روی هم حدود ۲۵۰ تا ۳۸۰ کلمه (برای متن خیلی کوتاه کمتر). "
    "عددها، درصدها، واحدها، نام‌ها و سال‌ها دقیقاً همان متن اصلی؛ چیزی از خودت اضافه نکن. "
    "حداکثر یک نقل‌قول کوتاه (کمتر از ۲۵ کلمه) در خطی که با «> » شروع شود، به شکل «> متن || گوینده». "
    "هر پاراگراف یک خط، بین پاراگراف‌ها یک خط خالی. بدون تیتر، بدون مقدمه، بدون JSON. "
    "همه‌چیز فارسی؛ فقط نام خاص خارج از واژه‌نامه لاتین بماند. کپشن عکس، کامنت و تبلیغ را نیاور. "
    "قانون دقت: هر عدد، درصد، تاریخ، سال و نام را دقیقاً همان‌طور که در متن منبع آمده بیاور؛ هیچ عددی را خودت حساب، گرد یا حدس نزن و عددی که در منبع نیست ننویس. "
    "واژه‌نامهٔ نمونه: " + _WA
)

SYS_META = (
    "تو دبیر خبر فارسی هستی. فقط یک JSON کوچک و معتبر بساز با کلیدهای: "
    'title (تیتر فارسی، حداکثر ۱۲ کلمه)، lede (چکیدهٔ فارسی یک‌خطی)، '
    'category (یکی از: ' + "|".join(CATS) + '؛ مس و سنگ‌آهن و فولاد = iron، خبر سهام و شرکت‌های معدنی بورس = stocks)، tags (۳ تا ۶ برچسب فارسی)، '
    'highlights (دقیقاً سه جملهٔ فارسیِ متفاوت). همهٔ مقادیر فارسی. متن خارج از JSON ننویس.'
)

SYS_ANALYSIS = (
    "تو تحلیل‌گر بازار فلزات هستی. فقط بر پایهٔ متن داده‌شده، دقیقاً ۴ جملهٔ فارسیِ کامل بنویس "
    "دربارهٔ چشم‌انداز و اثر این رویداد بر قیمت/عرضه/تقاضای فلز مربوطه و پیامد صنعتی یا سیاسی. "
    "هر جمله را کامل تمام کن. عدد یا واقعیت جدید اضافه نکن. فقط خودِ پاراگراف، بدون تیتر."
)

PREFER = ["gpt-oss-120b", "qwen3.8", "kimi-k2", "qwen3", "llama-4-maverick",
          "gpt-oss-20b", "llama-4-scout", "llama-3.3-70b"]
# مدل‌هایی که چت متنی نیستند
NON_CHAT = ("whisper", "orpheus", "prompt-guard", "safeguard", "tts", "guard", "compound")
_MODELS_CACHE = {}
DESK_PERSONA = ""  # پیشوند تخصصی میز؛ pipeline پیش از هر خبر تنظیمش می‌کند

COMMENT_RE = re.compile(
    r"(^\s*\d*\s*(comments?|discussion|replies|reply|like|likes|share|subscribe)\b"
    r"|posted by|says:|wrote:|\breply\b|\blogin\b|sign in to|join the conversation"
    r"|read more|related:|tags:|click here|newsletter|advertisement|disclaimer"
    r"|نظرات|دیدگاه|پاسخ دهید|ارسال دیدگاه|اشتراک‌گذاری|تبلیغات|مطالب مرتبط)", re.I)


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
        print("  [llm] فهرست مدل‌ها:", str(e)[:70])
    return ["openai/gpt-oss-120b", "moonshotai/kimi-k2-instruct", "qwen/qwen3-32b",
            "meta-llama/llama-4-maverick-17b-128e-instruct", "openai/gpt-oss-20b"]


def _models(base, key):
    if base in _MODELS_CACHE:
        return _MODELS_CACHE[base]
    live = [m for m in _live(base, key) if not any(n in m.lower() for n in NON_CHAT)]
    out = []
    forced = os.environ.get("AGENT_LLM_MODEL", "").strip()
    if forced and forced.lower() != "auto":
        # مدل از رده‌خارج‌شده (۴۰۴) را امتحان نکن
        out += [m.strip() for m in forced.split(",") if m.strip() and m.strip() in live]
    for kw in PREFER:
        for m in live:
            if kw in m and m not in out:
                out.append(m)
    for m in live:
        if m not in out:
            out.append(m)
    print("  [llm] مدل‌ها به ترتیب:", ", ".join(out[:5]))
    _MODELS_CACHE[base] = out
    return out


def _call(system, user, max_tokens=4000, temperature=0.15):
    """برمی‌گرداند: {'text','finish','model'} — finish=='length' یعنی خروجی بریده شده."""
    if DESK_PERSONA:
        system = DESK_PERSONA + system
    key = os.environ.get("AGENT_LLM_API_KEY", "").strip()
    if not key:
        return None
    provider = os.environ.get("AGENT_LLM_PROVIDER", "openai").lower()
    if provider in ("gemini", "anthropic"):
        try:
            if provider == "gemini":
                model = os.environ.get("AGENT_LLM_MODEL", "gemini-1.5-flash")
                d = _post("https://generativelanguage.googleapis.com/v1beta/models/" + model +
                          ":generateContent?key=" + key, {"Content-Type": "application/json"},
                          {"contents": [{"role": "user", "parts": [{"text": system + "\n\n" + user}]}],
                           "generationConfig": {"temperature": temperature, "maxOutputTokens": max_tokens}})
                c = d["candidates"][0]
                fin = "length" if c.get("finishReason") == "MAX_TOKENS" else "stop"
                return {"text": c["content"]["parts"][0]["text"], "finish": fin, "model": model}
            model = os.environ.get("AGENT_LLM_MODEL", "claude-3-5-sonnet-latest")
            d = _post("https://api.anthropic.com/v1/messages",
                      {"Content-Type": "application/json", "x-api-key": key,
                       "anthropic-version": "2023-06-01"},
                      {"model": model, "max_tokens": max_tokens, "temperature": temperature,
                       "system": system, "messages": [{"role": "user", "content": user}]})
            fin = "length" if d.get("stop_reason") == "max_tokens" else "stop"
            return {"text": d["content"][0]["text"], "finish": fin, "model": model}
        except Exception as e:
            print("  [llm]", provider, str(e)[:70])
            return None

    base = os.environ.get("AGENT_LLM_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    for model in _models(base, key):
        budget = max_tokens
        for attempt in range(3):
            try:
                d = _post(base + "/chat/completions",
                          {"Content-Type": "application/json", "Authorization": "Bearer " + key},
                          {"model": model, "temperature": temperature, "max_tokens": budget,
                           "messages": [{"role": "system", "content": system},
                                        {"role": "user", "content": user}]})
                ch = d["choices"][0]
                txt = ch.get("message", {}).get("content") or ""
                if txt.strip():
                    return {"text": txt, "finish": ch.get("finish_reason") or "stop", "model": model}
                break
            except urllib.error.HTTPError as e:
                detail = ""
                try:
                    detail = e.read().decode()[:180]
                except Exception:
                    pass
                if e.code == 429 and attempt >= 1:
                    # سهمیهٔ این مدل پر است؛ سراغ مدل بعدی برو (هر مدل سهمیهٔ جدا دارد)
                    print(f"  [llm] {model} سهمیه پر (429)؛ مدل بعدی")
                    break
                if e.code == 429 or e.code >= 500:
                    try:
                        wait = min(20, int(float(e.headers.get("retry-after", "0")))) or 6 * (attempt + 1)
                    except Exception:
                        wait = 6 * (attempt + 1)
                    print(f"  [llm] {model} شلوغ ({e.code})؛ {wait}s صبر")
                    time.sleep(wait)
                    continue
                if e.code in (400, 422) and ("token" in detail.lower()) and budget > 1200:
                    budget = budget // 2
                    print(f"  [llm] {model} سقف توکن؛ کاهش به {budget}")
                    continue
                print(f"  [llm] {model} رد شد ({e.code})")
                break
            except Exception as e:
                print(f"  [llm] {model} خطا: {str(e)[:60]}")
                break
        time.sleep(1.2)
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


def _clean(t):
    t = (t or "").strip()
    t = re.sub(r"^```[a-zA-Z]*\s*", "", t)
    t = re.sub(r"\s*```$", "", t)
    return t.strip()


def _sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?؟])\s+", text) if s.strip()]


def _trim_partial(text):
    """آخرین جملهٔ نیمه‌کاره را حذف می‌کند تا متن با جملهٔ کامل تمام شود."""
    t = text.rstrip()
    if not t or t[-1] in ".!?؟…»\"'":
        return t
    parts = _sentences(t)
    if len(parts) > 1:
        return " ".join(parts[:-1])
    i = max(t.rfind("."), t.rfind("!"), t.rfind("?"), t.rfind("؟"))
    return t[:i + 1] if i > 60 else t


def _group_sentences(text, per=2):
    ss = _sentences(text)
    return [" ".join(ss[i:i + per]) for i in range(0, len(ss), per)]


def _parse_body(text):
    """هر خط = یک پاراگراف. خطوط بلند به پاراگراف‌های ۲ جمله‌ای تقسیم می‌شوند."""
    out = []
    for raw in _clean(text).split("\n"):
        ln = raw.strip()
        if not ln:
            continue
        if ln.startswith("## "):
            out.append("زیرتیتر|" + ln[3:].strip()); continue
        if ln.startswith("> "):
            q = ln[2:].strip()
            if "||" in q:
                a, b = q.split("||", 1)
                out.append("نقل|" + a.strip() + "||" + b.strip())
            else:
                out.append("نقل|" + q)
            continue
        if COMMENT_RE.search(ln):
            continue
        if len(ln) > 420:
            out.extend(_group_sentences(ln, 2))
        else:
            out.append(ln)
    return out


def _split_src(text, size=1900):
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


def _halve(text):
    paras = [p for p in text.split("\n") if p.strip()]
    if len(paras) < 2:
        ss = _sentences(text)
        if len(ss) < 2:
            return None
        mid = len(ss) // 2
        return " ".join(ss[:mid]), " ".join(ss[mid:])
    mid = max(1, len(paras) // 2)
    return "\n".join(paras[:mid]), "\n".join(paras[mid:])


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



# نام کشورها به املای رایج فارسی (فقط کلمهٔ کامل، با پسوندهای ی/ِ/، مجاز)
COUNTRY_FIXES = [("جاپان", "ژاپن"), ("کازاخستان", "قزاقستان"), ("کزاخستان", "قزاقستان"), ("اوزبکستان", "ازبکستان"),
                 ("پولند", "لهستان"), ("گانا", "غنا"), ("افریقا", "آفریقا"), ("برازیل", "برزیل"), ("چیلی", "شیلی"),
                 ("کونگو", "کنگو"), ("روسیا", "روسیه"), ("فرانسا", "فرانسه"), ("ترکیا", "ترکیه"), ("سویدن", "سوئد"),
                 ("کوریا", "کره"), ("نیجریا", "نیجریه"), ("بولیویا", "بولیوی"), ("منغولیا", "مغولستان"), ("کرغیزستان", "قرقیزستان"),
                 ("اوکرائین", "اوکراین"), ("اندونزیا", "اندونزی"), ("مالزیا", "مالزی"), ("هولند", "هلند"), ("پرتقال", "پرتغال"),
                 ("ارجنتین", "آرژانتین"), ("مکسیک", "مکزیک"), ("فلیپین", "فیلیپین"), ("آستریلیا", "استرالیا"), ("زیمباوه", "زیمبابوه"),
                 ("چیلای", "شیلی"), ("کولومبیا", "کلمبیا"), ("کانگو", "کنگو"), ("ونزولیا", "ونزوئلا"), ("منگولیا", "مغولستان"), ("اتحاد اروپا", "اتحادیه اروپا"), ("انگلو امریکن", "آنگلو امریکن"), ("نایاب‌زمین‌ها", "عناصر کمیاب"), ("خاکی‌های نادر", "عناصر کمیاب"), ("ریشگی", "ریشتری"), ("ریشه‌ای", "ریشتری"), ("ریشتی", "ریشتری"), ("اتحاد آفریقا", "اتحادیه آفریقا"), ("تالبان", "طالبان"), ("فلویدا", "فلوریدا"), ("اقتراح", "پیشنهاد"), ("نیواادا", "نوادا"), ("لیتیوم امریکاس", "لیتیوم آمریکاز")]


def fix_countries(s):
    if not isinstance(s, str):
        return s
    for w, r in COUNTRY_FIXES:
        s = re.sub(r"(?<![آ-یپچژگکی])" + w + r"(?=$|[^آ-یپچژگکی]|ی|ای)", r, s)
    return s


def normalize_text(s):
    if not isinstance(s, str):
        return s
    s = fix_countries(s)
    for w, r in FIXES:
        s = s.replace(w, r)
    for en, fa in GLOSSARY:
        s = re.sub(r"\b" + re.escape(en) + r"\b", fa, s, flags=re.I)
    return s


def _translate_block(src, title, source, first, tail, depth=0):
    n = len([p for p in src.split("\n") if p.strip()])
    head = ("عنوان: " + title + "\nمنبع: " + source +
            "\nتعداد پاراگراف‌های این بخش: " + str(n) + "\n")
    if not first and tail:
        head += "\n<<< پایان ترجمهٔ قبلی، فقط برای پیوستگی >>>\n" + tail + "\n<<< پایان >>>\n"
    user = head + "\n=== متن اصلی ===\n" + src + "\n=== پایان ===\n"
    res = _call(SYS_BODY if first else SYS_CONT, user, max_tokens=4000)
    if not res:
        if depth < 3:
            h = _halve(src)
            if h:
                print("  [llm] بی‌پاسخ؛ نصف می‌کنم")
                a = _translate_block(h[0], title, source, first, tail, depth + 1)
                b = _translate_block(h[1], title, source, False, a[-400:], depth + 1)
                return (a + "\n\n" + b).strip()
        return ""
    txt = _clean(res["text"])
    if res["finish"] == "length":
        print(f"  [llm] ✂️ خروجی بریده شد (depth={depth})")
        if depth < 4:
            h = _halve(src)
            if h:
                a = _translate_block(h[0], title, source, first, tail, depth + 1)
                b = _translate_block(h[1], title, source, False, a[-400:], depth + 1)
                return (a + "\n\n" + b).strip()
        txt = _trim_partial(txt)
    got = len(_parse_body(txt))
    if got < max(1, int(n * 0.6)) and depth < 3:
        h = _halve(src)
        if h:
            print(f"  [llm] پوشش کم ({got}/{n})؛ نصف می‌کنم")
            a = _translate_block(h[0], title, source, first, tail, depth + 1)
            b = _translate_block(h[1], title, source, False, a[-400:], depth + 1)
            return (a + "\n\n" + b).strip()
    time.sleep(1.0)
    return txt


SYS_TITLE = ("فقط یک تیتر خبری فارسیِ روان، دقیق و کامل بنویس (حداکثر ۱۲ کلمه). همهٔ کلمه‌ها فارسی باشد (نه عربی)؛ "
             "معنای تیتر اصلی را دقیق برسان، اعداد و واحدها (میلیون/میلیارد) را درست برگردان و پیشوندی مثل «تیتر:» ننویس. "
             "فقط نام شرکت‌ها، نمادهای بورسی و سرواژه‌ها (مثل UBS یا JPMorgan) می‌تواند لاتین بماند. "
             "هیچ توضیح، نقل‌قول یا علامت اضافه ننویس.")


def _latin_words(t):
    """کلمه‌های لاتینِ معمولی (کوچک‌حرف؛ نه نام خاص یا سرواژه) را می‌شمارد."""
    return [w for w in re.findall(r"[A-Za-z][A-Za-z'’-]+", t or "")
            if w[0].islower() and len(w) >= 3]


ARABIC_ONLY = re.compile(r"[ةإأؤ]|(?<![\u0600-\u06FF])(?:دولار|استثمار|أکثر|ضعفاً)(?![\u0600-\u06FF])|(?<![\u0600-\u06FF])(?:عن|علماء|الذي|التي|هذا|هذه|إلى|على|في)(?![\u0600-\u06FF])")
MIXED = re.compile(r"[\u0600-\u06FF][A-Za-z]|[A-Za-z][\u0600-\u06FF]")
TITLE_PREFIX = re.compile(r"^\s*(?:تیتر(?:\s*(?:فارسی|خبری|اصلی))?|عنوان|Title)\s*[:：]\s*", re.I)


def _strip_prefix(t):
    t = (t or "").replace("ك", "ک").replace("ي", "ی")
    return TITLE_PREFIX.sub("", t).strip().strip('"«»').strip()


def _fa_ok(t, allow=1):
    return (bool(t) and _fa(t) >= 8 and len(_latin_words(t)) <= allow
            and not ARABIC_ONLY.search(t) and not MIXED.search(t) and not TITLE_PREFIX.match(t))


STOP = {"برای", "این", "است", "کرد", "های", "خود", "دارد", "شده", "شود", "می‌کند", "کند", "پس", "تا", "یک"}


def _cw(t):
    return {w for w in re.findall(r"[\u0600-\u06FF\u200c]{3,}", t or "") if w not in STOP}


def _overlap(title, ref):
    """سهم کلمه‌های فارسی تیتر که در متن خبر هم آمده‌اند؛ تیتر درهم‌برهم معمولاً زیر ۰٫۳ است."""
    tw = _cw(title)
    return 1.0 if not tw else len(tw & _cw(ref)) / len(tw)


SENT_BREAK = re.compile(r"[.!؟?]\s+\S")
FRAG_START = re.compile(r"^(?:توانسته|بوده|شده|می‌شود|است\s|که\s|و\s|را\s|در استدلال|به گفتهٔ? او)")


def _shape_ok(t):
    """تیتر باید کوتاه و یک‌جمله‌ای باشد؛ تکه‌ای از وسط متن یا یک پاراگراف کامل تیتر نیست."""
    t = (t or "").strip()
    return (bool(t) and len(t.split()) <= 18 and len(t) <= 125 and not SENT_BREAK.search(t)
            and not t.endswith(".") and not FRAG_START.match(t))


def _fix_title(cur, orig, lede, ref=""):
    cur = _strip_prefix(cur)
    if _fa_ok(cur) and _shape_ok(cur) and (not ref or _overlap(cur, ref) >= 0.3):
        return cur
    for _ in range(2):
        r = _call(SYS_TITLE, "تیتر اصلی: " + orig + "\nچکیده: " + (lede or "")[:400] +
                  ("\nمتن فارسی خبر (برای واژه‌ها): " + ref[:900] if ref else ""), max_tokens=120)
        t = _strip_prefix(normalize_text(_clean(r["text"]).strip().splitlines()[0])) if r and r.get("text") else ""
        if _fa_ok(t) and _shape_ok(t) and (not ref or _overlap(t, ref) >= 0.3):
            print("  [llm] تیتر نیمه‌انگلیسی اصلاح شد:", t[:60])
            return t
    return None



# ─── کنترل عددها: هر عدد خبر باید در متن منبع وجود داشته باشد ───
def _nums(s):
    s = (s or "").translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹٫٬", "0123456789.,"))
    s = re.sub(r"(?<=\d),(?=\d{3}\b)", "", s)
    out = set()
    for m in re.findall(r"\d+(?:\.\d+)?", s):
        try:
            v = float(m)
        except ValueError:
            continue
        if v < 10 or (1900 <= v <= 2100 and "." not in m):
            continue  # عددهای تک‌رقمی (اغلب به حروف در منبع) و سال‌ها (جدا بررسی می‌شوند)
        out.add(v)
    return out


def _bad_numbers(fa_text, src_nums):
    bad = []
    for v in sorted(_nums(fa_text)):
        if not any(abs(v - w) <= max(0.051, abs(w) * 0.005) for w in src_nums):
            bad.append(v)
    return bad


SYS_FIXNUM = ("ویراستار دقیق خبر هستی. متن فارسی زیر خلاصهٔ یک خبر است و چند عدد آن در متن منبع نیامده یا اشتباه است. "
              "فقط همان عددها را مطابق متن منبع اصلاح کن؛ اگر عددی در منبع نیست، آن عبارت را بدون عدد بازنویسی کن. "
              "هیچ تغییر دیگری نده، هیچ عدد جدیدی نساز، و همان پاراگراف‌ها را با همان ترتیب، هر کدام در یک خط جدا، برگردان. فقط متن.")


def _fmt_num(v):
    return str(int(v)) if v == int(v) else str(v)


def translate_article(title, text, source_name, url, full=False):
    if not os.environ.get("AGENT_LLM_API_KEY", "").strip():
        print("  [llm] کلید تنظیم نشده.")
        return None
    text = (text or "").strip()
    if len(text) < 400:
        print("  [llm] متن کافی نیست.")
        return None

    if full:
        chunks = _split_src(text, 1900)
        print(f"  [llm] {len(chunks)} بخش برای ترجمهٔ کامل")
        pieces, tail = [], ""
        for i, ch in enumerate(chunks):
            out = _translate_block(ch, title, source_name, i == 0, tail)
            if out:
                pieces.append(out)
                tail = out[-400:]
        body = _parse_body("\n\n".join(pieces))
    else:
        # حالت پیش‌فرض: خلاصهٔ بازنویسی‌شده (رعایت کپی‌رایت؛ متن کامل فقط در منبع)
        r = _call(SYS_SUMMARY, "تیتر اصلی: " + title + "\nمنبع: " + source_name +
                  "\n\nمتن خبر:\n" + text[:12000], max_tokens=2200)
        body = _parse_body(_clean(r["text"])) if r and r.get("text") else []
        if r and r.get("finish") == "length" and body:
            body[-1] = _trim_partial(body[-1])
        print(f"  [llm] خلاصهٔ بازنویسی‌شده: {len(body)} پاراگراف")
    # guard against degenerate output: label-only lines, repeats, "no info" analyses
    _seen, _kept = set(), []
    for p in body:
        core = re.sub(r"^(زیرتیتر|نقل)\|", "", p).strip()
        if len(core) < 25 or re.fullmatch(r"[\w\s‌]{0,20}[:：]", core):
            continue
        key = re.sub(r"\W+", "", core)[:80]
        if key in _seen:
            continue
        _seen.add(key); _kept.append(p)
    if len(body) >= 6 and len(_kept) < len(body) * 0.5:
        print(f"  [llm] خروجی تکراری/خراب ({len(_kept)}/{len(body)})؛ رد شد.")
        return None
    body = _kept
    if any(re.search(r"(متن (ارائه|داده)‌?شده|اطلاعات واقعی|نمی‌توان .*استخراج|خطای فنی|غیرقابل[‌ ]?خواندن|کاملاً نامفهوم|امکان استخراج اطلاعات|در متن موجود نیست)", p) for p in body[:3]):
        print("  [llm] مدل گفته متن اطلاعات ندارد؛ رد شد.")
        return None
    if not body:
        print("  [llm] بدنه خالی؛ رد شد.")
        return None

    meta_res = _call(SYS_META, "عنوان اصلی: " + title + "\nمنبع: " + source_name +
                     "\n\nمتن خبر:\n" + text[:5000], max_tokens=900)
    meta = _json(meta_res["text"] if meta_res else "") or {}

    prose = [p for p in body if not p.startswith(("زیرتیتر|", "نقل|"))]
    total_fa = sum(_fa(p) for p in prose)
    bad = sum(1 for p in prose if _fa(p) < _la(p))
    out_chars = sum(len(p) for p in prose)
    problems = []
    if len(prose) < 3 or total_fa < (400 if full else 250):
        problems.append("بدنهٔ فارسی ناکافی")
    if prose and bad > max(1, len(prose) // 4):
        problems.append("پاراگراف غیرفارسی")
    if full and out_chars < len(text) * 0.42:
        problems.append(f"پوشش ناکافی ({out_chars}/{len(text)})")
    if not full and len(text) > 3000 and out_chars > len(text) * 0.65:
        problems.append("خلاصه بیش از حد بلند (شبیه ترجمهٔ کامل)")
    sy = _src_years(text)
    if sy:
        oy = set(re.findall(r"(?:19|20)\d{2}", _en_digits("\n".join(body))))
        if oy - sy:
            problems.append("سال ناهمخوان: " + ",".join(sorted(oy - sy)))
    # عددهای ساختگی یا اشتباه: یک بار اصلاح با ویراستار، وگرنه رد
    src_nums = _nums(text)
    bad = _bad_numbers("\n".join(prose), src_nums)
    if bad and not problems:
        print("  [llm] عدد بدون پشتوانه در منبع:", ", ".join(_fmt_num(b) for b in bad[:8]), "→ ویرایش")
        fx = _call(SYS_FIXNUM, "عددهای مشکوک: " + "، ".join(_fmt_num(b) for b in bad) +
                   "\n\n=== متن منبع ===\n" + text[:9000] + "\n\n=== متن فارسی ===\n" + "\n".join(body), max_tokens=2200)
        fixed = _parse_body(_clean(fx["text"])) if fx and fx.get("text") else []
        if fixed and len(fixed) >= max(3, len(body) - 2):
            body = fixed
            prose = [p for p in body if not p.startswith(("زیرتیتر|", "نقل|"))]
            bad = _bad_numbers("\n".join(prose), src_nums)
        if bad:
            problems.append("عدد بدون پشتوانه: " + ",".join(_fmt_num(b) for b in bad[:5]))
        else:
            print("  [llm] ✅ عددها اصلاح و تأیید شد")
    if problems:
        print("  [llm] ⛔ رد در دروازهٔ ورود:", "; ".join(problems))
        return None

    joined = "\n".join(prose)[:7000]
    ar = _call(SYS_ANALYSIS, "=== متن ترجمه‌شده ===\n" + joined + "\n=== پایان ===", max_tokens=1600)
    if ar:
        analysis = _clean(ar["text"])
        if ar["finish"] == "length":
            analysis = _trim_partial(analysis)
            print("  [llm] تحلیل بریده بود؛ به جملهٔ کامل کوتاه شد")
        if _fa(analysis) > 60:
            body.append("زیرتیتر|چشم‌انداز و تحلیل")
            body.append(analysis)

    hl, seen = [], set()
    for h in (meta.get("highlights") or []):
        h = normalize_text(str(h).strip())
        k = re.sub(r"\s+", " ", h)
        if h and k not in seen and _fa(h) > 8 and not _bad_numbers(h, src_nums):
            seen.add(k); hl.append(h)
    for p in prose:
        if len(hl) >= 3:
            break
        first = _sentences(p)[0] if _sentences(p) else p
        k = re.sub(r"\s+", " ", first)
        if len(first) > 30 and k not in seen:
            seen.add(k); hl.append(first)
    hl = hl[:3]

    fa_title = _fix_title(normalize_text(str(meta.get("title") or "")), title, meta.get("lede"), " ".join(prose)[:3000])
    if not fa_title:
        print("  [llm] ⛔ تیتر فارسی درست ساخته نشد؛ رد شد.")
        return None
    if _bad_numbers(fa_title, src_nums):
        print("  [llm] ⛔ عدد تیتر در منبع نیست:", fa_title[:60]); return None
    meta["title"] = fa_title
    if meta.get("lede") and _bad_numbers(str(meta["lede"]), src_nums):
        meta["lede"] = hl[0] if hl else ""
    if meta.get("lede") and len(_latin_words(str(meta["lede"]))) > 3:
        meta["lede"] = hl[0] if hl else ""
    if not meta.get("lede") or _fa(str(meta["lede"])) < _la(str(meta["lede"])) or ARABIC_ONLY.search(str(meta["lede"])):
        meta["lede"] = hl[0] if hl else (_sentences(prose[0])[0] if prose and _sentences(prose[0]) else "")

    cat = meta.get("category")
    if cat == "copper":  # مس از دی ۱۴۰۵ جزو میز مس، آهن و فولاد است
        cat = "iron"
    if cat not in CATS:
        cat = "market"
    print(f"  [llm] ✅ پذیرفته: {len(prose)} پاراگراف، پوشش {int(out_chars/max(1,len(text))*100)}٪")
    return {
        "title": normalize_text(str(meta.get("title") or title)),
        "lede": normalize_text(str(meta.get("lede") or "")),
        "category": cat,
        "tags": [normalize_text(str(t)) for t in (meta.get("tags") or [])][:6],
        "highlights": hl,
        "facts": [[h, ""] for h in hl],
        "body": [normalize_text(p) for p in body],
    }
