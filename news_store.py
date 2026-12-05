"""SQLite persistence for collected AI news stories."""

import json
import os
import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


DEFAULT_DATABASE_PATH = Path(
    os.getenv("NEWS_DATABASE_PATH", "data/news.db")
)


class NewsStore:
    """Small SQLite repository used by the collector and HTTP API."""

    def __init__(self, database_path: str | Path = DEFAULT_DATABASE_PATH) -> None:
        self.database_path = Path(database_path)

    def _connect(self) -> sqlite3.Connection:
        if str(self.database_path) != ":memory:":
            self.database_path.parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def initialize(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS stories (
                    id INTEGER PRIMARY KEY,
                    title TEXT NOT NULL,
                    link TEXT NOT NULL UNIQUE,
                    published_at TEXT NOT NULL,
                    summary TEXT NOT NULL,
                    categories_json TEXT NOT NULL,
                    sources_json TEXT NOT NULL,
                    source_weight INTEGER NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS story_categories (
                    story_id INTEGER NOT NULL REFERENCES stories(id) ON DELETE CASCADE,
                    category TEXT NOT NULL,
                    PRIMARY KEY (story_id, category)
                )
                """
            )
            connection.execute(
                "CREATE INDEX IF NOT EXISTS idx_stories_published_at ON stories(published_at)"
            )
            connection.execute(
                "CREATE INDEX IF NOT EXISTS idx_story_categories_category ON story_categories(category)"
            )
            self._initialize_search_index(connection)

    @staticmethod
    def _initialize_search_index(connection: sqlite3.Connection) -> None:
        """Keep an FTS5 full-text index of titles and summaries in sync with stories."""
        already_exists = connection.execute(
            "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'stories_fts'"
        ).fetchone()
        connection.execute(
            """
            CREATE VIRTUAL TABLE IF NOT EXISTS stories_fts USING fts5(
                title, summary,
                content='stories', content_rowid='id',
                tokenize='porter unicode61 remove_diacritics 2'
            )
            """
        )
        connection.executescript(
            """
            CREATE TRIGGER IF NOT EXISTS stories_fts_insert AFTER INSERT ON stories BEGIN
                INSERT INTO stories_fts(rowid, title, summary)
                VALUES (new.id, new.title, new.summary);
            END;
            CREATE TRIGGER IF NOT EXISTS stories_fts_delete AFTER DELETE ON stories BEGIN
                INSERT INTO stories_fts(stories_fts, rowid, title, summary)
                VALUES ('delete', old.id, old.title, old.summary);
            END;
            CREATE TRIGGER IF NOT EXISTS stories_fts_update AFTER UPDATE ON stories BEGIN
                INSERT INTO stories_fts(stories_fts, rowid, title, summary)
                VALUES ('delete', old.id, old.title, old.summary);
                INSERT INTO stories_fts(rowid, title, summary)
                VALUES (new.id, new.title, new.summary);
            END;
            """
        )
        if not already_exists:
            # Index stories saved before the search index existed.
            connection.execute("INSERT INTO stories_fts(stories_fts) VALUES ('rebuild')")

    def search_stories(self, query: str, limit: int = 5) -> list[dict[str, Any]]:
        """Return the stories that best match the query words, ranked by BM25."""
        words = re.findall(r"\w+", query.lower())
        if not words:
            return []
        # Quote every word so punctuation in the query cannot break FTS5 syntax.
        match_expression = " OR ".join(f'"{word}"' for word in words)
        self.initialize()
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT s.id, s.title, s.link, s.published_at, s.summary,
                       s.categories_json, s.sources_json, s.source_weight, s.created_at
                FROM stories_fts
                JOIN stories s ON s.id = stories_fts.rowid
                WHERE stories_fts MATCH ?
                ORDER BY bm25(stories_fts, 3.0, 1.0)
                LIMIT ?
                """,
                (match_expression, limit),
            ).fetchall()
        return [self._row_to_story(row) for row in rows]

    @staticmethod
    def _row_to_story(row: sqlite3.Row) -> dict[str, Any]:
        return {
            "id": row["id"],
            "title": row["title"],
            "link": row["link"],
            "published_at": row["published_at"],
            "summary": row["summary"],
            "categories": json.loads(row["categories_json"]),
            "sources": json.loads(row["sources_json"]),
            "source_weight": row["source_weight"],
            "created_at": row["created_at"],
        }

    def known_links(self) -> set[str]:
        self.initialize()
        with self._connect() as connection:
            rows = connection.execute("SELECT link FROM stories").fetchall()
        return {row["link"] for row in rows}

    def save_stories(self, stories: list[dict[str, Any]]) -> int:
        """Insert unseen stories and return the number inserted."""
        self.initialize()
        inserted = 0
        created_at = datetime.now(timezone.utc).isoformat()
        with self._connect() as connection:
            for story in stories:
                cursor = connection.execute(
                    """
                    INSERT OR IGNORE INTO stories (
                        title, link, published_at, summary, categories_json,
                        sources_json, source_weight, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        story["title"],
                        story["link"],
                        story["published_at"],
                        story["summary"],
                        json.dumps(story["categories"], ensure_ascii=False),
                        json.dumps(story["sources"], ensure_ascii=False),
                        story["source_weight"],
                        created_at,
                    ),
                )
                if cursor.rowcount == 0:
                    continue
                inserted += 1
                story_id = cursor.lastrowid
                connection.executemany(
                    "INSERT INTO story_categories (story_id, category) VALUES (?, ?)",
                    [(story_id, category) for category in story["categories"]],
                )
        return inserted

    def list_stories(
        self,
        *,
        limit: int = 20,
        offset: int = 0,
        category: str | None = None,
        published_from: str | None = None,
        published_to: str | None = None,
    ) -> tuple[list[dict[str, Any]], int]:
        """Return a page of stories and the total matching count."""
        self.initialize()
        conditions = []
        parameters: list[Any] = []
        if category:
            conditions.append(
                "EXISTS (SELECT 1 FROM story_categories c "
                "WHERE c.story_id = stories.id AND c.category = ?)"
            )
            parameters.append(category)
        if published_from:
            conditions.append("substr(published_at, 1, 10) >= ?")
            parameters.append(published_from)
        if published_to:
            conditions.append("substr(published_at, 1, 10) <= ?")
            parameters.append(published_to)
        where_clause = f" WHERE {' AND '.join(conditions)}" if conditions else ""

        with self._connect() as connection:
            total = connection.execute(
                f"SELECT COUNT(*) FROM stories{where_clause}",
                parameters,
            ).fetchone()[0]
            rows = connection.execute(
                f"""
                SELECT id, title, link, published_at, summary,
                       categories_json, sources_json, source_weight, created_at
                FROM stories
                {where_clause}
                ORDER BY published_at DESC, id DESC
                LIMIT ? OFFSET ?
                """,
                [*parameters, limit, offset],
            ).fetchall()

        stories = [
            {
                "id": row["id"],
                "title": row["title"],
                "link": row["link"],
                "published_at": row["published_at"],
                "summary": row["summary"],
                "categories": json.loads(row["categories_json"]),
                "sources": json.loads(row["sources_json"]),
                "source_weight": row["source_weight"],
                "created_at": row["created_at"],
            }
            for row in rows
        ]
        return stories, total

    def get_story(self, story_id: int) -> dict[str, Any] | None:
        self.initialize()
        with self._connect() as connection:
            row = connection.execute(
                """
                SELECT id, title, link, published_at, summary,
                       categories_json, sources_json, source_weight, created_at
                FROM stories
                WHERE id = ?
                """,
                (story_id,),
            ).fetchone()
        if row is None:
            return None
        return {
            "id": row["id"],
            "title": row["title"],
            "link": row["link"],
            "published_at": row["published_at"],
            "summary": row["summary"],
            "categories": json.loads(row["categories_json"]),
            "sources": json.loads(row["sources_json"]),
            "source_weight": row["source_weight"],
            "created_at": row["created_at"],
        }
