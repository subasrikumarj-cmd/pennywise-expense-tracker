# PennyWise — Expense Tracker

A responsive expense-tracking web application built with Python, Flask and SQLite.

## Features
- Add expenses with title, amount, category, date and optional notes.
- View total spending, current-month spending and transaction count.
- Filter transactions by category.
- Delete an expense.
- SQLite database storage, input validation and basic error logging.
- Responsive desktop and mobile layout.

## Run locally
1. Install Python 3.10 or later.
2. Open this folder in a terminal.
3. Create and activate a virtual environment (recommended).
4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
5. Start the application:
   ```bash
   python app.py
   ```
6. Open http://127.0.0.1:5000 in your browser.

## Deploy on Render (free tier)
1. Push this project to a GitHub repository.
2. In Render, create a new **Web Service** and connect the repository.
3. Use build command `pip install -r requirements.txt`.
4. Use start command `gunicorn app:app`.
5. Select the free instance type and deploy.

The free hosting filesystem may be temporary and the service may sleep when idle. SQLite data stored on that filesystem may be lost after a restart or redeploy. This project is suitable for a learning/demo deployment, not important financial records. Do not enter real sensitive financial information.

## Security notes
- Set a strong `SECRET_KEY` environment variable before public deployment.
- This demo has no user login and is intended for local learning or non-sensitive demo data.
- Do not store real personal or financial information in a public demo.
