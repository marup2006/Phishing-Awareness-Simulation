from flask import Flask, render_template, request, redirect, url_for, session, flash, make_response
import sqlite3, secrets, csv, io, os
from datetime import datetime, timezone
from functools import wraps

APP_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(APP_DIR, "simulation.db")
app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-demo-secret-key")
ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "ChangeMe123!")

def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with db() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS campaigns(
            id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,
            subject TEXT NOT NULL, body TEXT NOT NULL, created_at TEXT NOT NULL)""")
        con.execute("""CREATE TABLE IF NOT EXISTS participants(
            id INTEGER PRIMARY KEY AUTOINCREMENT, campaign_id INTEGER NOT NULL,
            token TEXT UNIQUE NOT NULL, label TEXT NOT NULL,
            created_at TEXT NOT NULL, FOREIGN KEY(campaign_id) REFERENCES campaigns(id))""")
        con.execute("""CREATE TABLE IF NOT EXISTS events(
            id INTEGER PRIMARY KEY AUTOINCREMENT, campaign_id INTEGER NOT NULL,
            token TEXT NOT NULL, event_type TEXT NOT NULL,
            created_at TEXT NOT NULL, FOREIGN KEY(campaign_id) REFERENCES campaigns(id))""")
        count = con.execute("SELECT COUNT(*) FROM campaigns").fetchone()[0]
        if count == 0:
            cur = con.execute(
                "INSERT INTO campaigns(name,subject,body,created_at) VALUES(?,?,?,?)",
                ("Demo awareness campaign", "Action required: review your account notice",
                 "This is a controlled awareness simulation. Never enter a real password on an unexpected page.", now()))
            campaign_id = cur.lastrowid
            for label in ["Demo Participant 1", "Demo Participant 2", "Demo Participant 3"]:
                token = secrets.token_urlsafe(16)
                con.execute("INSERT INTO participants(campaign_id,token,label,created_at) VALUES(?,?,?,?)",
                            (campaign_id, token, label, now()))
init_db()

def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("admin"):
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if request.form.get("username") == ADMIN_USERNAME and request.form.get("password") == ADMIN_PASSWORD:
            session["admin"] = True
            return redirect(url_for("dashboard"))
        flash("Incorrect username or password.")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))

@app.route("/dashboard")
@admin_required
def dashboard():
    with db() as con:
        campaigns = con.execute("SELECT * FROM campaigns ORDER BY id DESC").fetchall()
        summary = con.execute("""SELECT
            (SELECT COUNT(*) FROM participants) participants,
            (SELECT COUNT(*) FROM events WHERE event_type='opened') opens,
            (SELECT COUNT(*) FROM events WHERE event_type='clicked') clicks,
            (SELECT COUNT(*) FROM events WHERE event_type='reported') reports,
            (SELECT COUNT(*) FROM events WHERE event_type='training_viewed') training_views""").fetchone()
        campaign_stats = []
        for c in campaigns:
            p = con.execute("SELECT COUNT(*) FROM participants WHERE campaign_id=?", (c["id"],)).fetchone()[0]
            e = con.execute("SELECT event_type, COUNT(DISTINCT token) n FROM events WHERE campaign_id=? GROUP BY event_type", (c["id"],)).fetchall()
            stats = {x["event_type"]: x["n"] for x in e}
            campaign_stats.append({"campaign": c, "participants": p, "opens": stats.get("opened",0),
                                   "clicks": stats.get("clicked",0), "reports": stats.get("reported",0)})
    return render_template("dashboard.html", summary=summary, campaign_stats=campaign_stats)

@app.route("/campaign/new", methods=["GET", "POST"])
@admin_required
def new_campaign():
    if request.method == "POST":
        name = request.form.get("name","").strip()
        subject = request.form.get("subject","").strip()
        body = request.form.get("body","").strip()
        labels = [x.strip() for x in request.form.get("participants","").splitlines() if x.strip()]
        if not name or not subject or not labels:
            flash("Campaign name, subject and at least one participant label are required.")
            return render_template("new_campaign.html")
        with db() as con:
            cur = con.execute("INSERT INTO campaigns(name,subject,body,created_at) VALUES(?,?,?,?)",
                              (name, subject, body, now()))
            cid = cur.lastrowid
            for label in labels:
                con.execute("INSERT INTO participants(campaign_id,token,label,created_at) VALUES(?,?,?,?)",
                            (cid, secrets.token_urlsafe(16), label, now()))
        flash("Campaign created. Copy the unique simulation links from its campaign page.")
        return redirect(url_for("campaign_detail", campaign_id=cid))
    return render_template("new_campaign.html")

@app.route("/campaign/<int:campaign_id>")
@admin_required
def campaign_detail(campaign_id):
    with db() as con:
        campaign = con.execute("SELECT * FROM campaigns WHERE id=?", (campaign_id,)).fetchone()
        if not campaign:
            return "Campaign not found", 404
        participants = con.execute("SELECT * FROM participants WHERE campaign_id=? ORDER BY id", (campaign_id,)).fetchall()
        events = con.execute("SELECT token,event_type,created_at FROM events WHERE campaign_id=? ORDER BY id DESC LIMIT 100", (campaign_id,)).fetchall()
    return render_template("campaign.html", campaign=campaign, participants=participants, events=events)

@app.route("/s/<token>")
def simulation(token):
    with db() as con:
        p = con.execute("SELECT * FROM participants WHERE token=?", (token,)).fetchone()
        if not p: return "Simulation link not found.", 404
        con.execute("INSERT INTO events(campaign_id,token,event_type,created_at) VALUES(?,?,?,?)",
                    (p["campaign_id"], token, "opened", now()))
    return render_template("simulation.html", token=token)

@app.route("/s/<token>/clicked", methods=["POST"])
def clicked(token):
    with db() as con:
        p = con.execute("SELECT * FROM participants WHERE token=?", (token,)).fetchone()
        if not p: return "Not found", 404
        con.execute("INSERT INTO events(campaign_id,token,event_type,created_at) VALUES(?,?,?,?)",
                    (p["campaign_id"], token, "clicked", now()))
    return redirect(url_for("training", token=token))

@app.route("/s/<token>/reported", methods=["POST"])
def reported(token):
    with db() as con:
        p = con.execute("SELECT * FROM participants WHERE token=?", (token,)).fetchone()
        if not p: return "Not found", 404
        con.execute("INSERT INTO events(campaign_id,token,event_type,created_at) VALUES(?,?,?,?)",
                    (p["campaign_id"], token, "reported", now()))
    return redirect(url_for("training", token=token))

@app.route("/training/<token>")
def training(token):
    with db() as con:
        p = con.execute("SELECT * FROM participants WHERE token=?", (token,)).fetchone()
        if not p: return "Not found", 404
        con.execute("INSERT INTO events(campaign_id,token,event_type,created_at) VALUES(?,?,?,?)",
                    (p["campaign_id"], token, "training_viewed", now()))
    return render_template("training.html")

@app.route("/export/<int:campaign_id>.csv")
@admin_required
def export_csv(campaign_id):
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Participant label", "Opened", "Clicked", "Reported", "Training viewed"])
    with db() as con:
        rows = con.execute("SELECT * FROM participants WHERE campaign_id=?", (campaign_id,)).fetchall()
        for p in rows:
            types = {r["event_type"] for r in con.execute(
                "SELECT DISTINCT event_type FROM events WHERE campaign_id=? AND token=?",
                (campaign_id,p["token"])).fetchall()}
            writer.writerow([p["label"], int("opened" in types), int("clicked" in types),
                             int("reported" in types), int("training_viewed" in types)])
    response = make_response(output.getvalue())
    response.headers["Content-Disposition"] = f"attachment; filename=campaign_{campaign_id}_results.csv"
    response.headers["Content-Type"] = "text/csv"
    return response

if __name__ == "__main__":
    app.run(debug=False)
