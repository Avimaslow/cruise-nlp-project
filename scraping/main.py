import csv
from datetime import datetime, timezone
from typing import List, Dict

import praw


# ========== CONFIGURATION ==========

REDDIT_CLIENT_ID = "blank. secrets shhhh"
REDDIT_CLIENT_SECRET = "blank. secrets shhhh"
REDDIT_USER_AGENT = "blank. secrets shhhh"

# Map subreddits to the cruise line they are mainly about.
# "Mixed" = general cruise subs with many lines discussed.
SUBREDDIT_CONFIG = {
    "royalcaribbean": "Royal Caribbean",
    "CarnivalCruise": "Carnival",
    "CarnivalCruiseFans": "Carnival",
    "NCL": "Norwegian",
    "MSCCruises": "MSC",
    "Cruise": "Mixed",
    "Cruises": "Mixed",
    # add more here if you find other relevant subs, e.g. "CruiseShips": "Mixed"
}

LIMIT_PER_SUB = 5000        # adjust down while testing (e.g., 200)
OUTPUT_CSV = "cruise_reddit_posts_raw.csv"


# ========== REDDIT CLIENT ==========

def create_reddit_client() -> praw.Reddit:
    reddit = praw.Reddit(
        client_id=REDDIT_CLIENT_ID,
        client_secret=REDDIT_CLIENT_SECRET,
        user_agent=REDDIT_USER_AGENT,
    )
    reddit.read_only = True
    return reddit


# ========== HELPERS ==========

def to_iso_utc(timestamp: float) -> str:
    dt = datetime.fromtimestamp(timestamp, tz=timezone.utc)
    return dt.isoformat()


# ========== FETCHING LOGIC ==========

def fetch_posts_for_subreddit(
    reddit: praw.Reddit,
    subreddit_name: str,
    cruise_line_label: str,
) -> List[Dict]:
    """
    Fetch recent posts from a subreddit (no query filter).
    For line-specific subs, cruise_line_label is that line.
    For generic subs, cruise_line_label is 'Mixed'.
    """
    print(f"\n[SUBREDDIT] Fetching from r/{subreddit_name} (limit={LIMIT_PER_SUB})")

    subreddit = reddit.subreddit(subreddit_name)
    records: List[Dict] = []

    # Use .new() to get most recent posts.
    for idx, submission in enumerate(subreddit.new(limit=LIMIT_PER_SUB)):
        # Skip removed/empty bodies
        if submission.selftext in ("[removed]", "[deleted]"):
            continue

        record = {
            "platform": "reddit",
            "subreddit": subreddit_name,
            "cruise_line_from_subreddit": cruise_line_label,
            "post_id": submission.id,
            "post_fullname": submission.fullname,
            "created_utc": submission.created_utc,
            "created_iso": to_iso_utc(submission.created_utc),
            "author": str(submission.author) if submission.author else None,
            "title": submission.title,
            "selftext": submission.selftext,
            "score": submission.score,
            "num_comments": submission.num_comments,
            "url": submission.url,
            "permalink": f"https://www.reddit.com{submission.permalink}",
            "over_18": submission.over_18,
            "is_self": submission.is_self,
            "link_flair_text": submission.link_flair_text,
        }
        records.append(record)

        if (idx + 1) % 50 == 0:
            print(f"  Collected {idx + 1} posts from r/{subreddit_name}...")

    print(f"[SUBREDDIT] Finished r/{subreddit_name}: {len(records)} posts kept.")
    return records


def fetch_all_posts() -> List[Dict]:
    reddit = create_reddit_client()
    all_records: List[Dict] = []

    for sub_name, line_label in SUBREDDIT_CONFIG.items():
        try:
            sub_records = fetch_posts_for_subreddit(reddit, sub_name, line_label)
            all_records.extend(sub_records)
        except Exception as e:
            print(f"[WARN] Failed to fetch r/{sub_name}: {e}")

    # Deduplicate by post_id in case of crossposts
    deduped: Dict[str, Dict] = {}
    for rec in all_records:
        deduped[rec["post_id"]] = rec

    deduped_list = list(deduped.values())
    print(f"\n[MAIN] Total unique posts collected: {len(deduped_list)}")
    return deduped_list


# ========== SAVE CSV ==========

def save_to_csv(records: List[Dict], filename: str) -> None:
    if not records:
        print("[CSV] No records to save.")
        return

    fieldnames = [
        "platform",
        "subreddit",
        "cruise_line_from_subreddit",
        "post_id",
        "post_fullname",
        "created_utc",
        "created_iso",
        "author",
        "title",
        "selftext",
        "score",
        "num_comments",
        "url",
        "permalink",
        "over_18",
        "is_self",
        "link_flair_text",
    ]

    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)

    print(f"[CSV] Saved {len(records)} rows to {filename}")


# ========== ENTRY POINT ==========

if __name__ == "__main__":
    print("Starting multi-subreddit cruise fetch...")
    records = fetch_all_posts()
    save_to_csv(records, OUTPUT_CSV)
    print("Done.")
