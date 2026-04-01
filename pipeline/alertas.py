import requests
import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")


def enviar_alerta(mensaje: str) -> None:
    if not BOT_TOKEN or not CHAT_ID:
        print(f"[ALERTA — Telegram no configurado]: {mensaje}")
        return

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {"chat_id": CHAT_ID, "text": mensaje, "parse_mode": "HTML"}

    try:
        r = requests.post(url, json=payload, timeout=10)
        r.raise_for_status()
        print("[Telegram] Alerta enviada correctamente.")
    except requests.RequestException as e:
        print(f"[Telegram] Error al enviar alerta: {e}")