import duckdb
import pandas as pd
from pathlib import Path
from datetime import datetime

SILVER_DIR = Path("data/silver")
GOLD_DIR = Path("data/gold")
GOLD_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = GOLD_DIR / "jobflow.duckdb"


def cargar_a_duckdb(ruta_parquet: Path = None) -> None:
    if ruta_parquet is None:
        archivos = sorted(SILVER_DIR.glob("*.parquet"))
        if not archivos:
            print("[Load] No hay archivos Parquet en Silver.")
            return
        ruta_parquet = archivos[-1]

    print(f"[Load] Cargando {ruta_parquet.name} en DuckDB...")

    con = duckdb.connect(str(DB_PATH))

    con.execute("""
        CREATE TABLE IF NOT EXISTS ofertas (
            id VARCHAR,
            title VARCHAR,
            company VARCHAR,
            location VARCHAR,
            salary_min DOUBLE,
            salary_max DOUBLE,
            description VARCHAR,
            created TIMESTAMP WITH TIME ZONE,
            redirect_url VARCHAR,
            processed_at VARCHAR
        )
    """)

    df = pd.read_parquet(ruta_parquet)
    existing_ids = con.execute("SELECT id FROM ofertas").df()["id"].tolist()
    df_new = df[~df["id"].isin(existing_ids)]

    if df_new.empty:
        print("[Load] No hay ofertas nuevas que insertar.")
        con.close()
        return

    con.execute("INSERT INTO ofertas SELECT * FROM df_new")

    con.execute("""
        CREATE OR REPLACE VIEW v_resumen_ubicacion AS
        SELECT
            location,
            COUNT(*) AS total_ofertas,
            ROUND(AVG(salary_min), 0) AS salario_medio_min,
            ROUND(AVG(salary_max), 0) AS salario_medio_max
        FROM ofertas
        WHERE salary_min IS NOT NULL
        GROUP BY location
        ORDER BY total_ofertas DESC
    """)

    con.execute("""
        CREATE OR REPLACE VIEW v_resumen_empresa AS
        SELECT
            company,
            COUNT(*) AS total_ofertas,
            ROUND(AVG(salary_min), 0) AS salario_medio
        FROM ofertas
        GROUP BY company
        ORDER BY total_ofertas DESC
        LIMIT 20
    """)

    total = con.execute("SELECT COUNT(*) FROM ofertas").fetchone()[0]
    print(f"[Load] Insertadas {len(df_new)} ofertas nuevas. Total en DW: {total}")
    con.close()


if __name__ == "__main__":
    cargar_a_duckdb()