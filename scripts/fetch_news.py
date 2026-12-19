#!/usr/bin/env python3
"""
ONENEX POWER MEDIA WORKS — Automated Legitimate News Fetcher & Trilingual Tuner
- Fetches live headlines from legitimate public RSS sources (PIB India, Google News RSS)
- Auto-tags India State / District / Region and World Country
- Optionally rewrites & translates into English, Telugu, and Hindi using GEMINI_API_KEY
- Writes clean, copyright-safe summaries with source attribution to news-live.json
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

RSS_SOURCES = [
    {
        "name": "Google News India",
        "url": "https://news.google.com/rss/headlines/section/topic/NATION?hl=en-IN&gl=IN&ceid=IN:en",
        "category": "politics",
        "scope": "india",
        "accent": "#ea580c",
        "limit": 4
    },
    {
        "name": "Andhra Pradesh Desk",
        "url": "https://news.google.com/rss/search?q=Andhra+Pradesh+development+OR+Amaravati+OR+Visakhapatnam+OR+Tirupati&hl=en-IN&gl=IN&ceid=IN:en",
        "category": "andhra",
        "scope": "india",
        "default_state": "AP",
        "accent": "#0b3d91",
        "limit": 4
    },
    {
        "name": "Telangana Desk",
        "url": "https://news.google.com/rss/search?q=Telangana+OR+Hyderabad+OR+Warangal&hl=en-IN&gl=IN&ceid=IN:en",
        "category": "telangana",
        "scope": "india",
        "default_state": "TG",
        "accent": "#15803d",
        "limit": 3
    },
    {
        "name": "World News Desk",
        "url": "https://news.google.com/rss/headlines/section/topic/WORLD?hl=en-IN&gl=IN&ceid=IN:en",
        "category": "world",
        "scope": "world",
        "accent": "#1e3a8a",
        "limit": 5
    },
    {
        "name": "Business Desk",
        "url": "https://news.google.com/rss/headlines/section/topic/BUSINESS?hl=en-IN&gl=IN&ceid=IN:en",
        "category": "business",
        "scope": "india",
        "default_state": "MH",
        "accent": "#0369a1",
        "limit": 3
    },
    {
        "name": "Sports Desk",
        "url": "https://news.google.com/rss/headlines/section/topic/SPORTS?hl=en-IN&gl=IN&ceid=IN:en",
        "category": "sports",
        "scope": "india",
        "accent": "#7c3aed",
        "limit": 2
    },
    {
        "name": "PIB India Official",
        "url": "https://pib.gov.in/RssMain.aspx?ModId=6&Lang=1&Regid=3",
        "category": "politics",
        "scope": "india",
        "default_state": "DL",
        "accent": "#c2410c",
        "limit": 3
    }
]

COUNTRY_KEYWORDS = {
    "usa": ["us ", "u.s.", "usa", "america", "washington", "trump", "white house", "pentagon"],
    "uk": ["uk ", "u.k.", "britain", "london", "british"],
    "europe": ["europe", "eu ", "france", "germany", "italy", "ukraine", "brussels", "paris"],
    "russia": ["russia", "moscow", "putin", "kremlin"],
    "israel": ["israel", "gaza", "jerusalem", "tel aviv", "middle east"],
    "uae": ["uae", "dubai", "abu dhabi", "gulf", "saudi"],
    "china": ["china", "beijing", "chinese", "taiwan"],
    "japan": ["japan", "tokyo", "japanese"],
    "australia": ["australia", "sydney", "canberra", "melbourne"],
    "canada": ["canada", "toronto", "ottawa", "canadian"]
}

STATE_HINTS = [
    ("AP", "Visakhapatnam", "North Andhra", ["visakhapatnam", "vizag", "north andhra", "vizianagaram"]),
    ("AP", "NTR (Vijayawada)", "Coastal Andhra", ["vijayawada", "amaravati", "guntur", "coastal andhra", "krishna"]),
    ("AP", "Tirupati", "Rayalaseema", ["tirupati", "kurnool", "kadapa", "rayalaseema", "anantapur"]),
    ("TG", "Hyderabad", "Greater Hyderabad", ["hyderabad", "secunderabad", "cyberabad", "telangana"]),
    ("TG", "Warangal", "North Telangana", ["warangal", "karimnagar", "nizamabad"]),
    ("DL", "New Delhi", "Lutyens Delhi", ["delhi", "parliament", "centre", "cabinet", "pm ", "modi", "union minister"]),
    ("UP", "Lucknow", "Awadh", ["uttar pradesh", "lucknow", "varanasi", "ayodhya", "noida"]),
    ("MH", "Mumbai", "Konkan", ["mumbai", "maharashtra", "pune", "nagpur", "sensex", "nifty"]),
    ("GJ", "Ahmedabad", "Central Gujarat", ["gujarat", "ahmedabad", "surat", "gandhinagar"]),
    ("KA", "Bengaluru Urban", "Old Mysuru", ["bengaluru", "bangalore", "karnataka"]),
    ("TN", "Chennai", "Northern TN", ["chennai", "tamil nadu", "coimbatore"]),
    ("WB", "Kolkata", "South Bengal", ["kolkata", "bengal"]),
    ("RJ", "Jaipur", "Dhundhar", ["rajasthan", "jaipur"]),
    ("BR", "Patna", "Magadh", ["bihar", "patna"])
]


def clean_text(raw: str) -> str:
    if not raw:
        return ""
    text = html.unescape(raw)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def strip_source_suffix(title: str):
    """Google News titles often end with ' - Source Name'. Separate them cleanly."""
    if " - " in title:
        parts = title.rsplit(" - ", 1)
        if len(parts[1]) <= 40:
            return parts[0].strip(), parts[1].strip()
    return title, ""


def detect_country(text: str) -> str:
    low = " " + text.lower() + " "
    for cid, kws in COUNTRY_KEYWORDS.items():
        if any(k in low for k in kws):
            return cid
    return "usa"


def detect_india_geo(text: str, default_state: str = ""):
    low = " " + text.lower() + " "
    for st, dist, reg, kws in STATE_HINTS:
        if any(k in low for k in kws):
            return st, dist, reg
    if default_state == "AP":
        return "AP", "NTR (Vijayawada)", "Coastal Andhra"
    if default_state == "TG":
        return "TG", "Hyderabad", "Greater Hyderabad"
    if default_state == "MH":
        return "MH", "Mumbai", "Konkan"
    return default_state or "DL", "New Delhi" if (default_state or "DL") == "DL" else "", ""


def fetch_rss_items(src: dict):
    items = []
    try:
        req = urllib.request.Request(
            src["url"],
            headers={"User-Agent": "OnenexPowerMediaBot/1.0 (+https://onenexpowermedia.com)"}
        )
        with urllib.request.urlopen(req, timeout=12) as resp:
            xml_data = resp.read()
        root = ET.fromstring(xml_data)
        channel_items = root.findall(".//item")[: src["limit"]]
        now_ist = datetime.now(IST)
        for idx, item in enumerate(channel_items):
            raw_title = clean_text(item.findtext("title", ""))
            if not raw_title:
                continue
            title, pub_source = strip_source_suffix(raw_title)
            desc = clean_text(item.findtext("description", ""))
            if desc.lower().startswith(title.lower()[:30]):
                desc = f"Latest update reported via {pub_source or src['name']}. Full coverage curated by Onenex Power Media Desk."
            if len(desc) > 220:
                desc = desc[:217].rsplit(" ", 1)[0] + "..."
            link = (item.findtext("link") or "").strip()
            time_str = now_ist.strftime("%H:%M")

            art = {
                "id": f"live-{src['category']}-{idx}-{abs(hash(title)) % 100000}",
                "category": src["category"],
                "scope": src["scope"],
                "time": time_str,
                "isVideo": False,
                "accent": src["accent"],
                "source": pub_source or src["name"],
                "sourceUrl": link,
                "rawTitle": title,
                "rawSummary": desc or f"Breaking update from {pub_source or src['name']}."
            }

            if src["scope"] == "world":
                art["country"] = detect_country(title + " " + desc)
                art["tag"] = {"en": "World Desk", "te": "ప్రపంచ వార్తలు", "hi": "दुनिया"}
            else:
                st, dist, reg = detect_india_geo(title + " " + desc, src.get("default_state", ""))
                art["state"] = st
                if dist:
                    art["district"] = dist
                if reg:
                    art["region"] = reg
                tag_map = {
                    "andhra": {"en": "Andhra Pradesh", "te": "ఆంధ్రప్రదేశ్", "hi": "आंध्र प्रदेश"},
                    "telangana": {"en": "Telangana", "te": "తెలంగాణ", "hi": "तेलंगाना"},
                    "business": {"en": "Business", "te": "బిజినెస్", "hi": "बिज़नेस"},
                    "sports": {"en": "Sports", "te": "క్రీడలు", "hi": "खेल"},
                    "politics": {"en": "National", "te": "జాతీయం", "hi": "राष्ट्रीय"}
                }
                art["tag"] = tag_map.get(src["category"], {"en": "National", "te": "జాతీయం", "hi": "राष्ट्रीय"})

            items.append(art)
    except Exception as exc:
        print(f"[WARN] Could not fetch {src['name']}: {exc}")
    return items


def tune_with_gemini(articles: list) -> list:
    """If GEMINI_API_KEY is set, rewrite & translate headlines + summaries cleanly into EN, TE, HI."""
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key or not articles:
        return articles

    batch = [
        {"id": a["id"], "title": a["rawTitle"], "summary": a["rawSummary"], "source": a["source"]}
        for a in articles[:14]
    ]
    prompt = (
        "You are the senior multilingual news editor for ONENEX POWER MEDIA WORKS (India). "
        "Rewrite each news item in original, copyright-safe journalistic language (never copy verbatim) "
        "with crisp, engaging headlines and 2-sentence factual summaries in English (en), natural newspaper Telugu (te), and Hindi (hi). "
        "Return ONLY valid JSON array of objects with exact keys: "
        '[{"id":"...","title":{"en":"...","te":"...","hi":"..."},"summary":{"en":"...","te":"...","hi":"..."},"body":{"en":"...","te":"...","hi":"..."}}].\n\n'
        f"INPUT:\n{json.dumps(batch, ensure_ascii=False)}"
    )

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={urllib.parse.quote(api_key)}"
    payload = json.dumps({
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseMimeType": "application/json", "temperature": 0.3}
    }).encode("utf-8")

    try:
        req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=45) as resp:
            res = json.loads(resp.read().decode("utf-8"))
        text = res["candidates"][0]["content"]["parts"][0]["text"]
        rewritten = json.loads(text)
        by_id = {r["id"]: r for r in rewritten if isinstance(r, dict) and "id" in r}
        for a in articles:
            if a["id"] in by_id:
                r = by_id[a["id"]]
                a["title"] = r["title"]
                a["summary"] = r["summary"]
                a["body"] = r["body"]
                a["aiTuned"] = True
        print(f"[INFO] Gemini tuned {len(by_id)} stories into EN/TE/HI.")
    except Exception as exc:
        print(f"[WARN] Gemini tuning skipped: {exc}")

    return articles


def finalize_articles(articles: list) -> list:
    final = []
    seen = set()
    for a in articles:
        key = a["rawTitle"].lower()[:55]
        if key in seen:
            continue
        seen.add(key)

        if "title" not in a:
            t_en = a["rawTitle"]
            s_en = a["rawSummary"]
            src_note = f"Source: {a['source']} • Curated by Onenex Power Media Desk."
            a["title"] = {"en": t_en, "te": t_en, "hi": t_en}
            a["summary"] = {"en": s_en, "te": s_en, "hi": s_en}
            a["body"] = {
                "en": f"{s_en}\n\n{src_note}",
                "te": f"{s_en}\n\nమూలం: {a['source']} • Onenex Power Media Desk.",
                "hi": f"{s_en}\n\nस्रोत: {a['source']} • Onenex Power Media Desk."
            }
        a.pop("rawTitle", None)
        a.pop("rawSummary", None)
        final.append(a)
    return final


def main():
    collected = []
    for src in RSS_SOURCES:
        collected.extend(fetch_rss_items(src))

    if not collected:
        print("[WARN] No live RSS items fetched; keeping existing news-live.json if present.")
        return

    collected = tune_with_gemini(collected)
    final_articles = finalize_articles(collected)

    now_ist = datetime.now(IST)
    output = {
        "updatedAt": now_ist.strftime("%d %b %Y, %I:%M %p IST"),
        "aiEnabled": any(a.get("aiTuned") for a in final_articles),
        "tickers": {
            "en": [a["title"]["en"] for a in final_articles[:6]],
            "te": [a["title"]["te"] for a in final_articles[:6]],
            "hi": [a["title"]["hi"] for a in final_articles[:6]]
        },
        "articles": final_articles
    }

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print(f"[OK] Wrote {len(final_articles)} live articles to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
