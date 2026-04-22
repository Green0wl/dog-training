import sqlite3
from pathlib import Path

DB_FILENAME = "hundeschule.db"

KURSE = ("Welpenkurs", "Junghundekurs", "Agility", "Obedience", "Mantrailing")

SCHEMA = """
CREATE TABLE IF NOT EXISTS halter (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    vorname   TEXT NOT NULL,
    nachname  TEXT NOT NULL,
    UNIQUE(vorname, nachname)
);

CREATE TABLE IF NOT EXISTS rasse (
    id    INTEGER PRIMARY KEY AUTOINCREMENT,
    name  TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS hund (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    name       TEXT NOT NULL,
    rasse_id   INTEGER NOT NULL REFERENCES rasse(id),
    halter_id  INTEGER NOT NULL REFERENCES halter(id),
    UNIQUE(name, rasse_id, halter_id)
);

CREATE TABLE IF NOT EXISTS kurs (
    id    INTEGER PRIMARY KEY AUTOINCREMENT,
    name  TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS hund_kurs (
    hund_id  INTEGER NOT NULL REFERENCES hund(id),
    kurs_id  INTEGER NOT NULL REFERENCES kurs(id),
    PRIMARY KEY (hund_id, kurs_id)
);
"""


def connect(db_path: Path | str = DB_FILENAME) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(SCHEMA)
    conn.executemany(
        "INSERT OR IGNORE INTO kurs(name) VALUES (?)",
        [(k,) for k in KURSE],
    )
    conn.commit()
    return conn
