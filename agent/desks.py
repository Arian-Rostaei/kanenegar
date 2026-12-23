"""میزهای تخصصی کانه‌نگار: هر دسته یک گزارشگر هوشمند با نام ایرانی و تخصص خودش."""

DESKS = {
    "stocks": {"name": "آذر", "fa": "سهام معدنی ایران و آمریکا", "focus": "mining and metals stocks on the Tehran Stock Exchange (فملی، فولاد، کچاد، فخوز، ومعادن، کگل) and US exchanges (Freeport, Newmont, Southern Copper, Alcoa, Cleveland-Cliffs, MP Materials), earnings, share moves and valuations", "kw": ['stock', 'shares', 'earnings', 'NYSE', 'Nasdaq']},
    "precious": {"name": "زرین", "fa": "طلا و فلزات گران‌بها", "focus": "gold, silver, platinum group metals, central-bank buying, bullion, ETFs", "kw": ['gold', 'silver', 'platinum', 'palladium', 'bullion']},
    "battery": {"name": "مهرزاد", "fa": "باتری و لیتیم", "focus": "lithium, nickel, cobalt, graphite, manganese and the EV battery supply chain", "kw": ['lithium', 'cobalt', 'graphite', 'battery', 'nickel']},
    "rare": {"name": "شهبانو", "fa": "عناصر کمیاب", "focus": "rare earths, tungsten, antimony, gallium, germanium, critical-minerals policy", "kw": ['rare earth', 'tungsten', 'antimony', 'gallium', 'germanium']},
    "iron": {"name": "پولاد", "fa": "مس، آهن و فولاد", "focus": "copper, porphyry deposits, smelting, iron ore, steel, coking coal, aluminium, zinc and base-metal industry", "kw": ['copper', 'iron ore', 'steel', 'smelter', 'Codelco', 'aluminium', 'aluminum', 'zinc']},
    "geo": {"name": "کوهیار", "fa": "زمین‌شناسی و علم", "focus": "geology, earthquakes, volcanoes, mineral exploration science and earth-science research", "kw": ['earthquake', 'volcano', 'geolog', 'fault', 'mineral']},
    "market": {"name": "تیرداد", "fa": "بازار", "focus": "metal prices, commodity markets, futures, mining stocks and M&A", "kw": ['price', 'futures', 'stocks', 'shares', 'deal']},
    "industry": {"name": "کاوه", "fa": "صنعت معدن", "focus": "mine operations, production, projects, permits, equipment, safety and labour", "kw": ['mine', 'production', 'project', 'drill', 'permit']},
    "politics": {"name": "داریوش", "fa": "سیاست و مقررات", "focus": "mining law, royalties, taxes, licences, nationalisation and government policy", "kw": ['royalt', 'tax', 'licen', 'ban', 'policy']},
    "defense": {"name": "سپهر", "fa": "دفاع و ژئوپلیتیک", "focus": "strategic minerals, sanctions, export controls, conflict and resource geopolitics", "kw": ['sanction', 'export control', 'military', 'defense', 'strategic']},
    "analysis": {"name": "فرزان", "fa": "تحلیل", "focus": "bank and analyst forecasts, outlooks and long-form market analysis", "kw": ['forecast', 'outlook', 'analyst', 'expects', 'report']},
}


def guess(title, summary=""):
    """حدس دستهٔ خبر پیش از ترجمه، فقط برای پخش سهم بین میزها."""
    t = (title + " " + summary).lower()
    best, score = "industry", 0
    for k, d in DESKS.items():
        s = sum(2 if w.lower() in title.lower() else 1 for w in d["kw"] if w.lower() in t)
        if s > score:
            best, score = k, s
    return best


def persona(cat):
    d = DESKS.get(cat)
    if not d:
        return ""
    return (f"تو «{d['name']}»، گزارشگر هوشمند و کارشناس میز {d['fa']} در کانه‌نگار هستی و در این حوزه تخصص داری: "
            f"{d['focus']}. اصطلاحات تخصصی را دقیق و یکدست به فارسی برگردان و نکتهٔ مهم برای خوانندهٔ این حوزه را برجسته کن. ")
