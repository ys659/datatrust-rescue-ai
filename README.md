# DataTrust Rescue AI

Find the duplicate, missing, and inconsistent records that quietly cost small businesses and nonprofits money, see the estimated dollar impact, and download a cleaned dataset.

> **Status: Week 1 skeleton.** The app serves a placeholder page and a health check. Upload, detection, and the Data Damage Calculator are planned. See `docs/design-note.md`.

## Quick start

Requires Python 3.12.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt

uvicorn app.main:app --reload      # http://127.0.0.1:8000  and  /health
pytest -q
ruff check .
```

Run with Docker:

```bash
docker build -t datatrust-rescue-ai .
docker run --rm -p 8000:8000 datatrust-rescue-ai
curl http://127.0.0.1:8000/health   # {"status":"ok"}
```

## Connect the Neon database

1. Create a free project at neon.com and copy the connection string (Project > Connect).
2. Locally: `cp .env.example .env`, paste the string, then `export DATABASE_URL="..."`.
3. Check it: `python -m scripts.check_db`, or open `/health/db` (returns 200 when connected, 503 otherwise).
4. On the host (for example Render), add `DATABASE_URL` as an environment variable. Never commit it.

`/health` does not touch the database, so a Neon cold start never fails the host's health check.

## Deploy (skeleton)

Create a Docker web service from this repo, set `DATABASE_URL`, and set the health check path to `/health`. The container listens on the `PORT` the host provides.

## Sample data

```bash
python -m scripts.generate_sample_data
```

Writes `data/sample/donors_messy.csv` (5,000 rows with 550 injected errors) and `donors_answer_key.csv`. Output is deterministic; a test fails if the committed files drift from the generator.

## Layout

```
app/            FastAPI app (main.py), database (db.py), dataset profiles (profiles.py)
app/checks/     detection checks, one file per check (Week 3)
app/templates/  Jinja2 pages
scripts/        sample-data generator, database check
data/sample/    synthetic donor file and answer key
docs/           design note
tests/          pytest suite
.github/        CI (Ruff, pytest, pip-audit, Docker build) and Dependabot
```

## Notes

- Pinned versions in `requirements*.txt` were set without checking the latest releases. Update them and review `pip-audit` output before the first public deploy.
- Run `ruff format .` once before enabling a format check in CI.
- Estimates produced by this tool are not financial or legal advice.

## License

MIT. See `LICENSE` (copyright holder still to be confirmed).
