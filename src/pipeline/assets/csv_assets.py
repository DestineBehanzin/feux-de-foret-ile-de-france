import os
import shutil
import uuid
from pathlib import Path

from dagster import AssetExecutionContext, MaterializeResult, MetadataValue, asset

from pipeline.config.source_loader import load_csv_sources
from pipeline.connectors.csv_connector import file_sha256, iter_csv_rows
from pipeline.repositories.csv_repository import CsvRepository
from pipeline.validators.bdiff_validator import validate_bdiff
from pipeline.validators.generic_validator import validate_required_columns


@asset(group_name="ingestion", compute_kind="python")
def ingest_csv_sources(context: AssetExecutionContext):
    """Charge chaque source CSV declaree dans config/sources.yml.

    - Un fichier absent est signale puis ignore : il ne bloque pas les autres sources.
    - Un fichier deja charge avec succes (meme empreinte SHA-256) est ignore : pas de
      rejets ni de copie d'archive en double.
    - Un fichier est charge en entier ou pas du tout (une transaction par fichier).
    - Si le taux de rejet depasse `max_reject_rate`, le chargement du fichier est annule
      et marque FAILED : un fichier entierement rejete ne peut plus passer pour un succes.
    """
    incoming = Path(os.getenv("CSV_INCOMING_DIR", "/app/data/incoming"))
    archive = Path(os.getenv("CSV_ARCHIVE_DIR", "/app/data/archive"))
    repository = CsvRepository(os.environ["DATABASE_URL"])
    totals = {"read": 0, "inserted": 0, "rejected": 0}
    processed, skipped, missing, failed = [], [], [], []

    for source in load_csv_sources():
        path = incoming / source["file_name"]
        if not path.is_file():
            context.log.warning(f"{source['name']}: fichier introuvable ({path}), source ignoree.")
            missing.append(source["file_name"])
            continue

        file_hash = file_sha256(path)
        max_reject_rate = float(source.get("max_reject_rate", 0.05))

        with repository.connect() as connection:
            if repository.already_loaded(connection, source["name"], file_hash):
                context.log.info(f"{source['name']}: {path.name} deja charge (meme empreinte), ignore.")
                skipped.append(path.name)
                continue

            batch_id = uuid.uuid4()
            read = inserted = rejected = 0
            encoding_used = None
            first_reason = None
            repository.start_batch(connection, batch_id, source["name"], path.name, file_hash)
            try:
                rows = iter_csv_rows(
                    path=path,
                    delimiter=source["delimiter"],
                    encoding=source["encoding"],
                    fallback_encodings=source["fallback_encodings"],
                    header_row=source["header_row"],
                    skip_blank_rows=source.get("skip_blank_rows", True),
                    header_starts_with=source.get("header_starts_with"),
                )
                for row_number, payload, row_hash, encoding_used, column_count in rows:
                    read += 1
                    if source.get("domain") == "bdiff":
                        errors = validate_bdiff(
                            payload,
                            source.get("expected_column_count"),
                            source.get("required_positions", []),
                        )
                    else:
                        errors = validate_required_columns(
                            payload,
                            source.get("expected_column_count"),
                            source.get("required_columns", []),
                        )
                    if errors:
                        rejected += 1
                        first_reason = first_reason or f"ligne {row_number}: {errors[0]}"
                        repository.reject_row(connection, batch_id, source["name"], path.name,
                                              row_number, payload, "; ".join(errors))
                        continue
                    inserted += repository.insert_row(connection, source["name"], path.name,
                                                      row_number, payload, row_hash, batch_id)

                reject_rate = rejected / read if read else 1.0
                if reject_rate > max_reject_rate:
                    raise ValueError(
                        f"taux de rejet {reject_rate:.1%} > seuil {max_reject_rate:.1%} "
                        f"({rejected}/{read} lignes) ; premier motif : {first_reason}"
                    )
                connection.commit()
                repository.finish_batch(connection, batch_id, "SUCCESS", read, inserted, rejected)
            except Exception as exc:
                connection.rollback()
                repository.finish_batch(connection, batch_id, "FAILED", read, 0, rejected, str(exc))
                context.log.error(f"{source['name']}: chargement annule : {exc}")
                failed.append(f"{path.name}: {exc}")
                continue

        totals["read"] += read
        totals["inserted"] += inserted
        totals["rejected"] += rejected
        processed.append(path.name)
        if source.get("archive_after_success", True):
            archive.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, archive / f"{batch_id}_{path.name}")
        context.log.info(
            f"{source['name']}: encodage={encoding_used}, lues={read}, "
            f"inserees={inserted}, rejetees={rejected}"
        )

    if failed:
        raise RuntimeError("Echec du chargement : " + " | ".join(failed))

    return MaterializeResult(metadata={
        "files": MetadataValue.json(processed),
        "skipped_already_loaded": MetadataValue.json(skipped),
        "missing_files": MetadataValue.json(missing),
        "rows_read": totals["read"],
        "rows_inserted": totals["inserted"],
        "rows_rejected": totals["rejected"],
    })
