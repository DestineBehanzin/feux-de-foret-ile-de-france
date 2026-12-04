import os
from pathlib import Path

from dagster import AssetExecutionContext
from dagster_dbt import DbtCliResource, DbtProject, dbt_assets

# Dossier du projet dbt (monté dans les conteneurs Dagster sur /app/dbt).
DBT_DIR = Path(os.getenv("DBT_PROJECT_DIR", "/app/dbt"))

# Nom du profil de connexion de dbt/profiles.yml. Il est passé explicitement à dbt :
# la variable DBT_PROFILE du .env sert au profil Docker Compose (« tools ») et serait
# sinon lue par dbt comme nom de profil de connexion.
DBT_PROFIL = "forest_fire_warehouse"

projet_dbt = DbtProject(project_dir=DBT_DIR, profiles_dir=DBT_DIR, profile=DBT_PROFIL)

# Génère le manifest.json de dbt au chargement du code (dbt parse), pour que Dagster
# connaisse les modèles et les tests sans étape manuelle.
projet_dbt.preparer.prepare(projet_dbt)

ressource_dbt = DbtCliResource(project_dir=projet_dbt, profiles_dir=DBT_DIR, profile=DBT_PROFIL)


@dbt_assets(manifest=projet_dbt.manifest_path)
def modeles_dbt(context: AssetExecutionContext, dbt: DbtCliResource):
    """Construit les modèles dbt (couche staging) et exécute leurs tests (dbt build)."""
    yield from dbt.cli(["build"], context=context).stream()