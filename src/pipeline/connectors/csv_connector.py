import csv
import gzip
import hashlib
import json
from pathlib import Path


def _open_with_fallback(path: Path, encodings: list[str]):
    last_error = None
    for encoding in dict.fromkeys(encodings):
        try:
            if path.suffix == ".gz":
                stream = gzip.open(path, "rt", encoding=encoding, newline="")
            else:
                stream = path.open("r", encoding=encoding, newline="")
            stream.read(4096)
            stream.seek(0)
            return stream, encoding
        except UnicodeDecodeError as exc:
            last_error = exc
            try:
                stream.close()
            except UnboundLocalError:
                pass
    raise ValueError(f"Encodage illisible pour {path.name}: {last_error}")


def _unique_headers(values: list[str]) -> list[str]:
    headers, seen = [], {}
    for index, value in enumerate(values, start=1):
        base = (value or "").strip().lstrip("\ufeff") or f"colonne_{index}"
        seen[base] = seen.get(base, 0) + 1
        headers.append(base if seen[base] == 1 else f"{base}_{seen[base]}")
    return headers


def file_sha256(path: Path) -> str:
    """Empreinte du fichier entier : sert a ne pas recharger deux fois le meme fichier."""
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _clean_cell(value) -> str:
    return (value or "").strip().lstrip("﻿").strip('"').strip()


def iter_csv_rows(path: Path, delimiter=";", encoding="utf-8-sig",
                  fallback_encodings=None, header_row=1, skip_blank_rows=True,
                  header_starts_with=None, header_search_limit=20):
    """Lit un CSV ligne par ligne.

    Si `header_starts_with` est renseigne (ex. "Année"), l'en-tete est la premiere ligne
    dont la 1re cellule vaut cette valeur, parmi les `header_search_limit` premieres lignes.
    Le nombre de lignes avant l'en-tete varie selon l'export BDIFF (2 ou 3 lignes).
    Sinon, `header_row` (numero de ligne fixe) est utilise.
    """
    encodings = [encoding] + list(fallback_encodings or [])
    stream, selected_encoding = _open_with_fallback(path, encodings)
    try:
        reader = csv.reader(stream, delimiter=delimiter)
        if header_starts_with:
            expected = _clean_cell(header_starts_with).lower()
            raw_headers, header_line = None, 0
            for line_number, values in enumerate(reader, start=1):
                if line_number > int(header_search_limit):
                    break
                if values and _clean_cell(values[0]).lower() == expected:
                    raw_headers, header_line = values, line_number
                    break
            if not raw_headers:
                raise ValueError(
                    f"En-tete commencant par '{header_starts_with}' introuvable "
                    f"dans les {header_search_limit} premieres lignes de {path.name}."
                )
        else:
            for _ in range(int(header_row) - 1):
                next(reader, None)
            raw_headers, header_line = next(reader, None), int(header_row)
            if not raw_headers:
                raise ValueError(f"Aucun en-tete trouve a la ligne {header_row}.")
        headers = _unique_headers(raw_headers)

        for row_number, values in enumerate(reader, start=header_line + 1):
            if skip_blank_rows and (not values or all(not str(v).strip() for v in values)):
                continue
            if len(values) < len(headers):
                values += [""] * (len(headers) - len(values))
            extra = values[len(headers):]
            payload = {header: value.strip() for header, value in zip(headers, values)}
            if extra:
                payload["_extra_columns"] = [value.strip() for value in extra]
            canonical = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
            row_hash = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
            yield row_number, payload, row_hash, selected_encoding, len(headers)
    finally:
        stream.close()
