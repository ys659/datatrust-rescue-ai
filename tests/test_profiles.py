import csv
from pathlib import Path

from app.profiles import PROFILES, get_profile

SAMPLE = Path(__file__).resolve().parent.parent / "data" / "sample" / "donors_messy.csv"


def test_three_profiles_exist():
    assert set(PROFILES) == {"people", "transactions", "inventory"}


def test_every_profile_has_required_fields_and_unique_keys():
    for profile in PROFILES.values():
        keys = [f.key for f in profile.fields]
        assert len(keys) == len(set(keys)), profile.key
        assert profile.required_fields, profile.key


def test_required_fields_match_design_note():
    assert [f.key for f in get_profile("people").required_fields] == [
        "name",
        "email",
        "phone",
        "zip",
    ]
    assert [f.key for f in get_profile("transactions").required_fields] == [
        "transaction_date",
        "amount",
        "customer_id",
    ]
    assert [f.key for f in get_profile("inventory").required_fields] == [
        "item_id",
        "item_name",
        "quantity",
    ]


def test_sample_file_columns_cover_people_profile():
    with open(SAMPLE, newline="", encoding="utf-8") as f:
        header = next(csv.reader(f))
    for needed in ("first_name", "last_name", "email", "phone", "zip"):
        assert needed in header
