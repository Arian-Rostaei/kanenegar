#!/usr/bin/env python3
"""یک‌بار-مصرف و بی‌خطر برای اجرای دوباره: خبرهایی که لینک منبعشان به گوگل/آیکون اشاره می‌کند حذف می‌شوند.
اسم رسانه‌ها هم یکدست می‌شود (مثلاً Mining.com → MINING.COM)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import pipeline
import extract

arts = pipeline.load_archive()
keep, bad = [], 0
for a in arts:
    url = (a.get("src") or {}).get("url", "")
    if not url or extract.is_google(url):
        bad += 1
        continue
    name = pipeline.clean_source(a.get("source", ""), url)
    a["source"] = name
    a.setdefault("src", {})["name"] = name
    keep.append(a)
if bad or keep != arts:
    pipeline.save(keep)
print(f"[purge] حذف شد: {bad} | باقی ماند: {len(keep)}")
