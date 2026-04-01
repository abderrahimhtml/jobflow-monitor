import json
import pandas as pd
from pathlib import Path
from datetime import datetime
from pydantic import ValidationError

from models.job_offer import JobOffer
from pipeline.alertas import enviar_alerta

BRONZE_DIR = Path("data/bronze")
SILVER_DIR = Path("data/silver")
SILVER_DIR.mkdir(parents=True, exist_ok=True)

UMBRAL_ERRORES = 0.10


def transformar_ofertas(ruta_bronze: Path = None) -> Path | None:
    if ruta_bronze is None:
        archivos = sorted(BRONZE_DIR.glob("*.json"))
        if not archivos:
            print("[Transform] No hay archivos en Bronze.")
            return None
        ruta_bronze = archivos[-1]

    print(f"[Transform] Procesando {ruta_bronze.name}...")

    with open(ruta_bronze, "r", encoding="utf-8") as f:
        raw = json.load(f)

    resultados = raw.get("results", [])
    total = len(resultados)

    if total == 0:
        print("[Transform] El archivo no contiene ofertas.")
        return None

    ofertas_validas = []
    errores = []

    for item in resultados:
        try:
            oferta = JobOffer(
                id=str(item.get("id", "")),
                title=item.get("title", ""),
                company=item.get("company", {}).get("display_name", "Unknown"),
                location=item.get("location", {}).get("display_name", "Unknown"),
                salary_min=item.get("salary_min"),
                salary_max=item.get("salary_max"),
                description=item.get("description", ""),
                created=item.get("created", ""),
                redirect_url=item.get("redirect_url", ""),
            )
            ofertas_validas.append(oferta.model_dump())
        except (ValidationError, Exception) as e:
            errores.append({"item": item.get("id", "?"), "error": str(e)})

    tasa_error = len(errores) / total
    print(f"[Transform] Válidas: {len(ofertas_validas)} | Errores: {len(errores)} | Tasa: {tasa_error:.1%}")

    if tasa_error > UMBRAL_ERRORES:
        mensaje = (
            f"⚠️ <b>Alerta jobflow-monitor</b>\n\n"
            f"Se ha detectado una degradación en la calidad de los datos de Adzuna.\n\n"
            f"• Total ofertas: {total}\n"
            f"• Ofertas con error: {len(errores)}\n"
            f"• Tasa de error: {tasa_error:.1%} (umbral: {UMBRAL_ERRORES:.0%})\n\n"
            f"Proceso detenido para evitar contaminar el Data Warehouse."
        )
        enviar_alerta(mensaje)
        raise ValueError(f"[Transform] PIPELINE DETENIDO — tasa de error {tasa_error:.1%} supera el umbral.")

    df = pd.DataFrame(ofertas_validas)
    df["processed_at"] = datetime.now().isoformat()

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    ruta_silver = SILVER_DIR / f"ofertas_clean_{timestamp}.parquet"
    df.to_parquet(ruta_silver, index=False)

    print(f"[Transform] Parquet guardado en {ruta_silver}")
    return ruta_silver


if __name__ == "__main__":
    transformar_ofertas()