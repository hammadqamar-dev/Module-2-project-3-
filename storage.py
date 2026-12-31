from pathlib import Path
import pandas as pd

DATA_DIR = Path("data")
LATEST_CSV = DATA_DIR / "products.csv"
LATEST_JSON = DATA_DIR / "products.json"
HISTORY_CSV = DATA_DIR / "price_history.csv"


def ensure_data_dir() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)


def save_latest_snapshot(records: list[dict]) -> pd.DataFrame:
    """Save the latest deduplicated dataset to CSV and JSON."""
    ensure_data_dir()
    df = pd.DataFrame(records)
    df.drop_duplicates(subset=["url"], keep="last", inplace=True)
    df.to_csv(LATEST_CSV, index=False, encoding="utf-8")
    df.to_json(LATEST_JSON, orient="records", indent=2, force_ascii=False)
    print(f"[INFO] Saved {len(df)} records to {LATEST_CSV} and {LATEST_JSON}")
    return df


def append_price_history(records: list[dict]) -> None:
    """Append new scraped records to price_history.csv without overwriting."""
    ensure_data_dir()
    new_df = pd.DataFrame(records)
    if HISTORY_CSV.exists():
        new_df.to_csv(HISTORY_CSV, mode="a", header=False, index=False, encoding="utf-8")
    else:
        new_df.to_csv(HISTORY_CSV, index=False, encoding="utf-8")
    print(f"[INFO] Appended {len(new_df)} records to {HISTORY_CSV}")


def load_previous_prices() -> dict[str, float]:
    """Load the most recent saved price per product URL from products.csv."""
    if not LATEST_CSV.exists():
        return {}
    df = pd.read_csv(LATEST_CSV)
    if df.empty or "url" not in df.columns or "price" not in df.columns:
        return {}
    return dict(zip(df["url"], df["price"].astype(float)))
