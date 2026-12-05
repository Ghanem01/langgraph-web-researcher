"""Backfill the archive with recent arXiv papers through the official arXiv API.

RSS feeds only expose their latest items (the arXiv RSS feed is even empty on
weekends), so they cannot rebuild past days. The arXiv API can.

Example:
    python arxiv_backfill.py --days 14 --max-results 300
"""

import argparse
import re
import time
from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import feedparser

from news_collector import article_categories, canonicalize_url, clean_text
from news_store import DEFAULT_DATABASE_PATH, NewsStore

API_URL = "https://export.arxiv.org/api/query"
# Topics relevant to tech watch on LLMs and agentic systems.
DEFAULT_QUERY = (
    "(cat:cs.AI OR cat:cs.CL OR cat:cs.MA OR cat:cs.SE) AND "
    '(abs:agent OR abs:agentic OR abs:"language model" OR abs:LLM)'
)
PAGE_SIZE = 100
SOURCE = {"name": "arXiv API", "weight": 3}


def fetch_page(query: str, start: int) -> feedparser.FeedParserDict:
    parameters = urlencode({
        "search_query": query,
        "start": start,
        "max_results": PAGE_SIZE,
        "sortBy": "submittedDate",
        "sortOrder": "descending",
    })
    request = Request(f"{API_URL}?{parameters}", headers={"User-Agent": "arxiv-backfill/0.1"})
    with urlopen(request, timeout=60) as response:
        return feedparser.parse(response.read())


def entry_to_story(entry) -> dict | None:
    published_at = datetime(*entry.published_parsed[:6], tzinfo=timezone.utc)
    title = clean_text(entry.title)
    summary = clean_text(entry.summary)
    categories = article_categories(title, summary)
    if "research" not in categories:
        categories.append("research")
    return {
        "title": title,
        # Drop the version suffix (…/2612.04866v1) so the link matches the RSS feed's link.
        "link": re.sub(r"v\d+$", "", canonicalize_url(entry.link)),
        "published_at": published_at.isoformat(),
        "date": published_at.date().isoformat(),
        "summary": summary,
        "categories": categories,
        "sources": [SOURCE["name"]],
        "source_weight": SOURCE["weight"],
    }


def collect(days: int, max_results: int, query: str) -> list[dict]:
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    stories: list[dict] = []
    for start in range(0, max_results, PAGE_SIZE):
        if start:
            time.sleep(3)  # The arXiv API terms ask for a 3-second delay between calls.
        entries = fetch_page(query, start).entries
        if not entries:
            break
        for entry in entries:
            story = entry_to_story(entry)
            if datetime.fromisoformat(story["published_at"]) < cutoff:
                return stories
            stories.append(story)
    return stories


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--days", type=int, default=14)
    parser.add_argument("--max-results", type=int, default=300)
    parser.add_argument("--query", default=DEFAULT_QUERY)
    parser.add_argument("--database-path", default=DEFAULT_DATABASE_PATH)
    arguments = parser.parse_args()

    stories = collect(arguments.days, arguments.max_results, arguments.query)
    inserted = NewsStore(arguments.database_path).save_stories(stories)
    print(f"Fetched {len(stories)} arXiv papers; new ones saved: {inserted}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
