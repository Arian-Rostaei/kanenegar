# منابع خبری کانه‌نگار.
# kind: news = خبر عادی | analysis = تحلیل و پیش‌بینی بانک‌ها و نهادها
# type: rss = فید مستقیم رسانه | gnews = جست‌وجوی گوگل‌نیوز (نام رسانهٔ واقعی از انتهای تیتر خوانده می‌شود)
# cap: سقف خبر از این منبع در هر اجرا (پیش‌فرض MAX_PER_SOURCE)

GN = "https://news.google.com/rss/search?hl=en-US&gl=US&ceid=US:en&q="

FEEDS = [
    # --- تحلیل بانک‌ها و نهادها (اولویت اول) ---
    {"name": "Google News", "type": "gnews", "kind": "analysis",
     "url": GN + "(%22J.P.+Morgan%22+OR+JPMorgan+OR+%22Goldman+Sachs%22+OR+Citi+OR+%22Morgan+Stanley%22"
                 "+OR+%22Bank+of+America%22+OR+UBS+OR+Macquarie+OR+%22Deutsche+Bank%22+OR+HSBC)"
                 "+(gold+OR+silver+OR+copper+OR+aluminium+OR+nickel+OR+lithium+OR+%22iron+ore%22+OR+metals)"
                 "+(forecast+OR+outlook+OR+target)+when:3d"},
    {"name": "Google News", "type": "gnews", "kind": "analysis",
     "url": GN + "(%22World+Bank%22+OR+%22World+Gold+Council%22+OR+Fitch+OR+BMI+OR+%22Wood+Mackenzie%22"
                 "+OR+%22CRU%22+OR+Fastmarkets+OR+%22Benchmark+Mineral%22+OR+IEA+OR+%22S%26P+Global%22)"
                 "+(gold+OR+copper+OR+lithium+OR+metals+OR+%22critical+minerals%22)+when:5d"},
    {"name": "World Gold Council", "type": "rss", "kind": "analysis", "url": "https://www.gold.org/rss.xml"},
    {"name": "Investing.com", "type": "rss", "kind": "analysis", "url": "https://www.investing.com/rss/news_11.rss"},
    {"name": "MarketWatch", "type": "rss", "kind": "analysis",
     "url": "https://feeds.content.dowjones.io/public/rss/mw_marketpulse"},

    # --- زمین‌شناسی و علوم زمین ---
    {"name": "Phys.org", "type": "rss", "kind": "geo", "cap": 1,
     "url": "https://phys.org/rss-feed/earth-news/earth-sciences/"},
    {"name": "ScienceDaily", "type": "rss", "kind": "geo", "cap": 1,
     "url": "https://www.sciencedaily.com/rss/earth_climate/geology.xml"},
    {"name": "British Geological Survey", "type": "rss", "kind": "geo", "cap": 1, "url": "https://www.bgs.ac.uk/feed/"},
    {"name": "The Conversation", "type": "rss", "kind": "geo", "cap": 1,
     "url": "https://theconversation.com/global/topics/geology-1201/articles.atom"},
    {"name": "Google News", "type": "gnews", "kind": "geo",
     "url": GN + "(geologists+OR+geological+OR+%22mineral+deposit%22+OR+%22ore+deposit%22+OR+USGS)"
                 "+(discovery+OR+study+OR+survey+OR+deposit)+when:4d"},

    # --- رسانه‌های تخصصی معدن ---
    {"name": "MINING.COM", "type": "rss", "kind": "news", "cap": 2, "url": "https://www.mining.com/feed/"},
    {"name": "Mining Technology", "type": "rss", "kind": "news", "url": "https://www.mining-technology.com/feed/"},
    {"name": "The Northern Miner", "type": "rss", "kind": "news", "url": "https://www.northernminer.com/feed/"},
    {"name": "Resource World", "type": "rss", "kind": "news", "cap": 1, "url": "https://www.resourceworld.com/feed/"},
    {"name": "International Mining", "type": "rss", "kind": "news", "url": "https://im-mining.com/feed/"},

    # --- جست‌وجوی موضوعی ---
    {"name": "Google News", "type": "gnews", "kind": "news",
     "url": GN + "mining+OR+mine+OR+%22iron+ore%22+OR+%22open-pit%22+when:2d"},
    {"name": "Google News", "type": "gnews", "kind": "news",
     "url": GN + "copper+OR+nickel+OR+lithium+OR+cobalt+OR+%22rare+earth%22+when:2d"},
    {"name": "Google News", "type": "gnews", "kind": "news",
     "url": GN + "%22gold+price%22+OR+%22silver+price%22+OR+%22precious+metals%22+when:2d"},
    {"name": "Google News", "type": "gnews", "kind": "news",
     "url": GN + "(%22critical+minerals%22+OR+%22rare+earths%22)+(defense+OR+military+OR+export+controls)+when:3d"},
    {"name": "Google News", "type": "gnews", "kind": "news",
     "url": GN + "(lithium+OR+graphite+OR+cobalt)+(battery+OR+EV)+supply+when:3d"},

    # --- تنوع منطقه‌ای و موضوعی ---
    {"name": "Google News", "type": "gnews", "kind": "news", "region": True, "feed_cap": 2,
     "url": GN + "(mining+OR+copper+OR+gold+OR+cobalt)+(Africa+OR+Congo+OR+Zambia+OR+Ghana+OR+Mali+OR+%22South+Africa%22)+when:3d"},
    {"name": "Google News", "type": "gnews", "kind": "news", "region": True,
     "url": GN + "(mining+OR+copper+OR+uranium+OR+%22rare+earth%22)+(Saudi+OR+Turkey+OR+Iran+OR+Pakistan+OR+Oman)+when:4d"},
    # آسیای میانه: انگلیسی و روسی، با اولویت بالاتر
    {"name": "Google News", "type": "gnews", "kind": "news", "region": True, "feed_cap": 2, "prio": 1.5,
     "url": GN + "(mining+OR+copper+OR+uranium+OR+gold+OR+tungsten+OR+%22rare+earth%22+OR+deposit)+(Kazakhstan+OR+Uzbekistan+OR+Kyrgyzstan+OR+Tajikistan+OR+Turkmenistan+OR+Mongolia)+when:5d"},
    {"name": "Google News", "type": "gnews", "kind": "news", "region": True, "feed_cap": 1, "prio": 1.5,
     "url": "https://news.google.com/rss/search?q=(%D1%80%D1%83%D0%B4%D0%BD%D0%B8%D0%BA+OR+%D0%BC%D0%B5%D0%B4%D1%8C+OR+%D1%83%D1%80%D0%B0%D0%BD+OR+%D0%B2%D0%BE%D0%BB%D1%8C%D1%84%D1%80%D0%B0%D0%BC+OR+%22%D0%BC%D0%B5%D1%81%D1%82%D0%BE%D1%80%D0%BE%D0%B6%D0%B4%D0%B5%D0%BD%D0%B8%D0%B5+%D0%B7%D0%BE%D0%BB%D0%BE%D1%82%D0%B0%22+OR+%D0%BD%D0%B5%D0%B4%D1%80%D0%BE%D0%BF%D0%BE%D0%BB%D1%8C%D0%B7%D0%BE%D0%B2%D0%B0%D0%BD%D0%B8%D0%B5)+(%D0%9A%D0%B0%D0%B7%D0%B0%D1%85%D1%81%D1%82%D0%B0%D0%BD+OR+%D0%A3%D0%B7%D0%B1%D0%B5%D0%BA%D0%B8%D1%81%D1%82%D0%B0%D0%BD+OR+%D0%9A%D1%8B%D1%80%D0%B3%D1%8B%D0%B7%D1%81%D1%82%D0%B0%D0%BD+OR+%D0%A2%D0%B0%D0%B4%D0%B6%D0%B8%D0%BA%D0%B8%D1%81%D1%82%D0%B0%D0%BD)+when:5d&hl=ru&gl=KZ&ceid=KZ:ru"},
    {"name": "Google News", "type": "gnews", "kind": "news", "region": True,
     "url": GN + "(mining+OR+copper+OR+lithium)+(Chile+OR+Peru+OR+Argentina+OR+Brazil+OR+Mexico)+when:3d"},
    {"name": "Google News", "type": "gnews", "kind": "news", "region": True,
     "url": GN + "(%22iron+ore%22+OR+steel+OR+aluminium+OR+aluminum+OR+zinc+OR+nickel)+(price+OR+output+OR+demand+OR+China)+when:2d"},


    # --- میز سهام معدنی ایران و آمریکا (آذر) ---
    {"name": "بورس‌نیوز", "type": "rss", "kind": "news", "region": True, "feed_cap": 2, "prio": 1.4,
     "desk": "stocks", "fa": True, "url": "https://www.boursenews.ir/fa/rss/allnews"},
    {"name": "Google News", "type": "gnews", "kind": "news", "region": True, "feed_cap": 1, "prio": 1.4, "desk": "stocks",
     "url": GN + "(%22Freeport-McMoRan%22+OR+Newmont+OR+%22Southern+Copper%22+OR+Alcoa+OR+%22Cleveland-Cliffs%22+OR+%22MP+Materials%22+OR+Albemarle+OR+%22Barrick+Mining%22)+(stock+OR+shares)+when:2d"},

    # --- میزهای تخصصی (برای اینکه هر بخش خبر داشته باشد) ---
    {"name": "Google News", "type": "gnews", "kind": "news", "region": True, "feed_cap": 1, "prio": 2.2,
     "url": GN + "(%22rare+earth%22+OR+tungsten+OR+antimony+OR+gallium+OR+germanium)+when:3d"},
    {"name": "Google News", "type": "gnews", "kind": "news", "region": True, "feed_cap": 1, "prio": 2.2,
     "url": GN + "(lithium+OR+cobalt+OR+graphite+OR+nickel)+(mine+OR+project+OR+price)+when:3d"},
    {"name": "Google News", "type": "gnews", "kind": "news", "region": True, "feed_cap": 1, "prio": 2.2,
     "url": GN + "(mining+law+OR+mining+royalty+OR+mining+licence+OR+mining+code)+when:4d"},
    {"name": "Google News", "type": "gnews", "kind": "news", "region": True, "feed_cap": 1, "prio": 2.2,
     "url": GN + "(silver+OR+platinum+OR+palladium)+(price+OR+mine+OR+demand)+when:3d"},
    # رسانه‌های تخصصی که RSS مستقیم ندارند یا مسدودند
    {"name": "Google News", "type": "gnews", "kind": "news", "region": True, "feed_cap": 2, "prio": 2.5,
     "url": GN + "(site:mining-technology.com+OR+site:mining-journal.com+OR+site:miningweekly.com+OR+site:kitco.com+OR+site:bnamericas.com+OR+site:fastmarkets.com)+when:3d"},

    # --- آسیا و آسیای شرقی ---
    {"name": "Google News", "type": "gnews", "kind": "news",
     "url": "https://news.google.com/rss/search?q=(mining+OR+metals+OR+copper+OR+gold)+when:2d&hl=en-SG&gl=SG&ceid=SG:en"},
    {"name": "Google News", "type": "gnews", "kind": "news",
     "url": "https://news.google.com/rss/search?q=(mining+OR+%22rare+earth%22+OR+lithium)+when:2d&hl=en-AU&gl=AU&ceid=AU:en"},
    {"name": "Nikkei Asia", "type": "rss", "kind": "news", "url": "https://asia.nikkei.com/rss/feed/nar"},
    {"name": "SCMP", "type": "rss", "kind": "news", "url": "https://www.scmp.com/rss/2/feed"},
    {"name": "Yonhap", "type": "rss", "kind": "news", "url": "https://en.yna.co.kr/RSS/news.xml"},
    {"name": "Asia Times", "type": "rss", "kind": "news", "url": "https://asiatimes.com/feed/"},

    # --- جهانی ---
    {"name": "BBC Business", "type": "rss", "kind": "news", "url": "https://feeds.bbci.co.uk/news/business/rss.xml"},
    {"name": "The Guardian", "type": "rss", "kind": "news", "url": "https://www.theguardian.com/uk/business/rss"},
    {"name": "Al Jazeera", "type": "rss", "kind": "news", "url": "https://www.aljazeera.com/xml/rss/all.xml"},
    {"name": "CNBC", "type": "rss", "kind": "news",
     "url": "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=20910258"},
]

# اسم یکدست برای رسانه‌هایی که با چند املا می‌آیند
SOURCE_ALIASES = {
    "mining.com": "MINING.COM", "mining com": "MINING.COM", "www.mining.com": "MINING.COM",
    "reuters.com": "Reuters", "jp morgan": "J.P. Morgan", "jpmorgan": "J.P. Morgan",
    "investing.com": "Investing.com", "yahoo finance uk": "Yahoo Finance",
    "scmp": "SCMP", "south china morning post": "SCMP",
}

# اسم‌هایی که عنوان صفحه‌اند نه نام رسانه؛ در این حالت نام از دامنه ساخته می‌شود
GENERIC_SOURCE = ("breaking news", "latest news", "home", "news", "homepage", "google news")

# دامنه‌هایی که پشت دیوار پرداخت‌اند یا متن نمی‌دهند
SKIP_DOMAINS = ("wsj.com", "ft.com", "bloomberg.com", "barrons.com", "economist.com", "seekingalpha.com", "tradingview.com")

# خبرهایی که با وجود کلیدواژهٔ معدنی، ربطی به معدن ندارند (سرقت، جواهرفروشی، مین دریایی، اسکی، ...)
NEG_WORDS = ["fencer", "fencing", "sponsor", "won gold", "wins gold", "gold medal", "bank account", "children", "футбол", "чемпион", "bank deposit", "slalom", "judo", "medal", "tournament", "championship", "olympic", "call of duty", "gaming", "theft", "thieves", "stolen", "steal", "robbery", "robbed", "knifepoint", "jewelry", "jewellery",
             "jeweller", "ski", "skiing", "halfpipe", "resort", "tanker", "naval mine", "sea mine", "landmine",
             "land mine", "minefield", "obituary", "passed away", "bitcoin", "crypto", "cryptocurrency",
             "olympic", "medal", "football", "soccer", "gold medal", "golden globe",
             "enriched uranium", "enrichment", "nuclear deal", "nuclear talks", "pork", "restaurant", "recipe", "wedding", "horoscope",
             "nfl", "nba", "mlb", "nhl", "quarterback", "touchdown", "head coach", "playoff", "police officer", "world record",
             "pull-up", "push-up", "k-pop", "kpop", "bulgari", "cartier", "tiffany", "fashion", "pop-up", "red carpet", "celebrity",
             "actor", "actress", "singer", "album", "travel", "tourism", "hotel", "hilton", "e-bike", "youtuber", "youtubers",
             "gold coast", "golden state", "gold cup", "hotpot"]

# زمین‌شناسیِ مرتبط با معدن و منابع (نه زلزله و آتش‌فشان و یخ قطبی)
ECON_GEO = ["ore", "deposit", "deposits", "mineral", "minerals", "critical minerals", "lithium", "rare earth",
            "rare earths", "copper", "gold", "silver", "nickel", "cobalt", "uranium", "graphite", "natural hydrogen",
            "geothermal", "mining", "mine", "mines", "exploration", "geochemical", "metal", "metals", "helium",
            "tungsten", "antimony", "gallium", "germanium", "potash", "phosphate", "iron"]

# خبرهای تحلیلی باید یکی از این کلیدواژه‌ها را داشته باشند
ANALYSIS_WORDS = ["forecast", "outlook", "target", "expects", "sees", "predict", "projection",
                  "upgrade", "downgrade", "raises", "cuts", "deficit", "surplus", "2027", "2028"]

GEO_WORDS = ["geology", "geological", "geologist", "geologists", "geoscience", "mineral", "minerals",
             "deposit", "deposits", "ore", "crust", "mantle", "magma", "volcano", "volcanic", "earthquake",
             "earthquakes", "seismic", "tectonic", "fault", "rock", "rocks", "sediment", "sediments", "basin",
             "lithium", "rare earth", "rare earths", "natural hydrogen", "groundwater", "usgs", "critical minerals",
             "metal", "metals", "copper", "gold", "fossil", "plate", "eruption", "landslide"]

KEYWORDS = ["рудник", "руда", "медь", "медн", "уран", "вольфрам", "золот", "месторождени", "недропользова", "горнодобыв", "ГМК", "редкоземель", "литий",
    "copper", "gold", "silver", "lithium", "iron ore", "nickel", "cobalt", "zinc",
    "aluminum", "aluminium", "uranium", "rare earth", "rare-earth", "critical mineral",
    "battery metal", "graphite", "manganese", "tungsten", "palladium", "platinum",
    "mine", "mining", "miner", "deposit", "exploration", "drill", "geolog",
    "concentrate", "smelter", "refinery", "tailings", "open-pit", "underground",
    "LME", "BHP", "Rio Tinto", "Glencore", "Freeport", "Codelco", "Vale",
    "First Quantum", "Teck", "Newmont", "Barrick", "Albemarle", "SQM",
    "Grasberg", "Kamoa", "Simandou", "Escondida", "Cobre Panama", "Thacker Pass",
    "metals", "bullion", "steel", "mineral", "coal", "potash", "gallium", "germanium", "antimony", "seabed mining",
]
