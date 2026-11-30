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
    last = (res.get("meta") or {}).get("regularMarketPrice")
    last = round(float(last), 2) if last is not None else (p[-1] if p else None)
    return last, ({"t": t, "p": p} if t else None)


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
        try:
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
