from dagster import Definitions
from pipeline.assets.csv_assets import ingest_csv_sources
from pipeline.assets.quality_assets import rapport_qualite

defs = Definitions(assets=[ingest_csv_sources, rapport_qualite])
