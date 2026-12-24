"""پست صبحگاهی قیمت جهانی فلزات در کانال تلگرام (از همان داده‌های نبض بازار سایت)."""
import json, os, sys, datetime
sys.path.insert(0, os.path.dirname(__file__))
from telegram import send, log  # noqa: E402
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://arian-rostaei.github.io/kanenegar/"
FA = str.maketrans("0123456789.,", "۰۱۲۳۴۵۶۷۸۹٫٬")
METALS = [  # نماد، نام، واحد، ایموجی
    ("Au", "طلا", "دلار/انس", "🥇"), ("Ag", "نقره", "دلار/انس", "🥈"),
    ("Pt", "پلاتین", "دلار/انس", "⚪️"), ("Pd", "پالادیوم", "دلار/انس", "⚪️"),
    ("Cu", "مس", "دلار/پوند", "🟠"), ("Al", "آلومینیوم", "دلار/تن", "🔘"),
    ("Zn", "روی", "دلار/تن", "🔘"), ("Fe", "سنگ‌آهن", "دلار/تن", "⛰"),
]

def js_obj(name):
    s = (ROOT / "data" / name).read_text(encoding="utf-8")
    return json.loads(s[s.index("{"): s.rstrip().rstrip(";").rindex("}") + 1])

def jalali(g):
    gy, gm, gd = g.year, g.month, g.day
    g_d_m = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334]
    gy2 = gy + 1 if gm > 2 else gy
    days = 355666 + 365 * gy + (gy2 + 3) // 4 - (gy2 + 99) // 100 + (gy2 + 399) // 400 + gd + g_d_m[gm - 1]
    jy = -1595 + 33 * (days // 12053); days %= 12053
    jy += 4 * (days // 1461); days %= 1461
    if days > 365: jy += (days - 1) // 365; days = (days - 1) % 365
    jm = 1 + days // 31 if days < 186 else 7 + (days - 186) // 30
    jd = 1 + (days % 31 if days < 186 else (days - 186) % 30)
    months = ["فروردین", "اردیبهشت", "خرداد", "تیر", "مرداد", "شهریور", "مهر", "آبان", "آذر", "دی", "بهمن", "اسفند"]
    return f"{jd} {months[jm-1]} {jy}".translate(FA)

def num(v):
    s = f"{v:,.0f}" if v >= 100 else f"{v:,.2f}"
    return s.translate(FA)

def main():
    token, chat = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip(), os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if not token or not chat:
        log("توکن تنظیم نشده؛ رد شد."); return
    today = datetime.datetime.utcnow() + datetime.timedelta(hours=3, minutes=30)
    force = os.environ.get("FORCE_PRICE_POST") == "1"
    stamp = os.path.join(ROOT, "data", "tg-prices-posted.txt")
    ds_today = today.strftime("%Y-%m-%d")
    last = open(stamp).read().strip() if os.path.exists(stamp) else ""
    if not force:
        # اجرای زمان‌بندی‌شدهٔ گیت‌هاب گاهی دیر یا اصلاً اجرا نمی‌شود؛ پس در هر اجرا بررسی می‌کنیم:
        # از ساعت ۸ تا ۱۴ تهران، اگر امروز هنوز پست نشده، بفرست.
        if last == ds_today:
            log("پست امروز قبلاً ارسال شده."); return
        if not (8 <= today.hour < 14):
            log(f"خارج از بازهٔ ۸ تا ۱۴ تهران (ساعت {today.hour})؛ رد شد."); return
    live, hist = js_obj("prices-live.js"), js_obj("market-history.js")
    lines = [f"📊 <b>قیمت جهانی فلزات</b> | {jalali(today)}", ""]
    for sym, name, unit, em in METALS:
        p = (live.get(sym) or {}).get("price")
        h = hist.get(sym) or {}
        if h.get("p") and (p is None or abs(p - h["p"][-1]) / h["p"][-1] > 0.05):
            p = h["p"][-1]  # قیمت لحظه‌ای با سری روزانه نمی‌خواند؛ آخرین بسته معتبرتر است
        if p is None: continue
        line = f"{em} {name}: <b>{num(p)}</b> {unit}"
        prev = None
        if h.get("p") and h.get("t"):
            # آخرین بستهٔ روز قبل از امروز
            ds = today.strftime("%Y-%m-%d")
            for t, v in zip(reversed(h["t"]), reversed(h["p"])):
                if t < ds: prev = v; break
        if prev:
            ch = (p - prev) / prev * 100
            if abs(ch) < 8:  # جهش‌های نامعقول (ناهمخوانی منبع) نمایش داده نمی‌شود
                arrow = "🟢▲" if ch > 0.05 else ("🔴▼" if ch < -0.05 else "⚪️")
                line += f"  {arrow}{abs(ch):.1f}٪".translate(FA)
        if sym == "Cu":
            line += f"\n      ≈ {num(p * 2204.62)} دلار/تن"
        lines.append(line)
    lines += ["", "تغییرها نسبت به بستهٔ روز قبل.",
              f'<a href="{SITE}market.html">📈 نمودارها در نبض بازار کانه‌نگار</a>', "",
              "#قیمت_طلا #قیمت_مس #فلزات"]
    ok = send(token, chat, "\n".join(lines))
    if ok:
        open(stamp, "w").write(ds_today + "\n")
    log("✅ پست قیمت ارسال شد" if ok else "ارسال نشد")

if __name__ == "__main__":
    try: main()
    except Exception as ex: log("خطا:", ex)
