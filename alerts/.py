import os
import smtplib
from email.message import EmailMessage
from pathlib import Path
import requests
from dotenv import load_dotenv

load_dotenv()

ALERT_LOG = Path("data/alerts.log")


def detect_price_drops(
    new_records: list[dict],
    previous_prices: dict[str, float],
    target_price: float | None = None,
) -> list[dict]:
    """Detect products whose price dropped or went below target_price."""
    drops = []
    for item in new_records:
        url = item["url"]
        new_price = float(item["price"])
        old_price = previous_prices.get(url)

        if old_price is not None and new_price < old_price:
            drops.append(
                {
                    "product_name": item["product_name"],
                    "old_price": old_price,
                    "new_price": new_price,
                    "currency": item["currency"],
                    "url": url,
                    "reason": "Price dropped compared to previous run",
                }
            )
        elif target_price is not None and new_price <= target_price:
            drops.append(
                {
                    "product_name": item["product_name"],
                    "old_price": old_price,
                    "new_price": new_price,
                    "currency": item["currency"],
                    "url": url,
                    "reason": f"Price <= target ({target_price})",
                }
            )
    return drops


def log_alerts(drops: list[dict]) -> None:
    """Print alerts to console and append them to data/alerts.log."""
    ALERT_LOG.parent.mkdir(parents=True, exist_ok=True)
    with ALERT_LOG.open("a", encoding="utf-8") as f:
        for drop in drops:
            msg = (
                f"[ALERT] {drop['product_name']} | "
                f"Old: {drop['old_price']} -> New: {drop['new_price']} {drop['currency']} | "
                f"Reason: {drop['reason']} | {drop['url']}"
            )
            print(msg)
            f.write(msg + "\n")


def send_telegram_alert(message: str) -> None:
    """Send optional Telegram alert if credentials exist in .env."""
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")
    if not token or not chat_id:
        return
    try:
        url = f"https://api.telegram.org/bot{token}/sendMessage"
        requests.post(url, json={"chat_id": chat_id, "text": message}, timeout=10)
    except requests.exceptions.RequestException as exc:
        print(f"[WARN] Telegram alert failed: {exc}")


def send_email_alert(subject: str, body: str) -> None:
    """Send optional Email alert via SMTP if credentials exist in .env."""
    smtp_host = os.getenv("SMTP_HOST")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    sender = os.getenv("EMAIL_SENDER")
    password = os.getenv("EMAIL_PASSWORD")
    recipient = os.getenv("EMAIL_RECIPIENT")
    if not all([smtp_host, sender, password, recipient]):
        return
    try:
        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = sender
        msg["To"] = recipient
        msg.set_content(body)
        with smtplib.SMTP(smtp_host, smtp_port, timeout=10) as server:
            server.starttls()
            server.login(sender, password)
            server.send_message(msg)
    except Exception as exc:
        print(f"[WARN] Email alert failed: {exc}")


def trigger_alerts(drops: list[dict]) -> None:
    """Dispatch alerts via console/log, Telegram, and Email."""
    if not drops:
        print("[INFO] No price drops detected.")
        return

    log_alerts(drops)

    summary_lines = [
        f"- {d['product_name']}: {d['new_price']} {d['currency']} ({d['reason']})"
        for d in drops[:10]
    ]
    summary = "Price Tracker Alerts:\n" + "\n".join(summary_lines)
    send_telegram_alert(summary)
    send_email_alert("Price Tracker Alert", summary)
