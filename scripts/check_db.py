"""Check the Neon connection from your machine.

export DATABASE_URL="postgresql://...?sslmode=require"
python -m scripts.check_db
"""

from __future__ import annotations

import sys

from app import db


def main() -> int:
    ok, detail = db.ping()
    print("Database connection:", "OK" if ok else f"FAILED ({detail})")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
