import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

from news_collector import (
    FEEDS,
    collect_stories,
    parse_entry,
    select_top_stories,
)


class NewsCollectorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.now = datetime(2026, 12, 4, 12, tzinfo=timezone.utc)
        self.source = FEEDS[0]

    def test_parse_entry_keeps_recent_relevant_story(self) -> None:
        published = self.now - timedelta(hours=2)
        entry = {
            "title": "New AI agent tool-use research",
            "link": "https://example.com/story?utm_source=rss",
            "published_parsed": published.timetuple(),
            "summary": "<p>Research on autonomous agents.</p>",
        }

        story = parse_entry(entry, self.source, self.now, days=1)

        self.assertIsNotNone(story)
        assert story is not None
        self.assertEqual(story["link"], "https://example.com/story")
        self.assertIn("agents", story["categories"])
        self.assertEqual(story["date"], "2026-12-04")

    def test_parse_entry_rejects_old_or_unrelated_story(self) -> None:
        old_entry = {
            "title": "Old AI agent research",
            "link": "https://example.com/old",
            "published_parsed": (self.now - timedelta(days=3)).timetuple(),
        }
        unrelated_entry = {
            "title": "A recipe for bread",
            "link": "https://example.com/bread",
            "published_parsed": (self.now - timedelta(hours=1)).timetuple(),
        }

        self.assertIsNone(parse_entry(old_entry, self.source, self.now, days=1))
        self.assertIsNone(parse_entry(unrelated_entry, self.source, self.now, days=1))

    def test_parse_entry_rejects_missing_summary(self) -> None:
        entry = {
            "title": "New AI agent tool-use research",
            "link": "https://example.com/without-description",
            "published_parsed": (self.now - timedelta(hours=1)).timetuple(),
        }

        self.assertIsNone(parse_entry(entry, self.source, self.now, days=1))

    def test_parse_entry_rejects_arxiv_replacement_updates(self) -> None:
        entry = {
            "title": "New AI agent tool-use research",
            "link": "https://arxiv.org/abs/2612.00001",
            "published_parsed": (self.now - timedelta(hours=1)).timetuple(),
            "summary": "Announce Type: replace Abstract: Revised paper.",
        }

        self.assertIsNone(parse_entry(entry, self.source, self.now, days=1))

    def test_selection_reserves_two_agent_stories_then_prefers_other_topics(self) -> None:
        stories = []
        for index, topic in enumerate(
            ["agent", "agentic", "model", "research", "product", "model"]
        ):
            published = self.now - timedelta(hours=index)
            stories.append({
                "title": f"Story {index} about {topic}",
                "link": f"https://example.com/{index}",
                "published_at": published.isoformat(),
                "date": published.date().isoformat(),
                "summary": f"{topic} update",
                "categories": (
                    ["agents"]
                    if topic in {"agent", "agentic"}
                    else [{"model": "models", "research": "research", "product": "products"}[topic]]
                ),
                "sources": ["Test source"],
                "source_weight": 2,
            })

        selected = select_top_stories(stories, limit=5, now=self.now)

        self.assertEqual(len(selected), 5)
        self.assertEqual(sum("agents" in story["categories"] for story in selected), 2)

    def test_feed_failures_are_reported_without_hiding_other_feeds(self) -> None:
        source = {"name": "Test feed", "url": "https://example.com/feed.xml", "weight": 1}
        with patch("news_collector.fetch_feed", side_effect=OSError("offline")):
            stories, errors = collect_stories(
                [source],
                days=1,
                now=self.now,
            )

        self.assertEqual(stories, [])
        self.assertEqual(errors[0]["source"], "Test feed")
        self.assertIn("offline", errors[0]["error"])


if __name__ == "__main__":
    unittest.main()
