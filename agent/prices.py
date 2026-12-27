#!/usr/bin/env python3
"""فقط قیمت و تاریخچهٔ فلزات. به هیچ فایل مقاله‌ای دست نمی‌زند."""
import csv
import io
import json
import re
import urllib.request
import datetime as dt
from pathlib import Path

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")
ROOT = Path(__file__).resolve().parent.parent
PRICES = ROOT / "data" / "prices-live.js"
HISTORY = ROOT / "data" / "market-history.js"

YAHOO = {"Au": "GC=F", "Ag": "SI=F", "Pt": "PL=F", "Pd": "PA=F",
         "Cu": "HG=F", "Ni": "NI=F", "Zn": "ZNC=F", "Al": "ALI=F", "Fe": "TIO=F"}
STOOQ = {"Au": "xauusd", "Ag": "xagusd", "Pt": "xptusd", "Pd": "xpdusd"}
GOLDAPI = {"Au": "XAU", "Ag": "XAG", "Pt": "XPT", "Pd": "XPD"}
# قیمت رسمی سه‌ماههٔ بورس فلزات لندن (LME، مرجع خبرگزاری‌ها) از Westmetall؛ برای روی و آلومینیوم مرجع اصلی است
WESTMETALL = {"Zn": "LME_Zn_cash", "Al": "LME_Al_cash"}
STALE_DAYS = 10   # قیمتی که قدیمی‌تر از این باشد کنار گذاشته می‌شود


def _req(u):
    return urllib.request.Request(u, headers={"User-Agent": UA, "Accept": "*/*"})


def jget(u):
    with urllib.request.urlopen(_req(u), timeout=25) as r:
        return json.loads(r.read().decode())


def yahoo(sym):
    d = jget("https://query1.finance.yahoo.com/v8/finance/chart/" + sym + "?range=1y&interval=1d")
    res = d["chart"]["result"][0]
    ts = res.get("timestamp") or []
    cl = (res.get("indicators", {}).get("quote", [{}]) or [{}])[0].get("close") or []
    t, p = [], []
    for i, c in enumerate(cl):
        if c is None or i >= len(ts):
            continue
        t.append(dt.datetime.utcfromtimestamp(ts[i]).strftime("%Y-%m-%d"))
        p.append(round(float(c), 2))
    meta = res.get("meta") or {}
    age = (dt.datetime.utcnow() - dt.datetime.utcfromtimestamp(meta.get("regularMarketTime") or 0)).days
    last = meta.get("regularMarketPrice")
    last = round(float(last), 2) if last is not None and age <= STALE_DAYS else None
    if last is None and t and (dt.datetime.utcnow() - dt.datetime.strptime(t[-1], "%Y-%m-%d")).days <= STALE_DAYS:
        last = p[-1]   # قیمت متا کهنه بود؛ آخرین قیمت بسته‌شدن تازه را بردار
    if t and (dt.datetime.utcnow() - dt.datetime.strptime(t[-1], "%Y-%m-%d")).days > STALE_DAYS:
        return None, None   # قرارداد منقضی یا بی‌معامله؛ کل داده کهنه است
    return last, ({"t": t, "p": p} if t else None)


MONTHS = {m: i for i, m in enumerate(["january", "february", "march", "april", "may", "june", "july",
                                      "august", "september", "october", "november", "december"], 1)}


def westmetall(field):
    """جدول قیمت نقدی LME؛ (آخرین قیمت، تاریخچهٔ یک‌ساله)."""
    with urllib.request.urlopen(_req("https://www.westmetall.com/en/markdaten.php?action=table&field=" + field),
                                timeout=25) as r:
        page = r.read().decode("utf-8", "ignore")
    pts = []
    for row in re.findall(r"<tr>(.*?)</tr>", page, re.S):
        cells = [re.sub(r"<[^>]+>", "", c).strip() for c in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)]
        if len(cells) < 3: continue
        m = re.match(r"(\d{1,2})\.\s*([A-Za-z]+)\s+(\d{4})", cells[0])
        if not m or m.group(2).lower() not in MONTHS: continue
        try:
            d = dt.date(int(m.group(3)), MONTHS[m.group(2).lower()], int(m.group(1)))
            pts.append((d, round(float(cells[2].replace(",", "")), 2)))
        except ValueError:
            continue
    pts = sorted(set(pts))
    since = dt.date.today() - dt.timedelta(days=366)
    pts = [x for x in pts if x[0] >= since]
    if not pts or (dt.date.today() - pts[-1][0]).days > STALE_DAYS:
        return None, None
    return pts[-1][1], {"t": [d.isoformat() for d, _ in pts], "p": [v for _, v in pts]}


def stooq_hist(pair):
    with urllib.request.urlopen(_req("https://stooq.com/q/d/l/?s=" + pair + "&i=d"), timeout=25) as r:
        rows = list(csv.reader(io.StringIO(r.read().decode())))
    t, p = [], []
    for row in rows[1:]:
        if len(row) >= 5:
            try:
                t.append(row[0]); p.append(round(float(row[4]), 2))
            except ValueError:
                pass
    return {"t": t, "p": p} if t else None


def stooq_last(pair):
    with urllib.request.urlopen(_req("https://stooq.com/q/l/?s=" + pair + "&f=sd2t2ohlcv&h&e=csv"),
                                timeout=25) as r:
        rows = list(csv.reader(io.StringIO(r.read().decode())))
    if len(rows) >= 2 and len(rows[1]) > 6:
        return round(float(rows[1][6]), 2)
    return None


def old_history():
    if not HISTORY.exists():
        return {}
    try:
        m = re.search(r"window\.MARKET_HISTORY = (\{.*\});", HISTORY.read_text(encoding="utf-8"), re.S)
        return json.loads(m.group(1)) if m else {}
    except Exception:
        return {}


def main():
    now = dt.datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
    prices, hist, old = {}, {}, old_history()
    gp = None
    try:
        it = (jget("https://data-asg.goldprice.org/dbXRates/USD").get("items") or [{}])[0]
        gp = {"Au": it.get("xauPrice"), "Ag": it.get("xagPrice")}
    except Exception as e:
        print("goldprice:", str(e)[:70])

    for sym, ys in YAHOO.items():
        last, h = None, None
        if sym in WESTMETALL:
            try:
                last, h = westmetall(WESTMETALL[sym])
                if h: hist[sym] = h
                print(f"{sym}: westmetall (LME) ok" if last else f"{sym}: westmetall stale")
            except Exception as e:
                print(f"{sym}: westmetall fail {str(e)[:60]}")
        try:
            if last is None:
                last, h = yahoo(ys)
            if h:
                hist[sym] = h
            print(f"{sym}: yahoo ok")
        except Exception as e:
            print(f"{sym}: yahoo fail {str(e)[:60]}")
        if sym in GOLDAPI and last is None:
            try:
                d = jget("https://api.gold-api.com/price/" + GOLDAPI[sym])
                if d.get("price") is not None:
                    last = round(float(d["price"]), 2)
                    print(f"{sym}: gold-api ok")
            except Exception as e:
                print(f"{sym}: gold-api fail {str(e)[:60]}")
        if sym in STOOQ:
            if last is None and gp and gp.get(sym):
                last = round(float(gp[sym]), 2)
            if last is None:
                try:
                    last = stooq_last(STOOQ[sym])
                except Exception:
                    last = None
            if not hist.get(sym):
                try:
                    h = stooq_hist(STOOQ[sym])
                    if h:
                        hist[sym] = h
                        print(f"{sym}: stooq hist ok")
                except Exception as e:
                    print(f"{sym}: stooq fail {str(e)[:60]}")
        if last is not None:
            prices[sym] = {"price": last, "src": "بازار جهانی", "ts": now}
        if not hist.get(sym) and old.get(sym):
            hist[sym] = old[sym]

    PRICES.write_text("window.LIVE_PRICES = " + json.dumps(prices) + ";\n", encoding="utf-8")
    HISTORY.write_text("window.MARKET_HISTORY = " + json.dumps(hist) + ";\n", encoding="utf-8")
    print(f"✅ {len(prices)} قیمت، {len(hist)} تاریخچه")


if __name__ == "__main__":
    main()
