# AI News Researcher

A learning project that collects recent AI stories from curated RSS feeds,
stores selected stories in SQLite, and exposes a read-only FastAPI archive.

## Local setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Generate a preview

The collector does not write to the database unless `--save-to-db` is supplied.
Preview files are written to the project root and ignored by Git.

```bash
python news_collector.py --days 1
```

To collect the last seven days and persist newly selected stories:

```bash
python news_collector.py --days 7 --save-to-db
```

The default SQLite file is `data/news.db`. Set `NEWS_DATABASE_PATH` to use a
different location. When database saving is enabled, stories already in the
database are excluded from future selections.

## Run the API

```bash
uvicorn api:app --reload
```

The API is read-only for now:

- `GET /health`
- `GET /api/stories?limit=20&offset=0`
- `GET /api/stories?category=agents`
- `GET /api/stories?published_from=2026-12-01&published_to=2026-12-07`
- `GET /api/stories/{id}`

FastAPI's interactive API documentation is available at `http://127.0.0.1:8000/docs`.
The development CORS allowlist currently permits a Next.js app on localhost port
3000.

## Run the website

The frontend is in `frontend/` and reads the API from
`http://127.0.0.1:8000` by default. Start the API and frontend in separate
terminals:

Terminal 1, from the project root:

```bash
source .venv/bin/activate
uvicorn api:app --reload
```

Terminal 2:

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:3000`. To use a different backend URL, set `API_URL`
in the frontend server environment before starting Next.js.

## Tests

```bash
python -m unittest discover -s tests -v
```

The collector currently uses transparent keyword rules for categories and
selection. Feed summaries are shown as supplied; linked full articles are not
fetched. Review the preview before treating it as editorially verified news.

The frontend is a read-only archive for now. It does not trigger collection,
publish stories, or send email.

## Schedule the daily collection

After reviewing the collected stories, start the standalone scheduler from the
project root:

```bash
source .venv/bin/activate
python scheduler.py
```

It collects stories published in the previous 24 hours at **09:00
Europe/Paris** and saves new stories to SQLite. Keep this process and the
computer running; stopping it pauses future scheduled collections. The API
does not start its own scheduler, which avoids running duplicate jobs when the
API is restarted or scaled.

## Reproducible runs with Docker

The image pins the exact package versions used for the reported results (`requirements.lock`).
The API key (`.env`), the news archive (`data/`) and the evaluation files (`evaluation/`) are
mounted at run time, never copied into the image.

```bash
docker compose run --rm tests        # unit tests (no API key, no network)
docker compose run --rm score        # rebuild evaluation/veille_report.md from saved results
docker compose run --rm agent        # chat with the agent (web search + archive)
docker compose run --rm benchmark --modes archive --repetitions 1
docker compose run --rm judge --judge-model google/gemma-4-31b-it
docker compose up api                # archive API on http://localhost:8000
```
