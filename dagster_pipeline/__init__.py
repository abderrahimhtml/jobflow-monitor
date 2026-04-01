from dagster import Definitions
from dagster_pipeline.jobs import jobflow_pipeline, schedule_diario

defs = Definitions(
    jobs=[jobflow_pipeline],
    schedules=[schedule_diario]
)
