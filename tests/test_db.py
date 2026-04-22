import sqlite3

import pytest

from src.db import KURSE, connect


def test_connect_creates_all_tables(workspace):
    conn = connect(workspace / "x.db")
    tables = {r[0] for r in conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table'"
    )}
    assert {"halter", "rasse", "hund", "kurs", "hund_kurs"} <= tables


def test_kurs_is_seeded(workspace):
    conn = connect(workspace / "x.db")
    rows = {r[0] for r in conn.execute("SELECT name FROM kurs")}
    assert rows == set(KURSE)


def test_connect_is_idempotent(workspace):
    db = workspace / "x.db"
    connect(db).close()
    connect(db).close()
    conn = connect(db)
    assert conn.execute("SELECT COUNT(*) FROM kurs").fetchone()[0] == 5


def test_halter_unique_constraint(workspace):
    conn = connect(workspace / "x.db")
    conn.execute("INSERT INTO halter(vorname, nachname) VALUES (?, ?)", ("A", "B"))
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute("INSERT INTO halter(vorname, nachname) VALUES (?, ?)", ("A", "B"))


def test_hund_kurs_composite_pk(workspace):
    conn = connect(workspace / "x.db")
    conn.execute("INSERT INTO halter(vorname, nachname) VALUES (?, ?)", ("A", "B"))
    conn.execute("INSERT INTO rasse(name) VALUES (?)", ("Pudel",))
    conn.execute("INSERT INTO hund(name, rasse_id, halter_id) VALUES (?, 1, 1)", ("Rex",))
    conn.execute("INSERT INTO hund_kurs(hund_id, kurs_id) VALUES (1, 1)")
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute("INSERT INTO hund_kurs(hund_id, kurs_id) VALUES (1, 1)")
