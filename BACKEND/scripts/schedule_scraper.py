"""Scheduler basique pour exécuter le scraper périodiquement en local.
Utilise APScheduler (BackgroundScheduler).
"""
from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime
import time
from scripts.run_scraper import run_once


def start_scheduler(interval_minutes: int = 60):
    sched = BackgroundScheduler()
    sched.add_job(run_once, 'interval', minutes=interval_minutes, next_run_time=datetime.now())
    sched.start()
    print(f"Scheduler démarré — exécution toutes les {interval_minutes} minutes")
    try:
        while True:
            time.sleep(1)
    except (KeyboardInterrupt, SystemExit):
        sched.shutdown()
        print("Scheduler arrêté")


if __name__ == '__main__':
    start_scheduler(60)
