# Publish ROSTERGUARD as a public website

The code is deploy-ready, but a public URL cannot be created without the project team's GitHub, hosting and database accounts. Do not share passwords with anyone.

## 1. Put the project on GitHub
1. Extract `ROSTERGUARD_Full_Web_Application.zip` on your computer.
2. Sign in to GitHub and create a new **private** or **public** repository named `rosterguard-mis-prototype`.
3. Choose **Add file → Upload files**. Upload the *contents* of the extracted project folder so `app.py`, `requirements.txt`, `render.yaml`, `templates/`, `static/`, `data/` and `rosterguard.db` are at the repository root. Do not upload the ZIP as a single file.
4. Commit the files.

## 2. Create the persistent database
1. Create a PostgreSQL database with a managed provider such as Neon.
2. Copy its connection string. Treat it as a password. Do not put it in GitHub or send it in chat.

## 3. Deploy the website on Render
1. Sign in to Render and choose **New → Web Service**.
2. Connect the GitHub repository.
3. Set build command to `pip install -r requirements.txt`.
4. Set start command to `gunicorn app:app --bind 0.0.0.0:$PORT --workers 1 --timeout 120`.
5. Add environment variables: `SECRET_KEY` (a long random value) and `DATABASE_URL` (the PostgreSQL connection string).
6. Deploy. Render will provide a public HTTPS URL.

## 4. Verify after deployment
- Open the homepage.
- Run a simulation and confirm a result page appears.
- Open Scenario History and confirm the run is saved.
- Restart/redeploy and confirm history remains (this tests PostgreSQL persistence).
- Download `/export.xlsx` and inspect the workbook.

## Database choices
- Local run: SQLite file `rosterguard.db`, included in the package.
- Hosted run: PostgreSQL recommended, because free web-host filesystems may be temporary. The app uses `DATABASE_URL` when supplied.

Hosting provider plans, limits and pricing can change. Check current terms before selecting a plan.
