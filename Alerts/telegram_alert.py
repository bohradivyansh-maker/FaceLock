"""
Telegram Security Alert Module
Sends intruder notifications with images.
"""

import os
import requests
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv


load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")


def send_intruder_alert(app_name, image_path=None, timestamp=None):
    """
    Send intruder alert via Telegram.

    Args:
        app_name (str): Application being accessed
        image_path (str): Path to intruder snapshot
        timestamp (str): Event timestamp
    """
    if not BOT_TOKEN or not CHAT_ID:
        return False

    if timestamp is None:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    try:
        caption = (
            "🚨 *SECURITY ALERT*\n\n"
            f"*Application:* {app_name}\n"
            f"*Time:* {timestamp}\n"
            "*Status:* Unauthorized access blocked"
        )

        url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendPhoto"

        if image_path and Path(image_path).exists():
            with open(image_path, "rb") as img:
                requests.post(
                    url,
                    data={
                        "chat_id": CHAT_ID,
                        "caption": caption,
                        "parse_mode": "Markdown"
                    },
                    files={"photo": img},
                    timeout=5
                )
        else:
            # fallback to text-only alert
            requests.post(
                f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
                json={
                    "chat_id": CHAT_ID,
                    "text": caption,
                    "parse_mode": "Markdown"
                },
                timeout=5
            )

        return True

    except Exception:
        # fail silently – security flow must not break
        return False
