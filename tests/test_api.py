import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

from api import create_app
from news_store import NewsStore
from tests.test_news_store import make_story


class NewsApiTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.database_path = Path(self.temporary_directory.name) / "api.db"
        self.store = NewsStore(self.database_path)
        self.store.save_stories([make_story()])
        self.client = TestClient(create_app(self.database_path))

    def tearDown(self) -> None:
        self.client.close()
        self.temporary_directory.cleanup()

    def test_health_endpoint(self) -> None:
        response = self.client.get("/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    def test_list_stories_and_filter_by_category(self) -> None:
        response = self.client.get("/api/stories", params={"category": "agents"})

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["total"], 1)
        self.assertEqual(payload["items"][0]["title"], "New AI agent tool")

    def test_invalid_category_is_rejected(self) -> None:
        response = self.client.get("/api/stories", params={"category": "unknown"})

        self.assertEqual(response.status_code, 422)

    def test_get_missing_story_returns_404(self) -> None:
        response = self.client.get("/api/stories/999")

        self.assertEqual(response.status_code, 404)


if __name__ == "__main__":
    unittest.main()
