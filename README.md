# Cruise NLP Project: Reddit-Based Cruise Line & Itinerary Analysis

This project uses Reddit posts from multiple cruise-related subreddits to analyze:

- How different cruise lines (Royal Caribbean, Carnival, Norwegian, MSC, etc.) are perceived
- Which **ships** and **destinations** passengers love or complain about
- What people praise vs. what they complain about (operational issues, weather, delays, service, etc.)
- Sentiment patterns by cruise line, ship, and itinerary

The pipeline is split into two parts:

1. **Scraping & Data Collection** (Python / PyCharm)
2. **NLP & Analysis** (Google Colab notebook)

---

##  Project Structure


This repository is organized into three main components: data collection, analysis notebook, and the resulting data file.

```bash
cruise-nlp-project/
├── scraping/
│   ├── main.py                     # Reddit scraping logic (PRAW)
│   └── enrich_reddit_reviews.py    # Optional data enrichment / preprocessing scripts
├── data/
│   └── cruise_reddit_posts_enriched.csv # The final enriched dataset used for analysis
├── notebook/
│   └── NLPCruiseAnalysis.ipynb     # Main analysis notebook (Google Colab-compatible)
└── README.md
```
---

##  Data Collection (local / PyCharm)

The scraper uses PRAW to pull posts from cruise subreddits like:

- \`r/Cruise\`
- \`r/Cruises\`
- \`r/royalcaribbean\`
- \`r/CarnivalCruise\`
- \`r/CarnivalCruiseFans\`
- \`r/NCL\`
- \`r/MSCCruises\`

Each post is stored with fields such as:

- \`subreddit\`
- \`cruise_line_from_subreddit\`
- \`title\`
- \`selftext\`
- \`created_utc\` / \`created_iso\`
- \`score\` (upvotes)
- \`num_comments\`
- \`permalink\`, etc.

An enrichment step (in Colab or Python) adds:

- \`cruise_line_inferred\` (based on the text)
- \`ships_mentioned\`
- \`destinations_mentioned\`
- \`month_mentioned\`, \`year_mentioned\`
- \`sentiment\` (VADER compound score)
- \`full_text\` (title + body)

Final result: **\`cruise_reddit_posts_enriched.csv\`**.

---

##  Analysis (Google Colab Notebook)

The main notebook lives at:

- \`notebook/NLPCruiseAnalysis.ipynb\`

It covers:

- **Sentiment by cruise line**  
  Mean and median sentiment per \`cruise_line_inferred\`.

- **Top ships vs. worst ships**  
  Average sentiment per ship based on mentions.

- **Favorite destinations & Destination Satisfaction Index (DSI)**  
  For each destination \(d\):
  \[
  N_d = \left|\{ i : d \in \text{destinations\_mentioned}(i) \}\right|
  \]
  \[
  \text{DSI}_d = \frac{1}{N_d} \sum_{i : d \in \text{destinations\_mentioned}(i)} s_i
  \]
  where \(s_i\) is the sentiment score of post \(i\).

- **Itinerary Risk Score**  
  For each (cruise line, destination), a risk metric:
  \[
  \text{Risk} = \frac{\#\text{problem-related posts}}{\#\text{all posts mentioning that destination}}
  \]
  Problem keywords include rough seas, cancellations, port delays, tendering issues, lost luggage, storms, etc.

- **Loyalty & Defection Signals**  
  Text patterns like "never cruise X again" or "switched from Carnival to MSC".

- **Top Complaints per Cruise Line**  
  Most upvoted negative posts per brand (what passengers are most upset about).

---

##  How to Run the Notebook in Colab

Once this repository is on GitHub, you can open the notebook directly in Google Colab using a URL of the form:

\`\`\text
https://colab.research.google.com/github/YOUR_GITHUB_USERNAME/cruise-nlp-project/blob/main/notebook/NLPCruiseAnalysis.ipynb
\`\`\

Inside the notebook, the dataset can be loaded straight from GitHub using:

\`\`\python
import pandas as pd

CSV_URL = "https://raw.githubusercontent.com/YOUR_GITHUB_USERNAME/cruise-nlp-project/main/data/cruise_reddit_posts_enriched.csv"
df = pd.read_csv(CSV_URL)
df.head()
\`\`\`

Replace \`YOUR_GITHUB_USERNAME\` with your actual GitHub handle.

---

##  Dependencies (scraping & enrichment)

For the scraping/enrichment scripts, you’ll typically need:

- \`python>=3.9\`
- \`praw\`
- \`pandas\`
- \`vaderSentiment\`

Example install:

```bash
pip install praw pandas vaderSentiment
```

---

##  Why This Project Matters

From a **product / data** perspective, this project demonstrates:

- Turning unstructured text (Reddit posts) into structured, queryable data
- Entity extraction (ships, destinations, dates)
- Sentiment measurement at multiple levels (post, brand, itinerary)
- Risk scoring and loyalty analysis
- Clear, business-facing storytelling about **where cruise lines delight or disappoint passengers**.
