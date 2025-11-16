import pandas as pd
import re
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer


# ========== LOAD DATA ==========
df = pd.read_csv("cruise_reddit_posts_raw.csv")

# Combine title + selftext into one text field
df["title"] = df["title"].fillna("")
df["selftext"] = df["selftext"].fillna("")
df["full_text"] = (df["title"] + " " + df["selftext"]).str.strip()


# ========== CRUISE LINE KEYWORDS ==========

CRUISE_LINE_KEYWORDS = {
    "Royal Caribbean": ["royal caribbean", "rccL"],
    "Carnival": ["carnival cruise", "carnival"],
    "Norwegian": ["norwegian cruise line", "ncl"],
    "MSC": ["msc cruises", "msc cruise", "msc"],
}

# If we see these in the subreddit, we trust that more than text
# (for non-"Mixed" subs this is already set in scrape script).
def infer_cruise_line(row):
    from_sub = row.get("cruise_line_from_subreddit")
    if pd.notna(from_sub) and from_sub != "Mixed":
        return from_sub

    text = str(row["full_text"]).lower()
    hits = []
    for line, keywords in CRUISE_LINE_KEYWORDS.items():
        if any(k in text for k in keywords):
            hits.append(line)

    return hits[0] if hits else None


df["cruise_line_inferred"] = df.apply(infer_cruise_line, axis=1)


# ========== SHIP + DESTINATION LISTS ==========

SHIP_NAMES = [
    # Royal Caribbean (you already had)
    "Oasis of the Seas", "Allure of the Seas", "Harmony of the Seas",
    "Symphony of the Seas", "Wonder of the Seas", "Utopia of the Seas",
    "Icon of the Seas", "Star of the Seas", "Explorer of the Seas",
    "Voyager of the Seas", "Mariner of the Seas", "Navigator of the Seas",
    "Serenade of the Seas", "Brilliance of the Seas", "Rhapsody of the Seas",
    "Vision of the Seas", "Radiance of the Seas", "Quantum of the Seas",
    "Anthem of the Seas", "Ovation of the Seas",

    # Carnival (a few common ones; you can expand)
    "Carnival Celebration", "Carnival Mardi Gras", "Carnival Vista",
    "Carnival Horizon", "Carnival Panorama", "Carnival Breeze",
    "Carnival Dream", "Carnival Sunshine",

    # Norwegian
    "Norwegian Prima", "Norwegian Viva", "Norwegian Encore",
    "Norwegian Bliss", "Norwegian Joy", "Norwegian Breakaway",
    "Norwegian Getaway", "Norwegian Gem", "Norwegian Jade",

    # MSC
    "MSC Seaside", "MSC Seascape", "MSC Seashore",
    "MSC Meraviglia", "MSC Virtuosa", "MSC World Europa",
]

DESTINATIONS = [
    "Cozumel", "Costa Maya", "Roatan", "Cabo", "Mazatlan", "Vallarta",
    "St. Thomas", "St. Kitts", "St. Croix", "Antigua", "St. Lucia",
    "Bahamas", "Nassau", "San Juan", "Puerto Rico",
    "Greek Isles", "Mediterranean", "Alaska", "Hawaii",
    "Mexico", "Caribbean", "Panama Canal",
]


# ========== REGEX PATTERNS ==========

MONTH_PATTERN = re.compile(
    r"\b(January|February|March|April|May|June|July|August|September|October|November|December)\b",
    re.IGNORECASE
)

YEAR_PATTERN = re.compile(
    r"\b(20\d{2})\b"
)


# ========== EXTRACTION FUNCTIONS ==========

def extract_ships(text):
    if not isinstance(text, str):
        return None
    lower = text.lower()
    matches = [ship for ship in SHIP_NAMES if ship.lower() in lower]
    return matches if matches else None


def extract_destinations(text):
    if not isinstance(text, str):
        return None
    lower = text.lower()
    matches = [dest for dest in DESTINATIONS if dest.lower() in lower]
    return matches if matches else None


def extract_month(text):
    if not isinstance(text, str):
        return None
    m = MONTH_PATTERN.search(text)
    return m.group(1) if m else None


def extract_year(text):
    if not isinstance(text, str):
        return None
    y = YEAR_PATTERN.search(text)
    return y.group(1) if y else None


# ========== SENTIMENT ==========

analyzer = SentimentIntensityAnalyzer()

def get_sentiment(text):
    if not isinstance(text, str):
        return 0.0
    return analyzer.polarity_scores(text)["compound"]


# ========== APPLY EXTRACTIONS ==========

df["ships_mentioned"] = df["full_text"].apply(extract_ships)
df["destinations_mentioned"] = df["full_text"].apply(extract_destinations)
df["month_mentioned"] = df["full_text"].apply(extract_month)
df["year_mentioned"] = df["full_text"].apply(extract_year)
df["sentiment"] = df["full_text"].apply(get_sentiment)


# ========== SAVE ENRICHED DATA ==========

OUTPUT_ENRICHED = "cruise_reddit_posts_enriched.csv"
df.to_csv(OUTPUT_ENRICHED, index=False)

print(f"Enrichment complete. Saved to {OUTPUT_ENRICHED}")
