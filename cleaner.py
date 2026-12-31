import html
import re


def clean_price(raw_price: str) -> float | None:
    """Strip currency symbols and convert price string to float."""
    if not raw_price:
        return None
    cleaned = re.sub(r"[^\d.]", "", str(raw_price))
    try:
        return round(float(cleaned), 2)
    except ValueError:
        return None


def clean_text(text: str) -> str:
    """Unescape HTML entities and collapse extra whitespace."""
    if not text:
        return ""
    unescaped = html.unescape(str(text))
    return re.sub(r"\s+", " ", unescaped).strip()


def clean_availability(raw_availability: str) -> str:
    """Normalize stock text to 'In Stock' or 'Out of Stock'."""
    text = clean_text(raw_availability).lower()
    if "in stock" in text:
        return "In Stock"
    if "out of stock" in text:
        return "Out of Stock"
    return "Unknown"


def clean_products(raw_products: list[dict]) -> list[dict]:
    """Clean all product records and remove duplicates by URL."""
    cleaned_records = []
    seen_urls = set()

    for item in raw_products:
        url = clean_text(item.get("url", ""))
        if not url or url in seen_urls:
            continue

        price = clean_price(item.get("price", ""))
        name = clean_text(item.get("product_name", ""))
        if price is None or not name:
            continue

        seen_urls.add(url)
        cleaned_records.append(
            {
                "product_name": name,
                "price": price,
                "currency": clean_text(item.get("currency", "GBP")).upper(),
                "url": url,
                "availability": clean_availability(item.get("availability", "")),
                "timestamp": clean_text(item.get("timestamp", "")),
                "rating": clean_text(item.get("rating", "Unknown")),
            }
        )

    return cleaned_records
