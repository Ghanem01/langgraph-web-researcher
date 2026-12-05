from datetime import datetime, timedelta, timezone
from pathlib import Path

import feedparser


FEEDS = [
    "https://rsshub.app/arxiv/cs.AI",
    "https://openai.com/news/rss/",
    "https://www.anthropic.com/news/rss",
    "https://www.theverge.com/rss/ai",
    "https://news.ycombinator.com/rss",
]

def is_recent(entry_date, days=7):
    if not entry_date:
        return False

    try:
        if isinstance(entry_date, datetime):
            dt = entry_date
        else:
            dt = datetime(*entry_date[:6], tzinfo=timezone.utc)
    except Exception:
        return False

    cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    return dt >= cutoff


def get_recent_stories(feeds, days=7):
    stories = []

    for url in feeds:
        feed = feedparser.parse(url)
        if not getattr(feed, "entries", None):
            continue

        for entry in feed.entries:
            published = entry.get("published_parsed") or entry.get("updated_parsed")
            if not is_recent(published, days):
                continue

            title = entry.get("title", "Untitled")
            link = entry.get("link", "#")
            published_str = entry.get("published", "Unknown date")

            stories.append({
                "title": title,
                "link": link,
                "date": published_str,
            })

    # keep newest first
    stories.sort(key=lambda s: s["date"], reverse=True)
    return stories


def build_digest(stories, max_items=5):
    if not stories:
        return "No recent AI news found in the last 7 days."

    lines = []
    lines.append("AI Weekly Brief")
    lines.append("Last 7 days")
    lines.append("")

    for i, story in enumerate(stories[:max_items], start=1):
        lines.append(f"{i}. {story['title']}")
        lines.append(f"   Date: {story['date']}")
        lines.append(f"   Link: {story['link']}")
        lines.append("")

    return "\n".join(lines)


if __name__ == "__main__":
    stories = get_recent_stories(FEEDS, days=7)
    digest = build_digest(stories, max_items=5)
    print(digest)
    Path("weekly_report.txt").write_text(digest, encoding="utf-8")