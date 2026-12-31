import os
from dotenv import load_dotenv
from scraper import scrape_books
from cleaner import clean_products
from storage import (
    load_previous_prices,
    save_latest_snapshot,
    append_price_history,
)
from alerts import detect_price_drops, trigger_alerts

load_dotenv()


def run_pipeline(max_pages: int = 3) -> None:
    print("=== Starting Price Tracker Pipeline ===")
    previous_prices = load_previous_prices()

    raw_products = scrape_books(max_pages=max_pages)
    if not raw_products:
        print("[WARN] No products scraped. Exiting.")
        return

    cleaned_products = clean_products(raw_products)
    print(f"[INFO] Cleaned records (deduplicated): {len(cleaned_products)}")

    target_env = os.getenv("TARGET_PRICE")
    target_price = float(target_env) if target_env else None

    drops = detect_price_drops(cleaned_products, previous_prices, target_price)
    trigger_alerts(drops)

    save_latest_snapshot(cleaned_products)
    append_price_history(cleaned_products)
    print("=== Pipeline Completed Successfully ===")


if __name__ == "__main__":
    pages = int(os.getenv("MAX_PAGES", "3"))
    run_pipeline(max_pages=pages)
