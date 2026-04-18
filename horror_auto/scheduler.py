"""
scheduler.py — Runs the pipeline automatically every N hours.

Usage:
    python scheduler.py

Keeps running in the background and calls main.py on the interval
set in config.POST_INTERVAL_HOURS (default: every 6 hours).
Press Ctrl+C to stop.
"""
import time
import logging
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.interval import IntervalTrigger
import config
from main import run_pipeline

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("scheduler.log"),
        logging.StreamHandler(),
    ],
)
log = logging.getLogger(__name__)


def job():
    log.info("Scheduler triggered — running pipeline...")
    try:
        run_pipeline()
    except Exception as e:
        log.error(f"Pipeline error: {e}", exc_info=True)


if __name__ == "__main__":
    scheduler = BlockingScheduler()
    scheduler.add_job(
        job,
        trigger=IntervalTrigger(hours=config.POST_INTERVAL_HOURS),
        id="horror_pipeline",
        name="Horror Auto Pipeline",
        replace_existing=True,
    )

    log.info(f"Scheduler started — posting every {config.POST_INTERVAL_HOURS} hours.")
    log.info("Running first job immediately...")

    # Run once immediately on start
    job()

    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        log.info("Scheduler stopped.")
