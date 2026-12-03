def validate_required_columns(payload: dict, expected_column_count=None,
                              required_columns=None) -> list[str]:
    """Controle generique, par NOM de colonne (pour les sources autres que la BDIFF).

    - nombre de colonnes egal a `expected_column_count` (si renseigne) ;
    - chaque colonne de `required_columns` existe et n'est pas vide.
    """
    errors = []
    values = {k: v for k, v in payload.items() if k != "_extra_columns"}
    if "_extra_columns" in payload:
        errors.append(f"colonnes en trop: {len(payload['_extra_columns'])}")
    if expected_column_count and len(values) != int(expected_column_count):
        errors.append(f"nombre de colonnes attendu={expected_column_count}, obtenu={len(values)}")
    for column in required_columns or []:
        if column not in values:
            errors.append(f"colonne obligatoire absente: {column}")
        elif not str(values[column]).strip():
            errors.append(f"colonne obligatoire vide: {column}")
    return errors
