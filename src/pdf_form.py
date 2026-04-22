from pathlib import Path

from pypdf import PdfReader

from src.db import KURSE

TEXT_FIELDS = ("Kunde_Vorname", "Kunde_Nachname", "Hund_Name", "Hund_Rasse")


def _text(field) -> str:
    v = field.get("/V")
    if v is None:
        return ""
    return str(v).strip()


def _checked(field) -> bool:
    v = field.get("/V")
    return v is not None and str(v) not in ("/Off", "")


def read_form(path: Path) -> dict | None:
    """Return parsed fields if the form is complete, else None."""
    fields = PdfReader(str(path)).get_fields() or {}

    texts = {name: _text(fields.get(name, {})) for name in TEXT_FIELDS}
    if not all(texts.values()):
        return None

    kurse = [name for name in KURSE if _checked(fields.get(name, {}))]
    if not kurse:
        return None

    return {
        "vorname": texts["Kunde_Vorname"],
        "nachname": texts["Kunde_Nachname"],
        "hund_name": texts["Hund_Name"],
        "hund_rasse": texts["Hund_Rasse"],
        "kurse": kurse,
    }
