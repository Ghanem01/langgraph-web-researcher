import subprocess
import sys
import unittest
from datetime import datetime
from unittest.mock import Mock, patch
from zoneinfo import ZoneInfo

from scheduler import PROJECT_ROOT, TIMEZONE, create_scheduler, run_daily_pipeline


class DailySchedulerTests(unittest.TestCase):
    def test_job_is_scheduled_for_nine_in_paris_time(self) -> None:
        scheduler = create_scheduler()
        job = scheduler.get_jobs()[0]

        self.assertEqual(job.id, "daily-ai-news-collection")
        self.assertEqual(job.trigger.timezone, ZoneInfo("Europe/Paris"))
        next_run = job.trigger.get_next_fire_time(
            None,
            datetime(2026, 12, 4, 8, 59, tzinfo=TIMEZONE),
        )
        self.assertEqual(next_run, datetime(2026, 12, 4, 9, 0, tzinfo=TIMEZONE))

    @patch("scheduler.subprocess.run")
    def test_daily_job_runs_collector_with_database_saving(
        self,
        run_process: Mock,
    ) -> None:
        run_daily_pipeline()

        run_process.assert_called_once_with(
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

    @patch(
        "scheduler.subprocess.run",
        side_effect=subprocess.CalledProcessError(1, "collector"),
    )
    def test_daily_job_does_not_hide_collector_failures(
        self,
        run_process: Mock,
    ) -> None:
        with self.assertRaises(subprocess.CalledProcessError):
            run_daily_pipeline()


if __name__ == "__main__":
    unittest.main()
