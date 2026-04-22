import sqlite3

from src.importer import run_import
from tests.conftest import valid_values


def _counts(workspace) -> dict:
    conn = sqlite3.connect(workspace / "hundeschule.db")
    return {
        t: conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
        for t in ("halter", "rasse", "hund", "kurs", "hund_kurs")
    }


def test_valid_pdf_imported_and_moved(workspace, make_pdf):
    pdf = make_pdf("A_1.pdf", **valid_values())
    rc = run_import(workspace)

    assert rc == 0
    assert not pdf.exists()
    assert (workspace / "importiert" / "A_1.pdf").exists()
    assert _counts(workspace) == {"halter": 1, "rasse": 1, "hund": 1, "kurs": 5, "hund_kurs": 1}


def test_invalid_pdf_stays_in_place(workspace, make_pdf):
    pdf = make_pdf("bad.pdf", **valid_values(Hund_Rasse=""))
    rc = run_import(workspace)

    assert rc == 0
    assert pdf.exists()
    assert not (workspace / "importiert").exists()
    assert _counts(workspace)["halter"] == 0


def test_dedup_halter_across_two_pdfs(workspace, make_pdf):
    make_pdf("A_1.pdf", **valid_values(Hund_Name="Rex", Hund_Rasse="Labrador"))
    make_pdf("A_2.pdf", **valid_values(Hund_Name="Bello", Hund_Rasse="Pudel"))
    run_import(workspace)

    c = _counts(workspace)
    assert c["halter"] == 1
    assert c["hund"] == 2


def test_dedup_hund_on_identical_form(workspace, make_pdf):
    make_pdf("A_1.pdf", **valid_values())
    make_pdf("A_2.pdf", **valid_values())
    run_import(workspace)

    c = _counts(workspace)
    assert c["halter"] == 1
    assert c["hund"] == 1
    assert c["hund_kurs"] == 1


def test_new_course_on_same_dog_adds_registration(workspace, make_pdf):
    make_pdf("A_1.pdf", **valid_values())
    make_pdf("A_2.pdf", **valid_values(Agility="/Yes"))
    run_import(workspace)

    c = _counts(workspace)
    assert c["hund"] == 1
    assert c["hund_kurs"] == 2


def test_blank_form_pdf_is_rejected(workspace):
    # form.pdf is in workspace thanks to fixture; not filled → rejected.
    rc = run_import(workspace)

    assert rc == 0
    assert (workspace / "form.pdf").exists()
    assert not (workspace / "importiert").exists()


def test_rerun_is_idempotent_when_nothing_new(workspace, make_pdf):
    make_pdf("A_1.pdf", **valid_values())
    run_import(workspace)
    counts_before = _counts(workspace)
    run_import(workspace)  # only blank form.pdf left — rejected, no changes
    assert _counts(workspace) == counts_before
