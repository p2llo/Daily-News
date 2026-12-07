"""Daily APPSC current affairs bot -> Telegram. Free: GitHub Actions + RSS + (optional) Gemini free tier."""
import os, re, time, datetime as dt
import feedparser, requests

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]
GEMINI_KEY = os.environ.get("GEMINI_API_KEY")          # optional
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.0-flash")

# Edit/add feeds freely. Order = order in your digest.
FEEDS = {
    "Andhra Pradesh": [
        "https://www.thehindu.com/news/national/andhra-pradesh/feeder/default.rss",
    ],
    "National": [
        "https://www.thehindu.com/news/national/feeder/default.rss",
        "https://pib.gov.in/RssMain.aspx?ModId=6&Lang=1&Regid=3",
    ],
    "International": [
        "https://www.thehindu.com/news/international/feeder/default.rss",
    ],
    "Economy": [
        "https://www.thehindu.com/business/Economy/feeder/default.rss",
    ],
    "Science & Tech": [
        "https://www.thehindu.com/sci-tech/feeder/default.rss",
    ],
}
MAX_PER_SECTION = 8
HOURS = 30  # look-back window

def clean(t):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", t or "")).strip()

def collect():
    cutoff = time.time() - HOURS * 3600
    out, seen = {}, set()
    for section, urls in FEEDS.items():
        items = []
        for url in urls:
            try:
                feed = feedparser.parse(url)
            except Exception as e:
                print("feed error", url, e); continue
            for e in feed.entries:
                ts = time.mktime(e.published_parsed) if getattr(e, "published_parsed", None) else time.time()
                title = clean(e.get("title"))
                if ts < cutoff or not title or title.lower() in seen:
                    continue
                seen.add(title.lower())
                items.append((ts, title, clean(e.get("summary"))[:300], e.get("link", "")))
        items.sort(reverse=True)
        out[section] = items[:MAX_PER_SECTION]
    return out

def gemini_digest(data):
    raw = ""
    for sec, items in data.items():
        raw += f"\n## {sec}\n" + "\n".join(f"- {t}. {s}" for _, t, s, _ in items)
    prompt = (
        "You are a mentor for APPSC exam aspirants (Andhra Pradesh). From the news below, write a "
        "concise daily current affairs digest in simple English. Sections: Andhra Pradesh, National, "
        "International, Economy, Science & Tech. Pick only exam-relevant items, 1-2 lines each, with "
        "key facts (names, places, schemes, numbers). Finish with 'Quick Facts' (5 one-line points) "
        "and 3 MCQs with answers. Plain text only, no markdown symbols.\n" + raw
    )
    r = requests.post(
        f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent",
        params={"key": GEMINI_KEY},
        json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=90)
    r.raise_for_status()
    return r.json()["candidates"][0]["content"]["parts"][0]["text"]

def plain_digest(data):
    txt = ""
    for sec, items in data.items():
        if not items: continue
        txt += f"\n== {sec} ==\n"
        for _, t, s, link in items:
            txt += f"• {t}\n  {link}\n"
    return txt

def send(text):
    for i in range(0, len(text), 4000):
        r = requests.post(f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
                          json={"chat_id": CHAT_ID, "text": text[i:i+4000],
                                "disable_web_page_preview": True}, timeout=30)
        r.raise_for_status()

if __name__ == "__main__":
    today = (dt.datetime.utcnow() + dt.timedelta(hours=5, minutes=30)).strftime("%d %b %Y")
    data = collect()
    body = None
    if GEMINI_KEY:
        try: body = gemini_digest(data)
        except Exception as e: print("Gemini failed, falling back:", e)
    if not body:
        body = plain_digest(data)
    send(f"📚 APPSC Current Affairs – {today}\n{body}")
