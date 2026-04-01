import requests
import json
import os
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

APP_ID = os.getenv("ADZUNA_APP_ID")
APP_KEY = os.getenv("ADZUNA_APP_KEY")

BRONZE_DIR = Path("data/bronze")
BRONZE_DIR.mkdir(parents=True, exist_ok=True)


def extraer_ofertas(pais: str = "gb", resultados: int = 50) -> dict:
    url = f"https://api.adzuna.com/v1/api/jobs/{pais}/search/1"
    params = {
        "app_id": APP_ID,
        "app_key": APP_KEY,
        "results_per_page": resultados,
        "what": "data engineer",
        "content-type": "application/json",
    }

    print(f"[Extract] Llamando a Adzuna API ({pais})...")
    response = requests.get(url, params=params, timeout=15)
    response.raise_for_status()
    data = response.json()

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    ruta = BRONZE_DIR / f"ofertas_{pais}_{timestamp}.json"
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"[Extract] {len(data.get('results', []))} ofertas guardadas en {ruta}")
    return data


if __name__ == "__main__":
    extraer_ofertas()