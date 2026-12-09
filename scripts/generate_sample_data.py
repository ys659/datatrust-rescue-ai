"""Generate the synthetic donor list and its answer key.

Uses only the standard library and a fixed seed, so the output is identical on
every run (Python 3.12). Run from the repository root:

    python -m scripts.generate_sample_data

Outputs, in data/sample/:
    donors_messy.csv               5,000 donor rows with known errors injected
    donors_answer_key.csv          one line per injected error
    donors_answer_key_summary.json counts and settings

Row numbers in the answer key are 1-based data rows (file line = row number + 1).
"""

from __future__ import annotations

import argparse
import csv
import json
import random
import unicodedata
from datetime import date, timedelta
from pathlib import Path

SEED = 20261130
N_TOTAL = 5000
N_DUPLICATES = 300
N_MISSING_EMAIL = 200
N_ZIP_LOST_ZERO = 20
N_ZIP_LETTER = 15
N_ZIP_SHORT = 8
N_ZIP_LONG = 7
N_BAD_ZIP = N_ZIP_LOST_ZERO + N_ZIP_LETTER + N_ZIP_SHORT + N_ZIP_LONG
N_BASE = N_TOTAL - N_DUPLICATES
N_ERRORS = N_DUPLICATES + N_MISSING_EMAIL + N_BAD_ZIP

COLUMNS = [
    "first_name",
    "last_name",
    "email",
    "phone",
    "address",
    "city",
    "state",
    "zip",
    "last_gift_date",
    "last_gift_amount",
]
KEY_COLUMNS = ["issue_type", "row_number", "related_row_number", "field", "detail"]

NICKNAMES = {
    "Robert": "Bob",
    "William": "Bill",
    "Elizabeth": "Liz",
    "Margaret": "Peggy",
    "James": "Jim",
    "Michael": "Mike",
    "Jennifer": "Jen",
    "Katherine": "Kate",
    "Patricia": "Pat",
    "Christopher": "Chris",
    "Daniel": "Dan",
    "Jessica": "Jess",
    "Thomas": "Tom",
    "Matthew": "Matt",
    "Anthony": "Tony",
    "Joseph": "Joe",
    "Benjamin": "Ben",
    "Samuel": "Sam",
    "Rebecca": "Becky",
    "Deborah": "Debbie",
    "Steven": "Steve",
    "Andrew": "Andy",
}

FIRST_NAMES = list(
    dict.fromkeys(
        list(NICKNAMES)
        + [
            "María",
            "José",
            "Carlos",
            "Ana",
            "Luis",
            "Sofía",
            "Miguel",
            "Carmen",
            "Juan",
            "Rosa",
            "Jorge",
            "Lucía",
            "Ricardo",
            "Elena",
            "Fernando",
            "Isabel",
            "Andrés",
            "Verónica",
            "Raúl",
            "Inés",
            "Alejandro",
            "Gabriela",
            "Marcus",
            "Tanya",
            "DeShawn",
            "Keisha",
            "Jamal",
            "Latoya",
            "Tyrone",
            "Imani",
            "Piotr",
            "Agnieszka",
            "Tomasz",
            "Kasia",
            "Anh",
            "Linh",
            "Wei",
            "Mei",
            "Priya",
            "Raj",
            "Aisha",
            "Omar",
            "Fatima",
            "Sean",
            "Maureen",
            "Patrick",
            "Colleen",
            "Emily",
            "Hannah",
            "Olivia",
            "Noah",
            "Grace",
            "Henry",
            "Nora",
            "Ethan",
            "Linda",
            "Susan",
            "Karen",
            "Nancy",
            "Paul",
            "Mark",
            "Donald",
            "George",
            "Kevin",
            "Brian",
            "Amanda",
            "Laura",
            "Megan",
            "Heather",
        ]
    )
)

LAST_NAMES = list(
    dict.fromkeys(
        [
            "López",
            "García",
            "Hernández",
            "Rodríguez",
            "Martínez",
            "González",
            "Pérez",
            "Sánchez",
            "Ramírez",
            "Gómez",
            "Flores",
            "Díaz",
            "Torres",
            "Rivera",
            "Morales",
            "Jiménez",
            "Ortiz",
            "Castillo",
            "Vázquez",
            "Guzmán",
            "Reyes",
            "Cruz",
            "Mendoza",
            "Ruiz",
            "Álvarez",
            "Muñoz",
            "Herrera",
            "Medina",
            "Aguilar",
            "Smith",
            "Johnson",
            "Williams",
            "Brown",
            "Jones",
            "Miller",
            "Davis",
            "Wilson",
            "Anderson",
            "Taylor",
            "Thomas",
            "Moore",
            "Jackson",
            "Martin",
            "Lee",
            "Thompson",
            "White",
            "Harris",
            "Clark",
            "Lewis",
            "Robinson",
            "Walker",
            "Young",
            "Allen",
            "King",
            "Wright",
            "Scott",
            "Green",
            "Baker",
            "Adams",
            "Nelson",
            "Hill",
            "Campbell",
            "Mitchell",
            "Roberts",
            "Carter",
            "Phillips",
            "Evans",
            "Turner",
            "Parker",
            "Collins",
            "Edwards",
            "Stewart",
            "Murphy",
            "Kelly",
            "O'Brien",
            "Kowalski",
            "Nowak",
            "Wójcik",
            "Kowalczyk",
            "Nguyen",
            "Tran",
            "Kim",
            "Park",
            "Chen",
            "Wang",
            "Patel",
            "Shah",
            "Khan",
            "Ali",
            "Singh",
            "Okafor",
            "Washington",
            "Jefferson",
            "Banks",
            "Coleman",
            "Simmons",
            "Brooks",
        ]
    )
)

STREETS = [
    "Michigan Ave",
    "State St",
    "Halsted St",
    "Western Ave",
    "Pulaski Rd",
    "Kedzie Ave",
    "Cicero Ave",
    "Clark St",
    "Damen Ave",
    "Ashland Ave",
    "Archer Ave",
    "Cermak Rd",
    "Madison St",
    "Division St",
    "Fullerton Ave",
    "Belmont Ave",
    "Lawrence Ave",
    "Roosevelt Rd",
    "Pershing Rd",
    "Stony Island Ave",
    "Commercial Ave",
    "Wabash Ave",
]

EMAIL_DOMAINS = ["gmail.com", "yahoo.com", "outlook.com", "hotmail.com", "icloud.com", "aol.com"]

# (city, state, zip codes, area codes, weight)
REGIONS = [
    ("Chicago", "IL", [f"{z:05d}" for z in range(60601, 60658)], ["312", "773", "872"], 0.80),
    ("Evanston", "IL", ["60201"], ["847"], 0.02),
    ("Oak Park", "IL", ["60302"], ["708"], 0.02),
    ("Cicero", "IL", ["60804"], ["708"], 0.02),
    ("Skokie", "IL", ["60076"], ["847"], 0.02),
    ("Berwyn", "IL", ["60402"], ["708"], 0.02),
    ("Naperville", "IL", ["60540"], ["630"], 0.02),
    ("Boston", "MA", [f"{z:05d}" for z in range(2108, 2131)], ["617", "857"], 0.04),
    ("Providence", "RI", ["02903"], ["401"], 0.01),
    ("Hartford", "CT", ["06103"], ["860"], 0.01),
    ("Newark", "NJ", ["07102"], ["973"], 0.02),
]

ACCENTED = {"a": "á", "e": "é", "i": "í", "o": "ó", "u": "ú"}


def strip_accents(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text)
    return "".join(c for c in decomposed if not unicodedata.combining(c))


def ascii_slug(text: str) -> str:
    return "".join(c for c in strip_accents(text).lower() if c.isascii() and c.isalnum())


def _make_base_rows(rng: random.Random) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    seen_people: set[tuple[str, str, str]] = set()
    seen_emails: set[str] = set()
    weights = [r[4] for r in REGIONS]
    while len(rows) < N_BASE:
        city, state, zips, areas, _ = rng.choices(REGIONS, weights)[0]
        first = rng.choice(FIRST_NAMES)
        last = rng.choice(LAST_NAMES)
        zip_code = rng.choice(zips)
        if (first, last, zip_code) in seen_people:
            continue
        seen_people.add((first, last, zip_code))

        local = f"{ascii_slug(first)}.{ascii_slug(last)}"
        email = f"{local}@{rng.choice(EMAIL_DOMAINS)}"
        while email in seen_emails:
            email = f"{local}{rng.randint(1, 99)}@{rng.choice(EMAIL_DOMAINS)}"
        seen_emails.add(email)

        street = f"{rng.randint(100, 9899)} {rng.choice(STREETS)}"
        if rng.random() < 0.2:
            street += f", Apt {rng.randint(1, 30)}"
        phone = f"({rng.choice(areas)}) {rng.randint(200, 999)}-{rng.randint(0, 9999):04d}"
        gift_date = date(2023, 1, 1) + timedelta(days=rng.randint(0, 1399))
        rows.append(
            {
                "first_name": first,
                "last_name": last,
                "email": email,
                "phone": phone,
                "address": street,
                "city": city,
                "state": state,
                "zip": zip_code,
                "last_gift_date": gift_date.isoformat(),
                "last_gift_amount": str(rng.choice([10, 15, 20, 25, 25, 50, 50, 100, 250])),
            }
        )
    return rows


def _swap_adjacent(text: str, rng: random.Random) -> str | None:
    spots = [i for i in range(1, len(text) - 2) if text[i] != text[i + 1]]
    if not spots:
        return None
    i = rng.choice(spots)
    return text[:i] + text[i + 1] + text[i] + text[i + 2 :]


def _name_variant(first: str, last: str, rng: random.Random) -> tuple[str, str, str]:
    """Return (first, last, kind) for a near-duplicate spelling of a name."""
    kinds = ["accent", "swap_last", "drop_letter", "nickname", "case", "swap_first"]
    weights = [3, 3, 2, 2, 2, 1]
    while True:
        kind = rng.choices(kinds, weights)[0]
        if kind == "accent":
            new_first, new_last = strip_accents(first), strip_accents(last)
            if (new_first, new_last) != (first, last):
                return new_first, new_last, "accents_removed"
            for i, ch in enumerate(last):
                if ch in ACCENTED:
                    return first, last[:i] + ACCENTED[ch] + last[i + 1 :], "accent_added"
        elif kind == "swap_last":
            new_last = _swap_adjacent(last, rng)
            if new_last:
                return first, new_last, "typo_swapped_letters"
        elif kind == "drop_letter" and len(last) >= 5:
            i = rng.randrange(1, len(last) - 1)
            return first, last[:i] + last[i + 1 :], "typo_dropped_letter"
        elif kind == "nickname" and first in NICKNAMES:
            return NICKNAMES[first], last, "nickname"
        elif kind == "case":
            return first.upper(), last.upper(), "uppercase"
        elif kind == "swap_first":
            new_first = _swap_adjacent(first, rng)
            if new_first:
                return new_first, last, "typo_swapped_letters"


def make_near_duplicate(row: dict[str, str], rng: random.Random) -> tuple[dict[str, str], str]:
    """Copy a row with a realistic variation. ZIP stays the same (blocking key)."""
    new = dict(row)
    new["first_name"], new["last_name"], kind = _name_variant(
        row["first_name"], row["last_name"], rng
    )
    roll = rng.random()
    if roll < 0.5:
        pass  # same email
    elif roll < 0.75:
        new["email"] = row["email"].upper()
    else:
        local = row["email"].split("@")[0]
        other = [d for d in EMAIL_DOMAINS if not row["email"].endswith("@" + d)]
        new["email"] = f"{local}@{rng.choice(other)}"
    if rng.random() < 0.5:
        new["phone"] = "".join(c for c in row["phone"] if c.isdigit())
    if rng.random() < 0.25:
        for short, long in ((" St", " Street"), (" Ave", " Avenue"), (" Rd", " Road")):
            if short in new["address"]:
                new["address"] = new["address"].replace(short, long, 1)
                break
    return new, kind


def build_dataset(seed: int = SEED) -> dict:
    """Build the messy rows and the answer key in memory."""
    rng = random.Random(seed)
    base = _make_base_rows(rng)

    zero_zip = [i for i, r in enumerate(base) if r["zip"].startswith("0")]
    lost_zero = rng.sample(zero_zip, N_ZIP_LOST_ZERO)
    available = [i for i in range(N_BASE) if i not in set(lost_zero)]
    picks = rng.sample(available, N_DUPLICATES + N_MISSING_EMAIL + (N_BAD_ZIP - N_ZIP_LOST_ZERO))
    dup_sources = picks[:N_DUPLICATES]
    missing_email = picks[N_DUPLICATES : N_DUPLICATES + N_MISSING_EMAIL]
    other_bad_zip = picks[N_DUPLICATES + N_MISSING_EMAIL :]

    issues: list[
        tuple[str, int, int | None, str, str]
    ] = []  # type, uid, related uid, field, detail

    for i in lost_zero:
        base[i]["zip"] = base[i]["zip"][1:]
        issues.append(("invalid_zip", i, None, "zip", "lost_leading_zero"))
    for n, i in enumerate(other_bad_zip):
        z = base[i]["zip"]
        if n < N_ZIP_LETTER:
            pos = z.index("0")
            base[i]["zip"] = z[:pos] + "O" + z[pos + 1 :]
            issues.append(("invalid_zip", i, None, "zip", "letter_in_zip"))
        elif n < N_ZIP_LETTER + N_ZIP_SHORT:
            base[i]["zip"] = z[:-1]
            issues.append(("invalid_zip", i, None, "zip", "too_short"))
        else:
            base[i]["zip"] = z + str(rng.randint(0, 9))
            issues.append(("invalid_zip", i, None, "zip", "too_long"))
    for i in missing_email:
        base[i]["email"] = ""
        issues.append(("missing_email", i, None, "email", "blank"))

    entries = list(base)
    for k, src in enumerate(dup_sources):
        variant, kind = make_near_duplicate(base[src], rng)
        entries.append(variant)
        issues.append(("likely_duplicate", N_BASE + k, src, "name", kind))

    order = list(range(N_TOTAL))
    rng.shuffle(order)
    row_number = {uid: pos + 1 for pos, uid in enumerate(order)}

    key_rows = [
        {
            "issue_type": issue_type,
            "row_number": row_number[uid],
            "related_row_number": row_number[related] if related is not None else "",
            "field": field,
            "detail": detail,
        }
        for issue_type, uid, related, field, detail in issues
    ]
    key_rows.sort(key=lambda r: (r["issue_type"], r["row_number"]))

    counts: dict[str, int] = {}
    for r in key_rows:
        counts[r["issue_type"]] = counts.get(r["issue_type"], 0) + 1
    summary = {
        "seed": seed,
        "total_rows": N_TOTAL,
        "total_injected_errors": len(key_rows),
        "errors_by_type": dict(sorted(counts.items())),
        "note": "likely_duplicate: row_number is the near-duplicate copy; related_row_number "
        "is the original. Row numbers are 1-based data rows (file line = row number + 1).",
    }
    return {
        "rows": [entries[uid] for uid in order],
        "key_rows": key_rows,
        "summary": summary,
    }


def write_dataset(out_dir: Path, seed: int = SEED) -> dict:
    """Write the three output files into out_dir and return the summary."""
    data = build_dataset(seed)
    out_dir.mkdir(parents=True, exist_ok=True)
    with open(out_dir / "donors_messy.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(data["rows"])
    with open(out_dir / "donors_answer_key.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=KEY_COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(data["key_rows"])
    with open(out_dir / "donors_answer_key_summary.json", "w", newline="\n", encoding="utf-8") as f:
        json.dump(data["summary"], f, indent=2, sort_keys=True, ensure_ascii=False)
        f.write("\n")
    return data["summary"]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--out", default="data/sample", help="output directory")
    parser.add_argument("--seed", type=int, default=SEED)
    args = parser.parse_args()
    summary = write_dataset(Path(args.out), args.seed)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
