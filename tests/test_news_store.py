import tempfile
import unittest
from pathlib import Path

from news_store import NewsStore


def make_story(link: str = "https://example.com/ai-agent") -> dict:
    return {
        "title": "New AI agent tool",
        "link": link,
        "published_at": "2026-12-04T08:30:00+00:00",
        "date": "2026-12-04",
        "summary": "A description from the RSS feed.",
        "categories": ["agents", "research"],
        "sources": ["Example AI News"],
        "source_weight": 2,
    }


class NewsStoreTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.database_path = Path(self.temporary_directory.name) / "news.db"
        self.store = NewsStore(self.database_path)

    def tearDown(self) -> None:
        self.temporary_directory.cleanup()

    def test_saves_and_lists_stories_with_filters(self) -> None:
        self.assertEqual(self.store.save_stories([make_story()]), 1)

        stories, total = self.store.list_stories(category="agents")

        self.assertEqual(total, 1)
        self.assertEqual(stories[0]["title"], "New AI agent tool")
        self.assertEqual(stories[0]["categories"], ["agents", "research"])
        self.assertEqual(stories[0]["sources"], ["Example AI News"])

        research_stories, research_total = self.store.list_stories(category="research")
        self.assertEqual(research_total, 1)
        self.assertEqual(research_stories[0]["id"], stories[0]["id"])

    def test_duplicate_links_are_not_inserted_twice(self) -> None:
        story = make_story()

        self.assertEqual(self.store.save_stories([story, story]), 1)
        self.assertEqual(self.store.save_stories([story]), 0)
        self.assertEqual(self.store.known_links(), {story["link"]})

    def test_date_range_and_pagination(self) -> None:
        self.store.save_stories([
            make_story("https://example.com/one"),
            {
                **make_story("https://example.com/two"),
                "published_at": "2026-12-03T08:30:00+00:00",
                "date": "2026-12-03",
            },
        ])

        stories, total = self.store.list_stories(
            published_from="2026-12-04",
            published_to="2026-12-04",
            limit=1,
        )

        self.assertEqual(total, 1)
        self.assertEqual(len(stories), 1)
        self.assertTrue(stories[0]["published_at"].startswith("2026-12-04"))

    def test_full_text_search_ranks_matches_and_ignores_punctuation(self) -> None:
        self.store.save_stories([
            {**make_story("https://example.com/harness"),
             "title": "Evaluating agent harness designs",
             "summary": "We compare planner-executor and ReAct loops."},
            {**make_story("https://example.com/vision"),
             "title": "A new image model",
             "summary": "Diffusion results on ImageNet."},
        ])

        results = self.store.search_stories("agent harness: (planner)?")

        self.assertEqual([story["link"] for story in results], ["https://example.com/harness"])
        self.assertEqual(self.store.search_stories("!!!"), [])

    def test_search_indexes_stories_saved_before_the_index_existed(self) -> None:
        self.store.save_stories([make_story()])
        with self.store._connect() as connection:
            connection.execute("DROP TABLE stories_fts")

        results = self.store.search_stories("agent tool")

        self.assertEqual(len(results), 1)


if __name__ == "__main__":
    unittest.main()
