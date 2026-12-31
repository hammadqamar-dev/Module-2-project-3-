import time
import schedule
from main import run_pipeline


def job():
    run_pipeline(max_pages=3)


if __name__ == "__main__":
    print("[INFO] Local scheduler started (runs every 30 minutes). Press Ctrl+C to stop.")
    job()
    schedule.every(30).minutes.do(job)

    while True:
        schedule.run_pending()
        time.sleep(1)
