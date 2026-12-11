"""Scaffold checks: modules import, repo guards work. Feature tests go in their own files."""

from pathlib import Path

from scripts.check_no_private_data import check


def test_modules_import():
    import tally.llm  # noqa: F401


def test_guard_blocks_iban(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    f = Path("leak.txt")
    fake_iban = " ".join(["CH93", "0076", "2011", "6238", "5295", "7"])  # split so this file passes
    f.write_text(f"pay to {fake_iban} please\n")
    assert check(f)


def test_guard_blocks_private_folder():
    assert check(Path("data/private/statement.csv"))
    assert check(Path("notes/decisions.md"))


def test_guard_passes_fixture():
    assert check(Path("tests/fixtures/revolut_synthetic.csv")) == []
