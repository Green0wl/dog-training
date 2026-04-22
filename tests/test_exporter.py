import csv

from src.db import KURSE
from src.exporter import CSV_HEADER, run_export
from src.importer import run_import
from tests.conftest import valid_values


def _read_csv(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.reader(f))


def test_creates_one_csv_per_course(workspace, make_pdf):
    make_pdf("A_1.pdf", **valid_values())
    run_import(workspace)
    rc = run_export(workspace)

    assert rc == 0
    for k in KURSE:
        assert (workspace / f"Teilnahmeliste_{k}.csv").exists()


def test_csv_has_header_and_participant_row(workspace, make_pdf):
    make_pdf("A_1.pdf", **valid_values(Agility="/Yes"))
    run_import(workspace)
    run_export(workspace)

    rows = _read_csv(workspace / "Teilnahmeliste_Agility.csv")
    assert rows[0] == list(CSV_HEADER)
    assert rows[1] == ["Max", "Mustermann", "Rex", "Labrador"]


def test_empty_course_csv_has_header_only(workspace, make_pdf):
    make_pdf("A_1.pdf", **valid_values())
    run_import(workspace)
    run_export(workspace)

    rows = _read_csv(workspace / "Teilnahmeliste_Mantrailing.csv")
    assert rows == [list(CSV_HEADER)]


def test_export_sorted_by_nachname_vorname(workspace, make_pdf):
    make_pdf("A_1.pdf", **valid_values(
        Kunde_Vorname="Anna", Kunde_Nachname="Zimmer", Hund_Name="Rex",
    ))
    make_pdf("A_2.pdf", **valid_values(
        Kunde_Vorname="Max", Kunde_Nachname="Abel", Hund_Name="Bella",
    ))
    run_import(workspace)
    run_export(workspace)

    rows = _read_csv(workspace / "Teilnahmeliste_Welpenkurs.csv")[1:]
    nachnamen = [r[1] for r in rows]
    assert nachnamen == ["Abel", "Zimmer"]
