import re
import unicodedata
from datetime import datetime
from typing import Any


NATURE_VALUES = {
    "naturelle",
    "accidentelle",
    "malveillance",
    "involontaire travaux",
    "involontaire particulier",
}


def _norm(value: Any) -> str:
    text = (
        ""
        if value is None
        else str(value).strip().lower()
    )

    text = "".join(
        character
        for character in unicodedata.normalize(
            "NFKD",
            text,
        )
        if not unicodedata.combining(character)
    )

    return re.sub(
        r"[^a-z0-9]+",
        " ",
        text,
    ).strip()


def _value_by_position(
    payload: dict,
    position: int,
) -> Any:
    """
    Retourne une valeur à partir de sa position dans le CSV.

    Les positions commencent à 1.
    La clé technique _extra_columns est ignorée.
    """
    values = [
        value
        for key, value in payload.items()
        if key != "_extra_columns"
    ]

    if 0 < position <= len(values):
        return values[position - 1]

    return ""


def _parse_expected_column_count(
    expected_column_count: Any,
) -> int | None:
    """
    Convertit le nombre de colonnes configuré.

    Le contrôle est désactivé pour :
    - None ;
    - une chaîne vide ;
    - "none" ;
    - "null".

    La prise en charge de "none" assure une compatibilité temporaire
    avec une ancienne configuration YAML.
    """
    if expected_column_count is None:
        return None

    text = str(
        expected_column_count
    ).strip().lower()

    if text in {
        "",
        "none",
        "null",
    }:
        return None

    try:
        value = int(text)
    except ValueError as error:
        raise ValueError(
            "expected_column_count doit être un entier "
            "positif ou null."
        ) from error

    if value <= 0:
        raise ValueError(
            "expected_column_count doit être strictement "
            "positif ou null."
        )

    return value


def validate_bdiff(
    payload: dict,
    expected_column_count: Any = None,
    required_positions: list[int] | None = None,
) -> list[str]:
    """
    Valide une ligne du fichier BDIFF.

    Cette première version repose volontairement sur les positions
    du fichier historique BDIFF 2016-2025 retenu comme source de
    référence.

    Une évolution ultérieure remplacera ces positions par une
    validation utilisant les noms d'en-têtes normalisés.
    """
    errors: list[str] = []

    values = [
        value
        for key, value in payload.items()
        if key != "_extra_columns"
    ]

    parsed_expected_count = (
        _parse_expected_column_count(
            expected_column_count
        )
    )

    if (
        parsed_expected_count is not None
        and len(values) != parsed_expected_count
    ):
        errors.append(
            "nombre de colonnes "
            f"attendu={parsed_expected_count}, "
            f"obtenu={len(values)}"
        )

    # Règle R1 pilotée depuis config/sources.yml.
    for position in required_positions or []:
        value = _value_by_position(
            payload,
            int(position),
        )

        if not str(value).strip():
            errors.append(
                "colonne obligatoire vide "
                f"a la position {position}"
            )

    # Position 1 : année.
    year = str(
        _value_by_position(
            payload,
            1,
        )
    ).strip()

    if (
        year
        and (
            not year.isdigit()
            or not 1900 <= int(year) <= 2100
        )
    ):
        errors.append(
            f"annee invalide: {year}"
        )

    # Position 3 : département.
    department = str(
        _value_by_position(
            payload,
            3,
        )
    ).strip().upper()

    department_pattern = (
        r"(?:"
        r"0[1-9]"
        r"|[1-8][0-9]"
        r"|9[0-5]"
        r"|97[1-6]"
        r"|2A"
        r"|2B"
        r")"
    )

    if (
        department
        and not re.fullmatch(
            department_pattern,
            department,
        )
    ):
        errors.append(
            f"departement invalide: {department}"
        )

    # Position 4 : code INSEE.
    insee = str(
        _value_by_position(
            payload,
            4,
        )
    ).strip().upper()

    insee_pattern = (
        r"(?:"
        r"\d{5}"
        r"|2[AB]\d{3}"
        r")"
    )

    if (
        insee
        and not re.fullmatch(
            insee_pattern,
            insee,
        )
    ):
        errors.append(
            f"code INSEE invalide: {insee}"
        )

    # Position 6 : date de première alerte.
    alert_date = str(
        _value_by_position(
            payload,
            6,
        )
    ).strip()

    if alert_date:
        accepted_formats = (
            "%Y-%m-%d %H:%M:%S",
            "%Y-%m-%d %H:%M",
            "%d/%m/%Y %H:%M:%S",
            "%d/%m/%Y %H:%M",
        )

        valid_date = False

        for date_format in accepted_formats:
            try:
                datetime.strptime(
                    alert_date,
                    date_format,
                )
                valid_date = True
                break
            except ValueError:
                continue

        if not valid_date:
            errors.append(
                "date de premiere alerte invalide: "
                f"{alert_date}"
            )

    # Positions 7 à 16 : surfaces du fichier de référence.
    for position in range(7, 17):
        value = str(
            _value_by_position(
                payload,
                position,
            )
        ).strip()

        if not value:
            continue

        normalized_value = (
            value
            .replace("\u00a0", "")
            .replace(" ", "")
            .replace(",", ".")
        )

        try:
            surface = float(
                normalized_value
            )
        except ValueError:
            errors.append(
                "surface non numerique "
                f"a la position {position}: {value}"
            )
            continue

        if surface < 0:
            errors.append(
                "surface negative "
                f"a la position {position}: {value}"
            )

    # Position 19 : nature de l'incendie.
    nature_value = _value_by_position(
        payload,
        19,
    )

    nature = _norm(
        nature_value
    )

    if (
        nature
        and nature not in NATURE_VALUES
    ):
        errors.append(
            f"nature inconnue: {nature_value}"
        )

    # Positions 21 à 23 : décès et bâtiments touchés.
    for position in (21, 22, 23):
        value = str(
            _value_by_position(
                payload,
                position,
            )
        ).strip()

        if not value:
            continue

        normalized_value = (
            value
            .replace("\u00a0", "")
            .replace(" ", "")
            .replace(",", ".")
        )

        try:
            count = float(
                normalized_value
            )
        except ValueError:
            errors.append(
                "compteur non numerique "
                f"a la position {position}: {value}"
            )
            continue

        if (
            count < 0
            or not count.is_integer()
        ):
            errors.append(
                "compteur invalide "
                f"a la position {position}: {value}"
            )

    return errors