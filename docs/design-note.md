# DataTrust Rescue AI: Design Note (Week 1)

**Goal:** a user uploads a CSV, JSON, or XLSX export and learns three things: what is wrong with the data, what it is likely costing them, and what to fix first.

**Flow:** upload → choose a profile → confirm column mapping → review results (Health Score, issues, Data Damage Calculator) → approve fixes → download cleaned file, change log, and printable report.

## The three profiles

Each profile defines which columns the app looks for (auto-suggested mapping) and which fields must be filled in. Blank required fields are flagged as missing information.

### 1. People (customers, donors, members)

| Field | Required | Notes |
| --- | --- | --- |
| Name | Yes | One full-name column, or first and last name columns |
| Email | Yes | |
| Phone | Yes | |
| ZIP code | Yes | Read as text so leading zeros are not lost |
| Street address | No | |
| City | No | |
| State | No | |

Checks: exact and likely duplicates, missing fields, invalid email, phone, and ZIP, inconsistent city and state spellings.

### 2. Transactions (sales, donations, payments)

| Field | Required | Notes |
| --- | --- | --- |
| Date | Yes | |
| Amount | Yes | |
| Customer or donor ID | Yes | An email may stand in when there is no ID |
| Transaction ID | No | Invoice or receipt number |
| Item ID | No | Product or fund code |
| Quantity | No | |
| Category | No | |

Checks: duplicate transactions (same person, amount, short window), zero or negative amounts, future dates, statistical outliers, missing customer IDs.

### 3. Inventory (items, stock counts)

| Field | Required | Notes |
| --- | --- | --- |
| Item ID | Yes | |
| Item name | Yes | |
| Counted quantity | Yes | |
| System quantity | No | Needed to find count mismatches |
| Unit cost | No | If missing, the user enters one for the damage estimate |
| Category, location, reorder level, last counted | No | |

Checks: duplicate item IDs, missing fields, negative quantities, count mismatches, inconsistent categories.

These definitions live in `app/profiles.py` and are covered by tests.

## Key design decisions

- **No raw-file retention.** Uploads are processed in memory and discarded. Only anonymous counts are stored. The approval screen and 60-minute downloads need the data to exist briefly, so results are held in a short-lived in-memory session on a single server instance. A restart clears it. Revisit if the app ever needs more than one instance.
- **Transparent estimates.** Every dollar figure is shown with its formula and the user's own assumptions. Formulas live in one tested module (`app/damage.py`, Week 4).
- **Risky fixes need approval.** Safe fixes (trim spaces, fix case) apply automatically. Merging possible duplicates never does.
- **One app, no frontend build.** FastAPI serves Jinja2 pages.
- **Sample data uses the standard library, not Faker.** The generator is deterministic and reproduces the committed answer key exactly.

## Test dataset

`data/sample/donors_messy.csv` has 5,000 donor rows with 550 injected errors, recorded in `donors_answer_key.csv`:

| Error | Count |
| --- | --- |
| Likely duplicates (name typos, accents, nicknames, case, same ZIP) | 300 |
| Missing email | 200 |
| Invalid ZIP (lost leading zero 20, letter in ZIP 15, too short 8, too long 7) | 50 |

Accuracy on this set will be reported as results on **synthetic** data. Real files will differ.

## Open items

- Final hosting provider (the brief names Render; the launch requirement says not Render).
- Copyright holder for the license, and who owns the hosting, Stripe, and domain accounts.
