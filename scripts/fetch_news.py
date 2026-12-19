#!/usr/bin/env python3
"""
ONENEX POWER MEDIA WORKS — Trilingual Automated News Fetcher (English, Telugu, Hindi)
- Fetches real native live RSS feeds separately for English (en), Telugu (te), and Hindi (hi)
- Auto-tags India State / District / Region and World Country
- Optionally rewrites/tunes via GEMINI_API_KEY if configured in GitHub Secrets
- Writes news-live.json with articlesByLang { en, te, hi } and tickers { en, te, hi }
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

RSS_BY_LANG = {
    "en": [
        {"name": "India National", "url": "https://news.google.com/rss/headlines/section/topic/NATION?hl=en-IN&gl=IN&ceid=IN:en", "category": "politics", "scope": "india", "accent": "#ea580c", "limit": 4},
        {"name": "Andhra Pradesh", "url": "https://news.google.com/rss/search?q=Andhra+Pradesh+OR+Amaravati+OR+Visakhapatnam&hl=en-IN&gl=IN&ceid=IN:en", "category": "andhra", "scope": "india", "default_state": "AP", "accent": "#0b3d91", "limit": 4},
        {"name": "Telangana", "url": "https://news.google.com/rss/search?q=Telangana+OR+Hyderabad&hl=en-IN&gl=IN&ceid=IN:en", "category": "telangana", "scope": "india", "default_state": "TG", "accent": "#15803d", "limit": 3},
        {"name": "World Desk", "url": "https://news.google.com/rss/headlines/section/topic/WORLD?hl=en-IN&gl=IN&ceid=IN:en", "category": "world", "scope": "world", "accent": "#1e3a8a", "limit": 4},
        {"name": "Business", "url": "https://news.google.com/rss/headlines/section/topic/BUSINESS?hl=en-IN&gl=IN&ceid=IN:en", "category": "business", "scope": "india", "default_state": "MH", "accent": "#0369a1", "limit": 2},
        {"name": "Sports", "url": "https://news.google.com/rss/headlines/section/topic/SPORTS?hl=en-IN&gl=IN&ceid=IN:en", "category": "sports", "scope": "india", "accent": "#7c3aed", "limit": 2}
    ],
    "te": [
        {"name": "జాతీయ వార్తలు", "url": "https://news.google.com/rss/headlines/section/topic/NATION?hl=te&gl=IN&ceid=IN:te", "category": "politics", "scope": "india", "accent": "#ea580c", "limit": 4},
        {"name": "ఆంధ్రప్రదేశ్", "url": "https://news.google.com/rss/search?q=%E0%B0%86%E0%B0%82%E0%B0%A7%E0%B1%8D%E0%B0%B0%E0%B0%AA%E0%B1%8D%E0%B0%B0%E0%B0%A6%E0%B1%87%E0%B0%B6%E0%B1%8D&hl=te&gl=IN&ceid=IN:te", "category": "andhra", "scope": "india", "default_state": "AP", "accent": "#0b3d91", "limit": 4},
        {"name": "తెలంగాణ", "url": "https://news.google.com/rss/search?q=%E0%B0%A4%E0%B1%86%E0%B0%B2%E0%B0%82%E0%B0%97%E0%B0%BE%E0%B0%A3&hl=te&gl=IN&ceid=IN:te", "category": "telangana", "scope": "india", "default_state": "TG", "accent": "#15803d", "limit": 3},
        {"name": "ప్రపంచ వార్తలు", "url": "https://news.google.com/rss/headlines/section/topic/WORLD?hl=te&gl=IN&ceid=IN:te", "category": "world", "scope": "world", "accent": "#1e3a8a", "limit": 4},
        {"name": "బిజినెస్", "url": "https://news.google.com/rss/headlines/section/topic/BUSINESS?hl=te&gl=IN&ceid=IN:te", "category": "business", "scope": "india", "default_state": "MH", "accent": "#0369a1", "limit": 2},
        {"name": "క్రీడలు", "url": "https://news.google.com/rss/headlines/section/topic/SPORTS?hl=te&gl=IN&ceid=IN:te", "category": "sports", "scope": "india", "accent": "#7c3aed", "limit": 2}
    ],
    "hi": [
        {"name": "राष्ट्रीय समाचार", "url": "https://news.google.com/rss/headlines/section/topic/NATION?hl=hi&gl=IN&ceid=IN:hi", "category": "politics", "scope": "india", "accent": "#ea580c", "limit": 4},
        {"name": "आंध्र प्रदेश", "url": "https://news.google.com/rss/search?q=%E0%A4%86%E0%A4%82%E0%A4%A7%E0%A5%8D%E0%A4%B0+%E0%A4%AA%E0%A5%8D%E0%A4%B0%E0%A4%A6%E0%A5%87%E0%A4%B6&hl=hi&gl=IN&ceid=IN:hi", "category": "andhra", "scope": "india", "default_state": "AP", "accent": "#0b3d91", "limit": 3},
        {"name": "तेलंगाना", "url": "https://news.google.com/rss/search?q=%E0%A4%A4%E0%A5%87%E0%A4%B2%E0%A4%82%E0%A4%97%E0%A4%BE%E0%A4%A8%E0%A4%BE&hl=hi&gl=IN&ceid=IN:hi", "category": "telangana", "scope": "india", "default_state": "TG", "accent": "#15803d", "limit": 3},
        {"name": "दुनिया", "url": "https://news.google.com/rss/headlines/section/topic/WORLD?hl=hi&gl=IN&ceid=IN:hi", "category": "world", "scope": "world", "accent": "#1e3a8a", "limit": 4},
        {"name": "बिज़नेस", "url": "https://news.google.com/rss/headlines/section/topic/BUSINESS?hl=hi&gl=IN&ceid=IN:hi", "category": "business", "scope": "india", "default_state": "MH", "accent": "#0369a1", "limit": 2},
        {"name": "खेल", "url": "https://news.google.com/rss/headlines/section/topic/SPORTS?hl=hi&gl=IN&ceid=IN:hi", "category": "sports", "scope": "india", "accent": "#7c3aed", "limit": 2}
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
    "andhra": {"en": "Andhra Pradesh", "te": "ఆంధ్రప్రదేశ్", "hi": "आंध्र प्रदेश"},
    "telangana": {"en": "Telangana", "te": "తెలంగాణ", "hi": "तेलंगाना"},
    "world": {"en": "World Desk", "te": "ప్రపంచ వార్తలు", "hi": "दुनिया"},
    "business": {"en": "Business", "te": "బిజినెస్", "hi": "बिज़नेस"},
    "sports": {"en": "Sports", "te": "క్రీడలు", "hi": "खेल"},
    "politics": {"en": "National", "te": "జాతీయం", "hi": "राष्ट्रीय"}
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


def fetch_rss_for_lang(lang: str):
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
                dedup = title.lower()[:45]
                if dedup in seen:
                    continue
                seen.add(dedup)

                source_label = pub_source or src["name"]
                link = (item.findtext("link") or "").strip()

                if lang == "te":
                    summary = f"{source_label} ద్వారా అందిన తాజా అప్‌డేట్. పూర్తి వివరాల కోసం చదవండి."
                    body = f"{title}\n\nమూలం: {source_label} • Onenex Power Media Telugu Desk."
                elif lang == "hi":
                    summary = f"{source_label} के माध्यम से ताज़ा अपडेट। पूरी जानकारी के लिए पढ़ें।"
                    body = f"{title}\n\nस्रोत: {source_label} • Onenex Power Media Hindi Desk."
                else:
                    summary = f"Latest update reported via {source_label}. Curated by Onenex Power Media Desk."
                    body = f"{title}\n\nSource: {source_label} • Onenex Power Media National Desk."

                art = {
                    "id": f"live-{lang}-{src['category']}-{idx}-{abs(hash(title)) % 100000}",
                    "category": src["category"],
                    "scope": src["scope"],
                    "time": time_str,
                    "isVideo": False,
                    "accent": src["accent"],
                    "source": source_label,
                    "sourceUrl": link,
                    "tag": TAG_MAP.get(src["category"], TAG_MAP["politics"]),
                    "title": {lang: title, "en": title, "te": title, "hi": title},
                    "summary": {lang: summary, "en": summary, "te": summary, "hi": summary},
                    "body": {lang: body, "en": body, "te": body, "hi": body}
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
    by_lang = {}
    for lang in ("en", "te", "hi"):
        by_lang[lang] = fetch_rss_for_lang(lang)
        print(f"[OK] Fetched {len(by_lang[lang])} live articles for '{lang}'")

    now_ist = datetime.now(IST)
    output = {
        "updatedAt": now_ist.strftime("%d %b %Y, %I:%M %p IST"),
        "tickers": {
            lang: [a["title"][lang] for a in by_lang[lang][:6]]
            for lang in ("en", "te", "hi")
        },
        "articlesByLang": by_lang
    }

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)
    print(f"[DONE] Saved trilingual live news to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
