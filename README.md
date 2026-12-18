# ROSTERGUARD — full-stack MIS prototype

## What is included
- Flask web application with Dashboard, Scenario Simulator, Saved Scenario History, Data Explorer and MIS/Project Alignment pages.
- Relational database: SQLite by default; PostgreSQL supported through `DATABASE_URL`.
- Database tables: `crew`, `duty_block`, `flight`, `scenario`.
- First-run database seeding from the included synthetic CSV files in `data/`.
- Scenario persistence: each simulation is saved and can be reopened later.
- Excel export with Crew, Duty Blocks, Flights, Scenario History and Assumptions worksheets.
- CSV exports for each master-data table.
- Render deployment configuration.
- Prebuilt SQLite database (`rosterguard.db`) containing the initial synthetic records.
- `ROSTERGUARD_Database.xlsx` for offline inspection.
- `PROJECT_ALIGNMENT.md` and `PRESENTATION_GUIDE.md` mapped to the MIS assignment brief.

## Run locally (Mac)
```bash
cd rosterguard_fullstack
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000

Windows:
```powershell
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

## Database
The package includes a pre-seeded `rosterguard.db` (SQLite). If the database is absent or empty, the app creates the schema and seeds it from `data/*.csv` on first run. It stores each scenario in the `scenario` table. The database is normalized into four core entities:
- Crew: crew master and reserve eligibility.
- DutyBlock: assigned crew, base, aircraft type and duty window.
- Flight: flight legs belonging to duty blocks.
- Scenario: user inputs, computed summary and detailed results (JSON snapshot).

To use PostgreSQL, set `DATABASE_URL` to a PostgreSQL connection URL. The app normalizes standard `postgresql://` URLs to the psycopg driver. For a persistent hosted database, create a free/low-cost PostgreSQL database with a provider such as Neon and set `DATABASE_URL` in the hosting provider's environment variables. Never put database credentials in source code or commit them to Git.

## Host publicly (Render + Neon)
1. Create a GitHub repository and upload the contents of this folder (not the ZIP file itself).
2. Create a PostgreSQL database with Neon. Copy its pooled connection string; ensure it starts with `postgresql://` and includes SSL settings if the provider requires them.
3. In Render, choose New > Web Service, connect the GitHub repository, and use:
   - Build command: `pip install -r requirements.txt`
   - Start command: `gunicorn app:app --bind 0.0.0.0:$PORT --workers 1 --timeout 120`
4. Add environment variables in Render:
   - `SECRET_KEY`: a long random value
   - `DATABASE_URL`: the Neon connection string
5. Deploy. Render provides a public `onrender.com` URL.
6. Test the URL: dashboard loads, run a scenario, open History, and download the Excel workbook.

Important: a Render service with SQLite on its own temporary filesystem is not a durable production database. Use PostgreSQL for a hosted demo whose scenario history must survive redeploys/restarts. Render free services may sleep when idle; the first request can take time to wake.

## Prototype use
1. Run a baseline scenario with no crew unavailable.
2. Mark one or more operating crew unavailable.
3. Change standby rank limit, delay, duty threshold and prior rest assumption.
4. Compare coverage and reserve deployment.
5. Save and compare scenarios from History.
6. Export the database workbook for audit and presentation.

## Data and safety
All records are synthetic and are not IndiGo data. Duty/rest thresholds are illustrative parameters, not legal FDTL limits. This academic prototype is not an operational airline system and must not be used to roster real crew or make flight-safety decisions. It does not model full crew pairing, cumulative duty/rest limits, time zones, positioning/deadheading, reserve call-out rules, aircraft rotations, airport slots or all DGCA requirements.
