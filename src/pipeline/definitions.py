from dagster import AssetSelection, Definitions, define_asset_job

from pipeline.assets.csv_assets import ingest_csv_sources
from pipeline.assets.dbt_assets import modeles_dbt, ressource_dbt
from pipeline.assets.quality_assets import rapport_qualite

# Ticket #77 : une seule commande lance tout le pipeline, dans l'ordre
# ingestion -> rapport et barrière de qualité -> couche staging dbt (modèles + tests).
pipeline_complet = define_asset_job(
    name="pipeline_complet",
    selection=AssetSelection.all(),
    description="Ingestion des sources, contrôle de qualité, puis nettoyage dbt et tests.",
)

defs = Definitions(
    assets=[ingest_csv_sources, rapport_qualite, modeles_dbt],
    jobs=[pipeline_complet],
    resources={"dbt": ressource_dbt},
)