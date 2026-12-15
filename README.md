# Zainab Rizwan — Portfolio

A responsive dark AI/technology-themed portfolio built with FastAPI, Jinja2, HTML, CSS and JavaScript. It includes a database-backed admin area for adding, editing and deleting project cards. WattWise is bundled locally under `static/projects/wattwise.html`, so its demo opens for visitors rather than relying on a `file:///` link from one computer.

## Run on Windows

1. Extract this folder.
2. Open PowerShell in the extracted `Zainab_Portfolio` folder.
3. Create and activate a virtual environment:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation, use `\.venv\Scripts\python.exe` in the commands below instead.
4. Install dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```
5. Copy `.env.example` to `.env`, then set a private `ADMIN_PASSWORD` and a long random `SESSION_SECRET`. Do not share these values or commit `.env` to GitHub.
6. Start the website:

   ```powershell
   python -m uvicorn main:app --reload
   ```
7. Open `http://127.0.0.1:8000`. Admin: `http://127.0.0.1:8000/admin/login`.

The default database is local SQLite (`portfolio.db`). For hosted deployment, configure a persistent PostgreSQL `DATABASE_URL` and the two secret environment variables in the hosting dashboard. Do not use an ephemeral filesystem for the production database.

## Project links

- HMS live demo: https://hms-wlv0.onrender.com
- HMS GitHub: https://github.com/ZR-800/HMS
- WattWise demo: served by this portfolio at `/static/projects/wattwise.html`
- WattWise GitHub: not available yet

## Personal details

The education entry uses the institution name supplied by Zainab: Centre for Advanced Studies in Pure and Applied Mathematics (CASPAM), Bahauddin Zakariya University (BZU), Multan. No certificates section or profile photo is included.
