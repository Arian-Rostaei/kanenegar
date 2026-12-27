"""ارسال خبرهای تازهٔ کانه‌نگار به کانال تلگرام.

نیازمند دو Secret در مخزن:
  TELEGRAM_BOT_TOKEN  توکن ربات از @BotFather
  TELEGRAM_CHAT_ID    آیدی کانال، مثل @kanenegar  (ربات باید ادمین کانال باشد)
اگر نباشند، بی‌صدا رد می‌شود. هر خبر فقط یک‌بار ارسال می‌شود (data/telegram-posted.json).
"""
import hashlib, html, json, os, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARCH = ROOT / "data" / "articles.json"
POSTED = ROOT / "data" / "telegram-posted.json"
SITE = "https://arian-rostaei.github.io/kanenegar/"
MAX_PER_RUN = int(os.environ.get("TELEGRAM_MAX", "15"))
FIRST_RUN_SEND = 3  # بار اول فقط ۳ خبر آخر، بقیهٔ آرشیو ارسال نمی‌شود

def log(*a): print("[telegram]", *a, flush=True)

def load_articles():
    d = json.loads(ARCH.read_text(encoding="utf-8"))
    return d if isinstance(d, list) else d.get("articles", [])

def fmt(a):
    e = html.escape
    lines = [f"<b>{e(a.get('title',''))}</b>"]
    if a.get("lede"): lines += ["", f"<i>{e(a['lede'])}</i>"]
    # دو-سه بند اول متن، تا حدود ۷۰۰ نویسه، تا خبر بدون رفتن به سایت هم فهمیده شود
    paras, total = [], 0
    for b in a.get("body") or []:
        if (b.get("t") or b.get("type")) != "p": continue
        x = (b.get("x") or "").strip()
        if not x or x == a.get("lede"): continue
        if paras and total + len(x) > 700: break
        paras.append(e(x)); total += len(x)
        if len(paras) >= 3: break
    if paras: lines += [""] + ["\n\n".join(paras)]
    hl = [h for h in (a.get("highlights") or []) if h][:3]
    if hl: lines += ["", "📌 <b>نکات کلیدی</b>"] + ["• " + e(h) for h in hl]
    desk = a.get("desk") or {}
    if not desk.get("name"):
        try:
            sys.path.insert(0, str(Path(__file__).resolve().parent))
            from desks import DESKS
            d = DESKS.get(a.get("cat"))
            if isinstance(d, dict): desk = {"name": d.get("name"), "fa": d.get("fa") or d.get("label", "")}
            elif d: desk = {"name": d[0], "fa": d[1]}
        except Exception: pass
    meta = []
    if desk.get("name"): meta.append(f"✍︎ {e(desk['name'])} · میز هوشمند {e(desk.get('fa',''))}")
    src = (a.get("src") or {}).get("name") or a.get("source")
    au = (a.get("src") or {}).get("author")
    if src: meta.append("منبع: " + e(src) + (f" (نوشتهٔ {e(au)})" if au else ""))
    if meta: lines += ["", " | ".join(meta)]
    url = SITE + "article.html?id=" + urllib.parse.quote(a.get("id", ""))
    lines += ["", f'🔗 <a href="{url}">مشاهدهٔ خبر در سایت</a>']
    tags = ["#" + str(t).strip().replace(" ", "_").replace("\u200c", "_") for t in (a.get("tags") or [])[:3] if str(t).strip()]
    if tags: lines += ["", " ".join(tags)]
    return "\n".join(lines)[:4000]

MSGIDS = ROOT / "data" / "telegram-msgids.json"   # شناسهٔ پیام هر خبر، برای ویرایش/حذف بعدی
REMOVED = ROOT / "data" / "removed.json"


def api(token, method, payload):
    body = json.dumps(payload).encode()
    for attempt in range(4):
        req = urllib.request.Request(f"https://api.telegram.org/bot{token}/{method}", data=body,
                                     headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as ex:
            try: info = json.loads(ex.read())
            except Exception: info = {}
            wait = (info.get("parameters") or {}).get("retry_after")
            if ex.code == 429 and wait:
                log("محدودیت تلگرام، صبر", wait, "ثانیه"); time.sleep(int(wait) + 1); continue
            log("خطا", method, ex.code, info.get("description", "")); return info or {}
        except Exception as ex:
            log("خطای شبکه:", ex); time.sleep(5)
    return {}


def send(token, chat, text):
    """شناسهٔ پیام را برمی‌گرداند (۰ یعنی ارسال نشد)."""
    r = api(token, "sendMessage", {"chat_id": chat, "text": text, "parse_mode": "HTML",
                                   "link_preview_options": {"is_disabled": True}})
    return (r.get("result") or {}).get("message_id", 0) if r.get("ok") else 0


def sync(token, chat, arts, ids):
    """خبرهای حذف‌شده را از کانال پاک و خبرهایی که تیترشان اصلاح شده را ویرایش می‌کند."""
    try: removed = {r["id"] for r in json.loads(REMOVED.read_text(encoding="utf-8"))}
    except Exception: removed = set()
    for aid in [k for k in ids if k in removed]:
        r = api(token, "deleteMessage", {"chat_id": chat, "message_id": ids[aid]["m"]})
        if r.get("ok") or "not found" in str(r.get("description", "")).lower() or "can't be deleted" in str(r.get("description", "")):
            log("حذف از کانال:", aid); ids.pop(aid, None)
        time.sleep(1)
    by_id = {a["id"]: a for a in arts}
    for aid, v in list(ids.items()):
        a = by_id.get(aid)
        if not a: continue
        text = fmt(a)
        h = hashlib.md5(text.encode()).hexdigest()[:10]
        if v.get("h") and v["h"] != h:
            r = api(token, "editMessageText", {"chat_id": chat, "message_id": v["m"], "text": text, "parse_mode": "HTML",
                                               "link_preview_options": {"is_disabled": True}})
            if r.get("ok") or "not modified" in str(r.get("description", "")):
                log("ویرایش در کانال:", aid)
            v["h"] = h; time.sleep(1)

def main():
    token, chat = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip(), os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if not token or not chat:
        log("توکن یا آیدی کانال تنظیم نشده؛ رد شد."); return
    arts = sorted(load_articles(), key=lambda a: (a.get("date", ""),), reverse=False)
    if POSTED.exists():
        posted = set(json.loads(POSTED.read_text(encoding="utf-8")))
        todo = [a for a in arts if a.get("id") not in posted]
    else:
        posted = {a["id"] for a in arts[:-FIRST_RUN_SEND]}
        todo = arts[-FIRST_RUN_SEND:]
        log("اولین اجرا: آرشیو قدیمی علامت خورد، فقط", len(todo), "خبر آخر ارسال می‌شود")
    todo = todo[-MAX_PER_RUN:]
    try: ids = json.loads(MSGIDS.read_text(encoding="utf-8"))
    except Exception: ids = {}
    try: sync(token, chat, arts, ids)
    except Exception as ex: log("خطای همگام‌سازی کانال:", ex)
    sent = 0
    for a in todo:
        text = fmt(a)
        mid = send(token, chat, text)
        if mid:
            posted.add(a["id"]); sent += 1
            ids[a["id"]] = {"m": mid, "h": hashlib.md5(text.encode()).hexdigest()[:10]}
            time.sleep(3)
    MSGIDS.write_text(json.dumps(ids, ensure_ascii=False), encoding="utf-8")
    # خبرهای اضافه بر سقف هم علامت می‌خورند تا کانال سیل نشود
    posted |= {a["id"] for a in arts}
    if sent == 0 and todo:
        posted -= {a["id"] for a in todo}  # اگر هیچ‌کدام نرفت، دفعهٔ بعد دوباره امتحان شود
    POSTED.write_text(json.dumps(sorted(posted), ensure_ascii=False), encoding="utf-8")
    log("✅", sent, "خبر به کانال ارسال شد")

if __name__ == "__main__":
    try: main()
    except Exception as ex:
        log("خطا (انتشار سایت متوقف نمی‌شود):", ex); sys.exit(0)
