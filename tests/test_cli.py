"""End-to-end CLI tests via subprocess against hundeschule.py."""
import subprocess
import sys
from pathlib import Path

from tests.conftest import PROJECT_ROOT, valid_values

ENTRY = PROJECT_ROOT / "hundeschule.py"


def _run(workspace: Path, *args) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(ENTRY), *args],
        cwd=workspace,
        capture_output=True,
        text=True,
        env={"PYTHONPATH": str(PROJECT_ROOT), "PATH": ""},
    )


def test_n_prints_group_names(workspace):
    res = _run(workspace, "/n")
    assert res.returncode == 0
    assert res.stdout.strip() == "Ivan Kolomiiets"


def test_no_args_is_usage_error(workspace):
    res = _run(workspace)
    assert res.returncode == 1
    assert "Aufruf" in res.stdout


def test_unknown_flag_is_usage_error(workspace):
    res = _run(workspace, "/bogus")
    assert res.returncode == 1
    assert "Aufruf" in res.stdout


def test_full_flow_imp_then_exp(workspace, make_pdf):
    make_pdf("A_1.pdf", **valid_values())
    make_pdf("A_2.pdf", **valid_values(Hund_Rasse=""))  # invalid

    imp = _run(workspace, "/imp")
    assert "A_1.pdf erfolgreich importiert!" in imp.stdout
    assert "A_2.pdf nicht erfolgreich importiert!" in imp.stdout
    assert imp.returncode == 0  # import ran to completion; failures are reported, not fatal

    exp = _run(workspace, "/exp")
    assert exp.returncode == 0
    assert "Teilnahmeliste_Welpenkurs.csv erfolgreich erstellt" in exp.stdout
    assert (workspace / "Teilnahmeliste_Welpenkurs.csv").exists()
