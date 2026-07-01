# Exchange Rates ETL Pipeline

A modular ETL pipeline that extracts exchange rate records from the [Frankfurter API](https://api.frankfurter.dev), validates and transforms the data, and loads clean records into a PostgreSQL database.

## Tech Stack

- Python 3.x
- PostgreSQL + psycopg2
- pandas
- python-dotenv
- pytest

## Project Structure

```
exchange_tracker_pipeline/
├── sql/
│   └── create_table.sql    # DDL to create the shipments table
├── tests/
│   ├── test_extract.py
│   ├── test_transform.py
│   └── test_load.py
├── exceptions.py           # Custom pipeline exceptions
├── logger.py               # Centralized logger
├── extract.py              # Fetch API data into a named tuple
├── transform.py            # Validates and cleans rows
├── load.py                 # Inserts clean rows into PostgreSQL
├── main.py                 # Pipeline entrypoint
├── conftest.py             # Adds root to sys.path for pytest
├── requirements.txt
└── .env
```

## Setup

### 1. Clone the repo and create a virtual environment

```bash
git clone https://github.com/sammmcm/Exchange-Tracker-Pipeline.git
cd Exchange-Tracker-Pipeline
python -m venv venv
venv\Scripts\activate      # Windows
source venv/bin/activate   # Mac/Linux
pip install -r requirements.txt
```

### 2. Configure environment variables

Create a `.env` file in the root directory:

```
DB_HOST=localhost
DB_PORT=5432
DB_NAME=your_database
DB_USER=your_user
DB_PASSWORD=your_password
```

### 3. Create the database table

```bash
psql -U your_user -d your_database -f sql/create_table.sql
```

**Schema:**

| Column | Type | Constraints |
|---|---|---|
| exchange_id | SERIAL | PRIMARY KEY |
| date | DATE | NOT NULL |
| base_currency | VARCHAR(3) | NOT NULL |
| target_currency | VARCHAR(3) | NOT NULL |
| rate | NUMERIC(12,6) | NOT NULL |
| fetched_at | TIMESTAMP | NOT NULL |

Unique constraint on `(date, base_currency, target_currency)` — enables idempotent upserts.

### 4. Run the pipeline

```bash
python main.py
```

**Example output:**

| date | base_currency | target_currency | rate | fetched_at |
|---|---|---|---|---|
| 2026-06-23 | USD | MXN | 18.3 | 2026-06-23 09:14:02 |
| 2026-06-23 | USD | GBP | 0.79 | 2026-06-23 09:14:02 |
| 2026-06-23 | USD | JPY | 144.2 | 2026-06-23 09:14:02 |

## Running Tests

```bash
pytest tests/
```

## Design Decisions

- **`NamedTuple` for `ExtractResult`** — allows accessing `raw.data` and `raw.fetched_at` by name instead of index, making the handoff between extract and transform explicit and readable.
- **Upsert with `ON CONFLICT`** — re-runs on the same day overwrite stale rates rather than failing or creating duplicates.
- **`execute_values` over `executemany`** — inserts all rows in a single round-trip to the database.
- **Custom exceptions per stage** — `ExtractionError`, `TransformError`, and `LoadError` all inherit from `PipelineError`, so callers can catch them individually or as a group.
- **Centralized logger** — a single `get_logger()` factory ensures consistent formatting across all modules.