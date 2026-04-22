import csv
from pathlib import Path

from src.db import KURSE, connect

CSV_HEADER = ("Vorname", "Nachname", "Hundename", "Rasse")

QUERY = """
SELECT halter.vorname, halter.nachname, hund.name, rasse.name
FROM hund_kurs
JOIN hund   ON hund.id    = hund_kurs.hund_id
JOIN halter ON halter.id  = hund.halter_id
JOIN rasse  ON rasse.id   = hund.rasse_id
JOIN kurs   ON kurs.id    = hund_kurs.kurs_id
WHERE kurs.name = ?
ORDER BY halter.nachname, halter.vorname, hund.name
"""


def run_export(cwd: Path | None = None) -> int:
    cwd = Path(cwd) if cwd else Path.cwd()
    conn = connect(cwd / "hundeschule.db")
    try:
        for kurs in KURSE:
            rows = conn.execute(QUERY, (kurs,)).fetchall()
            out = cwd / f"Teilnahmeliste_{kurs}.csv"
            with out.open("w", encoding="utf-8", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(CSV_HEADER)
                writer.writerows(rows)
            print(f"Teilnahmeliste_{kurs}.csv erfolgreich erstellt")
    finally:
        conn.close()
    return 0
