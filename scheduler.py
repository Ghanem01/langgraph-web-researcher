"""Run the daily AI news collection workflow at 09:00 Europe/Paris."""

import logging
import subprocess
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger


PROJECT_ROOT = Path(__file__).resolve().parent
TIMEZONE = ZoneInfo("Europe/Paris")


def run_daily_pipeline() -> None:
    """Run the existing collector and let failures reach the scheduler logs."""
    logging.info("Starting the daily AI news collection.")
    subprocess.run(
        [
            sys.executable,
            str(PROJECT_ROOT / "news_collector.py"),
            "--days",
            "1",
            "--save-to-db",
        ],
        cwd=PROJECT_ROOT,
        check=True,
    )
    logging.info("Daily AI news collection finished successfully.")


def create_scheduler() -> BlockingScheduler:
    """Configure one daily job without coupling it to the API server."""
    scheduler = BlockingScheduler(timezone=TIMEZONE)
    scheduler.add_job(
        run_daily_pipeline,
        trigger=CronTrigger(hour=9, minute=0, timezone=TIMEZONE),
        id="daily-ai-news-collection",
        name="Collect and save daily AI news",
        max_instances=1,
        coalesce=True,
        misfire_grace_time=3600,
    )
    return scheduler


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
    )
    scheduler = create_scheduler()
    logging.info(
        "Scheduler started; the next collection is scheduled for 09:00 %s.",
        TIMEZONE.key,
    )
    try:
        scheduler.start()
    except KeyboardInterrupt:
        logging.info("Scheduler stopped.")


if __name__ == "__main__":
    main()
