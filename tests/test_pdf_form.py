from src.pdf_form import read_form
from tests.conftest import valid_values


def test_valid_form_returns_parsed_dict(make_pdf):
    pdf = make_pdf("ok.pdf", **valid_values())
    data = read_form(pdf)
    assert data == {
        "vorname": "Max",
        "nachname": "Mustermann",
        "hund_name": "Rex",
        "hund_rasse": "Labrador",
        "kurse": ["Welpenkurs"],
    }


def test_multiple_courses_all_returned(make_pdf):
    pdf = make_pdf("multi.pdf", **valid_values(
        Agility="/Yes", Mantrailing="/Yes", Obedience="/Yes",
    ))
    assert set(read_form(pdf)["kurse"]) == {
        "Welpenkurs", "Agility", "Mantrailing", "Obedience",
    }


def test_empty_vorname_returns_none(make_pdf):
    pdf = make_pdf("no_vorname.pdf", **valid_values(Kunde_Vorname=""))
    assert read_form(pdf) is None


def test_empty_rasse_returns_none(make_pdf):
    pdf = make_pdf("no_rasse.pdf", **valid_values(Hund_Rasse=""))
    assert read_form(pdf) is None


def test_no_courses_ticked_returns_none(make_pdf):
    vals = valid_values()
    del vals["Welpenkurs"]
    pdf = make_pdf("no_course.pdf", **vals)
    assert read_form(pdf) is None


def test_blank_template_returns_none(workspace):
    # The unfilled form.pdf copied into workspace by the fixture.
    assert read_form(workspace / "form.pdf") is None
