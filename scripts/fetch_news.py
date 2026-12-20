#!/usr/bin/env python3
"""
ONENEX POWER MEDIA WORKS — 100% Copyright-Safe + Gemini AI Trilingual News Engine
- Reads GEMINI_API_KEY securely from environment / GitHub Secrets (NEVER hardcoded in code)
- Fetches legitimate RSS headlines in EN, TE, HI
- Reuses already-rewritten stories from existing news-live.json (saves 70%+ API quota)
- Uses Gemini 2.5 Flash to rewrite fresh items into 100% original 3-paragraph reports
- Uses ONLY 100% Royalty-Free commercial-safe photography (zero third-party photo hotlinking)
"""

import html
import json
import os
import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta

IST = timezone(timedelta(hours=5, minutes=30))
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_FILE = os.path.join(ROOT_DIR, "news-live.json")

# 100% Royalty-Free Topic-Matched Editorial Photos (NO random tourist monuments!)
# When no specific topic matches, falls back to Onenex's own studio visual (assets/onair-banner.jpg)
TOPIC_PHOTOS = {
    "court": "https://images.unsplash.com/photo-1589829545856-d10d557cf95f?auto=format&fit=crop&w=1000&q=80",
    "police": "https://images.unsplash.com/photo-1453873531674-2151bcd01707?auto=format&fit=crop&w=1000&q=80",
    "politics": "https://images.unsplash.com/photo-1532375810709-75b1da00537c?auto=format&fit=crop&w=1000&q=80",
    "finance": "https://images.unsplash.com/photo-1611974789855-9c2a0a7236a3?auto=format&fit=crop&w=1000&q=80",
    "gold": "https://images.unsplash.com/photo-1610375461246-83df859d849d?auto=format&fit=crop&w=1000&q=80",
    "tech": "https://images.unsplash.com/photo-1518770660439-4636190af475?auto=format&fit=crop&w=1000&q=80",
    "infrastructure": "https://images.unsplash.com/photo-1519003722824-194d4455a60c?auto=format&fit=crop&w=1000&q=80",
    "cricket": "https://images.unsplash.com/photo-1531415074968-036ba1b575da?auto=format&fit=crop&w=1000&q=80",
    "sports": "https://images.unsplash.com/photo-1540747913346-19e32dc3e97e?auto=format&fit=crop&w=1000&q=80",
    "diplomacy": "https://images.unsplash.com/photo-1526778548025-fa2f459cd5c1?auto=format&fit=crop&w=1000&q=80",
    "defense": "https://images.unsplash.com/photo-1540962351504-03099e0a754b?auto=format&fit=crop&w=1000&q=80",
    "education": "https://images.unsplash.com/photo-1523050854058-8df90110c9f1?auto=format&fit=crop&w=1000&q=80",
    "health": "https://images.unsplash.com/photo-1519494026892-80bbd2d6fd0d?auto=format&fit=crop&w=1000&q=80",
    "agriculture": "https://images.unsplash.com/photo-1500382017468-9049fed747ef?auto=format&fit=crop&w=1000&q=80",
    "energy": "https://images.unsplash.com/photo-1509391366360-2e959784a276?auto=format&fit=crop&w=1000&q=80",
    "temple": "https://images.unsplash.com/photo-1582510003544-4d00b7f74220?auto=format&fit=crop&w=1000&q=80",
    "cinema": "https://images.unsplash.com/photo-1489599849927-2ee91cede3ba?auto=format&fit=crop&w=1000&q=80",
    "weather": "https://images.unsplash.com/photo-1504608524841-42fe6f032b4b?auto=format&fit=crop&w=1000&q=80",
    "studio": "assets/onair-banner.jpg"
}

TOPIC_KEYWORDS = [
    ("police", ["police", "constable", "acp", "dgp", "arrest", "fir", "scam", "fraud", "crime", "murder", "suicide", "remand", "raid", "explosion", "case", "కానిస్టేబుల్", "ఏసీపీ", "పోలీస్", "పోలీసు", "అరెస్ట్", "కేసు", "ఆత్మహత్య", "రిమాండ్", "హత్య", "నేరం", "దాడి", "విచారణ", "దర్యాప్తు", "అట్రాసిటీ", "पुलिस", "गिरफ्तार", "केस", "हत्या", "जांच", "हमला", "धमाका"]),
    ("court", ["court", "judge", "bail", "supreme", "high court", "legal", "verdict", "కోర్టు", "న్యాయస్థానం", "బెయిల్", "తీర్పు", "कोर्ट", "जमानत", "अदालत", "सुप्रीम"]),
    ("gold", ["gold", "silver", "bullion", "బంగారం", "వెండి", "सोना", "चांदी"]),
    ("finance", ["stock", "sensex", "nifty", "budget", "tax", "bank", "rbi", "rupee", "economy", "crore", "బడ్జెట్", "బ్యాంక్", "రూపాయి", "స్టాక్", "बजट", "बैंक", "शेयर", "रुपया"]),
    ("cricket", ["cricket", "ipl", "bcci", "wicket", "odi", "t20", "test match", "క్రికెట్", "ఐపీఎల్", "మ్యాచ్", "क्रिकेट", "मैच", "विकेट"]),
    ("tech", ["ai ", "tech", "data", "cyber", "semiconductor", "startup", "isro", "space", "digital", "ఏఐ", "టెక్", "డిజిటల్", "సైబర్", "एआई", "टेक", "डिजिटल", "इसरो"]),
    ("infrastructure", ["highway", "metro", "rail", "train", "airport", "bridge", "port", "రైలు", "మెట్రో", "హైవే", "రోడ్డు", "रेल", "मेट्रो", "हाईवे", "एयरपोर्ट"]),
    ("education", ["exam", "school", "college", "student", "university", "ssc", "upsc", "విద్యార్థి", "పరీక్ష", "స్కూల్", "కాలేజీ", "छात्र", "परीक्षा", "स्कूल"]),
    ("health", ["hospital", "doctor", "health", "vaccine", "medical", "ఆసుపత్రి", "వైద్య", "ఆరోగ్య", "अस्पताल", "डॉक्टर", "स्वास्थ्य"]),
    ("agriculture", ["farmer", "crop", "irrigation", "polavaram", "dam", "రైతు", "పంట", "పోలవరం", "किसान", "फसल", "सिंचाई"]),
    ("energy", ["solar", "power", "electricity", "oil", "petrol", "diesel", "విద్యుత్", "సోలార్", "పెట్రోల్", "बिजली", "सोलर", "पेट्रोल"]),
    ("temple", ["temple", "tirumala", "tirupati", "ayodhya", "festival", "తిరుమల", "ఆలయం", "ఉత్సవం", "मंदिर", "अयोध्या", "तिरुपति"]),
    ("defense", ["army", "navy", "air force", "border", "missile", "defense", "సైన్యం", "రక్షణ", "సరిహద్దు", "सेना", "रक्षा", "सीमा"]),
    ("weather", ["rain", "cyclone", "flood", "cold", "weather", "వర్షం", "తుపాను", "చలి", "వాతావరణం", "बारिश", "मौसम", "तूफान"]),
    ("cinema", ["film", "movie", "actor", "cinema", "box office", "సినిమా", "హీరో", "చిత్రం", "फिल्म", "सिनेमा", "बॉक्स ऑफिस"]),
    ("diplomacy", ["summit", "treaty", "un ", "nato", "president", "foreign", "embassy", "సదస్సు", "అధ్యక్షుడు", "విదేశాంగ", "शिखर", "राष्ट्रपति", "विदेश"])
]

ROYALTY_FREE_PHOTOS = {
    "politics": [TOPIC_PHOTOS["studio"]],
    "andhra": [TOPIC_PHOTOS["studio"]],
    "telangana": [TOPIC_PHOTOS["studio"]],
    "world": [TOPIC_PHOTOS["diplomacy"]],
    "business": [TOPIC_PHOTOS["finance"]],
    "sports": [TOPIC_PHOTOS["cricket"], TOPIC_PHOTOS["sports"]]
}

RSS_BY_LANG = {
    "en": [
        {"name": "National Desk", "url": "https://news.google.com/rss/headlines/section/topic/NATION?hl=en-IN&gl=IN&ceid=IN:en", "category": "politics", "scope": "india", "accent": "#ea580c", "limit": 5},
        {"name": "Andhra Pradesh", "url": "https://news.google.com/rss/search?q=Andhra+Pradesh+OR+Amaravati+OR+Visakhapatnam&hl=en-IN&gl=IN&ceid=IN:en", "category": "andhra", "scope": "india", "default_state": "AP", "accent": "#0b3d91", "limit": 4},
        {"name": "Telangana", "url": "https://news.google.com/rss/search?q=Telangana+OR+Hyderabad&hl=en-IN&gl=IN&ceid=IN:en", "category": "telangana", "scope": "india", "default_state": "TG", "accent": "#15803d", "limit": 4},
        {"name": "World Desk", "url": "https://news.google.com/rss/headlines/section/topic/WORLD?hl=en-IN&gl=IN&ceid=IN:en", "category": "world", "scope": "world", "accent": "#1e3a8a", "limit": 4},
        {"name": "Business", "url": "https://news.google.com/rss/headlines/section/topic/BUSINESS?hl=en-IN&gl=IN&ceid=IN:en", "category": "business", "scope": "india", "default_state": "MH", "accent": "#0369a1", "limit": 2},
        {"name": "Sports", "url": "https://news.google.com/rss/headlines/section/topic/SPORTS?hl=en-IN&gl=IN&ceid=IN:en", "category": "sports", "scope": "india", "accent": "#7c3aed", "limit": 2}
    ],
    "te": [
        {"name": "జాతీయ వార్తలు", "url": "https://news.google.com/rss/headlines/section/topic/NATION?hl=te&gl=IN&ceid=IN:te", "category": "politics", "scope": "india", "accent": "#ea580c", "limit": 5},
        {"name": "ఆంధ్రప్రదేశ్", "url": "https://news.google.com/rss/search?q=%E0%B0%86%E0%B0%82%E0%B0%A7%E0%B1%8D%E0%B0%B0%E0%B0%AA%E0%B1%8D%E0%B0%B0%E0%B0%A6%E0%B1%87%E0%B0%B6%E0%B1%8D&hl=te&gl=IN&ceid=IN:te", "category": "andhra", "scope": "india", "default_state": "AP", "accent": "#0b3d91", "limit": 4},
        {"name": "తెలంగాణ", "url": "https://news.google.com/rss/search?q=%E0%B0%A4%E0%B1%86%E0%B0%B2%E0%B0%82%E0%B0%97%E0%B0%BE%E0%B0%A3&hl=te&gl=IN&ceid=IN:te", "category": "telangana", "scope": "india", "default_state": "TG", "accent": "#15803d", "limit": 4},
        {"name": "ప్రపంచ వార్తలు", "url": "https://news.google.com/rss/headlines/section/topic/WORLD?hl=te&gl=IN&ceid=IN:te", "category": "world", "scope": "world", "accent": "#1e3a8a", "limit": 4},
        {"name": "బిజినెస్", "url": "https://news.google.com/rss/headlines/section/topic/BUSINESS?hl=te&gl=IN&ceid=IN:te", "category": "business", "scope": "india", "default_state": "MH", "accent": "#0369a1", "limit": 2},
        {"name": "క్రీడలు", "url": "https://news.google.com/rss/headlines/section/topic/SPORTS?hl=te&gl=IN&ceid=IN:te", "category": "sports", "scope": "india", "accent": "#7c3aed", "limit": 2}
    ],
    "hi": [
        {"name": "राष्ट्रीय समाचार", "url": "https://news.google.com/rss/headlines/section/topic/NATION?hl=hi&gl=IN&ceid=IN:hi", "category": "politics", "scope": "india", "accent": "#ea580c", "limit": 5},
        {"name": "आंध्र प्रदेश", "url": "https://news.google.com/rss/search?q=%E0%A4%86%E0%A4%82%E0%A4%A7%E0%A5%8D%E0%A4%B0+%E0%A4%AA%E0%A5%8D%E0%A4%B0%E0%A4%A6%E0%A5%87%E0%A4%B6&hl=hi&gl=IN&ceid=IN:hi", "category": "andhra", "scope": "india", "default_state": "AP", "accent": "#0b3d91", "limit": 3},
        {"name": "तेलंगाना", "url": "https://news.google.com/rss/search?q=%E0%A4%A4%E0%A5%87%E0%A4%B2%E0%A4%82%E0%A4%97%E0%A4%BE%E0%A4%A8%E0%A4%BE&hl=hi&gl=IN&ceid=IN:hi", "category": "telangana", "scope": "india", "default_state": "TG", "accent": "#15803d", "limit": 3},
        {"name": "दुनिया", "url": "https://news.google.com/rss/headlines/section/topic/WORLD?hl=hi&gl=IN&ceid=IN:hi", "category": "world", "scope": "world", "accent": "#1e3a8a", "limit": 4},
        {"name": "बिज़नेस", "url": "https://news.google.com/rss/headlines/section/topic/BUSINESS?hl=hi&gl=IN&ceid=IN:hi", "category": "business", "scope": "india", "default_state": "MH", "accent": "#0369a1", "limit": 2},
        {"name": "खेल", "url": "https://news.google.com/rss/headlines/section/topic/SPORTS?hl=hi&gl=IN&ceid=IN:hi", "category": "sports", "scope": "india", "accent": "#7c3aed", "limit": 2}
    ],
    "or": [
        {"name": "ଓଡ଼ିଶା ଖବର", "url": "https://news.google.com/rss/search?q=%E0%AC%93%E0%AC%A1%E0%AC%BC%E0%AC%BF%E0%AC%B6%E0%AC%BE&hl=or&gl=IN&ceid=IN:or", "category": "politics", "scope": "india", "default_state": "OD", "accent": "#0f766e", "limit": 6},
        {"name": "ଜାତୀୟ ଖବର", "url": "https://news.google.com/rss/headlines/section/topic/NATION?hl=or&gl=IN&ceid=IN:or", "category": "politics", "scope": "india", "default_state": "DL", "accent": "#ea580c", "limit": 5},
        {"name": "ବିଶ୍ୱ ଖବର", "url": "https://news.google.com/rss/headlines/section/topic/WORLD?hl=or&gl=IN&ceid=IN:or", "category": "world", "scope": "world", "accent": "#1e3a8a", "limit": 4},
        {"name": "ବ୍ୟବସାୟ", "url": "https://news.google.com/rss/headlines/section/topic/BUSINESS?hl=or&gl=IN&ceid=IN:or", "category": "business", "scope": "india", "default_state": "OD", "accent": "#0369a1", "limit": 2},
        {"name": "କ୍ରୀଡ଼ା", "url": "https://news.google.com/rss/headlines/section/topic/SPORTS?hl=or&gl=IN&ceid=IN:or", "category": "sports", "scope": "india", "accent": "#7c3aed", "limit": 2}
    ]
}

COUNTRY_KEYWORDS = {
    "usa": ["us ", "usa", "america", "washington", "trump", "అమెరికా", "अमेरिका"],
    "uk": ["uk ", "britain", "london", "బ్రిటన్", "లండన్", "ब्रिटेन"],
    "europe": ["europe", "france", "germany", "ukraine", "యూరప్", "यूरोप"],
    "russia": ["russia", "moscow", "putin", "రష్యా", "रूस"],
    "israel": ["israel", "gaza", "ఇజ్రాయెల్", "इज़राइल"],
    "uae": ["uae", "dubai", "gulf", "దుబాయ్", "యూఏఈ", "दुबई"],
    "china": ["china", "beijing", "చైనా", "चीन"],
    "japan": ["japan", "tokyo", "జపాన్", "जापान"],
    "australia": ["australia", "sydney", "ఆస్ట్రేలియా", "ऑस्ट्रेलिया"],
    "canada": ["canada", "toronto", "కెనడా", "कनाडा"]
}

TAG_MAP = {
    "andhra": {"en": "Andhra Pradesh", "te": "ఆంధ్రప్రదేశ్", "hi": "आंध्र प्रदेश", "or": "ଆନ୍ଧ୍ର ପ୍ରଦେଶ"},
    "telangana": {"en": "Telangana", "te": "తెలంగాణ", "hi": "तेलंगाना", "or": "ତେଲେଙ୍ଗାନା"},
    "world": {"en": "World Desk", "te": "ప్రపంచ వార్తలు", "hi": "दुनिया", "or": "ବିଶ୍ୱ ଖବର"},
    "business": {"en": "Business", "te": "బిజినెస్", "hi": "बिज़नेस", "or": "ବ୍ୟବସାୟ"},
    "sports": {"en": "Sports", "te": "క్రీడలు", "hi": "खेल", "or": "କ୍ରୀଡ଼ା"},
    "politics": {"en": "National", "te": "జాతీయం", "hi": "राष्ट्रीय", "or": "ଜାତୀୟ"}
}


def clean_text(raw: str) -> str:
    if not raw:
        return ""
    text = html.unescape(raw)
    text = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def strip_source_suffix(title: str):
    if " - " in title:
        parts = title.rsplit(" - ", 1)
        if len(parts[1]) <= 45:
            return parts[0].strip(), parts[1].strip()
    return title, ""


def detect_country(text: str) -> str:
    low = " " + text.lower() + " "
    for cid, kws in COUNTRY_KEYWORDS.items():
        if any(k in low for k in kws):
            return cid
    return "usa"


def pick_safe_photo(category: str, idx: int, title: str = "") -> str:
    low = " " + (title or "").lower() + " "
    for topic, kws in TOPIC_KEYWORDS:
        if any(k in low for k in kws):
            return TOPIC_PHOTOS[topic]
    pool = ROYALTY_FREE_PHOTOS.get(category, ROYALTY_FREE_PHOTOS["politics"])
    return pool[idx % len(pool)]


def load_existing_cache():
    """Reuse already AI-tuned stories so we don't spend tokens re-rewriting the same headline."""
    cache = {}
    if not os.path.exists(OUTPUT_FILE):
        return cache
    try:
        with open(OUTPUT_FILE, "r", encoding="utf-8") as f:
            old = json.load(f)
        for lang, arts in (old.get("articlesByLang") or {}).items():
            for a in arts:
                if a.get("aiTuned") and a.get("origKey"):
                    cache[(lang, a["origKey"])] = a
    except Exception:
        pass
    return cache


def tune_lang_batch_with_gemini(lang: str, articles: list, api_key: str):
    """Rewrite up to 12 fresh stories per language into 100% original journalistic reports."""
    if not api_key or not articles:
        return

    fresh = [a for a in articles if not a.get("aiTuned")][:14]
    if not fresh:
        return

    lang_name = {
        "en": "English",
        "te": "natural newspaper Telugu (తెలుగు)",
        "hi": "natural newspaper Hindi (हिन्दी)",
        "or": "natural newspaper Odia (ଓଡ଼ିଆ)"
    }[lang]
    batch = [{"id": a["id"], "headline": a["title"][lang], "source": a["source"]} for a in fresh]
    allowed_topics = ", ".join(TOPIC_PHOTOS.keys())

    prompt = (
        f"You are the Senior News Editor at ONENEX POWER MEDIA WORKS (India). "
        f"Rewrite each news headline below into 100% original, copyright-safe, detailed {lang_name} journalism. "
        f"For each item, produce:\n"
        f"- title: crisp, engaging original news headline in {lang_name}\n"
        f"- summary: 2-sentence sharp factual summary in {lang_name}\n"
        f"- body: 4 rich, well-structured paragraphs separated by \\n\\n in {lang_name} covering background, key context, impact on citizens/nation, and what to watch next (factual, no invented numbers or fake quotes)\n"
        f"- topic: choose the SINGLE best matching photo topic strictly from [{allowed_topics}]\n"
        f"Return ONLY a valid JSON array: "
        f'[{{"id":"...","title":"...","summary":"...","body":"...","topic":"..."}}].\n\n'
        f"INPUT:\n{json.dumps(batch, ensure_ascii=False)}"
    )

    payload = json.dumps({
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseMimeType": "application/json", "temperature": 0.35}
    }).encode("utf-8")

    models_to_try = ["gemini-3.1-flash-lite", "gemini-flash-latest", "gemini-3-flash-preview"]
    rewritten = None
    for model_name in models_to_try:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={urllib.parse.quote(api_key)}"
            req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=65) as resp:
                res = json.loads(resp.read().decode("utf-8"))
            raw_out = res["candidates"][0]["content"]["parts"][0]["text"]
            rewritten = json.loads(raw_out)
            print(f"[AI] [{lang}] Used model {model_name}")
            break
        except Exception as exc:
            print(f"[WARN] [{lang}] {model_name} failed: {exc}")

    if not rewritten:
        return

    try:
        by_id = {r["id"]: r for r in rewritten if isinstance(r, dict) and "id" in r}
        count = 0
        for a in fresh:
            if a["id"] in by_id:
                r = by_id[a["id"]]
                a["title"][lang] = r.get("title", a["title"][lang])
                a["summary"][lang] = r.get("summary", a["summary"][lang])
                a["body"][lang] = r.get("body", a["body"][lang])
                ai_topic = (r.get("topic") or "").strip().lower()
                if ai_topic in TOPIC_PHOTOS:
                    a["image"] = TOPIC_PHOTOS[ai_topic]
                a["aiTuned"] = True
                a["source"] = f"Onenex Power Media Desk (Input: {a['source']})"
                a["sourceUrl"] = ""
                count += 1
        print(f"[AI] [{lang}] Gemini tuned {count} original reports.")
    except Exception as exc:
        print(f"[WARN] [{lang}] Gemini parse failed: {exc}")


def fetch_rss_for_lang(lang: str, cache: dict):
    results = []
    seen = set()
    now_ist = datetime.now(IST)
    time_str = now_ist.strftime("%H:%M")

    for src in RSS_BY_LANG[lang]:
        try:
            req = urllib.request.Request(
                src["url"],
                headers={"User-Agent": "OnenexPowerMediaBot/1.0 (+https://onenexpowermedia.com)"}
            )
            with urllib.request.urlopen(req, timeout=12) as resp:
                xml_data = resp.read()
            root = ET.fromstring(xml_data)
            for idx, item in enumerate(root.findall(".//item")[: src["limit"]]):
                raw_title = clean_text(item.findtext("title", ""))
                if not raw_title:
                    continue
                title, pub_source = strip_source_suffix(raw_title)
                orig_key = title.lower()[:50]
                if orig_key in seen:
                    continue
                seen.add(orig_key)

                # Reuse cached AI-tuned story if already processed, always refresh photo match
                if (lang, orig_key) in cache:
                    cached_art = cache[(lang, orig_key)]
                    cached_art["image"] = pick_safe_photo(src["category"], len(results), cached_art["title"].get(lang, title))
                    results.append(cached_art)
                    continue

                source_label = pub_source or src["name"]
                link = (item.findtext("link") or "").strip()
                img_url = pick_safe_photo(src["category"], len(results), title)

                if lang == "te":
                    summary = f"తాజా వార్తా సారాంశం • మూలం: {source_label}."
                    body = f"{title}\n\nఈ అంశాన్ని {source_label} నివేదించింది. వనెక్స్ పవర్ మీడియా న్యూస్ డెస్క్ తాజా అప్‌డేట్స్ అందిస్తోంది."
                elif lang == "hi":
                    summary = f"ताज़ा समाचार संक्षेप • स्रोत: {source_label}।"
                    body = f"{title}\n\nइस खबर की रिपोर्ट {source_label} द्वारा प्रकाशित की गई है। वननेक्स पावर मीडिया न्यूज़ डेस्क लगातार अपडेट दे रहा है।"
                elif lang == "or":
                    summary = f"ତାଜା ଖବର ସଂକ୍ଷେପ • ଉତ୍ସ: {source_label}।"
                    body = f"{title}\n\nଏହି ଖବର {source_label} ଦ୍ୱାରା ପ୍ରକାଶିତ ହୋଇଛି। ୱନନେକ୍ସ ପାୱାର ମିଡିଆ ନ୍ୟୁଜ୍ ଡେସ୍କ ନିରନ୍ତର ତାଜା ଅପଡେଟ୍ ପ୍ରଦାନ କରୁଛି।"
                else:
                    summary = f"News brief • Reported by {source_label}."
                    body = f"{title}\n\nReported via {source_label}. Onenex Power Media Digital Desk is tracking further developments on this story."

                art = {
                    "id": f"live-{lang}-{src['category']}-{idx}-{abs(hash(title)) % 100000}",
                    "origKey": orig_key,
                    "category": src["category"],
                    "scope": src["scope"],
                    "time": time_str,
                    "isVideo": False,
                    "accent": src["accent"],
                    "image": img_url,
                    "source": source_label,
                    "sourceUrl": link,
                    "tag": TAG_MAP.get(src["category"], TAG_MAP["politics"]),
                    "title": {lang: title, "en": title, "te": title, "hi": title, "or": title},
                    "summary": {lang: summary, "en": summary, "te": summary, "hi": summary, "or": summary},
                    "body": {lang: body, "en": body, "te": body, "hi": body, "or": body}
                }

                if src["scope"] == "world":
                    art["country"] = detect_country(title)
                else:
                    st = src.get("default_state", "DL")
                    art["state"] = st
                    if st == "AP":
                        art["district"] = "NTR (Vijayawada)"
                        art["region"] = "Coastal Andhra"
                    elif st == "TG":
                        art["district"] = "Hyderabad"
                        art["region"] = "Greater Hyderabad"
                    elif st == "OD":
                        art["district"] = "Bhubaneswar"
                        art["region"] = "Coastal Odisha"
                    elif st == "MH":
                        art["district"] = "Mumbai"
                        art["region"] = "Konkan"
                    else:
                        art["district"] = "New Delhi"
                        art["region"] = "Lutyens Delhi"

                results.append(art)
        except Exception as exc:
            print(f"[WARN] [{lang}] Failed {src['name']}: {exc}")

    return results


def main():
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    cache = load_existing_cache()
    by_lang = {}

    for lang in ("en", "te", "hi", "or"):
        arts = fetch_rss_for_lang(lang, cache)
        if api_key:
            tune_lang_batch_with_gemini(lang, arts, api_key)
        by_lang[lang] = arts
        tuned_n = sum(1 for a in arts if a.get("aiTuned"))
        print(f"[OK] [{lang}] {len(arts)} articles ({tuned_n} AI-tuned original)")

    now_ist = datetime.now(IST)
    output = {
        "updatedAt": now_ist.strftime("%d %b %Y, %I:%M %p IST"),
        "copyrightSafe": True,
        "aiEnabled": bool(api_key),
        "tickers": {
            lang: [a["title"][lang] for a in by_lang[lang][:6]]
            for lang in ("en", "te", "hi", "or")
        },
        "articlesByLang": by_lang
    }

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)
    print(f"[DONE] Saved AI-tuned copyright-safe trilingual news to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
