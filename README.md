# Phishing Awareness Simulation Using Social Engineering Techniques

A safe, consent-based classroom simulation for measuring phishing-awareness behaviours. Built with Python, Flask, SQLite, HTML and CSS.

## Safety design
- Does **not** collect, store, or request real passwords, OTPs, personal data, or payment details.
- Simulation pages immediately disclose the exercise and teach warning signs.
- Use only with a test group that has been informed and has agreed to participate.
- Do not impersonate real services or send unsolicited messages.
- The app does not send email. It creates unique test links that the project team can share with consent.

## Features
- Admin login and dashboard
- Campaign creation with participant labels
- Unique simulation link for each participant
- Open, click, report and training-view event tracking
- Campaign-level statistics and CSV export
- SQLite database created automatically

## Setup (Windows)
1. Install Python 3.10 or newer.
2. Extract the project ZIP and open Command Prompt in the project folder.
3. Create and activate a virtual environment:
   ```bat
   python -m venv venv
   venv\Scripts\activate
   ```
4. Install dependencies:
   ```bat
   pip install -r requirements.txt
   ```
5. Start the app:
   ```bat
   python app.py
   ```
6. Open `http://127.0.0.1:5000`.

## Demo admin credentials
- Username: `admin`
- Password: `ChangeMe123!`

Change these before any demonstration by setting environment variables:
```bat
set ADMIN_USERNAME=youradmin
set ADMIN_PASSWORD=use-a-strong-password
set SECRET_KEY=use-a-long-random-secret
python app.py
```

## Suggested demonstration
1. Sign in to the admin dashboard.
2. Create a campaign and enter participant labels (one per line).
3. Open the campaign detail page and copy a unique simulation link.
4. Use the link only with a consenting test participant. For a quick demo, open it in another browser/incognito session.
5. Click “Review the notice” to record a click, or “Report this message” to record a report.
6. View results in the dashboard and export the campaign CSV.

## Metrics
- Open rate = unique participants who opened / total participants × 100
- Click rate = unique participants who clicked / total participants × 100
- Report rate = unique participants who reported / total participants × 100
- Training completion = unique participants who viewed training / total participants × 100

The dashboard counts unique participants per event type. Repeated opens are recorded in the event log but count once in the campaign summary.

## Limitations
- Localhost links work only on the same computer. A shared network or hosted deployment is required for remote participants.
- This is an educational prototype, not a production email-security product.
- Event tracking is limited to the generated token and event type; it intentionally avoids collecting IP addresses or device fingerprints.
- For formal research, obtain instructor approval, informed consent, and report aggregate results without identifying participants.

## Project team
- Shaikh Md Marup Yunush Ali
- Swayam Uddepta Bhuyan
- Vyom Singh Rawat
