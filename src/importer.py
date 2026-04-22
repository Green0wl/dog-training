import shutil
import sqlite3
from pathlib import Path

from src.db import connect
from src.pdf_form import read_form

IMPORTED_DIR = "importiert"


def _get_or_create_halter(conn: sqlite3.Connection, vorname: str, nachname: str) -> int:
    conn.execute(
        "INSERT OR IGNORE INTO halter(vorname, nachname) VALUES (?, ?)",
        (vorname, nachname),
    )
    row = conn.execute(
        "SELECT id FROM halter WHERE vorname = ? AND nachname = ?",
        (vorname, nachname),
    ).fetchone()
    return row[0]


def _get_or_create_rasse(conn: sqlite3.Connection, name: str) -> int:
    conn.execute("INSERT OR IGNORE INTO rasse(name) VALUES (?)", (name,))
    row = conn.execute("SELECT id FROM rasse WHERE name = ?", (name,)).fetchone()
    return row[0]


def _get_or_create_hund(conn: sqlite3.Connection, name: str, rasse_id: int, halter_id: int) -> int:
    conn.execute(
        "INSERT OR IGNORE INTO hund(name, rasse_id, halter_id) VALUES (?, ?, ?)",
        (name, rasse_id, halter_id),
    )
    row = conn.execute(
        "SELECT id FROM hund WHERE name = ? AND rasse_id = ? AND halter_id = ?",
        (name, rasse_id, halter_id),
    ).fetchone()
    return row[0]


def _insert_registrations(conn: sqlite3.Connection, hund_id: int, kurs_names: list[str]) -> None:
    conn.executemany(
        """
        INSERT OR IGNORE INTO hund_kurs(hund_id, kurs_id)
        SELECT ?, id FROM kurs WHERE name = ?
        """,
        [(hund_id, k) for k in kurs_names],
    )


def _import_one(conn: sqlite3.Connection, pdf: Path) -> bool:
    data = read_form(pdf)
    if data is None:
        return False
    try:
        with conn:
            halter_id = _get_or_create_halter(conn, data["vorname"], data["nachname"])
            rasse_id = _get_or_create_rasse(conn, data["hund_rasse"])
            hund_id = _get_or_create_hund(conn, data["hund_name"], rasse_id, halter_id)
            _insert_registrations(conn, hund_id, data["kurse"])
    except sqlite3.DatabaseError:
        return False
    return True


def run_import(cwd: Path | None = None) -> int:
    cwd = Path(cwd) if cwd else Path.cwd()
    pdfs = sorted(cwd.glob("*.pdf"))

    conn = connect(cwd / "hundeschule.db")
    try:
        imported_dir = cwd / IMPORTED_DIR
        for pdf in pdfs:
            if _import_one(conn, pdf):
                imported_dir.mkdir(exist_ok=True)
                shutil.move(str(pdf), str(imported_dir / pdf.name))
                print(f"{pdf.name} erfolgreich importiert!")
            else:
                print(f"{pdf.name} nicht erfolgreich importiert!")
    finally:
        conn.close()
    return 0
