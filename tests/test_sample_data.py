import csv
import re
from collections import Counter
from pathlib import Path

from scripts import generate_sample_data as gen

SAMPLE_DIR = Path(__file__).resolve().parent.parent / "data" / "sample"
VALID_ZIP = re.compile(r"^\d{5}$")


def _key_by_type(data):
    groups = {}
    for row in data["key_rows"]:
        groups.setdefault(row["issue_type"], []).append(row)
    return groups


def test_dataset_size_and_error_counts():
    data = gen.build_dataset()
    assert len(data["rows"]) == 5000
    counts = Counter(r["issue_type"] for r in data["key_rows"])
    assert counts == {"likely_duplicate": 300, "missing_email": 200, "invalid_zip": 50}
    assert data["summary"]["total_injected_errors"] == 550


def test_build_is_deterministic():
    assert gen.build_dataset() == gen.build_dataset()


def test_row_numbers_are_valid_and_unique_per_type():
    data = gen.build_dataset()
    for rows in _key_by_type(data).values():
        numbers = [r["row_number"] for r in rows]
        assert len(numbers) == len(set(numbers))
        assert all(1 <= n <= 5000 for n in numbers)


def test_missing_email_rows_are_blank():
    data = gen.build_dataset()
    for r in _key_by_type(data)["missing_email"]:
        assert data["rows"][r["row_number"] - 1]["email"] == ""


def test_only_the_injected_rows_have_invalid_zips():
    data = gen.build_dataset()
    bad = {r["row_number"] for r in _key_by_type(data)["invalid_zip"]}
    for number, row in enumerate(data["rows"], start=1):
        assert bool(VALID_ZIP.match(row["zip"])) == (number not in bad)


def test_lost_leading_zero_rows_are_four_digits():
    data = gen.build_dataset()
    lost = [r for r in _key_by_type(data)["invalid_zip"] if r["detail"] == "lost_leading_zero"]
    assert len(lost) == 20
    for r in lost:
        assert len(data["rows"][r["row_number"] - 1]["zip"]) == 4


def test_only_injected_rows_have_blank_email():
    data = gen.build_dataset()
    blank = {n for n, row in enumerate(data["rows"], start=1) if not row["email"]}
    expected = {r["row_number"] for r in _key_by_type(data)["missing_email"]}
    assert blank == expected


def test_duplicate_pairs_share_zip_and_differ_in_name():
    data = gen.build_dataset()
    for r in _key_by_type(data)["likely_duplicate"]:
        copy = data["rows"][r["row_number"] - 1]
        original = data["rows"][r["related_row_number"] - 1]
        assert copy["zip"] == original["zip"]
        assert (copy["first_name"], copy["last_name"]) != (
            original["first_name"],
            original["last_name"],
        )


def test_committed_files_match_generator(tmp_path):
    gen.write_dataset(tmp_path)
    for name in (
        "donors_messy.csv",
        "donors_answer_key.csv",
        "donors_answer_key_summary.json",
    ):
        assert (tmp_path / name).read_bytes() == (SAMPLE_DIR / name).read_bytes(), name


def test_messy_file_has_5000_rows_and_expected_header():
    with open(SAMPLE_DIR / "donors_messy.csv", newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    assert rows[0] == gen.COLUMNS
    assert len(rows) - 1 == 5000
