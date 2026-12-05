from flask import Flask, render_template, request, redirect, url_for, session, flash, Response, abort
import sqlite3, secrets, csv, io, os
from datetime import datetime

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'change-this-demo-secret-key')
DB = os.path.join(os.path.dirname(__file__), 'simulation.db')
ADMIN_USER = os.environ.get('ADMIN_USER', 'admin')
ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', 'ChangeMe123!')


def db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con


def init_db():
    with db() as con:
        con.execute('''CREATE TABLE IF NOT EXISTS participants (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            token TEXT UNIQUE NOT NULL,
            created_at TEXT NOT NULL)''')
        con.execute('''CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            participant_id INTEGER NOT NULL,
            event_type TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY(participant_id) REFERENCES participants(id))''')


def record(token, event_type):
    with db() as con:
        p = con.execute('SELECT id FROM participants WHERE token=?', (token,)).fetchone()
        if not p:
            abort(404)
        con.execute('INSERT INTO events(participant_id,event_type,created_at) VALUES(?,?,?)',
                    (p['id'], event_type, datetime.now().strftime('%Y-%m-%d %H:%M:%S')))


@app.route('/')
def home():
    return render_template('home.html')


@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        if request.form.get('username') == ADMIN_USER and request.form.get('password') == ADMIN_PASSWORD:
            session['admin'] = True
            return redirect(url_for('dashboard'))
        flash('Incorrect username or password.')
    return render_template('admin_login.html')


@app.route('/admin/logout')
def admin_logout():
    session.clear()
    return redirect(url_for('home'))


def admin_required():
    if not session.get('admin'):
        return redirect(url_for('admin_login'))
    return None


@app.route('/admin')
def dashboard():
    check = admin_required()
    if check: return check
    with db() as con:
        participants = con.execute('SELECT * FROM participants ORDER BY id DESC').fetchall()
        events = con.execute('''SELECT e.*, p.name FROM events e JOIN participants p ON p.id=e.participant_id
                                ORDER BY e.id DESC LIMIT 50''').fetchall()
        totals = {r['event_type']: r['n'] for r in con.execute(
            'SELECT event_type, COUNT(*) n FROM events GROUP BY event_type').fetchall()}
    return render_template('dashboard.html', participants=participants, events=events, totals=totals)


@app.route('/admin/add-participant', methods=['POST'])
def add_participant():
    check = admin_required()
    if check: return check
    name = request.form.get('name', '').strip()
    if not name:
        flash('Enter a participant label or name.')
    else:
        with db() as con:
            con.execute('INSERT INTO participants(name,token,created_at) VALUES(?,?,?)',
                        (name, secrets.token_urlsafe(18), datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
        flash('Participant link created.')
    return redirect(url_for('dashboard'))


@app.route('/email/<token>')
def email_preview(token):
    with db() as con:
        p = con.execute('SELECT * FROM participants WHERE token=?', (token,)).fetchone()
    if not p: abort(404)
    return render_template('email_preview.html', participant=p, token=token)


@app.route('/sim/<token>')
def simulation(token):
    with db() as con:
        p = con.execute('SELECT * FROM participants WHERE token=?', (token,)).fetchone()
    if not p: abort(404)
    record(token, 'email_opened')
    return render_template('simulation.html', token=token)


@app.route('/sim/<token>/review', methods=['POST'])
def review_notice(token):
    record(token, 'review_clicked')
    return redirect(url_for('demo_login', token=token))


@app.route('/sim/<token>/report', methods=['POST'])
def report_notice(token):
    record(token, 'reported_message')
    return redirect(url_for('awareness', token=token, reason='reported'))


@app.route('/demo-login/<token>')
def demo_login(token):
    with db() as con:
        p = con.execute('SELECT id FROM participants WHERE token=?', (token,)).fetchone()
    if not p: abort(404)
    return render_template('demo_login.html', token=token)


@app.route('/demo-login/<token>/submit', methods=['POST'])
def demo_submit(token):
    # Deliberately discard all form values. Only the event type is stored.
    record(token, 'attempted_entry')
    return redirect(url_for('awareness', token=token, reason='attempted'))


@app.route('/awareness/<token>')
def awareness(token):
    with db() as con:
        p = con.execute('SELECT id FROM participants WHERE token=?', (token,)).fetchone()
    if not p: abort(404)
    reason = request.args.get('reason', 'reported')
    record(token, 'training_viewed')
    return render_template('training.html', reason=reason)


@app.route('/admin/export.csv')
def export_csv():
    check = admin_required()
    if check: return check
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Participant', 'Email opened', 'Review clicked', 'Reported', 'Attempted entry', 'Training viewed'])
    with db() as con:
        people = con.execute('SELECT id,name FROM participants ORDER BY id').fetchall()
        for p in people:
            counts = {r['event_type']: r['n'] for r in con.execute(
                'SELECT event_type,COUNT(*) n FROM events WHERE participant_id=? GROUP BY event_type', (p['id'],)).fetchall()}
            writer.writerow([p['name'], counts.get('email_opened',0), counts.get('review_clicked',0),
                             counts.get('reported_message',0), counts.get('attempted_entry',0), counts.get('training_viewed',0)])
    return Response(output.getvalue(), mimetype='text/csv', headers={'Content-Disposition':'attachment; filename=phishing_awareness_results.csv'})


if __name__ == '__main__':
    init_db()
    app.run(host='127.0.0.1', port=5000, debug=False)
