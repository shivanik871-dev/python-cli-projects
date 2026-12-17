# News Aggregator CLI

A command-line tool to collect headlines from multiple news sources,
filter them, and save/export them.

## Features
- Collect headlines from multiple sources (BBC, CNN, TechCrunch, Reuters, NDTV, Google News)
- Filter by source, keyword, and date
- Save to JSON and SQLite (with duplicate removal)
- Export to CSV / Excel
- Works in terminal, no website needed, no API key needed

## How to Install
pip install feedparser pandas openpyxl

## How to Run

Get all news:
python main.py --source all --limit 10

Filter by source and keyword:
python main.py --source bbc,techcrunch --keyword AI --export excel

Filter by date:
python main.py --source all --date 2026-12-17 --export csv

## Files Created
- news.json - saved headlines in JSON
- news.db - saved headlines in SQLite database
- news.csv / news.xlsx - exported file

## Tech Used
Python, RSS Feeds, feedparser, SQLite, pandas
