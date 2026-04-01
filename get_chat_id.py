import requests
import os
from dotenv import load_dotenv

load_dotenv()

token = os.getenv("TELEGRAM_BOT_TOKEN")
r = requests.get(f"https://api.telegram.org/bot{token}/getUpdates")
data = r.json()

if data["result"]:
    chat_id = data["result"][0]["message"]["chat"]["id"]
    print(f"Tu CHAT_ID es: {chat_id}")
else:
    print("No hay mensajes. Envía cualquier mensaje a tu bot en Telegram primero y vuelve a ejecutar.")