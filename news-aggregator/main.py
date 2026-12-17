import argparse
import csv
import json
import sqlite3
import os
from datetime import datetime, date
import feedparser
import pandas as pd

# Multiple news sources - RSS feeds
SOURCES = {
    "bbc": "http://feeds.bbci.co.uk/news/rss.xml",
    "cnn": "http://rss.cnn.com/rss/edition.rss",
    "techcrunch": "https://techcrunch.com/feed/",
    "reuters": "https://www.reuters.com/rssfeed/topNews",
    "ndtv": "https://feeds.feedburner.com/ndtvnews-top-stories",
    "google-news": "https://news.google.com/rss?hl=en-IN&gl=IN&ceid=IN:en",
}

def fetch_news(selected_sources):
    all_news = []
    for name in selected_sources:
        url = SOURCES.get(name)
        if not url:
            print(f"Unknown source: {name}")
            continue
        print(f"Fetching from {name}...")
        feed = feedparser.parse(url)
        for entry in feed.entries:
            # Parse date
            pub_date = ""
            pub_date_obj = None
            if hasattr(entry, 'published_parsed') and entry.published_parsed:
                pub_date_obj = datetime(*entry.published_parsed[:6])
                pub_date = pub_date_obj.strftime("%Y-%m-%d")
            all_news.append({
                "title": entry.get("title", ""),
                "link": entry.get("link", ""),
                "source": name,
                "published": pub_date,
                "summary": entry.get("summary", "")[:200],
                "_date_obj": pub_date_obj
            })
    return all_news

def remove_duplicates(news):
    seen = set()
    unique = []
    for item in news:
        key = item["link"].lower() if item["link"] else item["title"].lower()
        if key not in seen:
            seen.add(key)
            unique.append(item)
    return unique

def save_json(news, filename="news.json"):
    clean = [{k: v for k, v in item.items() if not k.startswith("_")} for item in news]
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(clean, f, indent=2, ensure_ascii=False)
    print(f"Saved {len(news)} news to {filename}")

def save_sqlite(news, db_name="news.db"):
    conn = sqlite3.connect(db_name)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS news (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT UNIQUE,
            link TEXT,
            source TEXT,
            published TEXT,
            summary TEXT
        )
    """)
    added = 0
    for item in news:
        try:
            cur.execute("INSERT INTO news (title, link, source, published, summary) VALUES (?,?,?,?,?)",
                        (item["title"], item["link"], item["source"], item["published"], item["summary"]))
            added += 1
        except sqlite3.IntegrityError:
            pass  # duplicate title, skip
    conn.commit()
    conn.close()
    print(f"Saved {added} new articles to {db_name} (duplicates skipped)")

def export_file(news, filename, format):
    clean = [{k: v for k, v in item.items() if not k.startswith("_")} for item in news]
    df = pd.DataFrame(clean)
    if format == "csv":
        df.to_csv(filename, index=False)
    elif format == "excel":
        df.to_excel(filename, index=False)
    print(f"Exported to {filename}")

def main():
    parser = argparse.ArgumentParser(description="News Aggregator CLI")
    parser.add_argument("--source", help="Comma separated sources: bbc,cnn,techcrunch,reuters,ndtv,google-news or 'all'")
    parser.add_argument("--keyword", help="Filter by keyword in title")
    parser.add_argument("--date", help="Filter by date YYYY-MM-DD")
    parser.add_argument("--save", choices=["json", "sqlite", "both"], default="both", help="Where to save")
    parser.add_argument("--export", choices=["csv", "excel", "none"], default="none", help="Export format")
    parser.add_argument("--limit", type=int, default=20, help="How many headlines to show")
    args = parser.parse_args()

    # Choose sources
    if not args.source or args.source == "all":
        selected = list(SOURCES.keys())
    else:
        selected = [s.strip().lower() for s in args.source.split(",")]

    news = fetch_news(selected)
    news = remove_duplicates(news)
    print(f"\nTotal unique articles: {len(news)}")

    # Filter by keyword
    if args.keyword:
        news = [n for n in news if args.keyword.lower() in n["title"].lower()]
        print(f"After keyword '{args.keyword}': {len(news)}")

    # Filter by date
    if args.date:
        news = [n for n in news if n["published"] == args.date]
        print(f"After date '{args.date}': {len(news)}")

    # Show in terminal
    print("\n--- HEADLINES ---")
    for i, n in enumerate(news[:args.limit], 1):
        print(f"{i}. [{n['source'].upper()}] {n['title']}")
        print(f"   {n['published']} | {n['link']}\n")

    # Save
    if args.save in ["json", "both"]:
        save_json(news)
    if args.save in ["sqlite", "both"]:
        save_sqlite(news)

    # Export
    if args.export == "csv":
        export_file(news, "news.csv", "csv")
    elif args.export == "excel":
        export_file(news, "news.xlsx", "excel")

if __name__ == "__main__":
    main()
