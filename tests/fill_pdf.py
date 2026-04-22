"""Fill `form.pdf` with a given dict of values. Reusable helper for tests."""
from pathlib import Path

from pypdf import PdfReader, PdfWriter


def fill(template: Path, values: dict, out: Path) -> Path:
    reader = PdfReader(str(template))
    writer = PdfWriter(clone_from=reader)
    writer.update_page_form_field_values(writer.pages[0], values)
    with out.open("wb") as f:
        writer.write(f)
    return out


if __name__ == "__main__":
    here = Path(__file__).resolve().parent.parent
    template = here / "form.pdf"
    fill(template, {
        "Kunde_Vorname": "Max",
        "Kunde_Nachname": "Mustermann",
        "Hund_Name": "Rex",
        "Hund_Rasse": "Labrador",
        "Welpenkurs": "/Yes",
        "Agility": "/Yes",
    }, here / "example_filled.pdf")
    print("wrote example_filled.pdf")
