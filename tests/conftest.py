"""Shared fixtures. Each test gets a fresh tmp dir with form.pdf copied in."""
import shutil
from pathlib import Path

import pytest

from tests.fill_pdf import fill

PROJECT_ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = PROJECT_ROOT / "form.pdf"


@pytest.fixture
def workspace(tmp_path: Path, monkeypatch) -> Path:
    shutil.copy(TEMPLATE, tmp_path / "form.pdf")
    monkeypatch.chdir(tmp_path)
    return tmp_path


@pytest.fixture
def make_pdf(workspace):
    def _make(name: str, **values) -> Path:
        return fill(TEMPLATE, values, workspace / name)
    return _make


def valid_values(**overrides) -> dict:
    base = {
        "Kunde_Vorname": "Max",
        "Kunde_Nachname": "Mustermann",
        "Hund_Name": "Rex",
        "Hund_Rasse": "Labrador",
        "Welpenkurs": "/Yes",
    }
    base.update(overrides)
    return base
