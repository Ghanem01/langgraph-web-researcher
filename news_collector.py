"""Collect and rank recent AI stories from a small allowlist of RSS feeds."""

import argparse
import calendar
import html
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

import feedparser
from news_store import DEFAULT_DATABASE_PATH, NewsStore


FEEDS = [
    {
        "name": "arXiv cs.AI",
        "url": "https://rss.arxiv.org/rss/cs.AI",
        "weight": 3,
    },
    {
        "name": "OpenAI News",
        "url": "https://openai.com/news/rss.xml",
        "weight": 3,
    },
    {
        "name": "The Verge AI",
        "url": "https://www.theverge.com/rss/ai-artificial-intelligence/index.xml",
        "weight": 2,
    },
    {
        "name": "TechCrunch AI",
        "url": "https://techcrunch.com/category/artificial-intelligence/feed/",
        "weight": 2,
    },
    {
        "name": "Hugging Face Blog",
        "url": "https://huggingface.co/blog/feed.xml",
        "weight": 3,
    },
]

AGENT_TERMS = (
    "agent",
    "agentic",
    "agents",
    "autonomous",
    "tool use",
    "multi-agent",
    "orchestration",
)
MODEL_TERMS = (
    "llm",
    "language model",
    "foundation model",
    "gpt",
    "claude",
    "gemini",
    "llama",
    "model release",
)
RESEARCH_TERMS = (
    "arxiv",
    "research",
    "paper",
    "study",
    "benchmark",
    "dataset",
)
PRODUCT_TERMS = (
    "launch",
    "release",
    "product",
    "announces",
    "introducing",
    "feature",
)
TRACKING_PARAMETERS = {"fbclid", "gclid", "ref", "source"}


class TextExtractor(HTMLParser):
    """Extract readable text from an RSS description that contains HTML."""

    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []

    def handle_data(self, data: str) -> None:
        self.parts.append(data)


def clean_text(value: str, max_length: int = 700) -> str:
    """Turn feed HTML into a short, readable description."""
    extractor = TextExtractor()
    extractor.feed(html.unescape(value))
    text = " ".join(" ".join(extractor.parts).split())
    if len(text) > max_length:
        return text[: max_length - 1].rsplit(" ", 1)[0] + "…"
    return text


def canonicalize_url(url: str) -> str:
    """Remove common tracking data so the same article deduplicates reliably."""
    parts = urlsplit(url.strip())
    query = [
        (key, value)
        for key, value in parse_qsl(parts.query, keep_blank_values=True)
        if not key.lower().startswith("utm_")
        and key.lower() not in TRACKING_PARAMETERS
    ]
    host = (parts.hostname or "").lower()
    if host.startswith("www."):
        host = host[4:]
    netloc = host
    if parts.port:
        netloc = f"{host}:{parts.port}"
    path = parts.path.rstrip("/") or "/"
    return urlunsplit((parts.scheme.lower(), netloc, path, urlencode(query), ""))


def article_categories(title: str, summary: str) -> list[str]:
    """Assign lightweight topic tags using transparent keyword rules."""
    title_text = title.casefold()
    text = f"{title_text} {summary.casefold()}"
    categories = []
    if any(term in title_text for term in AGENT_TERMS):
        categories.append("agents")
    if any(term in text for term in MODEL_TERMS):
        categories.append("models")
    if any(term in text for term in RESEARCH_TERMS):
        categories.append("research")
    if any(term in title_text for term in PRODUCT_TERMS):
        categories.append("products")
    return categories


def parse_entry(entry: Any, source: dict[str, Any], now: datetime, days: int) -> dict[str, Any] | None:
    """Convert a feed entry to a normalized story if it is recent and relevant."""
    parsed_date = entry.get("published_parsed") or entry.get("updated_parsed")
    if not parsed_date:
        return None

    try:
        published_at = datetime.fromtimestamp(
            calendar.timegm(parsed_date),
            tz=timezone.utc,
        )
    except (OverflowError, TypeError, ValueError):
        return None

    cutoff = now - timedelta(days=days)
    if published_at < cutoff or published_at > now:
        return None

    title = clean_text(entry.get("title", "")).strip()
    try:
        link = canonicalize_url(entry.get("link", ""))
    except ValueError:
        return None
    if not title or not link or urlsplit(link).scheme not in {"http", "https"}:
        return None

    summary_source = entry.get("summary", "")
    if not summary_source and entry.get("content"):
        summary_source = entry["content"][0].get("value", "")
    summary = clean_text(summary_source)
    if not summary:
        return None
    if (
        source["name"] == "arXiv cs.AI"
        and "announce type: replace" in summary.casefold()
    ):
        return None
    categories = article_categories(title, summary)
    if not categories:
        return None

    return {
        "title": title,
        "link": link,
        "published_at": published_at.isoformat(),
        "date": published_at.date().isoformat(),
        "summary": summary,
        "categories": categories,
        "sources": [source["name"]],
        "source_weight": source["weight"],
    }


def fetch_feed(source: dict[str, Any], timeout: int = 20) -> Any:
    """Download and parse one feed, raising a useful error if it is invalid."""
    request = Request(
        source["url"],
        headers={"User-Agent": "AIResearchDigest/0.1 (personal learning project)"},
    )
    with urlopen(request, timeout=timeout) as response:
        if response.status != 200:
            raise OSError(f"HTTP status {response.status}")
        payload = response.read(2_000_001)
    if len(payload) > 2_000_000:
        raise ValueError("Feed exceeded the 2 MB size limit")

    parsed = feedparser.parse(payload)
    if parsed.bozo:
        raise ValueError(f"Invalid RSS/Atom document: {parsed.bozo_exception}")
    return parsed


def collect_stories(
    feeds: list[dict[str, Any]],
    days: int,
    now: datetime | None = None,
) -> tuple[list[dict[str, Any]], list[dict[str, str]]]:
    """Collect relevant stories while retaining per-feed errors for the report."""
    current_time = now or datetime.now(timezone.utc)
    if current_time.tzinfo is None:
        raise ValueError("now must be timezone-aware")

    stories = []
    errors = []
    for source in feeds:
        try:
            feed = fetch_feed(source)
        except (HTTPError, URLError, TimeoutError, OSError, ValueError) as error:
            errors.append({
                "source": source["name"],
                "error": f"{type(error).__name__}: {error}",
            })
            continue

        for entry in feed.entries:
            story = parse_entry(entry, source, current_time, days)
            if story:
                stories.append(story)

    return deduplicate_stories(stories), errors


def title_key(title: str) -> str:
    """Make a conservative key for deduplicating identical headlines."""
    return re.sub(r"[^a-z0-9]+", " ", title.casefold()).strip()


def deduplicate_stories(stories: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Merge identical headlines from multiple feeds and keep the richer summary."""
    grouped: dict[str, dict[str, Any]] = {}
    for story in stories:
        key = title_key(story["title"])
        if not key:
            continue
        existing = grouped.get(key)
        if existing is None:
            grouped[key] = story.copy()
            continue

        existing["sources"] = sorted(set(existing["sources"] + story["sources"]))
        existing["source_weight"] = max(existing["source_weight"], story["source_weight"])
        if len(story["summary"]) > len(existing["summary"]):
            existing["summary"] = story["summary"]
        if datetime.fromisoformat(story["published_at"]) > datetime.fromisoformat(existing["published_at"]):
            existing["published_at"] = story["published_at"]
            existing["date"] = story["date"]
        existing["categories"] = sorted(set(existing["categories"] + story["categories"]))
    return list(grouped.values())


def rank_stories(stories: list[dict[str, Any]], now: datetime) -> list[dict[str, Any]]:
    """Rank stories by source support and freshness, with deterministic tie-breaks."""
    def score(story: dict[str, Any]) -> tuple[float, int, str]:
        published_at = datetime.fromisoformat(story["published_at"])
        age_hours = max(0.0, (now - published_at).total_seconds() / 3600)
        freshness = max(0.0, 1.0 - age_hours / (7 * 24))
        source_support = len(story["sources"]) - 1
        total = story["source_weight"] + source_support + freshness
        return total, int("agents" in story["categories"]), story["title"].casefold()

    return sorted(stories, key=score, reverse=True)


def select_top_stories(
    stories: list[dict[str, Any]],
    limit: int = 5,
    minimum_agentic: int = 2,
    now: datetime | None = None,
) -> list[dict[str, Any]]:
    """Reserve agent-story slots when enough qualifying items exist."""
    ranked = rank_stories(stories, now or datetime.now(timezone.utc))
    agent_stories = [story for story in ranked if "agents" in story["categories"]]
    reserved = agent_stories[: min(limit, minimum_agentic)]
    selected_keys = {title_key(story["title"]) for story in reserved}
    remaining = [
        story for story in ranked
        if title_key(story["title"]) not in selected_keys
    ]

    selected = reserved[:]
    represented = {
        category
        for story in selected
        for category in story["categories"]
    }
    represented_sources = {
        source for story in selected for source in story["sources"]
    }

    non_agent_stories = [
        story for story in remaining if "agents" not in story["categories"]
    ]
    for story in non_agent_stories:
        if len(selected) >= limit:
            break
        new_categories = set(story["categories"]) - represented
        new_sources = set(story["sources"]) - represented_sources
        if new_categories and new_sources:
            selected.append(story)
            represented.update(story["categories"])
            represented_sources.update(story["sources"])

    if len(selected) < limit:
        selected_keys = {title_key(story["title"]) for story in selected}
        rank_positions = {
            title_key(story["title"]): index
            for index, story in enumerate(ranked)
        }
        fallback = sorted(
            remaining,
            key=lambda story: (
                bool(set(story["sources"]) - represented_sources),
                -rank_positions.get(title_key(story["title"]), len(ranked)),
            ),
            reverse=True,
        )
        for story in fallback:
            if len(selected) >= limit:
                break
            if title_key(story["title"]) not in selected_keys:
                selected.append(story)
                selected_keys.add(title_key(story["title"]))
                represented_sources.update(story["sources"])
    return selected


def build_markdown(
    stories: list[dict[str, Any]],
    errors: list[dict[str, str]],
    days: int,
    generated_at: datetime,
) -> str:
    """Format a transparent preview using only titles and RSS descriptions."""
    cutoff = generated_at - timedelta(days=days)
    lines = [
        "# AI News Preview",
        "",
        f"Window: {cutoff.date().isoformat()} to {generated_at.date().isoformat()} ({days} days)",
        f"Generated: {generated_at.isoformat()}",
        "",
        "> Summaries below come from RSS descriptions; the linked full articles were not fetched.",
        "",
    ]
    if not stories:
        lines.extend(["No qualifying stories were found in this time window.", ""])

    for index, story in enumerate(stories, start=1):
        sources = ", ".join(story["sources"])
        tags = ", ".join(story["categories"])
        lines.extend([
            f"## {index}. {story['title']}",
            "",
            f"- Published: {story['date']}",
            f"- Source: {sources}",
            f"- Topics: {tags}",
            f"- Link: {story['link']}",
            f"- RSS description: {story['summary'] or 'No description supplied by the feed.'}",
            "",
        ])

    if errors:
        lines.extend(["## Feed errors", ""])
        for error in errors:
            lines.append(f"- {error['source']}: {error['error']}")
        lines.append("")
    return "\n".join(lines)


def main() -> int:
    """Collect a preview and save both structured and readable reports."""
    parser = argparse.ArgumentParser(description="Preview recent AI stories from curated RSS feeds.")
    parser.add_argument("--days", type=int, default=1, help="Look back this many days (default: 1).")
    parser.add_argument("--limit", type=int, default=5, help="Maximum number of stories to select.")
    parser.add_argument("--output-dir", type=Path, default=Path("."), help="Directory for preview files.")
    parser.add_argument(
        "--save-to-db",
        action="store_true",
        help="Save newly selected stories to SQLite instead of producing a preview only.",
    )
    parser.add_argument(
        "--db-path",
        type=Path,
        default=DEFAULT_DATABASE_PATH,
        help="SQLite database path used with --save-to-db.",
    )
    args = parser.parse_args()
    if args.days < 1 or args.limit < 1:
        parser.error("--days and --limit must both be positive integers")

    generated_at = datetime.now(timezone.utc)
    stories, errors = collect_stories(FEEDS, days=args.days, now=generated_at)
    store = NewsStore(args.db_path) if args.save_to_db else None
    already_saved = store.known_links() if store else set()
    unseen_stories = [story for story in stories if story["link"] not in already_saved]
    selected = select_top_stories(unseen_stories, limit=args.limit, now=generated_at)
    saved_count = store.save_stories(selected) if store else 0
    args.output_dir.mkdir(parents=True, exist_ok=True)

    report = {
        "generated_at": generated_at.isoformat(),
        "window_days": args.days,
        "story_count": len(selected),
        "candidate_count": len(stories),
        "unseen_candidate_count": len(unseen_stories),
        "saved_to_database": saved_count,
        "stories": selected,
        "feed_errors": errors,
    }
    json_path = args.output_dir / "news_preview.json"
    markdown_path = args.output_dir / "news_preview.md"
    json_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    markdown_path.write_text(
        build_markdown(selected, errors, args.days, generated_at),
        encoding="utf-8",
    )

    print(f"Collected {len(stories)} qualifying stories; selected {len(selected)}.")
    if store:
        print(f"New stories saved to SQLite: {saved_count} ({args.db_path}).")
    print(f"Feed failures: {len(errors)}.")
    print(f"Saved preview: {markdown_path} and {json_path}")
    for error in errors:
        print(f"WARNING: {error['source']}: {error['error']}", file=sys.stderr)
    return 1 if errors and not stories else 0


if __name__ == "__main__":
    raise SystemExit(main())
