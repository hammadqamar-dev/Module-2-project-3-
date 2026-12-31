import time
from datetime import datetime, timezone
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup

BASE_URL = "https://books.toscrape.com/"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; InsightForgePriceTracker/1.0)"
}


def fetch_page(url: str, timeout: int = 10) -> str | None:
    """Fetch HTML content from a URL with error handling."""
    try:
        response = requests.get(url, headers=HEADERS, timeout=timeout)
        response.raise_for_status()
        response.encoding = "utf-8"
        return response.text
    except requests.exceptions.RequestException as exc:
        print(f"[ERROR] Failed to fetch {url}: {exc}")
        return None


def parse_books_from_page(html: str, page_url: str) -> list[dict]:
    """Extract raw product records from a single catalogue page."""
    soup = BeautifulSoup(html, "html.parser")
    articles = soup.select("article.product_pod")
    scraped_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    raw_products = []
    for article in articles:
        title_tag = article.select_one("h3 a")
        price_tag = article.select_one("p.price_color")
        availability_tag = article.select_one("p.instock.availability")
        rating_tag = article.select_one("p.star-rating")

        if not title_tag or not price_tag:
            continue

        raw_name = title_tag.get("title", "").strip()
        relative_url = title_tag.get("href", "")
        full_url = urljoin(page_url, relative_url)
        raw_price = price_tag.get_text(strip=True)
        raw_availability = (
            availability_tag.get_text(" ", strip=True) if availability_tag else "Unknown"
        )

        # Bonus field: star rating
        rating_classes = rating_tag.get("class", []) if rating_tag else []
        rating = next((c for c in rating_classes if c != "star-rating"), "Unknown")

        raw_products.append(
            {
                "product_name": raw_name,
                "price": raw_price,
                "currency": "GBP",
                "url": full_url,
                "availability": raw_availability,
                "timestamp": scraped_at,
                "rating": rating,
            }
        )

    return raw_products


def get_next_page_url(html: str, current_url: str) -> str | None:
    """Find the 'next' pagination link URL, if available."""
    soup = BeautifulSoup(html, "html.parser")
    next_link = soup.select_one("li.next a")
    if next_link and next_link.get("href"):
        return urljoin(current_url, next_link["href"])
    return None


def scrape_books(max_pages: int = 3, delay_seconds: float = 0.5) -> list[dict]:
    """
    Scrape books across multiple pages starting from the homepage.
    Set max_pages=50 to scrape the entire catalog (1,000 books).
    """
    all_raw_products = []
    current_url = BASE_URL
    page_count = 0

    while current_url and page_count < max_pages:
        page_count += 1
        print(f"[INFO] Scraping page {page_count}: {current_url}")
        html = fetch_page(current_url)
        if not html:
            print(f"[WARN] Skipping page {page_count} due to fetch error.")
            break

        page_products = parse_books_from_page(html, current_url)
        all_raw_products.extend(page_products)
        print(f"[INFO] Found {len(page_products)} products on page {page_count}.")

        current_url = get_next_page_url(html, current_url)
        if current_url and page_count < max_pages:
            time.sleep(delay_seconds)

    print(f"[INFO] Finished scraping {page_count} page(s), {len(all_raw_products)} raw records.")
    return all_raw_products
