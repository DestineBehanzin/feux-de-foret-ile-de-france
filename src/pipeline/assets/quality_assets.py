import os
import uuid
from pathlib import Path

import psycopg
from dagster import AssetExecutionContext, Failure, MaterializeResult, MetadataValue, asset

from pipeline.assets.csv_assets import ingest_csv_sources

DOSSIER_REGLES = Path(__file__).resolve().parents[1] / "quality"
# Ordre d'exécution : d'abord le schéma (#86), puis les règles de qualité.
FICHIERS_REGLES = [
    DOSSIER_REGLES / "regles_schema.sql",
    DOSSIER_REGLES / "regles_qualite.sql",
    DOSSIER_REGLES / "regles_bonus.sql",
]
COLONNES = ["regle", "source", "dimension", "severite", "mesure", "seuil", "resultat", "decision"]


def _tableau_markdown(lignes: list[dict]) -> str:
    entete = "| Règle | Source | Dimension | Sévérité | Mesure | Seuil | Résultat | Décision |\n"
    entete += "|---|---|---|---|---|---|---|---|\n"
    corps = "".join(
        f"| {l['regle']} | {l['source']} | {l['dimension']} | {l['severite']} | "
        f"{'' if l['mesure'] is None else l['mesure']} | {l['seuil']} | {l['resultat']} | {l['decision']} |\n"
        for l in lignes
    )
    return entete + corps


@asset(group_name="qualite", compute_kind="sql", deps=[ingest_csv_sources])
def rapport_qualite(context: AssetExecutionContext):
    """Exécute la validation de schéma puis les règles de qualité après chaque ingestion (QUA-5, QUA-7, QUA-8, QUA-9).

    - Chaque résultat est enregistré dans audit.quality_results (une ligne par règle et par exécution).
    - Le rapport (règle, portée, seuil, résultat, sévérité, décision) est affiché dans Dagster.
    - Barrière de qualité : une règle « block » en ÉCHEC fait échouer l'exécution (run rouge) ;
      une règle « warn » en ÉCHEC est signalée dans le journal, sans arrêter.
    """
    url = os.environ["DATABASE_URL"].replace("postgresql+psycopg://", "postgresql://", 1)
    run_id = uuid.uuid4()

    with psycopg.connect(url) as connexion:
        with connexion.cursor() as curseur:
            lignes = []
            for fichier in FICHIERS_REGLES:
                curseur.execute(fichier.read_text(encoding="utf-8"))
                lignes += [dict(zip(COLONNES, valeurs)) for valeurs in curseur.fetchall()]
            curseur.executemany(
                """
                INSERT INTO audit.quality_results
                    (run_id, regle, source, dimension, severite, mesure, seuil, resultat, decision)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                """,
                [(run_id, *(l[c] for c in COLONNES)) for l in lignes],
            )
        connexion.commit()

    ok = [l for l in lignes if l["resultat"] == "OK"]
    echecs_block = [l for l in lignes if l["resultat"] == "ÉCHEC" and l["severite"] == "block"]
    echecs_warn = [l for l in lignes if l["resultat"] == "ÉCHEC" and l["severite"] == "warn"]
    non_executables = [l for l in lignes if l["resultat"] == "NON EXÉCUTABLE"]

    for l in echecs_warn:
        context.log.warning(f"{l['regle']} ({l['source']}) en ÉCHEC : mesure {l['mesure']}, seuil {l['seuil']} -> {l['decision']}")
    for l in non_executables:
        context.log.warning(f"{l['regle']} ({l['source']}) non exécutable : source absente de la base")

    rapport = (
        f"**{len(ok)} OK** · **{len(echecs_block)} échec(s) bloquant(s)** · "
        f"**{len(echecs_warn)} alerte(s)** · {len(non_executables)} non exécutable(s) "
        f"sur {len(lignes)} règles — exécution `{run_id}`\n\n" + _tableau_markdown(lignes)
    )

    if echecs_block:
        raise Failure(
            description="Barrière de qualité : "
            + ", ".join(f"{l['regle']} ({l['source']}, mesure {l['mesure']}, seuil {l['seuil']})" for l in echecs_block),
            metadata={"rapport": MetadataValue.md(rapport), "run_id": str(run_id)},
        )

    return MaterializeResult(metadata={
        "rapport": MetadataValue.md(rapport),
        "run_id": str(run_id),
        "regles_ok": len(ok),
        "echecs_bloquants": len(echecs_block),
        "alertes": len(echecs_warn),
        "non_executables": len(non_executables),
    })
