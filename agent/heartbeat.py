"""زمان‌بند درونی کانه‌نگار.

زمان‌بندی (cron) گیت‌هاب در ساعت‌های شلوغ اجراها را دیر می‌کند یا کلاً جا می‌اندازد.
این اسکریپت در یک اجرای طولانی (تا ~۵ ساعت و ۴۰ دقیقه) هر چند دقیقه یک بار ساعت را
بررسی می‌کند و خودش daily-news و price-refresh را اجرا (dispatch) می‌کند؛ پیش از تمام شدن
وقتش هم یک نسخهٔ تازه از خودش را راه می‌اندازد، پس زنجیره هیچ‌وقت قطع نمی‌شود.
cron های خود گیت‌هاب فقط پشتیبان‌اند (اگر زنجیره قطع شد، دوباره راهش می‌اندازند).

هر اجرا پیش از dispatch نگاه می‌کند آخرین اجرای آن workflow کی بوده؛ پس اجرای تکراری نمی‌سازد.
"""
import json, os, sys, time, datetime, urllib.request

REPO = os.environ.get("GITHUB_REPOSITORY", "Arian-Rostaei/kanenegar")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
RUN_ID = int(os.environ.get("GITHUB_RUN_ID", "0") or 0)
API = f"https://api.github.com/repos/{REPO}/actions"

LIFETIME = 5 * 3600 + 40 * 60   # کمتر از سقف ۶ ساعتهٔ هر job
TICK = 300                      # هر ۵ دقیقه
NEWS_EVERY = 3 * 3600 - 10 * 60 # خبر: هر ~۳ ساعت
PRICE_EVERY = 60 * 60 - 5 * 60  # قیمت: هر ~۱ ساعت


def log(*a):
    print("[heartbeat]", datetime.datetime.utcnow().strftime("%H:%M"), *a, flush=True)


def api(path, method="GET", body=None):
    req = urllib.request.Request(API + path, method=method,
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Authorization": f"Bearer {TOKEN}",
                                          "Accept": "application/vnd.github+json",
                                          "X-GitHub-Api-Version": "2022-11-28"})
    with urllib.request.urlopen(req, timeout=30) as r:
        t = r.read().decode()
        return json.loads(t) if t.strip() else {}


def ts(s):
    return datetime.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc).timestamp()


def last_start(wf):
    """زمان شروع آخرین اجرای یک workflow (هر نوع: زمان‌بندی، دستی، همین زنجیره)، شامل اجراهای در صف."""
    runs = api(f"/workflows/{wf}/runs?per_page=5").get("workflow_runs", [])
    good = [r for r in runs if r.get("conclusion") not in ("cancelled", "skipped")]
    return max((ts(r["created_at"]) for r in good), default=0)


def dispatch(wf):
    api(f"/workflows/{wf}/dispatches", "POST", {"ref": "main"})
    log("▶️ اجرا شد:", wf)


def newer_heartbeat_exists():
    runs = []
    for st in ("in_progress", "queued"):
        runs += api(f"/workflows/heartbeat.yml/runs?status={st}&per_page=10").get("workflow_runs", [])
    return any(r["id"] > RUN_ID for r in runs)


def due(wf, every):
    try:
        return time.time() - last_start(wf) >= every
    except Exception as ex:
        log("خطا در خواندن اجراها:", wf, ex); return False


def main():
    if not TOKEN:
        log("توکن نیست."); return
    start = time.time()
    while time.time() - start < LIFETIME:
        try:
            if newer_heartbeat_exists():
                log("نسخهٔ تازه‌تری از زمان‌بند در حال اجراست؛ این یکی کنار می‌رود."); return
            if due("daily-news.yml", NEWS_EVERY):
                dispatch("daily-news.yml")
            if due("price-refresh.yml", PRICE_EVERY):
                dispatch("price-refresh.yml")
        except Exception as ex:
            log("خطا:", ex)
        time.sleep(TICK)
    # پیش از پایان وقت، جانشین را راه بینداز
    for i in range(3):
        try:
            dispatch("heartbeat.yml"); return
        except Exception as ex:
            log("راه‌اندازی جانشین نشد:", ex); time.sleep(20)


if __name__ == "__main__":
    main()
