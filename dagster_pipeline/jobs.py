from dagster import op, job, Out, In, schedule, RunRequest
from pathlib import Path

from pipeline.extract import extraer_ofertas
from pipeline.transform import transformar_ofertas
from pipeline.load import cargar_a_duckdb


@op(out=Out(str))
def op_extract(context):
    context.log.info("Iniciando extracción de Adzuna...")
    data = extraer_ofertas(pais="gb", resultados=50)
    archivos = sorted(Path("data/bronze").glob("*.json"))
    ruta = str(archivos[-1])
    context.log.info(f"Archivo bronze: {ruta}")
    return ruta


@op(ins={"ruta_bronze": In(str)}, out=Out(str))
def op_transform(context, ruta_bronze):
    context.log.info("Validando con Pydantic...")
    ruta_silver = transformar_ofertas(ruta_bronze=Path(ruta_bronze))
    context.log.info(f"Parquet: {ruta_silver}")
    return str(ruta_silver)


@op(ins={"ruta_parquet": In(str)})
def op_load(context, ruta_parquet):
    context.log.info("Cargando en DuckDB...")
    cargar_a_duckdb(ruta_parquet=Path(ruta_parquet))
    context.log.info("Carga completada.")
    from pipeline.alertas import enviar_alerta
    enviar_alerta("✅ <b>jobflow-monitor</b>\n\nPipeline ejecutado correctamente.\nDatos nuevos disponibles en el Data Warehouse.")


@job
def jobflow_pipeline():
    op_load(op_transform(op_extract()))


@schedule(cron_schedule="0 8 * * *", job=jobflow_pipeline, execution_timezone="Europe/Madrid")
def schedule_diario(_context):
    return RunRequest()